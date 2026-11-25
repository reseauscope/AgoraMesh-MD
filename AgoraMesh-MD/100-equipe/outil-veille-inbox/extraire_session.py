"""Extrait d'une session d'IDE (Codex ou Claude Code), à citer dans une revue.

Lecture seule : le fichier de session n'est jamais modifié, rien n'est écrit sur le disque,
l'extrait va sur la sortie standard. La session reste sur le poste (AGENTS.md § 9) : on ne
copie dans le projet que cet extrait, qui porte l'empreinte SHA-256 du fichier d'origine.

Usage :
  python extraire_session.py <fichier.jsonl>                    extrait Markdown complet
  python extraire_session.py <fichier.jsonl> --id "#<id>"       seulement ce qui cite cet identifiant INBOX
  python extraire_session.py <fichier.jsonl> --json             même contenu en JSON, pour un autre outil

Où trouver les sessions :
  Codex        ~/.codex/sessions/AAAA/MM/JJ/rollout-*.jsonl
  Claude Code  ~/.claude/projects/<dossier du projet>/<identifiant>.jsonl

L'extrait donne : l'en-tête (IDE, identifiant, commit de départ s'il est enregistré, version),
une ligne par commande (heure, commande, code de sortie, première et dernière ligne de la
sortie), les fichiers modifiés, les tours interrompus et les compactages de contexte, les
identifiants INBOX cités, et le compte des événements que l'outil ne sait pas lire. Rien
n'est écarté en silence : un type inconnu est compté et nommé.

Masquage. Les clés d'API, jetons, mots de passe et clés privées reconnus sont remplacés par
« [masqué] » ; le dossier de travail de la session et le dossier personnel sont remplacés par
« . » et « ~ », pour que l'extrait n'ait que des chemins relatifs (AGENTS.md § 10). Le
masquage repose sur des motifs : relire l'extrait avant de le coller.

Code de sortie : 0 extrait produit ; 1 avec --id, si l'identifiant n'apparaît nulle part ;
2 fichier illisible ou format non reconnu.

Formats lus d'après les fichiers des IDE (Codex : session_meta, turn_context, response_item,
event_msg, compacted ; Claude Code : user, assistant, summary, system). La logique de lecture
de Codex suit celle du lecteur open source openai/euphony (appariement par call_id, commandes
exec_command, patchs apply_patch). Les formats changent avec les versions des IDE : les
exemples de exemples-sessions/ fixent ce que l'outil sait lire.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
from pathlib import Path

ID_INBOX = re.compile(r"#\d{6}-\d{4}-[a-z0-9]+(?:-[a-z0-9]+)*", re.I | re.A)
LONGUEUR_MAX = 200   # caractères gardés d'une ligne de commande ou de sortie

# Motifs de secrets. Liste volontairement large : un faux positif masque un mot, un oubli publie une clé.
SECRETS = [
    re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----.*?(?:-----END [A-Z ]*PRIVATE KEY-----|$)", re.S),
    re.compile(r"\b(?:sk|pk|rk)-(?:proj-|ant-|live-|test-)?[A-Za-z0-9_\-]{16,}"),
    re.compile(r"\b(?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{20,}|\bgithub_pat_[A-Za-z0-9_]{20,}"),
    re.compile(r"\bxox[abposr]-[A-Za-z0-9\-]{10,}"),
    re.compile(r"\bAKIA[0-9A-Z]{16}\b"),
    re.compile(r"\bAIza[0-9A-Za-z_\-]{30,}"),
    re.compile(r"\beyJ[A-Za-z0-9_\-]{10,}\.[A-Za-z0-9_\-]{10,}\.[A-Za-z0-9_\-]{5,}"),   # JWT
    re.compile(r"(?i)\b((?:bearer|basic)\s+)[A-Za-z0-9._~+/=\-]{12,}"),
    re.compile(r"(?i)((?:api[_-]?key|apikey|secret|token|passwd|password|mot[_ ]de[_ ]passe|access[_-]?key)"
               r"[\"']?\s*[:=]\s*[\"']?)[^\s\"',;]{4,}"),
    re.compile(r"(?i)(://[^/\s:@]+:)[^@\s/]+(@)"),   # identifiants dans une URL
]

CODEX_TYPES = {"session_meta", "turn_context", "response_item", "event_msg", "compacted"}
CLAUDE_TYPES = {"user", "assistant", "summary", "system", "file-history-snapshot", "queue-operation"}
CLAUDE_ECRITURE = {"Edit", "Write", "MultiEdit", "NotebookEdit"}
CODEX_EVENTS_SANS_INTERET = {"token_count", "user_message", "agent_message", "agent_reasoning",
                             "agent_reasoning_raw_content", "exec_command_begin", "exec_command_end",
                             "patch_apply_begin", "patch_apply_end", "task_started", "task_complete"}
CODEX_ITEMS_SANS_INTERET = {"message", "reasoning"}


class Masque:
    """Masque les secrets et rend les chemins relatifs."""

    def __init__(self) -> None:
        self.prefixes: list[tuple[str, str]] = []
        maison = os.path.expanduser("~")
        if maison and maison not in ("~", "/"):
            self.prefixes.append((maison, "~"))

    def dossier_de_travail(self, cwd: str) -> None:
        if cwd and cwd not in ("/", "~") and all(cwd != p for p, _ in self.prefixes):
            self.prefixes.insert(0, (cwd.rstrip("/\\"), "."))

    def __call__(self, texte: str) -> str:
        for motif in SECRETS:
            texte = motif.sub(lambda m: (m.group(1) if m.lastindex else "") + "[masqué]"
                              + (m.group(2) if m.lastindex and m.lastindex >= 2 else ""), texte)
        for prefixe, rempl in self.prefixes:
            texte = texte.replace(prefixe, rempl)
        return texte


def _court(texte: str) -> str:
    texte = texte.replace("\r", "").replace("\t", " ")
    return texte if len(texte) <= LONGUEUR_MAX else texte[:LONGUEUR_MAX - 1] + "…"


def _bornes(sortie: str) -> tuple[str, str]:
    lignes = [l for l in sortie.replace("\r", "").split("\n") if l.strip()]
    if not lignes:
        return "", ""
    return _court(lignes[0]), (_court(lignes[-1]) if len(lignes) > 1 else "")


def _texte(valeur) -> str:
    if isinstance(valeur, str):
        return valeur
    if isinstance(valeur, list):
        return "\n".join(t for t in (_texte(v) for v in valeur) if t)
    if isinstance(valeur, dict):
        for cle in ("text", "content", "output", "value"):
            if cle in valeur:
                return _texte(valeur[cle])
    return ""


def _json(texte):
    try:
        return json.loads(texte)
    except (TypeError, ValueError):
        return None


def _fichiers_du_patch(patch: str) -> list[str]:
    return re.findall(r"^\*\*\* (?:Add|Update|Delete) File: (.+?)\s*$", patch, re.M)


def _nouveau() -> dict:
    return {"ide": "", "session": "", "commit": "", "branche": "", "version": "", "modele": "", "debut": "",
            "commandes": [], "fichiers": [], "evenements": [], "ids": [], "inconnus": {}, "lignes_illisibles": 0}


def _inconnu(res: dict, nom: str) -> None:
    res["inconnus"][nom] = res["inconnus"].get(nom, 0) + 1


def _code_sortie_codex(brut) -> tuple[str, str]:
    """(code de sortie, texte de la sortie) d'un function_call_output Codex."""
    texte = brut if isinstance(brut, str) else _texte(brut)
    donnees = _json(texte) if isinstance(texte, str) else None
    if isinstance(donnees, dict):
        meta = donnees.get("metadata") if isinstance(donnees.get("metadata"), dict) else {}
        code = meta.get("exit_code", donnees.get("exit_code", ""))
        return (str(code) if code != "" else ""), _texte(donnees.get("output", "")) or texte
    m = re.search(r"(?:Exit code|Process exited with code):?\s*(-?\d+)", texte or "")
    return (m.group(1) if m else ""), texte or ""


