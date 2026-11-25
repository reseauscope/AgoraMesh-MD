"""Adaptateur de hooks commun : déclenche la veille de l'INBOX dans l'IDE.

Appelé par les hooks de Claude Code (.claude/settings.json) et de Codex
(.codex/hooks.json). Ne bloque jamais l'agent : toute erreur est ignorée et
le script sort avec le code 0.

  python 100-equipe/outil-veille-inbox/veille_hook.py --ide claude --evenement demarrage
  python 100-equipe/outil-veille-inbox/veille_hook.py --ide codex  --evenement message
  python 100-equipe/outil-veille-inbox/veille_hook.py --ide claude --evenement lecture

Événements :
- demarrage : début ou reprise de session ; rapport complet (texte ajouté au contexte).
- message   : à chaque message du chef de projet ; rapport seulement s'il y a des entrées nouvelles.
- lecture   : après un outil (lecture de fichier, commande shell) ; rapport si l'outil a lu
              010-INBOX.md ou AGENTS.md et que le rapport a changé depuis le dernier rappel.
              Sortie JSON hookSpecificOutput.additionalContext (format commun Claude Code / Codex).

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
    ap.add_argument("--evenement", choices=("demarrage", "message", "lecture"), required=True)
    ap.add_argument("--agent", default="")
    args = ap.parse_args()
    donnees = lire_stdin()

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
    except Exception as exc:  # la veille ne doit jamais bloquer l'agent
        print(f"[veille INBOX indisponible : {exc}]", file=sys.stderr)
        sys.exit(0)
