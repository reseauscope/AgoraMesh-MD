"""Adaptateur de hooks commun : déclenche la veille de l'INBOX dans l'IDE.

Appelé par les hooks de Claude Code (.claude/settings.json) et de Codex
(.codex/hooks.json). Ne bloque jamais l'agent pour la veille : le script sort
toujours avec le code 0. Si la veille ne peut pas s'établir, l'agent le lit dans
son contexte (« VEILLE INBOX EN PANNE ») au lieu d'un silence (AGENTS.md § 6).

  python 100-equipe/outil-veille-inbox/veille_hook.py --ide claude --evenement demarrage
  python 100-equipe/outil-veille-inbox/veille_hook.py --ide codex  --evenement message
  python 100-equipe/outil-veille-inbox/veille_hook.py --ide claude --evenement lecture

Événements :
- demarrage : début ou reprise de session ; rapport complet (texte ajouté au contexte).
- message   : à chaque message du chef de projet ; rapport seulement s'il y a des entrées nouvelles.
- lecture   : après un outil (lecture de fichier, commande shell) ; rapport si l'outil a lu
              010-INBOX.md ou AGENTS.md et que le rapport a changé depuis le dernier rappel.
              Sortie JSON hookSpecificOutput.additionalContext (format commun Claude Code / Codex).
- ecriture  : avant un outil (PreToolUse) ; refuse toute réécriture de 010-INBOX.md, qui est en
              ajout seul (AGENTS.md § 5 et § 7). Laisse passer l'ajout en fin de fichier et le
              remplacement par copie (cp, mv, Copy-Item, Move-Item) du rituel d'archivage. Si le
              contrôle tombe en panne sur une commande qui nomme 010-INBOX.md, il refuse aussi.
              Sortie JSON hookSpecificOutput.permissionDecision « deny » (commun Claude Code / Codex).

Agent : --agent, sinon variable AGENT_NOM, sinon agents-ide.json (clé = --ide).
"""
import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))
sys.dont_write_bytecode = True  # pas de __pycache__ dans outil-veille-inbox/ à l'import de veille_inbox
CIBLES = re.compile(r"010-INBOX\.md|(?<![\w-])AGENTS\.md", re.I)
ECRITURE = re.compile(r"(?<![0-9])(>>?|Add-Content|Set-Content|Out-File|\btee\b|sed\s+-i)[^|;&]*?(010-INBOX|AGENTS)\.md", re.I)
# Réécritures de l'INBOX par une commande shell : redirection simple, édition sur place,
# effacement, écriture PowerShell sans -Append, tee sans -a. L'ajout (>>, Add-Content, tee -a)
# et la copie (cp, mv) passent. Contrôle de bonne foi contre l'erreur, pas une barrière.
_CIBLE_INBOX = r"[^|;&\n]*?010-INBOX\.md"
REECRITURE_SHELL = re.compile(
    r"(?<![>0-9&])>(?![>&])\s*[\"']?[^\s|;&\"']*010-INBOX\.md"
    r"|\b(?:sed|perl)\b[^|;&\n]*?\s(?:-[A-Za-z]*i|--in-place)" + _CIBLE_INBOX
    + r"|\b(?:Set-Content|Clear-Content|Remove-Item|rm|del|erase|truncate|unlink)\b" + _CIBLE_INBOX
    + r"|\bOut-File\b(?![^|;&\n]*-Append)" + _CIBLE_INBOX
    + r"|\btee\b(?![^|;&\n]*\s(?:-a|--append)\b)" + _CIBLE_INBOX, re.I)
INBOX_NOM = "010-inbox.md"
PANNE = ("VEILLE INBOX EN PANNE ({motif}). État : panne. Le rapport automatique n'a pas pu être établi : lisez "
         "100-equipe/010-INBOX.md vous-même avant toute action (AGENTS.md § 7). Dans le doute, c'est non "
         "(AGENTS.md § 6) : ne tenez aucune tâche pour close ni aucun feu vert pour acquis sur la foi de la "
         "veille, et signalez la panne au chef de projet."
         " Mode dégradé tant que dure la panne : commencez chaque réponse par « [DÉGRADÉ : veille en panne] », ne faites que du régime L (AGENTS.md § 6), dites ce que vous n'avez pas pu vérifier ; au retour de la veille, relisez AGENTS.md et l'INBOX avant toute autre action.")
REFUS = ("Refusé par la veille AgoraMesh : 010-INBOX.md est en ajout seul (AGENTS.md § 5 et § 7). {motif} "
         "Écrivez votre entrée à la fin du fichier, sans toucher au reste. Pour corriger une entrée, ajoutez-en "
         "une nouvelle (champ « remplace »). L'archivage suit le skill archivage-inbox, après le feu vert du chef de projet.")