def lire_codex(lignes: list[dict], masque: Masque) -> dict:
    res = _nouveau()
    res["ide"] = "Codex"
    appels: dict[str, dict] = {}
    for ev in lignes:
        type_, charge, heure = ev.get("type"), ev.get("payload") or {}, ev.get("timestamp", "")
        if not isinstance(charge, dict):
            charge = {}
        if type_ == "session_meta":
            res["session"] = res["session"] or str(charge.get("id", ""))
            res["debut"] = res["debut"] or str(charge.get("timestamp", heure))
            res["version"] = res["version"] or str(charge.get("cli_version", ""))
            git = charge.get("git") if isinstance(charge.get("git"), dict) else {}
            res["commit"] = res["commit"] or str(git.get("commit_hash", "") or "")
            res["branche"] = res["branche"] or str(git.get("branch", "") or "")
            masque.dossier_de_travail(str(charge.get("cwd", "") or ""))
        elif type_ == "turn_context":
            res["modele"] = res["modele"] or str(charge.get("model", ""))
            masque.dossier_de_travail(str(charge.get("cwd", "") or ""))
        elif type_ == "compacted":
            res["evenements"].append({"heure": heure, "quoi": "compactage du contexte"})
        elif type_ == "event_msg":
            sous = charge.get("type", "")
            if sous == "turn_aborted":
                raison = charge.get("reason", "")
                res["evenements"].append({"heure": heure, "quoi": "tour interrompu" + (f" ({raison})" if raison else "")})
            elif sous == "context_compacted":
                res["evenements"].append({"heure": heure, "quoi": "compactage du contexte"})
            elif sous not in CODEX_EVENTS_SANS_INTERET:
                _inconnu(res, f"event_msg/{sous or '?'}")
        elif type_ == "response_item":
            sous = charge.get("type", "")
            if sous in ("function_call", "custom_tool_call", "local_shell_call"):
                nom = str(charge.get("name", "") or ("shell" if sous == "local_shell_call" else "outil"))
                ident = str(charge.get("call_id", "") or f"sans-id-{len(appels)}")
                brut = charge.get("arguments", charge.get("input", charge.get("action", "")))
                args = _json(brut) if isinstance(brut, str) else brut
                commande = ""
                if isinstance(args, dict):
                    cmd = args.get("cmd", args.get("command", ""))
                    commande = " ".join(map(str, cmd)) if isinstance(cmd, list) else str(cmd or "")
                if nom == "apply_patch" or (isinstance(brut, str) and brut.lstrip().startswith("*** Begin Patch")):
                    patch = brut if isinstance(brut, str) else _texte(args)
                    fichiers = _fichiers_du_patch(patch)
                    for f in fichiers:
                        res["fichiers"].append({"heure": heure, "fichier": masque(f), "outil": "apply_patch"})
                    commande = commande or ("apply_patch " + ", ".join(fichiers))
                if not commande:
                    commande = f"{nom} " + (brut if isinstance(brut, str) else json.dumps(brut, ensure_ascii=False))
                entier = brut if isinstance(brut, str) else json.dumps(brut, ensure_ascii=False)
                appel = {"heure": heure, "outil": nom, "commande": _court(masque(commande)), "code": "",
                         "debut_sortie": "", "fin_sortie": "", "sortie": False, "_brut": masque(entier)}
                appels[ident] = appel
                res["commandes"].append(appel)
            elif sous in ("function_call_output", "custom_tool_call_output"):
                appel = appels.get(str(charge.get("call_id", "")))
                code, texte = _code_sortie_codex(charge.get("output", ""))
                texte = masque(texte)
                if appel is None:
                    _inconnu(res, f"{sous} sans appel")
                    continue
                appel["code"], appel["sortie"], appel["_sortie"] = code, True, texte
                appel["debut_sortie"], appel["fin_sortie"] = _bornes(texte)
            elif sous not in CODEX_ITEMS_SANS_INTERET:
                _inconnu(res, f"response_item/{sous or '?'}")
        else:
            _inconnu(res, str(type_ or "?"))
    return res


