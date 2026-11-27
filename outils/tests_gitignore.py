"""Vérifie la liste blanche du .gitignore racine avec le moteur de motifs de Git.

La liste blanche est un « /* » suivi d'exceptions « !… ». Trois contrôles :

  1. chaque exception correspond à un chemin réellement suivi (pas d'exception orpheline) ;
  2. chaque entrée suivie à la racine est couverte par une exception (rien de suivi par accident) ;
  3. un fichier témoin créé à la racine d'une copie jetable est bien ignoré.

Les contrôles sont aussi rejoués sur des listes blanches volontairement cassées : ils doivent
alors signaler l'écart. Même principe que « ControlesSaventEchouer » dans outils/tests_ci.py.

  python -B outils/tests_gitignore.py
"""
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

RACINE = Path(__file__).resolve().parents[1]


def git(*args, dossier=RACINE, entree=None):
    return subprocess.check_output(["git", *args], cwd=dossier, input=entree)


def regle_effective(nom, dossier):
    """(source, motif, chemin) rendus par git check-ignore, ou None si aucune règle ne s'applique."""
    resultat = subprocess.run(
        ["git", "check-ignore", "--no-index", "-v", "-z", "--stdin"],
        input=nom + b"\0", cwd=dossier, stdout=subprocess.PIPE, check=False)
    if resultat.returncode != 0:
        return None
    source, _, motif, chemin, _ = resultat.stdout.split(b"\0")
    return source, motif, chemin


def exceptions_orphelines(dossier):
    """Exceptions « !… » sans aucun chemin suivi correspondant."""
    lignes = (dossier / ".gitignore").read_text(encoding="utf-8").splitlines()
    return [ligne for ligne in lignes
            if ligne.startswith("!")
            and not git("ls-files", "-ci", "-z", "--exclude=" + ligne[1:], dossier=dossier)]


def entrees_racine_non_couvertes(dossier):
    """Entrées suivies à la racine dont la règle effective n'est pas une exception."""
    chemins = git("ls-files", "-z", dossier=dossier).split(b"\0")
    racines = {chemin.split(b"/", 1)[0] for chemin in chemins if chemin}
    fautives = []
    for nom in sorted(racines):
        regle = regle_effective(nom, dossier)
        if regle is None:
            fautives.append((os.fsdecode(nom), "aucune règle"))
        elif regle[0] != b".gitignore" or not regle[1].startswith(b"!") or regle[2] != nom:
            fautives.append((os.fsdecode(nom), os.fsdecode(regle[1])))
    return fautives


def temoin_ignore(dossier):
    """Vrai si un fichier témoin à la racine d'une copie jetable est ignoré."""
    with tempfile.TemporaryDirectory() as tmp:
        copie = Path(tmp)
        git("init", "-q", dossier=copie)
        shutil.copyfile(dossier / ".gitignore", copie / ".gitignore")
        temoin = copie / "temoin-hors-liste"
        temoin.touch()
        regle = regle_effective(os.fsencode(temoin.name), copie)
        return regle is not None and regle[0] == b".gitignore" and not regle[1].startswith(b"!")


def ecrire(chemin, texte):
    """Écrit un fichier en LF, quelle que soit la plateforme."""
    chemin.parent.mkdir(parents=True, exist_ok=True)
    with open(chemin, "w", encoding="utf-8", newline="\n") as fichier:
        fichier.write(texte)


class ListeBlancheRacine(unittest.TestCase):
    def test_exceptions_sans_orpheline(self):
        orphelines = exceptions_orphelines(RACINE)
        self.assertEqual(orphelines, [], f"Exceptions sans chemin suivi : {orphelines}")

    def test_entrees_suivies_couvertes(self):
        fautives = entrees_racine_non_couvertes(RACINE)
        self.assertEqual(fautives, [], f"Entrées suivies non couvertes par une exception : {fautives}")

    def test_fichier_temoin_ignore(self):
        self.assertTrue(temoin_ignore(RACINE), "Le témoin créé à la racine n'est pas ignoré")


class ControlesSaventEchouer(unittest.TestCase):
    """Chaque contrôle, rejoué sur une liste blanche cassée, doit signaler l'écart."""

    def setUp(self):
        self.depots = []

    def tearDown(self):
        for depot in self.depots:
            depot.cleanup()

    def depot(self, gitignore, suivis=()):
        """Dépôt jetable : le .gitignore donné, et les chemins suivis listés."""
        temporaire = tempfile.TemporaryDirectory()
        self.depots.append(temporaire)
        dossier = Path(temporaire.name)
        git("init", "-q", dossier=dossier)
        ecrire(dossier / ".gitignore", gitignore)
        for chemin in suivis:
            ecrire(dossier / chemin, "x")
        if suivis:
            git("add", "-f", *suivis, dossier=dossier)
        return dossier

    def test_liste_saine_acceptee(self):
        dossier = self.depot("/*\n!/present\n!/dossier/\n", ["present", "dossier/f.txt"])
        self.assertEqual(exceptions_orphelines(dossier), [])
        self.assertEqual(entrees_racine_non_couvertes(dossier), [])
        self.assertTrue(temoin_ignore(dossier))

    def test_exception_orpheline_detectee(self):
        dossier = self.depot("/*\n!/present\n!/absent\n", ["present"])
        self.assertEqual(exceptions_orphelines(dossier), ["!/absent"])

    def test_entree_non_couverte_detectee(self):
        dossier = self.depot("/*\n!/present\n", ["present", "intrus"])
        self.assertEqual(entrees_racine_non_couvertes(dossier), [("intrus", "/*")])

    def test_temoin_non_ignore_detecte(self):
        dossier = self.depot("/*\n!/temoin-hors-liste\n")
        self.assertFalse(temoin_ignore(dossier))


if __name__ == "__main__":
    unittest.main()
