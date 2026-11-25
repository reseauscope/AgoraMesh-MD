"""Recopie dans le plugin Codex les scripts de veille du modèle, octet pour octet.

Source unique : AgoraMesh-MD/100-equipe/outil-veille-inbox/ (veille_inbox.py, veille_hook.py, veille.sh).
Copie : plugins/agoramesh/scripts/. À lancer après toute modification des scripts du modèle,
puis rejouer outils/tests_plugin.py. Toute modification du plugin change son empreinte :
Codex redemande alors l'approbation de ses hooks.

  python outils/synchroniser_plugin.py            recopie les fichiers qui diffèrent
  python outils/synchroniser_plugin.py --verifier code 1 si une copie diffère, sans rien écrire
  python outils/synchroniser_plugin.py --enregistrer-version
                                                  enregistre la version et l'empreinte du plugin

Version du plugin : propre au plugin, distincte de AgoraMesh-MD/VERSION. Claude Code range le
plugin installé sous sa version et ne le met à jour que si elle change : tout changement du
dossier plugins/agoramesh/ doit donc changer la version (deux manifestes et catalogue Claude).
outils/plugin-version.json associe la dernière version livrée à l'empreinte du dossier ;
outils/tests_plugin.py échoue si l'empreinte change sans la version. --enregistrer-version
refuse d'enregistrer une nouvelle empreinte sous une version égale ou inférieure.
"""
import argparse
import hashlib
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
SOURCE = RACINE / "AgoraMesh-MD" / "100-equipe" / "outil-veille-inbox"
CIBLE = RACINE / "plugins" / "agoramesh" / "scripts"
FICHIERS = ("veille_inbox.py", "veille_hook.py", "veille.sh")
PLUGIN = RACINE / "plugins" / "agoramesh"
REGISTRE = RACINE / "outils" / "plugin-version.json"
MANIFESTES = (PLUGIN / ".claude-plugin" / "plugin.json", PLUGIN / ".codex-plugin" / "plugin.json")
CATALOGUE_CLAUDE = RACINE / ".claude-plugin" / "marketplace.json"


def fichiers_livres(dossier: Path):
    """Fichiers suivis par git (ceux qu'une installation reçoit) : un .DS_Store ou un __pycache__ local ne
    change pas l'empreinte. Hors d'un dépôt git (copie de test), tous les fichiers du dossier."""
    try:
        r = subprocess.run(["git", "-C", str(dossier), "ls-files", "-z", "--", "."],
                           stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, timeout=30)
    except (OSError, subprocess.SubprocessError):
        r = None
    if r is not None and r.returncode == 0:
        return [dossier / n for n in r.stdout.decode("utf-8").split("\0") if n and (dossier / n).is_file()]
    return [p for p in dossier.rglob("*") if p.is_file()]


def empreinte_plugin(dossier: Path = PLUGIN) -> str:
    """SHA-256 du dossier du plugin : chemins relatifs (séparateur /) et contenu de chaque fichier,
    dans l'ordre des chemins. Le dépôt garde les octets tels quels (.gitattributes : -text), donc
    la même empreinte sous Linux et sous Windows."""
    h = hashlib.sha256()
    for f in sorted(fichiers_livres(dossier), key=lambda p: p.relative_to(dossier).as_posix()):
        contenu = f.read_bytes()
        h.update(f.relative_to(dossier).as_posix().encode("utf-8") + b"\0")
        h.update(str(len(contenu)).encode("ascii") + b"\0" + contenu)
    return h.hexdigest()


def versions_declarees(manifestes=MANIFESTES, catalogue=CATALOGUE_CLAUDE) -> set:
    vs = {json.loads(m.read_text(encoding="utf-8"))["version"] for m in manifestes}
    vs |= {p["version"] for p in json.loads(catalogue.read_text(encoding="utf-8"))["plugins"]}
    return vs


def cle(version: str):
    return tuple(int(x) for x in version.split("."))


def enregistrer_version(dossier: Path = PLUGIN, registre: Path = REGISTRE,
                        manifestes=MANIFESTES, catalogue=CATALOGUE_CLAUDE) -> str:
    """Enregistre (version, empreinte) dans le registre. Lève ValueError si la livraison est incohérente."""
    vs = versions_declarees(manifestes, catalogue)
    if len(vs) != 1:
        raise ValueError(f"versions différentes entre les manifestes et le catalogue Claude : {sorted(vs)}")
    version = vs.pop()
    if not re.fullmatch(r"\d+\.\d+\.\d+", version):
        raise ValueError(f"version {version!r} : attendu MAJEUR.MINEUR.CORRECTIF")
    empreinte = empreinte_plugin(dossier)
    ancien = json.loads(registre.read_text(encoding="utf-8")) if registre.is_file() else None
    if ancien and ancien["empreinte"] == empreinte:
        if ancien["version"] != version:
            raise ValueError(f"version changée ({ancien['version']} → {version}) sans changement du plugin")
        return "déjà enregistré"
    if ancien and cle(version) <= cle(ancien["version"]):
        raise ValueError(f"le plugin a changé : passer la version au-delà de {ancien['version']} "
                         f"dans les deux manifestes et le catalogue Claude (actuellement {version})")
    with open(registre, "w", encoding="utf-8", newline="\n") as f:  # write_text(newline=) : Python 3.10 et plus
        f.write(json.dumps({"version": version, "empreinte": empreinte}, indent=2) + "\n")
    return f"enregistré : {version} {empreinte}"


def ecarts():
    return [nom for nom in FICHIERS
            if not (CIBLE / nom).is_file() or (CIBLE / nom).read_bytes() != (SOURCE / nom).read_bytes()]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--verifier", action="store_true")
    ap.add_argument("--enregistrer-version", action="store_true")
    args = ap.parse_args()
    if args.enregistrer_version:
        try:
            print(enregistrer_version())
        except ValueError as exc:
            print(f"refusé : {exc}")
            return 1
        return 0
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
