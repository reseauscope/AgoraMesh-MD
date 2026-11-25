"""Taille et ordre d'AGENTS.md : le fichier doit être lu en entier par tous les IDE.

Codex ne lit que les 32 Kio d'AGENTS.md (DEFAULT_PROJECT_DOC_MAX_BYTES de codex-rs) : au-delà, la fin
du fichier est coupée sans avertissement. Le modèle garde donc AGENTS.md sous 30 Ko (30 000 octets),
avec une marge, et place les interdictions absolues en tête, pour qu'elles soient lues quoi qu'il
arrive. Le détail de certaines règles est tenu ailleurs, sous le titre « règle d'AGENTS.md » (§ 2) :
ce test vérifie aussi que chaque renvoi mène à un passage qui existe. Bibliothèque standard seule.

  python -B outils/tests_agents_md.py
"""
import re
import unittest
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
MODELE = RACINE / "AgoraMesh-MD"
AGENTS = MODELE / "AGENTS.md"
LIMITE = 30_000  # octets ; Codex en lit 32 768


def texte(chemin: Path) -> str:
    return chemin.read_text(encoding="utf-8")


class TailleEtOrdre(unittest.TestCase):

    def test_agents_md_sous_30_ko(self):
        taille = AGENTS.stat().st_size
        self.assertLessEqual(
            taille, LIMITE,
            f"AGENTS.md pèse {taille} octets, plus que {LIMITE} : Codex risque d'en couper la fin. "
            "Déplacer le détail dans la charte (§ 9), un skill ou un gabarit, sous un titre « règle "
            "d'AGENTS.md § <n> », et laisser un renvoi dans AGENTS.md.")

    def test_interdictions_absolues_en_tete(self):
        titres = re.findall(r"^## (.+)$", texte(AGENTS), flags=re.M)
        self.assertTrue(titres, "aucun titre de section dans AGENTS.md")
        self.assertEqual(titres[0], "12. Interdictions absolues")

    def test_numeros_de_section_conserves(self):
        # Les autres fichiers citent « AGENTS.md § n » : aucun numéro ne doit disparaître.
        titres = set(re.findall(r"^##+ (\d+(?: bis)?)\.", texte(AGENTS), flags=re.M))
        for n in [str(i) for i in range(1, 14)] + ["7 bis"]:
            with self.subTest(section=n):
                self.assertIn(n, titres)


class RenvoisVersLesRegles(unittest.TestCase):
    """Chaque renvoi « règle d'AGENTS.md » d'AGENTS.md mène à un passage titré de la même façon."""

    def test_sections_de_la_charte(self):
        charte = texte(MODELE / "100-equipe" / "000-CHARTE-EQUIPE.md")
        self.assertIn("## 9. Règles détaillées d'AGENTS.md", charte)
        for n in sorted(set(re.findall(r"charte § (9\.\d)", texte(AGENTS)))):
            with self.subTest(section=n):
                self.assertRegex(charte, rf"\n### {re.escape(n)} .*\(règle d'AGENTS\.md § ")

    def test_skills_cites(self):
        agents = texte(AGENTS)
        for nom in sorted(set(re.findall(r"skill `([a-z-]+)`[^.;]*?\(règle d'AGENTS\.md", agents))):
            with self.subTest(skill=nom):
                skill = texte(MODELE / ".agents" / "skills" / nom / "SKILL.md")
                self.assertRegex(skill, r"\n## .*\(règle d'AGENTS\.md § ")

    def test_en_tetes_des_fichiers_communs(self):
        for chemin in (MODELE / "Log_Works.md", MODELE / "100-equipe" / "005-A-TRANCHER-CHEF-DE-PROJET.md"):
            with self.subTest(fichier=chemin.name):
                self.assertIn("règle d'AGENTS.md § ", texte(chemin))


if __name__ == "__main__":
    unittest.main(verbosity=2)
