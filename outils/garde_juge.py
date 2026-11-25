"""Garde du juge : un lot ne retire pas en silence les tests qui le jugent.

Repris du kit de migration d'Anthropic (anthropics/code-migration-kit-with-claude-code, CLAUDE.md,
règles 1 et 7) : « la partie jugée ne relâche pas son propre juge » ; ne jamais sauter, supprimer
ni affaiblir un test pour faire passer une file. Ici, le juge, ce sont les suites de tests, la CI
et les consignes de revue.

Entre un commit de base et la tête, la garde compte, dans chaque fichier de tests, les sites
d'assertion (`note(`, `self.assert…(`, `assert `). Un compte qui baisse, ou un fichier de tests
supprimé, fait échouer la garde, sauf si un message de commit de l'intervalle porte une ligne
`Tests retirés : <motif>` : le retrait est alors voulu, dit, et relu par l'auditeur. La garde
liste aussi, pour l'auditeur, les fichiers du juge que le lot modifie (REVIEW.md, APPROBATIONS.md,
gabarit et skill de revue, CI, outils de contrôle) : les toucher n'est pas interdit, mais le
handoff doit l'avoir prévu (REVIEW.md § 3).

Compter n'est pas comprendre : une assertion affaiblie sans être retirée (tolérance relâchée,
valeur exacte remplacée par « vrai ») passe la garde. C'est à la revue de la voir ; la garde
attrape le cas mécanique, le plus fréquent. Bibliothèque standard seule, aucun service payant.

  python -B outils/garde_juge.py --base origin/main           # base..HEAD
  python -B outils/garde_juge.py --base <commit> --tete <ref>

Code de sortie : 0 si aucun test n'est retiré sans motif, 1 sinon, 2 si git échoue.
"""
from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import PurePosixPath

ASSERTION = re.compile(r"(?<![\w.])note\(|\bself\.assert[A-Z]\w*\(|^\s*assert\s", re.M)
MOTIF = re.compile(r"^\s*Tests retir[ée]s\s*:\s*\S", re.M | re.I)
# Fichiers qui jugent un lot, en plus des fichiers de tests : à relire si le lot les touche.
JUGE = (
    "AgoraMesh-MD/REVIEW.md", "AgoraMesh-MD/APPROBATIONS.md", "AgoraMesh-MD/AGENTS.md",
    "AgoraMesh-MD/100-equipe/040-Revues/_GABARIT-revue.md",
    "AgoraMesh-MD/.agents/skills/revue-croisee/SKILL.md", "AgoraMesh-MD/.claude/skills/revue-croisee/SKILL.md",
    "AgoraMesh-MD/.agents/skills/cas-declenchement.json",
    "outils/garde_juge.py", "outils/sonde_mutations.py", "outils/essai-a-blanc/CORRIGE.md",
    ".github/pull_request_template.md",
)
PREFIXES_JUGE = (".github/workflows/", "outils/hors_reseau/")


class ErreurGit(Exception):
    pass


def git(*args: str) -> str:
    r = subprocess.run(["git", *args], capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode != 0:
        raise ErreurGit(f"git {' '.join(args)} : {r.stderr.strip() or 'code ' + str(r.returncode)}")
    return r.stdout


def est_fichier_de_tests(chemin: str) -> bool:
    nom = PurePosixPath(chemin).name
    return nom.endswith(".py") and (nom.startswith("tests_") or nom.startswith("test_"))


def est_du_juge(chemin: str) -> bool:
    return est_fichier_de_tests(chemin) or chemin in JUGE or chemin.startswith(PREFIXES_JUGE)


def compter(texte: str) -> int:
    """Sites d'assertion d'un fichier de tests (lignes de commentaire exclues)."""
    utile = "\n".join(l for l in texte.splitlines() if not l.lstrip().startswith("#"))
    return len(ASSERTION.findall(utile))


def comptes(ref: str) -> dict[str, int]:
    fichiers = [f for f in git("ls-tree", "-r", "--name-only", ref).splitlines() if est_fichier_de_tests(f)]
    return {f: compter(git("show", f"{ref}:{f}")) for f in fichiers}


def examiner(base: str, tete: str) -> tuple[list[str], list[str], list[str], bool]:
    """(baisses, hausses, fichiers du juge touchés, motif donné)."""
    avant, apres = comptes(base), comptes(tete)
    baisses, hausses = [], []
    for f in sorted(set(avant) | set(apres)):
        a, b = avant.get(f, 0), apres.get(f)
        if b is None:
            baisses.append(f"{f} : supprimé ({a} assertions)")
        elif b < a:
            baisses.append(f"{f} : {a} -> {b} assertions")
        elif b > a:
            hausses.append(f"{f} : {a} -> {b} assertions")
    touches = [f for f in git("diff", "--name-only", f"{base}...{tete}").splitlines() if est_du_juge(f)]
    motif = bool(MOTIF.search(git("log", "--format=%B", f"{base}..{tete}")))
    return baisses, hausses, touches, motif


def main(argv: list[str]) -> int:
    p = argparse.ArgumentParser(description="Un lot ne retire pas en silence les tests qui le jugent.")
    p.add_argument("--base", required=True, help="commit ou branche de base (ex. origin/main)")
    p.add_argument("--tete", default="HEAD", help="tête du lot (HEAD par défaut)")
    a = p.parse_args(argv)
    try:
        baisses, hausses, touches, motif = examiner(a.base, a.tete)
    except ErreurGit as exc:
        print(f"ERREUR {exc}", file=sys.stderr)
        return 2
    for ligne in hausses:
        print(f"OK    tests ajoutés : {ligne}")
    for ligne in baisses:
        print(("NOTE  tests retirés, motif donné : " if motif else "ÉCHEC tests retirés sans motif : ") + ligne)
    if touches:
        print("À RELIRE par l'auditeur, fichiers du juge modifiés (le handoff doit le prévoir) :")
        for f in touches:
            print(f"      {f}")
    if baisses and not motif:
        print("\nUn lot ne retire pas en silence les tests qui le jugent. Si le retrait est voulu, l'écrire dans un "
              "message de commit : « Tests retirés : <quels tests, pourquoi> ».")
        return 1
    print(f"\nGarde du juge : {'aucun test retiré' if not baisses else 'retrait motivé, à relire'} "
          f"({a.base}..{a.tete}).")
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main(sys.argv[1:]))