def lire_claude(lignes: list[dict], masque: Masque) -> dict:
    res = _nouveau()
    res["ide"] = "Claude Code"
    appels: dict[str, dict] = {}
    for ev in lignes:
        type_, heure = ev.get("type"), ev.get("timestamp", "")
        if type_ in ("user", "assistant", "system"):
            res["session"] = res["session"] or str(ev.get("sessionId", "") or "")
            res["version"] = res["version"] or str(ev.get("version", "") or "")
            res["branche"] = res["branche"] or str(ev.get("gitBranch", "") or "")
            res["debut"] = res["debut"] or str(heure)
            masque.dossier_de_travail(str(ev.get("cwd", "") or ""))
        if type_ == "summary" or (type_ == "system" and ev.get("subtype") == "compact_boundary"):
            res["evenements"].append({"heure": heure, "quoi": "compactage du contexte"})
            continue
        if type_ == "system" or type_ in ("file-history-snapshot", "queue-operation"):
            continue
        if type_ not in ("user", "assistant"):
            _inconnu(res, str(type_ or "?"))
            continue
        message = ev.get("message") if isinstance(ev.get("message"), dict) else {}
        if type_ == "assistant" and message.get("model"):
            res["modele"] = res["modele"] or str(message["model"])
        contenu = message.get("content", "")
        parts = contenu if isinstance(contenu, list) else [{"type": "text", "text": contenu}]
        for part in parts:
            if not isinstance(part, dict):
                continue
            genre = part.get("type")
            if genre == "text":
                if type_ == "user" and "[Request interrupted by user" in str(part.get("text", "")):
                    res["evenements"].append({"heure": heure, "quoi": "tour interrompu"})
            elif genre == "tool_use":
                nom = str(part.get("name", "outil"))
                entree = part.get("input") if isinstance(part.get("input"), dict) else {}
                if "command" in entree:
                    commande = str(entree.get("command", ""))
                elif "file_path" in entree or "notebook_path" in entree:
                    commande = f"{nom} " + str(entree.get("file_path", entree.get("notebook_path", "")))
                else:
                    commande = f"{nom} " + json.dumps(entree, ensure_ascii=False)
                if nom in CLAUDE_ECRITURE:
                    chemin = str(entree.get("file_path", entree.get("notebook_path", "")))
                    res["fichiers"].append({"heure": heure, "fichier": masque(chemin), "outil": nom})
                appel = {"heure": heure, "outil": nom, "commande": _court(masque(commande)), "code": "",
                         "debut_sortie": "", "fin_sortie": "", "sortie": False,
                         "_brut": masque(json.dumps(entree, ensure_ascii=False))}
                appels[str(part.get("id", ""))] = appel
                res["commandes"].append(appel)
            elif genre == "tool_result":
                appel = appels.get(str(part.get("tool_use_id", "")))
                texte = masque(_texte(part.get("content", "")))
                if appel is None:
                    _inconnu(res, "tool_result sans appel")
                    continue
                appel["sortie"], appel["_sortie"] = True, texte
                appel["code"] = "erreur" if part.get("is_error") else ""
                m = re.search(r"(?:Exit code|exit code)\s*:?\s*(-?\d+)", texte)
                if m:
                    appel["code"] = m.group(1)
                appel["debut_sortie"], appel["fin_sortie"] = _bornes(texte)
            elif genre not in ("thinking", "redacted_thinking", "image"):
                _inconnu(res, f"{type_}/{genre or '?'}")
    return res


