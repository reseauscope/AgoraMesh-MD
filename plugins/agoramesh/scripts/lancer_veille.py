"""Lanceur de la veille de l'INBOX pour le plugin Codex AgoraMesh.

Appelé par hooks/hooks.json du plugin, sous Codex comme sous Claude Code. Remonte depuis le dossier de la session
(champ « cwd » du hook, sinon dossier courant) jusqu'au premier dossier qui
contient 100-equipe/010-INBOX.md et 100-equipe/outil-veille-inbox/. Hors d'un
projet AgoraMesh-MD, ne fait rien.

Exécute les copies de veille_inbox.py et veille_hook.py livrées avec le plugin,
jamais celles du projet : le code lancé est celui que Codex a fait approuver
(empreinte du plugin). Le projet ne fournit que des données : l'INBOX,
005-A-TRANCHER-CHEF-DE-PROJET.md, agents-ide.json et VERSION. Les pointeurs de
lecture et les rapports sont écrits, comme avec l'installation manuelle, dans
100-equipe/outil-veille-inbox/ du projet, jamais dans le plugin.

Les deux scripts sont des copies octet pour octet de ceux du modèle
(AgoraMesh-MD/100-equipe/outil-veille-inbox/) ; outils/synchroniser_plugin.py
les recopie et outils/tests_plugin.py vérifie qu'ils sont identiques.

  python -I lancer_veille.py --evenement demarrage|message|lecture|ecriture|fin [--agent NOM]

IDE : Codex fournit PLUGIN_ROOT (et CLAUDE_PLUGIN_ROOT, par compatibilité) ; Claude Code ne
fournit que CLAUDE_PLUGIN_ROOT. Sans PLUGIN_ROOT, l'IDE est donc « claude », sinon « codex » :
c'est la clé lue dans agents-ide.json, et le nom du pointeur de lecture.

Ne bloque jamais l'agent pour la veille : le script sort toujours avec le code 0. Si la veille
ne peut pas s'établir, l'agent lit « VEILLE INBOX EN PANNE » dans son contexte ; si le contrôle
d'écriture (--evenement ecriture) tombe en panne sur un outil qui nomme 010-INBOX.md, il refuse
l'écriture (AGENTS.md § 6 : dans le doute, c'est non).
"""
import importlib.util
import io
import json
import os
import sys
from pathlib import Path

sys.dont_write_bytecode = True  # pas de __pycache__ dans le plugin : il changerait son empreinte
ICI = Path(__file__).resolve().parent
OUTIL = Path("100-equipe") / "outil-veille-inbox"
ENTREE = {"brut": ""}  # entrée du hook, gardée pour l'avis de panne
PANNE = ("VEILLE INBOX EN PANNE ({motif}). État : panne. Le rapport automatique n'a pas pu être établi : lisez "
         "100-equipe/010-INBOX.md vous-même avant toute action (AGENTS.md § 7). Dans le doute, c'est non "
         "(AGENTS.md § 6) : ne tenez aucune tâche pour close ni aucun feu vert pour acquis sur la foi de la "
         "veille, et signalez la panne au chef de projet."
         " Mode dégradé tant que dure la panne : commencez chaque réponse par « [DÉGRADÉ : veille en panne] », ne faites que du régime L (AGENTS.md § 6), dites ce que vous n'avez pas pu vérifier ; au retour de la veille, relisez AGENTS.md et l'INBOX avant toute autre action.")


def lire_stdin() -> str:
    try:
        if sys.stdin is None or sys.stdin.isatty():
            return ""
        return sys.stdin.buffer.read().decode("utf-8", errors="replace")
    except (OSError, ValueError, AttributeError):
        return ""


def trouver_projet(depart: Path):
    for dossier in (depart, *depart.parents):
        if (dossier / "100-equipe" / "010-INBOX.md").is_file() and (dossier / OUTIL).is_dir():
            return dossier
    return None


