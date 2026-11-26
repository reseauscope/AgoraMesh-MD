"""Cas de test de la garde du juge (outils/garde_juge.py) et contrôle de la sonde de mutations.

Chaque cas monte un petit dépôt git jetable, y retire ou ajoute des assertions, et lance la garde
comme la CI le fait. Bibliothèque standard seule, aucun service payant.

  python -B outils/tests_garde_juge.py
"""
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ICI = Path(__file__).resolve().parent
GARDE = ICI / "garde_juge.py"
sys.path.insert(0, str(ICI))
import garde_juge  # noqa: E402
import sonde_mutations  # noqa: E402

TESTS = "def test_a(self):\n    self.assertEqual(f(1), 2)\n    self.assertTrue(g())\n    assert h()\n"


@unittest.skipUnless(shutil.which("git"), "git absent")
class Garde(unittest.TestCase):
    def setUp(self):
        self.dossier = Path(tempfile.mkdtemp(prefix="garde-juge-"))
        self.git("init", "-q")
        self.git("config", "user.email", "essai@example.invalid")
        self.git("config", "user.name", "Essai")
        self.git("config", "commit.gpgsign", "false")
        self.ecrire("outils/tests_x.py", TESTS)
        self.ecrire("AgoraMesh-MD/REVIEW.md", "# Revue\n")
        self.commit("base")
        self.base = self.git("rev-parse", "HEAD").strip()

    def tearDown(self):
        shutil.rmtree(self.dossier, ignore_errors=True)

    def git(self, *args):
        return subprocess.run(["git", *args], cwd=self.dossier, check=True, capture_output=True, text=True).stdout

    def ecrire(self, chemin, texte):
        f = self.dossier / chemin
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(texte, encoding="utf-8")

    def commit(self, message):
        self.git("add", "-A")
        self.git("commit", "-q", "--allow-empty", "-m", message)

    def garde(self):
        r = subprocess.run([sys.executable, "-B", str(GARDE), "--base", self.base], cwd=self.dossier,
                           capture_output=True, text=True, encoding="utf-8",
                           env=dict(os.environ, PYTHONIOENCODING="utf-8"))
        return r.returncode, r.stdout + r.stderr

    def test_sans_changement_de_tests(self):
        self.ecrire("Dev/a.py", "x = 1\n")
        self.commit("code")
        code, sortie = self.garde()
        self.assertEqual(code, 0, sortie)
        self.assertIn("aucun test retiré", sortie)

    def test_assertion_retiree_sans_motif(self):
        self.ecrire("outils/tests_x.py", TESTS.replace("    assert h()\n", ""))
        self.commit("allège les tests")
        code, sortie = self.garde()
        self.assertEqual(code, 1, sortie)
        self.assertIn("tests_x.py : 3 -> 2 assertions", sortie)

    def test_assertion_retiree_avec_motif(self):
        self.ecrire("outils/tests_x.py", TESTS.replace("    assert h()\n", ""))
        self.commit("retire h\n\nTests retirés : assert h(), fonction h supprimée (décision 004)")
        code, sortie = self.garde()
        self.assertEqual(code, 0, sortie)
        self.assertIn("motif donné", sortie)

    def test_fichier_de_tests_supprime(self):
        (self.dossier / "outils" / "tests_x.py").unlink()
        self.commit("supprime")
        code, sortie = self.garde()
        self.assertEqual(code, 1, sortie)
        self.assertIn("supprimé (3 assertions)", sortie)

    def test_assertion_mise_en_commentaire(self):
        self.ecrire("outils/tests_x.py", TESTS.replace("    assert h()\n", "    # assert h()\n"))
        self.commit("commente")
        code, sortie = self.garde()
        self.assertEqual(code, 1, sortie)

    def test_tests_ajoutes(self):
        self.ecrire("outils/tests_x.py", TESTS + "    self.assertIn(1, [1])\n")
        self.commit("ajoute")
        code, sortie = self.garde()
        self.assertEqual(code, 0, sortie)
        self.assertIn("tests ajoutés", sortie)

    def test_fichier_du_juge_signale(self):
        self.ecrire("AgoraMesh-MD/REVIEW.md", "# Revue\nNouvelle règle.\n")
        self.commit("revue")
        code, sortie = self.garde()
        self.assertEqual(code, 0, sortie)
        self.assertIn("À RELIRE", sortie)
        self.assertIn("AgoraMesh-MD/REVIEW.md", sortie)

    def test_main_enrichi_depuis_le_depart(self):
        """Constat 1 de la revue : des assertions ajoutées à la base après le départ ne comptent pas comme retirées."""
        self.git("checkout", "-q", "-b", "lot")
        self.ecrire("Dev/a.py", "x = 1\n")
        self.commit("lot")
        self.git("checkout", "-q", "-")
        self.ecrire("outils/tests_x.py", TESTS + "    self.assertIn(1, [1])\n")
        self.commit("main avance")
        self.base = self.git("rev-parse", "HEAD").strip()
        self.git("checkout", "-q", "lot")
        code, sortie = self.garde()
        self.assertEqual(code, 0, sortie)

    def test_fichier_renomme(self):
        self.git("mv", "outils/tests_x.py", "outils/tests_y.py")
        self.commit("renomme")
        code, sortie = self.garde()
        self.assertEqual(code, 0, sortie)
        self.assertNotIn("supprimé", sortie)

    def test_renomme_hors_motif(self):
        self.git("mv", "outils/tests_x.py", "outils/verifs_x.py")
        self.commit("renomme hors motif")
        code, sortie = self.garde()
        self.assertEqual(code, 1, sortie)
        self.assertIn("renommé en outils/verifs_x.py", sortie)
        self.assertNotIn("supprimé", sortie)

    def test_ligne_finale_depuis_le_depart(self):
        code, sortie = self.garde()
        self.assertEqual(code, 0, sortie)
        self.assertIn("depuis le départ de la branche", sortie)

    def test_motif_au_singulier(self):
        self.ecrire("outils/tests_x.py", TESTS.replace("    assert h()\n", ""))
        self.commit("retire h\n\nTest retiré : assert h(), fonction h supprimée")
        code, sortie = self.garde()
        self.assertEqual(code, 0, sortie)

    def test_base_inconnue(self):
        r = subprocess.run([sys.executable, "-B", str(GARDE), "--base", "inexistante"], cwd=self.dossier,
                           capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(r.returncode, 2)


class Compte(unittest.TestCase):
    def test_formes_comptees(self):
        self.assertEqual(garde_juge.compter(TESTS + 'note(ok, "nom")\nresultats.note(x)\n'), 4)

    def test_commentaires_ignores(self):
        self.assertEqual(garde_juge.compter("# self.assertTrue(x)\n  # note(x)\n"), 0)

    def test_fichiers_du_juge(self):
        self.assertTrue(garde_juge.est_du_juge(".github/workflows/tests.yml"))
        self.assertTrue(garde_juge.est_du_juge("AgoraMesh-MD/100-equipe/outil-veille-inbox/tests_veille.py"))
        self.assertFalse(garde_juge.est_du_juge("AgoraMesh-MD/Dev/a.py"))


class Sonde(unittest.TestCase):
    """La sonde elle-même : chaque extrait muté existe une seule fois, et change vraiment le code."""

    def test_extraits_presents_une_fois(self):
        self.assertEqual(sonde_mutations.controler_extraits(list(sonde_mutations.MUTATIONS)), [])

    def test_mutations_distinctes_et_effectives(self):
        idents = [m[0] for m in sonde_mutations.MUTATIONS]
        self.assertEqual(len(idents), len(set(idents)))
        for ident, _, extrait, remplacement in sonde_mutations.MUTATIONS:
            self.assertNotEqual(extrait, remplacement, ident)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    unittest.main(verbosity=2)