def lire(chemin: Path) -> tuple[dict, str]:
    """(extrait, empreinte SHA-256 du fichier). Lève ValueError si le format n'est pas reconnu."""
    octets = chemin.read_bytes()
    empreinte = hashlib.sha256(octets).hexdigest()
    lignes, illisibles = [], 0
    for brute in octets.decode("utf-8", errors="replace").splitlines():
        if not brute.strip():
            continue
        donnee = _json(brute)
        if isinstance(donnee, dict):
            lignes.append(donnee)
        else:
            illisibles += 1
    types = {str(l.get("type", "")) for l in lignes}
    masque = Masque()
    if "session_meta" in types or (types and len(types & CODEX_TYPES) >= len(types & CLAUDE_TYPES) and types & CODEX_TYPES):
        res = lire_codex(lignes, masque)
    elif types & CLAUDE_TYPES:
        res = lire_claude(lignes, masque)
    else:
        raise ValueError("format de session non reconnu (ni Codex ni Claude Code)")
    res["lignes_illisibles"] = illisibles
    # Identifiants INBOX cités, dans l'ordre d'apparition (masqué d'abord : un identifiant n'est pas un secret).
    vus: list[str] = []
    for l in lignes:
        for m in ID_INBOX.findall(masque(json.dumps(l, ensure_ascii=False))):
            if m.lower() not in vus:
                vus.append(m.lower())
    res["ids"] = vus
    return res, empreinte


def filtrer(res: dict, ident: str) -> dict:
    """Garde les commandes et fichiers dont la commande ou la sortie cite l'identifiant."""
    motif = re.compile(re.escape(ident) + r"(?![a-z0-9-])", re.I)
    garde = [c for c in res["commandes"] if motif.search(c.get("_brut", "")) or motif.search(c.get("_sortie", ""))]
    heures = {c["heure"] for c in garde}
    return dict(res, commandes=garde, fichiers=[f for f in res["fichiers"] if f["heure"] in heures])


