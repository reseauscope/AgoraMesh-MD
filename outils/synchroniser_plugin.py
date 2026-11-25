"""Recopie dans le plugin Codex les scripts de veille du modèle, octet pour octet.

Source unique : AgoraMesh-MD/100-equipe/outil-veille-inbox/ (veille_inbox.py, veille_hook.py, veille.sh).
Copie : plugins/agoramesh/scripts/. À lancer après toute modification des scripts du modèle,
puis rejouer outils/tests_plugin.py. Toute modification du plugin change son empreinte :
Codex redemande alors l'approbation de ses hooks.

  python outils/synchroniser_plugin.py            recopie les fichiers qui diffèrent
  python outils/synchroniser_plugin.py --verifier code 1 si une copie diffère, sans rien écrire
"""
import argparse
import shutil
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
SOURCE = RACINE / "AgoraMesh-MD" / "100-equipe" / "outil-veille-inbox"
CIBLE = RACINE / "plugins" / "agoramesh" / "scripts"
FICHIERS = ("veille_inbox.py", "veille_hook.py", "veille.sh")


def ecarts():
    return [nom for nom in FICHIERS
            if not (CIBLE / nom).is_file() or (CIBLE / nom).read_bytes() != (SOURCE / nom).read_bytes()]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--verifier", action="store_true")
    args = ap.parse_args()
    differents = ecarts()
    if args.verifier:
        for nom in differents:
            print(f"différent du modèle : plugins/agoramesh/scripts/{nom}")
        return 1 if differents else 0
    for nom in differents:
        shutil.copyfile(SOURCE / nom, CIBLE / nom)
        print(f"recopié : plugins/agoramesh/scripts/{nom}")
    if not differents:
        print("copies déjà identiques au modèle")
    return 0


if __name__ == "__main__":
    sys.exit(main())
