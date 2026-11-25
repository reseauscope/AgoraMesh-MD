"""La CI du dépôt peut échouer, et chaque suite de tests y est bien lancée.

Repris, par contraste, d'anthropics/devcontainer-features (MIT) : ses trois jobs de tests portent
« continue-on-error: true », si bien que sa CI ne peut pas être rouge ; ses actions suivent une
étiquette mobile (@v4, @v1) ; elle installe Claude Code sans version (dernière publiée) et Node.js
18, en fin de vie ; un script de test n'y tourne que si son nom correspond à un scénario. Aucune
de ces dérives ne se voit : la CI reste verte. Ce test fige, sur .github/workflows/*.yml, ce que la
CI d'AgoraMesh-MD fait déjà, pour qu'une modification ne le défasse pas sans échec :

  1. chaque fichier tests_*.py du dépôt est lancé par une étape (`python -B <chemin>`) ;
  2. aucune clé `continue-on-error` ;
  3. chaque action est épinglée par une empreinte de commit de 40 caractères, version en commentaire ;
  4. chaque `npm install -g` et `pip install` nomme une version exacte ;
  5. aucun `|| true` sur une ligne qui lance une suite de tests ;
  6. permissions du jeton en lecture seule, et canari hebdomadaire (`schedule`) présent.

Lecture ligne à ligne, sans lecteur YAML (le modèle n'a pas de dépendance). Les contrôles sont
aussi rejoués sur des copies altérées du workflow, pour prouver qu'ils savent échouer.

  python -B outils/tests_ci.py
"""
import re
import sys
import unittest
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
WORKFLOWS = RACINE / ".github" / "workflows"

USES = re.compile(r"^\s*-?\s*uses:\s*(\S+)(.*)$")
EPINGLE = re.compile(r"^[\w.-]+/[\w.-]+(/[\w./-]+)?@[0-9a-f]{40}$")
COMMENTAIRE_VERSION = re.compile(r"#\s*v\d")
LANCE_SUITE = re.compile(r"python3?\s+(?:-\w+\s+)*([\w./-]*tests_\w+\.py)")
NPM = re.compile(r"npm\s+install\s+(?:-g|--global)\b(.*)")
PIP = re.compile(r"pip3?\s+install\b(.*)")


def workflows() -> dict[str, str]:
    return {f.name: f.read_text(encoding="utf-8") for f in sorted(WORKFLOWS.glob("*.y*ml"))}


def suites_du_depot() -> set[str]:
    return {
        f.relative_to(RACINE).as_posix()
        for f in RACINE.rglob("tests_*.py")
        if ".git" not in f.parts and "essai-a-blanc" not in f.parts
    }


def suites_lancees(texte: str) -> set[str]:
    """Chemins des suites lancées, rapportés à la racine (working-directory compris)."""
    lancees, dossier = set(), ""
    for ligne in texte.splitlines():
        if re.match(r"^\s*-\s", ligne):
            dossier = ""
        m = re.match(r"^\s*working-directory:\s*(\S+)", ligne)
        if m:
            dossier = m.group(1).strip("/") + "/"
        for chemin in LANCE_SUITE.findall(ligne):
            lancees.add(chemin if chemin.startswith(("outils/", "AgoraMesh-MD/")) else dossier + chemin)
    return lancees


def ecarts(texte: str) -> list[str]:
    """Écarts aux règles 2 à 6 dans un workflow (liste vide : conforme)."""
    trouves = []
    for n, ligne in enumerate(texte.splitlines(), 1):
        code = ligne.split(" #", 1)[0] if not ligne.lstrip().startswith("#") else ""
        if re.match(r"^\s*continue-on-error\s*:", code):
            trouves.append(f"l. {n} : continue-on-error, la CI ne peut plus échouer")
        m = USES.match(ligne)
        if m and not m.group(1).startswith("./"):
            if not EPINGLE.match(m.group(1)):
                trouves.append(f"l. {n} : action non épinglée par empreinte ({m.group(1)})")
            elif not COMMENTAIRE_VERSION.search(m.group(2)):
                trouves.append(f"l. {n} : version lisible absente en commentaire ({m.group(1)})")
        for motif, outil in ((NPM, "npm"), (PIP, "pip")):
            m = motif.search(code)
            if m:
                paquets = [p for p in m.group(1).split() if not p.startswith("-") and p not in ("||", "&&", ";")]
                paquets = paquets[: next((i for i, p in enumerate(paquets) if p in ("true",)), len(paquets))]
                for p in paquets:
                    nom = p.strip("\"'")
                    exact = ("==" in nom) if outil == "pip" else bool(re.search(r".@[^@/\s]+$", nom))
                    if not exact:
                        trouves.append(f"l. {n} : {outil} install sans version exacte ({nom})")
        if "|| true" in code and LANCE_SUITE.search(code):
            trouves.append(f"l. {n} : « || true » sur une suite de tests, son échec serait avalé")
    if not re.search(r"^permissions:\s*\n\s+contents:\s*read\s*$", texte, re.M):
        trouves.append("permissions du jeton absentes ou plus larges que « contents: read »")
    if not re.search(r"^\s*schedule:\s*\n\s*-\s*cron:", texte, re.M):
        trouves.append("canari hebdomadaire (schedule) absent")
    return trouves