def charger(nom: str):
    """Charge le module livré avec le plugin, quel que soit sys.path."""
    spec = importlib.util.spec_from_file_location(nom, ICI / f"{nom}.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[nom] = module
    spec.loader.exec_module(module)
    return module


def ide_hote() -> str:
    return "codex" if os.environ.get("PLUGIN_ROOT") else "claude"


def main(argv) -> int:
    brut = lire_stdin()
    ENTREE["brut"] = brut
    try:
        donnees = json.loads(brut) if brut.strip() else {}
    except ValueError:
        donnees = {}
    cwd = donnees.get("cwd") if isinstance(donnees, dict) else None
    depart = Path(cwd) if isinstance(cwd, str) and cwd else Path(os.getcwd())
    projet = trouver_projet(depart.resolve())
    if projet is None:
        return 0
    outil = projet / OUTIL

    v = charger("veille_inbox")
    # Chemins du projet, à la place de ceux que veille_inbox.py calcule depuis son propre emplacement.
    v.ICI = outil
    v.INBOX = outil.parent / "010-INBOX.md"
    v.A_TRANCHER = outil.parent / "005-A-TRANCHER-CHEF-DE-PROJET.md"
    v.AGENTS_IDE = outil / "agents-ide.json"
    v.VERSION = projet / "VERSION"
    v.AGENTS = projet / "AGENTS.md"
    h = charger("veille_hook")
    h.ICI = outil  # marque du dernier rappel, propre à l'agent, dans le projet

    sys.stdin = io.StringIO(brut)
    sys.argv = ["veille_hook.py", "--ide", ide_hote(), *argv]
    return h.main()


def arret_demande(brut: str) -> bool:
    """STOP.md existe-t-il à la racine du projet ? Cherché sans la veille ; dans le doute, oui."""
    try:
        try:
            donnees = json.loads(brut) if brut.strip() else {}
        except ValueError:
            donnees = {}
        cwd = donnees.get("cwd") if isinstance(donnees, dict) else None
        projet = trouver_projet((Path(cwd) if isinstance(cwd, str) and cwd else Path(os.getcwd())).resolve())
        return projet is not None and os.path.lexists(str(projet / "STOP.md"))
    except Exception:
        return True


def avis_panne(argv, motif: str) -> None:
    """Rend la panne visible, avec les mêmes textes que veille_hook.py (copie du modèle)."""
    try:
        sys.stdout.reconfigure(encoding="utf-8")  # l'IDE lit de l'UTF-8 ; sous Windows, la sortie serait en cp1252
    except (AttributeError, ValueError, OSError):
        pass
    motif = " ".join(motif.split())[:200]
    evenement = next((argv[i + 1] for i, a in enumerate(argv[:-1]) if a == "--evenement"), "")
    brut = ENTREE["brut"]
    if evenement in ("demarrage", "message"):
        print(PANNE.format(motif=motif))
    elif evenement == "lecture" and ("010-inbox.md" in brut.lower() or "agents.md" in brut.lower()):
        print(json.dumps({"hookSpecificOutput": {"hookEventName": "PostToolUse",
                                                 "additionalContext": PANNE.format(motif=motif)}}, ensure_ascii=False))
    elif evenement == "ecriture" and arret_demande(brut):
        raison = ("Refusé par la veille AgoraMesh : arrêt d'urgence demandé par le chef de projet (STOP.md à la racine "
                  "du projet, AGENTS.md § 7). Aucune écriture ni commande tant que ce fichier existe ; la lecture reste "
                  f"permise. La veille est par ailleurs en panne ({motif}) : signalez-le au chef de projet.")
        print(json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny",
                                                 "permissionDecisionReason": raison}}, ensure_ascii=False))
    elif evenement == "ecriture" and "010-inbox.md" in brut.lower():
        raison = (f"Refusé par la veille AgoraMesh : le contrôle de 010-INBOX.md (ajout seul, AGENTS.md § 5 et § 7) "
                  f"est en panne ({motif}) ; par prudence, l'écriture est refusée.")
        print(json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny",
                                                 "permissionDecisionReason": raison}}, ensure_ascii=False))


if __name__ == "__main__":
    try:
        main(sys.argv[1:])
    except SystemExit as exc:  # argparse : arguments invalides
        print(f"[veille INBOX indisponible : arguments {exc}]", file=sys.stderr)
        avis_panne(sys.argv, f"arguments {exc}")
    except Exception as exc:  # la veille ne doit jamais bloquer l'agent, mais sa panne se voit
        print(f"[veille INBOX indisponible : {exc}]", file=sys.stderr)
        avis_panne(sys.argv, f"{type(exc).__name__} : {exc}")
    sys.exit(0)
