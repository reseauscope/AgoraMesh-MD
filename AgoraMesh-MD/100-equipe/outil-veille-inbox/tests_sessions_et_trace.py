"""Cas de test de l'extracteur de session (extraire_session.py) et de veille_inbox.py --trace.

  python -B 100-equipe/outil-veille-inbox/tests_sessions_et_trace.py

Ne lit que les sessions fictives de exemples-sessions/ et des fichiers écrits dans un dossier
temporaire, supprimé à la fin. Aucune vraie session, aucune vraie clé : les faux secrets du
test du masquage sont assemblés à l'exécution. Code de sortie 0 si tous les cas réussissent, 1 sinon.
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ICI = Path(__file__).resolve().parent
EXEMPLES = ICI / "exemples-sessions"
sys.path.insert(0, str(ICI))
sys.dont_write_bytecode = True
sys.stdout.reconfigure(encoding="utf-8")
import extraire_session as x  # noqa: E402

resultats: list[bool] = []


def note(ok: bool, nom: str, detail: str = "") -> None:
    resultats.append(ok)
    print(("OK    " if ok else "ÉCHEC ") + nom + ("" if ok or not detail else f"  -> {detail}"))


def lancer(args: list[str], cwd: Path | None = None) -> tuple[int, str, str]:
    p = subprocess.run([sys.executable, "-B", *args], capture_output=True, text=True, encoding="utf-8",
                       env=dict(os.environ, PYTHONIOENCODING="utf-8"), cwd=str(cwd or ICI))
    return p.returncode, p.stdout, p.stderr


# ---------------------------------------------------------------- Session Codex
res, sha = x.lire(EXEMPLES / "codex-exemple.jsonl")
note(res["ide"] == "Codex" and res["session"] == "0199aaaa-bbbb-7ccc-8ddd-eeeeeeeeeeee", "Codex : IDE et identifiant lus")
note(res["commit"].startswith("1bb5aa5") and res["branche"] == "main" and res["version"] == "0.172.0",
     "Codex : commit de départ, branche et version lus dans session_meta")
cmds = res["commandes"]
note(len(cmds) == 4, "Codex : quatre appels d'outil", str(len(cmds)))
note(cmds[0]["commande"] == "python -B 100-equipe/outil-veille-inbox/tests_veille.py" and cmds[0]["code"] == "0"
     and cmds[0]["fin_sortie"] == "361/361 cas réussis", "Codex : commande appariée à sa sortie par call_id, code 0", str(cmds[0]))
note(cmds[2]["code"] == "1" and "not a git repository" in cmds[2]["fin_sortie"],
     "Codex : code de sortie lu dans une sortie en texte (« Exit code: 1 »)", str(cmds[2]))
note(cmds[3]["sortie"] is False, "Codex : une commande sans sortie est signalée comme telle")
note([f["fichier"] for f in res["fichiers"]] == ["Log_Works.md"], "Codex : fichier modifié lu dans le patch", str(res["fichiers"]))
quoi = [e["quoi"] for e in res["evenements"]]
note(any("interrompu" in q for q in quoi) and any("compactage" in q for q in quoi),
     "Codex : tour interrompu et compactage relevés (euphony ne les montre pas)", str(quoi))
note(res["inconnus"] == {"response_item/web_search_call": 1}, "Codex : un type inconnu est compté et nommé, jamais écarté en silence",
     str(res["inconnus"]))
note(res["ids"] == ["#261125-0930-fable"], "Codex : identifiants INBOX cités", str(res["ids"]))
texte = x.markdown(res, sha, "codex-exemple.jsonl")
note("/projets/demo" not in texte and "SHA-256 `" + sha + "`" in texte, "Codex : extrait sans chemin absolu, avec l'empreinte du fichier")
note("exemple-chiffre" not in texte, "Codex : le raisonnement chiffré n'apparaît pas dans l'extrait")

# ---------------------------------------------------------------- Session Claude Code
res, sha = x.lire(EXEMPLES / "claude-exemple.jsonl")
note(res["ide"] == "Claude Code" and res["session"].startswith("5f0c0000") and res["commit"] == "",
     "Claude Code : identifiant lu, commit non enregistré (le format ne le porte pas)")
cmds = res["commandes"]
note(len(cmds) == 3 and cmds[0]["fin_sortie"] == "361/361 cas réussis", "Claude Code : commande Bash appariée à sa sortie", str(cmds[:1]))
note(cmds[2]["code"] == "2", "Claude Code : code de sortie lu dans un résultat en erreur", str(cmds[2]))
note([f["fichier"] for f in res["fichiers"]] == ["./100-equipe/040-Revues/20261125-revue-demo-par-Sol.md"],
     "Claude Code : fichier modifié par Edit, chemin rendu relatif", str(res["fichiers"]))
quoi = [e["quoi"] for e in res["evenements"]]
note(quoi == ["tour interrompu", "compactage du contexte"], "Claude Code : interruption et compactage relevés", str(quoi))
note(res["inconnus"] == {"assistant/server_tool_use": 1}, "Claude Code : un type inconnu est compté et nommé", str(res["inconnus"]))

# ---------------------------------------------------------------- Ligne de commande
code, sortie, _ = lancer(["extraire_session.py", str(EXEMPLES / "codex-exemple.jsonl")])
note(code == 0 and sortie.startswith("### Extrait de session Codex"), "commande : extrait Markdown, code 0", sortie[:200])
code, sortie, _ = lancer(["extraire_session.py", str(EXEMPLES / "codex-exemple.jsonl"), "--json"])
donnees = json.loads(sortie) if code == 0 else {}
note(code == 0 and donnees.get("sha256") and not any(k.startswith("_") for c in donnees["commandes"] for k in c),
     "commande --json : JSON lisible, sans champ interne")
code, sortie, _ = lancer(["extraire_session.py", str(EXEMPLES / "codex-exemple.jsonl"), "--id", "#261125-0930-fable"])
note(code == 0 and "Commandes (1)" in sortie and "apply_patch Log_Works.md" in sortie,
     "commande --id : ne garde que la commande qui cite l'identifiant", sortie[:600])
code, _, _ = lancer(["extraire_session.py", str(EXEMPLES / "codex-exemple.jsonl"), "--id", "#261125-0931-absent"])
note(code == 1, "commande --id : code 1 si l'identifiant n'apparaît pas")
code, _, erreur = lancer(["extraire_session.py", str(EXEMPLES / "codex-exemple.jsonl"), "--id", "pas un id"])
note(code == 2 and "mal écrit" in erreur, "commande --id : identifiant mal écrit refusé, code 2")
code, _, erreur = lancer(["extraire_session.py", str(EXEMPLES / "format-inconnu.jsonl")])
note(code == 2 and "non reconnu" in erreur, "commande : format inconnu refusé, code 2")
code, _, _ = lancer(["extraire_session.py", str(EXEMPLES / "absent.jsonl")])
note(code == 2, "commande : fichier absent, code 2")

with tempfile.TemporaryDirectory(prefix="agoramesh-sessions-") as tmp:
    tmp = Path(tmp)

    # ------------------------------------------------------------ Masquage (faux secrets assemblés ici)
    faux = {
        "openai": "sk-" + "proj-" + "A1b2C3d4" * 4,
        "github": "gh" + "p_" + "Z9y8X7w6" * 5,
        "aws": "AK" + "IA" + "ABCDEFGHIJKLMNOP",
        "mot": "pass" + "word=" + "Tres" + "Secret42",
        "url": "https://jean:" + "motsecret" + "@exemple.invalid/depot",
        "cle": "-----BEGIN " + "PRIVATE KEY-----\nMIIEv" + "Q\n-----END " + "PRIVATE KEY-----",
    }
    lignes = [
        {"type": "session_meta", "payload": {"id": "s-masque", "cwd": "/projets/demo", "git": {}}},
        {"type": "response_item", "payload": {"type": "function_call", "name": "exec_command", "call_id": "m1",
                                              "arguments": json.dumps({"cmd": "curl -H 'Authorization: Bearer " + "abcdefghijklmnop1234' "
                                                                       + faux["url"]})}},
        {"type": "response_item", "payload": {"type": "function_call_output", "call_id": "m1",
                                              "output": "\n".join([faux["openai"], faux["github"], faux["aws"], faux["mot"], faux["cle"],
                                                                   "fin /projets/demo/Dev/a.py"])}},
    ]
    session = tmp / "masque.jsonl"
    session.write_text("\n".join(json.dumps(l) for l in lignes) + "\n", encoding="utf-8")
    res, sha = x.lire(session)
    sortie = json.dumps(x._public(res), ensure_ascii=False) + x.markdown(res, sha, "masque.jsonl")
    fragments = {"openai": faux["openai"][-8:], "github": faux["github"][-8:], "aws": faux["aws"][-8:],
                 "mot": "Secret42", "url": "motsecret", "cle": "MIIEvQ", "bearer": "1234'"}
    fuites = [k for k, fragment in fragments.items() if fragment in sortie]
    note(not fuites and "Bearer [masqué]" in sortie, "masquage : clés, jetons, mot de passe, identifiants d'URL et clé privée masqués",
         str(fuites))
    note("/projets/demo" not in sortie and "./Dev/a.py" in sortie, "masquage : dossier de travail rendu relatif")
    note(session.read_text(encoding="utf-8").count(faux["openai"]) == 1, "lecture seule : le fichier de session n'est pas modifié")

    # ------------------------------------------------------------ --trace, dans un projet temporaire
    projet = tmp / "projet"
    outil = projet / "100-equipe" / "outil-veille-inbox"
    outil.mkdir(parents=True)
    for nom in ("veille_inbox.py", "extraire_session.py", "agents-ide.json"):
        shutil.copyfile(ICI / nom, outil / nom)
    for dossier in ("030-Handoffs", "040-Revues", "090-Decisions"):
        (projet / "100-equipe" / dossier).mkdir()
    (projet / "100-equipe" / "010-INBOX.md").write_text(
        "# INBOX\n\n"
        "## 2026-11-25 09:30 +0100 : LOT L1\n\n- id : #261125-0930-fable\n- de : Fable (orchestrateur)\n- à : Opus\n\nFaire L1.\n\nFable\n\n"
        "## 2026-11-25 10:42 +0100 : LOT L1 À RELIRE\n\n- id : #261125-1042-opus\n- de : Opus (développeur)\n- à : Sol\n"
        "- répond à : #261125-0930-fable\n- statut : PRÊT POUR LA REVUE\n\nSessions : Codex · 0199aaaa · 1bb5aa5\n\nOpus\n\n"
        "## 2026-11-25 11:00 +0100 : AUTRE\n\n- id : #261125-1100-sol\n- de : Sol\n- à : Fable\n\nVoir #261125-0930-fable.\n\nSol\n\n"
        "## 2026-11-25 11:05 +0100 : SANS RAPPORT\n\n- id : #261125-1105-sol\n- de : Sol\n- à : Fable\n\nVoir #261125-0930-fable-2.\n\nSol\n",
        encoding="utf-8")
    (projet / "100-equipe" / "010-INBOX-archive-2026-10.md").write_text(
        "## 2026-10-01 09:00 +0200 : ANCIEN\n\n- id : #261001-0900-fable\n- de : Fable\n- à : Opus\n\nPrépare #261125-0930-fable.\n\nFable\n",
        encoding="utf-8")
    (projet / "Log_Works.md").write_text(
        "| Date | Agent | Type | Zone | Changement | Trace | État |\n|---|---|---|---|---|---|---|\n"
        "| 2026-11-25 10:40 | Opus | ÉVOL | `Dev/` | Export | export L1 · #261125-0930-fable · commit 3f2a1c9 | en revue |\n",
        encoding="utf-8")
    (projet / "100-equipe" / "040-Revues" / "20261125-revue-export-par-Sol.md").write_text(
        "# Revue\n\n- Demande : #261125-0930-fable\n", encoding="utf-8")
    (projet / "100-equipe" / "040-Revues" / "_GABARIT-revue.md").write_text("Exemple : #261125-0930-fable\n", encoding="utf-8")
    veille = str(Path("100-equipe") / "outil-veille-inbox" / "veille_inbox.py")

    code, sortie, _ = lancer([veille, "--trace", "#261125-0930-fable"], projet)
    inbox_part = sortie.split("## Log_Works")[0]
    note(code == 0 and "· demande · #261125-0930-fable" in inbox_part and "· réponse, PRÊT POUR LA REVUE · #261125-1042-opus" in inbox_part,
         "--trace : la demande et la réponse qui la désigne", sortie[:800])
    note("· mention · #261125-1100-sol" in inbox_part and "010-INBOX-archive-2026-10.md" in inbox_part,
         "--trace : une mention dans le corps et une entrée archivée sont relevées", inbox_part)
    note("#261125-1105-sol" not in sortie, "--trace : un identifiant plus long (#…-fable-2) n'est pas confondu")
    note(inbox_part.index("#261125-0930-fable de") < inbox_part.index("#261125-1042-opus"),
         "--trace : l'ordre est celui du fichier")
    note("`Log_Works.md:3`" in sortie and "20261125-revue-export-par-Sol.md:3" in sortie and "_GABARIT" not in sortie,
         "--trace : lignes de Log_Works.md et de la revue, gabarits ignorés", sortie[-600:])
    code, sortie, _ = lancer([veille, "--trace", "261125-0930-fable", "--session", str(EXEMPLES / "codex-exemple.jsonl"),
                              "--session", str(EXEMPLES / "claude-exemple.jsonl")], projet)
    note(code == 0 and "## Sessions d'IDE" in sortie and "Extrait de session Codex (ce qui cite #261125-0930-fable)" in sortie
         and "apply_patch Log_Works.md" in sortie, "--trace --session : commandes de la session qui citent l'identifiant", sortie[-900:])
    code, sortie, _ = lancer([veille, "--trace", "#261125-0931-absent"], projet)
    note(code == 1 and "Aucune entrée." in sortie, "--trace : code 1 si l'identifiant n'apparaît nulle part")
    code, _, erreur = lancer([veille, "--trace", "pas un id"], projet)
    note(code == 2 and "mal écrit" in erreur, "--trace : identifiant mal écrit refusé, code 2")
    code, _, erreur = lancer([veille, "--session", str(EXEMPLES / "codex-exemple.jsonl")], projet)
    note(code == 2, "--session sans --trace : refusé, code 2")
    avant = sorted(p.name for p in outil.iterdir())
    lancer([veille, "--trace", "#261125-0930-fable"], projet)
    note(sorted(p.name for p in outil.iterdir()) == avant, "--trace : lecture seule, aucun pointeur ni rapport écrit", str(avant))

    # Fichier lié hors du projet : nommé et ignoré, jamais lu.
    ailleurs = tmp / "ailleurs.md"
    ailleurs.write_text("Fuite #261125-0930-fable\n", encoding="utf-8")
    lien = projet / "100-equipe" / "090-Decisions" / "piege.md"
    try:
        lien.symlink_to(ailleurs)
        lie = True
    except (OSError, NotImplementedError):
        lie = False
    if lie:
        code, sortie, _ = lancer([veille, "--trace", "#261125-0930-fable"], projet)
        note("Fuite" not in sortie and "piege.md` (lien" in sortie, "--trace : un fichier lié hors du projet est ignoré et nommé", sortie[-400:])
    else:
        print("NON CONTRÔLÉ : liens symboliques indisponibles sur ce poste")

    note(not list(tmp.rglob("__pycache__")), "appels réels : aucun __pycache__ créé")

print()
print(f"{sum(resultats)}/{len(resultats)} cas réussis" + ("" if all(resultats) else " — DES ÉCHECS"))
sys.exit(0 if all(resultats) else 1)