class DisciplineCI(unittest.TestCase):
    def test_un_workflow_au_moins(self):
        self.assertIn("tests.yml", workflows())

    def test_chaque_suite_est_lancee(self):
        lancees = set().union(*(suites_lancees(t) for t in workflows().values()))
        oubliees = sorted(suites_du_depot() - lancees)
        self.assertEqual(oubliees, [], f"suites jamais lancées par la CI : {oubliees}")
        fantomes = sorted(s for s in lancees if not (RACINE / s).is_file())
        self.assertEqual(fantomes, [], f"étapes qui lancent une suite absente : {fantomes}")

    def test_workflows_conformes(self):
        for nom, texte in workflows().items():
            with self.subTest(workflow=nom):
                self.assertEqual(ecarts(texte), [])


class ControlesSaventEchouer(unittest.TestCase):
    """Chaque contrôle rejoué sur une copie altérée du vrai workflow doit trouver l'écart."""

    def setUp(self):
        self.texte = (WORKFLOWS / "tests.yml").read_text(encoding="utf-8")
        self.assertEqual(ecarts(self.texte), [])

    def altere(self, avant, apres):
        self.assertIn(avant, self.texte)
        return ecarts(self.texte.replace(avant, apres, 1))

    def test_continue_on_error(self):
        e = self.altere("    timeout-minutes: 10\n", "    timeout-minutes: 10\n    continue-on-error: true\n")
        self.assertTrue(any("continue-on-error" in x for x in e), e)

    def test_etiquette_mobile(self):
        e = self.altere("actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1", "actions/checkout@v4")
        self.assertTrue(any("non épinglée" in x for x in e), e)

    def test_commentaire_de_version(self):
        e = self.altere("3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1", "3d3c42e5aac5ba805825da76410c181273ba90b1")
        self.assertTrue(any("commentaire" in x for x in e), e)

    def test_npm_sans_version(self):
        e = self.altere('"@anthropic-ai/sandbox-runtime@${SRT_VERSION}"', "@anthropic-ai/sandbox-runtime")
        self.assertTrue(any("npm install sans version" in x for x in e), e)

    def test_pip_sans_version(self):
        self.assertTrue(ecarts("permissions:\n  contents: read\non:\n  schedule:\n    - cron: x\n"
                               "      - run: pip install requests\n"))
        self.assertFalse([x for x in ecarts("      - run: pip install requests==2.32.3\n") if "pip" in x])

    def test_suite_avalee(self):
        e = self.altere("run: python -B outils/tests_skills.py", "run: python -B outils/tests_skills.py || true")
        self.assertTrue(any("avalé" in x for x in e), e)

    def test_permissions_elargies(self):
        e = self.altere("permissions:\n  contents: read\n", "permissions:\n  contents: write\n")
        self.assertTrue(any("permissions" in x for x in e), e)

    def test_canari_retire(self):
        e = self.altere('  schedule:\n    - cron: "17 5 * * 1"\n', "")
        self.assertTrue(any("canari" in x for x in e), e)

    def test_suite_oubliee(self):
        retiree = self.texte.replace("run: python -B outils/tests_skills.py", "run: echo rien", 1)
        self.assertNotIn("outils/tests_skills.py", suites_lancees(retiree))
        self.assertIn("outils/tests_skills.py", suites_lancees(self.texte))

    def test_working_directory(self):
        self.assertIn("AgoraMesh-MD/100-equipe/outil-veille-inbox/tests_veille.py", suites_lancees(self.texte))


if __name__ == "__main__":
    sys.exit(0 if unittest.main(exit=False, verbosity=1).result.wasSuccessful() else 1)