ENTETE = ("Veille automatique de l'INBOX, déclenchée par la lecture de 010-INBOX.md ou AGENTS.md "
          "(AGENTS.md § 7). Traitez vos tâches ouvertes avant toute autre ; posez dans le chat les points "
          "EN ATTENTE que vous avez ouverts.\n\n")


def lire_stdin() -> dict:
    try:
        brut = sys.stdin.read() if not sys.stdin.isatty() else ""
        return json.loads(brut) if brut.strip() else {}
    except (OSError, ValueError):
        return {}


def a_lu_une_cible(donnees: dict) -> bool:
    entree = donnees.get("tool_input") or {}
    texte = json.dumps(entree, ensure_ascii=False) if not isinstance(entree, str) else entree
    if not CIBLES.search(texte):
        return False
    commande = entree.get("command", "") if isinstance(entree, dict) else ""
    if isinstance(commande, list):
        commande = " ".join(map(str, commande))
    return not (commande and ECRITURE.search(commande))


def _motif_court(exc: BaseException) -> str:
    texte = " ".join(f"{type(exc).__name__} : {exc}".split())
    return texte if len(texte) <= 200 else texte[:199] + "…"


def avis_panne(evenement: str, motif: str) -> str:
    """Texte à verser dans le contexte de l'agent quand la veille n'a pas pu tourner."""
    texte = PANNE.format(motif=motif)
    if evenement == "lecture":
        return json.dumps({"hookSpecificOutput": {"hookEventName": "PostToolUse", "additionalContext": texte}},
                          ensure_ascii=False)
    return texte


def refus(motif: str) -> str:
    return json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny",
                                              "permissionDecisionReason": REFUS.format(motif=motif)}},
                      ensure_ascii=False)


def _est_inbox(chemin) -> bool:
    return isinstance(chemin, str) and Path(chemin.replace("\\", "/")).name.lower() == INBOX_NOM


def _chemin(chemin: str, donnees: dict) -> Path:
    p = Path(chemin)
    if not p.is_absolute():
        base = donnees.get("cwd")
        p = (Path(base) if isinstance(base, str) and base else Path.cwd()) / p
    return p


def _ajout_seul(avant: str, apres: str) -> bool:
    """Vrai si apres garde avant intact en tête. Seule tolérance : remplir le titre du modèle vierge
    (« # INBOX : {{NOM_PROJET}} »), ligne qui contient encore un champ {{…}}."""
    if apres.startswith(avant):
        return True
    tete, _, reste = avant.partition("\n")
    if "{{" in tete and tete.startswith("# INBOX"):
        tete2, _, reste2 = apres.partition("\n")
        return tete2.startswith("# INBOX") and reste2.startswith(reste)
    return False


def _lf(texte):
    """Fins de ligne comparées sans tenir compte de CRLF : une INBOX en CRLF (Windows) reste comparable."""
    return texte.replace("\r\n", "\n") if isinstance(texte, str) else texte


def _apres_edition(avant: str, ancien, nouveau, tout: bool):
    ancien, nouveau = _lf(ancien), _lf(nouveau)
    if not isinstance(ancien, str) or not isinstance(nouveau, str) or not ancien or ancien not in avant:
        return None  # l'outil échouera de lui-même ; rien à juger
    return avant.replace(ancien, nouveau) if tout else avant.replace(ancien, nouveau, 1)


def reecriture_inbox(donnees: dict) -> str:
    """Motif du refus si l'outil s'apprête à réécrire 010-INBOX.md, chaîne vide sinon."""
    outil = str(donnees.get("tool_name") or "")
    entree = donnees.get("tool_input") or {}
    if not isinstance(entree, dict):
        return ""
    if outil in ("Write", "Edit", "MultiEdit"):
        chemin = entree.get("file_path")
        if not _est_inbox(chemin):
            return ""
        fichier = _chemin(chemin, donnees)
        if not fichier.is_file():
            return ""  # création : rien à préserver
        avant = _lf(fichier.read_bytes().decode("utf-8"))
        if outil == "Write":
            apres = _lf(entree.get("content"))
        elif outil == "Edit":
            apres = _apres_edition(avant, entree.get("old_string"), entree.get("new_string"),
                                   bool(entree.get("replace_all")))
        else:
            apres = avant
            for ed in entree.get("edits") or []:
                apres = _apres_edition(apres, ed.get("old_string"), ed.get("new_string"),
                                       bool(ed.get("replace_all"))) if isinstance(ed, dict) and apres is not None else None
        if apres is None or not isinstance(apres, str):
            return ""
        return "" if _ajout_seul(avant, apres) else "Cette écriture modifie ou retire du texte déjà présent."
    commande = entree.get("command", "")
    if isinstance(commande, list):
        commande = " ".join(map(str, commande))
    if not isinstance(commande, str) or "010-inbox.md" not in commande.lower():
        return ""
    if outil == "apply_patch" or commande.lstrip().startswith("*** Begin Patch"):
        fichier_courant, motif = "", ""
        for ligne in commande.splitlines():
            m = re.match(r"\*\*\* (Add|Update|Delete) File: (.+)$", ligne)
            if m:
                fichier_courant = m.group(2).strip() if _est_inbox(m.group(2).strip()) else ""
                if fichier_courant and m.group(1) != "Update":
                    return "Le correctif crée à nouveau ou supprime le fichier."
                continue
            if ligne.startswith("*** Move to:") and fichier_courant:
                return "Le correctif déplace le fichier."
            if fichier_courant and ligne.startswith("-"):
                motif = "Le correctif retire des lignes existantes."
        return motif
    if REECRITURE_SHELL.search(commande):
        return "La commande réécrit, vide ou supprime le fichier."
    return ""


