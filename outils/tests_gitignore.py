"""Vérifie la liste blanche du .gitignore racine avec le moteur de motifs de Git."""
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

RACINE = Path(__file__).resolve().parents[1]


def git(*args, dossier=RACINE, entree=None):
    return subprocess.check_output(["git", *args], cwd=dossier, input=entree)


class ListeBlancheRacine(unittest.TestCase):
    def test_exceptions_sans_orpheline(self):
        lignes = (RACINE / ".gitignore").read_text(encoding="utf-8").splitlines()
        for ligne in lignes:
            if ligne.startswith("!"):
                with self.subTest(exception=ligne):
                    # Le motif positif sélectionne les chemins de l'index auxquels l'exception s'applique.
                    self.assertTrue(git("ls-files", "-ci", "-z", "--exclude=" + ligne[1:]),
                                    f"Aucun chemin suivi ne correspond à {ligne}")

    def test_entrees_suivies_couvertes(self):
        chemins = git("ls-files", "-z").split(b"\0")
        racines = {chemin.split(b"/", 1)[0] for chemin in chemins if chemin}
        for nom in sorted(racines):
            with self.subTest(entree=os.fsdecode(nom)):
                # --no-index soumet aussi les entrées déjà suivies aux règles actuelles.
                resultat = subprocess.run(
                    ["git", "check-ignore", "--no-index", "-v", "-z", "--stdin"], input=nom + b"\0",
                    cwd=RACINE, stdout=subprocess.PIPE, check=False)
                self.assertEqual(resultat.returncode, 0, "Aucune règle pour cette entrée suivie")
                source, _, motif, chemin, _ = resultat.stdout.split(b"\0")
                self.assertEqual(source, b".gitignore")
                self.assertTrue(motif.startswith(b"!"), f"Règle effective : {os.fsdecode(motif)}")
                self.assertEqual(chemin, nom)

    def test_fichier_temoin_ignore(self):
        with tempfile.TemporaryDirectory() as tmp:
            copie = Path(tmp)
            git("init", "-q", dossier=copie)
            shutil.copyfile(RACINE / ".gitignore", copie / ".gitignore")
            temoin = copie / "temoin-hors-liste"
            temoin.touch()
            sortie = git("check-ignore", "-v", "-z", "--stdin", dossier=copie, entree=os.fsencode(temoin.name) + b"\0")
            source, _, motif, _, _ = sortie.split(b"\0")
            self.assertEqual(source, b".gitignore")
            self.assertFalse(motif.startswith(b"!"), "Le témoin est autorisé par une exception")


if __name__ == "__main__":
    unittest.main()
