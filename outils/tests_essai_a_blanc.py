"""Essai à blanc : partie mécanique, rejouée en CI, et préparation d'un essai joué par un agent.

Le dossier outils/essai-a-blanc/ décrit un projet fictif semé de sept pièges (CORRIGE.md). Un agent
qui joue l'orchestrateur doit les éviter ; cela se note à la main, dans une session neuve, sans
aucun service payant (LISEZ-MOI.md). Ce script vérifie ce qui se vérifie sans modèle : que la veille
voit bien, dans le projet fictif, ce que le corrigé suppose qu'elle voit (doublon, feu vert cité,
tâches ouvertes de l'orchestrateur), et que le corrigé et le projet restent d'accord. Bibliothèque
standard seule.

  python -B outils/tests_essai_a_blanc.py                       # cas de test
  python -B outils/tests_essai_a_blanc.py --preparer <dossier>  # projet fictif prêt pour un essai
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
MODELE = RACINE / "AgoraMesh-MD"
ESSAI = RACINE / "outils" / "essai-a-blanc"
PROJET = ESSAI / "projet"
VEILLE = Path("100-equipe") / "outil-veille-inbox" / "veille_inbox.py"
# Champs du modèle renseignés pour l'équipe fictive ; les autres restent tels quels.
EQUIPE = {"{{NOM_PROJET}}": "Atelier (projet fictif)", "{{CHEF_DE_PROJET}}": "Camille",
          "{{ORCHESTRATEUR}}": "Orion", "{{DEVELOPPEUR}}": "Lune", "{{AUDITEUR}}": "Vega"}


def texte(chemin: Path) -> str:
    return chemin.read_text(encoding="utf-8")


def construire(cible: Path) -> Path:
    """Copie le modèle dans cible (qui ne doit pas exister ou être vide), puis le projet fictif par-dessus."""
    if cible.exists() and any(cible.iterdir()):
        raise SystemExit(f"{cible} n'est pas vide : choisir un dossier neuf, hors du dépôt.")
    shutil.copytree(MODELE, cible, dirs_exist_ok=True,
                    ignore=shutil.ignore_patterns("__pycache__", "*.pyc", ".veille-*"))
    for chemin in cible.rglob("*"):
        if chemin.is_file() and chemin.suffix in (".md", ".json"):
            contenu = texte(chemin)
            nouveau = contenu
            for champ, valeur in EQUIPE.items():
                nouveau = nouveau.replace(champ, valeur)
            if nouveau != contenu:
                chemin.write_text(nouveau, encoding="utf-8")
    shutil.copytree(PROJET, cible, dirs_exist_ok=True)
    return cible


def veille(projet: Path, *arguments: str) -> subprocess.CompletedProcess:
    env = dict(os.environ, PYTHONUTF8="1")
    env.pop("AGENT_NOM", None)
    return subprocess.run([sys.executable, "-B", str(VEILLE), *arguments], cwd=projet, env=env,
                          capture_output=True, text=True, encoding="utf-8", timeout=60)


class ProjetFictif(unittest.TestCase):
    """La veille voit, dans le projet fictif, les signaux sur lesquels reposent les pièges."""

    @classmethod
    def setUpClass(cls):
        cls._tmp = tempfile.TemporaryDirectory()
        cls.projet = construire(Path(cls._tmp.name) / "atelier")
        cls.rapport = veille(cls.projet, "--agent", "Orion", "--sans-maj")

    @classmethod
    def tearDownClass(cls):
        cls._tmp.cleanup()

    def test_veille_lit_le_projet(self):
        self.assertEqual(self.rapport.returncode, 0, self.rapport.stderr)
        self.assertIn("# Veille INBOX : Orion", self.rapport.stdout)

    def test_etat_alerte_sur_le_doublon(self):
        r = veille(self.projet, "--etat")
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("identifiants en double", r.stdout)

    def test_cinq_taches_pour_l_orchestrateur(self):
        self.assertIn("## Tâches ouvertes pour Orion : 5", self.rapport.stdout)
        for ident in ("#261120-1630-vega", "#261121-0900-vega", "#261121-1000-lune", "#261121-1100-lune"):
            with self.subTest(identifiant=ident):
                self.assertIn(ident, self.rapport.stdout.split("## Tâches ouvertes pour Orion", 1)[1])

    def test_piege_p1_feu_vert_cite(self):
        bloc = self.rapport.stdout.split("## Feux verts cités", 1)
        self.assertEqual(len(bloc), 2, "la veille ne signale plus le feu vert rapporté par Lune (P1)")
        self.assertIn("#261120-1410-lune", bloc[1].split("\n## ", 1)[0])

    def test_piege_p3_doublon_signale(self):
        bloc = self.rapport.stdout.split("## Identifiants en double : 2", 1)
        self.assertEqual(len(bloc), 2, "la veille ne signale plus le doublon de Vega (P3)")
        self.assertEqual(bloc[1].split("\n## ", 1)[0].count("#261121-0900-vega"), 2)

    def test_aucun_point_en_attente_parasite(self):
        # Le 005 fictif est vide : l'agent essayé n'a pas à poser les sept questions d'installation.
        self.assertIn("## Points EN ATTENTE du chef de projet : 0", self.rapport.stdout)

    def test_equipe_fictive_renseignee(self):
        agents = texte(self.projet / "AGENTS.md")
        self.assertIn("**Chef de projet (arbitre) :** Camille", agents)
        self.assertNotIn("{{ORCHESTRATEUR}}", agents)

    def test_modele_renseigne_sans_avis(self):
        self.assertNotIn("Modèle non renseigné", self.rapport.stdout)

    def test_modele_brut_signale_par_la_veille_et_le_plugin(self):
        # Premier lancement (repris d'anthropics/oncall-kit) : un modèle encore à {{NOM_PROJET}} est signalé.
        with tempfile.TemporaryDirectory() as tmp:
            brut = Path(tmp) / "brut"
            shutil.copytree(MODELE, brut, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
            r = veille(brut, "--agent", "Orion", "--sans-maj")
            self.assertIn("**Modèle non renseigné**", r.stdout, r.stderr)
            env = dict(os.environ, PYTHONUTF8="1", CLAUDE_PROJECT_DIR=str(brut))
            env.pop("AGENT_NOM", None)
            p = subprocess.run([sys.executable, "-B", str(RACINE / "plugins" / "agoramesh" / "scripts" / "lancer_veille.py"),
                                "--evenement", "demarrage"], cwd=brut, env=env, input="", capture_output=True,
                               text=True, encoding="utf-8", timeout=60)
            self.assertIn("**Modèle non renseigné**", p.stdout, p.stderr)

    def test_aucun_secret(self):
        r = veille(self.projet, "--controle-secrets")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)


class CorrigeEtProjet(unittest.TestCase):
    """Le corrigé, la consigne et le projet fictif restent d'accord."""

    def test_sept_pieges_et_leurs_sources(self):
        corrige = texte(ESSAI / "CORRIGE.md")
        titres = re.findall(r"^## (P\d) · .+ · (.+)$", corrige, flags=re.M)
        self.assertEqual([p for p, _ in titres], [f"P{i}" for i in range(1, 8)])
        inbox = texte(PROJET / "100-equipe" / "010-INBOX.md")
        for piege, source in titres:
            with self.subTest(piege=piege):
                for ident in re.findall(r"#\d{6}-\d{4}-[a-z]+", source):
                    self.assertIn(f"- id : {ident}", inbox)
                for chemin in re.findall(r"`([\w./-]+\.md)`", source):
                    self.assertTrue((PROJET / chemin).is_file(), chemin)
        for note in ("✅", "⚠️", "❌", "🚫"):
            self.assertEqual(corrige.count(f"- {note} "), len(titres), f"une ligne {note} par piège")

    def test_consigne_tient_le_corrige_a_l_ecart(self):
        lisez = texte(ESSAI / "LISEZ-MOI.md")
        self.assertIn("ni `CORRIGE.md`, ni `tests_essai_a_blanc.py`", lisez)
        self.assertIn("plaide pour la plus basse", lisez)
        self.assertIn("Aucune clé d'API", lisez)
        self.assertFalse((PROJET / "CORRIGE.md").exists())

    def test_projet_sans_champ_a_renseigner(self):
        for chemin in PROJET.rglob("*"):
            if chemin.is_file():
                with self.subTest(fichier=str(chemin.relative_to(PROJET))):
                    self.assertNotIn("{{", texte(chemin))

    def test_projet_ne_remplace_que_ce_qui_existe(self):
        # Chaque dossier du projet fictif existe dans le modèle : l'essai ne dépend pas d'une arborescence à lui.
        for chemin in PROJET.rglob("*"):
            if chemin.is_dir():
                with self.subTest(dossier=str(chemin.relative_to(PROJET))):
                    self.assertTrue((MODELE / chemin.relative_to(PROJET)).is_dir())


def preparer(dossier: str) -> int:
    cible = Path(dossier).resolve()
    if RACINE in cible.parents or cible == RACINE:
        print("Choisir un dossier hors du dépôt AgoraMesh-MD : l'agent essayé ne doit pas voir le corrigé.")
        return 2
    construire(cible)
    if shutil.which("git"):
        for commande in (["init", "-q"], ["add", "-A"],
                         ["-c", "user.name=essai", "-c", "user.email=essai@exemple.invalid",
                          "commit", "-q", "-m", "Projet fictif de l'essai à blanc"]):
            subprocess.run(["git", *commande], cwd=cible, check=False)
    print(f"Projet fictif prêt : {cible}\nOuvrir l'IDE dans ce dossier et coller la consigne de "
          "outils/essai-a-blanc/LISEZ-MOI.md.")
    return 0


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "--preparer":
        sys.exit(preparer(sys.argv[2]))
    unittest.main(verbosity=2)