def controle_ecriture(brut: str) -> str:
    """PreToolUse : sortie JSON de refus, ou chaîne vide pour laisser passer. Dans le doute, c'est non :
    une panne du contrôle sur un outil qui nomme 010-INBOX.md donne un refus motivé."""
    try:
        donnees = json.loads(brut) if brut.strip() else {}
        motif = reecriture_inbox(donnees) if isinstance(donnees, dict) else ""
    except Exception as exc:  # contrôle impossible : refuser seulement ce qui touche l'INBOX
        if INBOX_NOM in brut.lower():
            return refus(f"Le contrôle n'a pas pu juger cette écriture ({_motif_court(exc)}) : par prudence, elle est refusée.")
        return ""
    return refus(motif) if motif else ""


def deja_rappele(agent: str, texte: str) -> bool:
    """Vrai si le même rapport (hors ligne d'horodatage) a déjà été injecté."""
    import veille_inbox as v
    # Tout le rapport compte (entrées nouvelles/cc, tâches, points en attente, alertes), sauf l'horodatage.
    fond = re.sub(r"^- Relevé : .*$", "", texte, count=1, flags=re.M)
    cle = hashlib.sha256(fond.encode("utf-8")).hexdigest()
    marque = ICI / f".dernier-rappel-{v.nom_fichier(agent)}"
    try:
        # Marque remplacée par un lien dans le dépôt : ni lue ni écrite, le rappel est redonné.
        if not v.ecriture_sure(marque):
            return False
        if marque.exists() and marque.read_text(encoding="utf-8").strip() == cle:
            return True
        v.ecrire_sur(marque, cle)
    except OSError:
        pass
    return False


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--ide", default="claude")
    ap.add_argument("--evenement", choices=("demarrage", "message", "lecture", "ecriture"), required=True)
    ap.add_argument("--agent", default="")
    args = ap.parse_args()
    if args.evenement == "ecriture":
        try:
            brut = sys.stdin.read() if sys.stdin is not None and not sys.stdin.isatty() else ""
        except (OSError, ValueError):
            brut = ""
        sortie = controle_ecriture(brut)
        if sortie:
            print(sortie)
        return 0
    donnees = lire_stdin()
    try:
        return veille(args, donnees)
    except Exception as exc:  # la veille ne bloque pas l'agent, mais sa panne se voit
        print(f"[veille INBOX indisponible : {exc}]", file=sys.stderr)
        if args.evenement != "lecture" or a_lu_une_cible(donnees):
            print(avis_panne(args.evenement, _motif_court(exc)))
        return 0


def veille(args, donnees: dict) -> int:
    import veille_inbox as v
    agent = args.agent or v.agent_de_l_ide(args.ide)
    lecteur = v.suffixe_lecteur(agent, args.ide)  # pointeur et rappel propres à l'agent, sinon à l'IDE

    if args.evenement == "demarrage":
        texte, _ = v.rapport(agent, ide=args.ide)
        deja_rappele(lecteur, texte)
        print(ENTETE + texte)
    elif args.evenement == "message":
        texte, _ = v.rapport(agent, seulement_si_nouveau=True, ide=args.ide)
        if texte and not deja_rappele(lecteur, texte):
            print(ENTETE + texte)
    else:
        if not a_lu_une_cible(donnees):
            return 0
        texte, _ = v.rapport(agent, ide=args.ide)
        if deja_rappele(lecteur, texte):
            return 0
        print(json.dumps({"hookSpecificOutput": {"hookEventName": "PostToolUse",
                                                 "additionalContext": ENTETE + texte}}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as exc:  # dernier filet : la veille ne doit jamais bloquer l'agent
        print(f"[veille INBOX indisponible : {exc}]", file=sys.stderr)
        evenement = next((sys.argv[i + 1] for i, a in enumerate(sys.argv[:-1]) if a == "--evenement"), "")
        try:
            sys.stdout.reconfigure(encoding="utf-8")
        except (AttributeError, ValueError, OSError):
            pass
        if evenement in ("demarrage", "message"):
            print(avis_panne(evenement, _motif_court(exc)))
        sys.exit(0)