def _public(res: dict) -> dict:
    return dict(res, commandes=[{k: v for k, v in c.items() if not k.startswith("_")} for c in res["commandes"]])


def markdown(res: dict, empreinte: str, nom: str, ident: str = "") -> str:
    l = [f"### Extrait de session {res['ide']}" + (f" (ce qui cite {ident})" if ident else ""), ""]
    l.append(f"- **Session :** {res['ide']} · `{res['session'] or 'identifiant non enregistré'}` · commit de départ "
             + (f"`{res['commit'][:12]}`" if res["commit"] else "non enregistré")
             + (f" · branche `{res['branche']}`" if res["branche"] else ""))
    details = [x for x in (f"début {res['debut']}" if res["debut"] else "",
                           f"version {res['version']}" if res["version"] else "",
                           f"modèle {res['modele']}" if res["modele"] else "") if x]
    if details:
        l.append("- **Détails :** " + " · ".join(details))
    l.append(f"- **Fichier d'origine :** `{nom}` · SHA-256 `{empreinte}` (reste sur le poste, AGENTS.md § 9)")
    l.append(f"- **Identifiants INBOX cités :** " + (", ".join(f"`{i}`" for i in res["ids"]) or "aucun"))
    l += ["", f"#### Commandes ({len(res['commandes'])})", ""]
    if res["commandes"]:
        l += ["| Heure | Outil | Commande | Sortie | Première ligne | Dernière ligne |", "|---|---|---|---|---|---|"]
        for c in res["commandes"]:
            sortie = ("code " + c["code"]) if c["code"] else ("reçue" if c["sortie"] else "**aucune**")
            cellules = [c["heure"], c["outil"], f"`{c['commande']}`", sortie, c["debut_sortie"], c["fin_sortie"]]
            l.append("| " + " | ".join(x.replace("|", "\\|").replace("`|", "`\\|") for x in cellules) + " |")
    else:
        l.append("Aucune.")
    l += ["", f"#### Fichiers modifiés ({len(res['fichiers'])})", ""]
    l += [f"- {f['heure']} · `{f['fichier']}` ({f['outil']})" for f in res["fichiers"]] or ["Aucun."]
    l += ["", "#### Interruptions et compactages", ""]
    l += [f"- {e['heure']} · {e['quoi']}" for e in res["evenements"]] or ["Aucun."]
    l += ["", "#### Non lu par l'outil", ""]
    inconnus = [f"- {n} : {k}" for n, k in sorted(res["inconnus"].items())]
    if res["lignes_illisibles"]:
        inconnus.append(f"- lignes qui ne sont pas du JSON : {res['lignes_illisibles']}")
    l += inconnus or ["Rien."]
    l += ["", "_Masquage par motifs : relire l'extrait avant de le coller dans une revue._"]
    return "\n".join(l)


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description="Extrait d'une session d'IDE (Codex ou Claude Code), en lecture seule.")
    ap.add_argument("fichier", help="fichier .jsonl de la session")
    ap.add_argument("--id", default="", help='identifiant INBOX à suivre, par exemple "#261125-0930-fable"')
    ap.add_argument("--json", action="store_true", help="sortie JSON au lieu de Markdown")
    args = ap.parse_args()
    ident = args.id.strip()
    if ident and not ident.startswith("#"):
        ident = "#" + ident
    if ident and not ID_INBOX.fullmatch(ident):
        print(f"Identifiant mal écrit : {args.id} (attendu : #AAMMJJ-HHMM-nom)", file=sys.stderr)
        return 2
    chemin = Path(args.fichier)
    try:
        res, empreinte = lire(chemin)
    except OSError as erreur:
        print(f"Lecture impossible : {erreur}", file=sys.stderr)
        return 2
    except ValueError as erreur:
        print(f"{chemin.name} : {erreur}", file=sys.stderr)
        return 2
    trouve = True
    if ident:
        trouve = ident.lower() in res["ids"]
        res = filtrer(res, ident)
    if args.json:
        print(json.dumps(dict(_public(res), sha256=empreinte, fichier=chemin.name), ensure_ascii=False, indent=2))
    else:
        print(markdown(res, empreinte, chemin.name, ident))
    return 0 if trouve else 1


if __name__ == "__main__":
    sys.exit(main())
