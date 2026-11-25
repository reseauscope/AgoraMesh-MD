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

  python -I lancer_veille.py --evenement demarrage|message|lecture [--agent NOM]

IDE : Codex fournit PLUGIN_ROOT (et CLAUDE_PLUGIN_ROOT, par compatibilité) ; Claude Code ne
fournit que CLAUDE_PLUGIN_ROOT. Sans PLUGIN_ROOT, l'IDE est donc « claude », sinon « codex » :
c'est la clé lue dans agents-ide.json, et le nom du pointeur de lecture.

Ne bloque jamais l'agent : toute erreur est ignorée et le script sort avec le code 0.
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
    h = charger("veille_hook")
    h.ICI = outil  # marque du dernier rappel, propre à l'agent, dans le projet

    sys.stdin = io.StringIO(brut)
    sys.argv = ["veille_hook.py", "--ide", ide_hote(), *argv]
    return h.main()


if __name__ == "__main__":
    try:
        main(sys.argv[1:])
    except SystemExit as exc:  # argparse : arguments invalides
        print(f"[veille INBOX indisponible : arguments {exc}]", file=sys.stderr)
    except Exception as exc:  # la veille ne doit jamais bloquer l'agent
        print(f"[veille INBOX indisponible : {exc}]", file=sys.stderr)
    sys.exit(0)
