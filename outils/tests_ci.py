"""La CI du dépôt peut échouer, et chaque suite de tests y est bien lancée.

Repris, par contraste, d'anthropics/devcontainer-features (MIT) : ses trois jobs de tests portent
« continue-on-error: true », si bien que sa CI ne peut pas être rouge ; ses actions suivent une
étiquette mobile (@v4, @v1) ; elle installe Claude Code sans version (dernière publiée) et Node.js
18, en fin de vie ; un script de test n'y tourne que si son nom correspond à un scénario. Aucune
de ces dérives ne se voit : la CI reste verte. Ce test fige, sur .github/workflows/*.yml, ce que la
CI d'AgoraMesh-MD fait déjà, pour qu'une modification ne le défasse pas sans échec :

  1. chaque fichier tests_*.py suivi par git est lancé par une étape active (`run:` qui commence par
     `python`, ni commentée ni en `if: false`), et aucune étape ne lance une suite absente ;
  2. aucune clé `continue-on-error`, même entre guillemets ;
  3. chaque action est épinglée par une empreinte de commit de 40 caractères, version en commentaire ;
  4. chaque `npm install -g` (ou `npm i -g`, `-g` où qu'il soit) et `pip install` nomme une version
     exacte (x.y.z, ou une variable d'`env:` qui la vaut) ;
  5. rien après une suite sur sa ligne (`||`, `|`, `;`, `&` ; `2>&1` permis), pas de `set +e` dans son étape ;
  6. permissions du jeton : `contents: read` seul en tête, aucune écriture par job ; canari
     hebdomadaire (`schedule`) présent dans tests.yml.

Lecture ligne à ligne, sans lecteur YAML (le modèle n'a pas de dépendance). Les contrôles sont
aussi rejoués sur des copies altérées du workflow, pour prouver qu'ils savent échouer.

  python -B outils/tests_ci.py
"""
import re
import subprocess
import sys
import unittest
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
WORKFLOWS = RACINE / ".github" / "workflows"

USES = re.compile(r"^\s*-?\s*uses:\s*(\S+)(.*)$")
EPINGLE = re.compile(r"^[\w.-]+/[\w.-]+(/[\w./-]+)?@[0-9a-f]{40}$")
COMMENTAIRE_VERSION = re.compile(r"#\s*v\d")
# Une suite est lancée quand la commande de la ligne est python (variables d'environnement permises devant) :
# « echo python … tests_x.py » ne lance rien.
LANCE_SUITE = re.compile(r"^(?:\w+=\S*\s+)*python3?\s+(?:-\w+\s+)*([\w./-]*tests_\w+\.py)")
NPM = re.compile(r"\bnpm\s+(?:install|i|add)\b(.*)")
PIP = re.compile(r"\bpip3?\s+install\b(.*)")
VERSION_EXACTE = re.compile(r"^\d+\.\d+\.\d+[\w.+-]*$")
CONTINUE = re.compile(r"""^\s*-?\s*["']?continue-on-error["']?\s*:""")
# Après une suite, sur la même ligne : « || », un tube « | » (bash -e sans pipefail garde le code du dernier),
# « ; » ou « & » permettraient d'avaler son code de sortie ; « 2>&1 » est permis.
AVALE = re.compile(r"\|\|?|;|(?<![&>])&(?!&)")


def workflows() -> dict:
    return {f.name: f.read_text(encoding="utf-8") for f in sorted(WORKFLOWS.glob("*.y*ml"))}


def suites_du_depot() -> set:
    """Fichiers tests_*.py suivis par git (repli : tout le dossier, hors .git)."""
    try:
        sortie = subprocess.run(["git", "-C", str(RACINE), "ls-files", "*tests_*.py"], capture_output=True,
                                text=True, encoding="utf-8", check=True).stdout
        suivis = {l for l in sortie.splitlines() if Path(l).name.startswith("tests_")}
        if suivis:
            return suivis
    except (OSError, subprocess.CalledProcessError):
        pass
    return {f.relative_to(RACINE).as_posix() for f in RACINE.rglob("tests_*.py") if ".git" not in f.parts}


def sans_commentaire(ligne: str) -> str:
    if ligne.lstrip().startswith("#"):
        return ""
    return re.split(r"\s#", ligne, maxsplit=1)[0].rstrip()


def etapes(texte: str) -> list:
    """Étapes du workflow : dict avec « run » (lignes du script), « dossier » et « if ».

    Une étape commence par « - clé: » ; ses lignes vont jusqu'à la prochaine ligne aussi peu ou moins
    indentée. Les lignes en commentaire sont ignorées : une étape commentée n'existe pas.
    """
    trouvees, courante, retrait, bloc = [], None, None, None
    for brute in texte.splitlines():
        ligne = sans_commentaire(brute)
        if not ligne.strip():
            continue
        indent = len(ligne) - len(ligne.lstrip())
        m = re.match(r"^(\s*)-\s+([\w-]+)\s*:\s*(.*)$", ligne)
        if m and (courante is None or indent <= retrait):
            courante = {"run": [], "dossier": "", "if": ""}
            trouvees.append(courante)
            retrait, bloc = indent, None
            cle, valeur = m.group(2), m.group(3)
        elif courante is not None and indent > retrait:
            if bloc is not None and indent > bloc:
                courante["run"].append(ligne.strip())
                continue
            bloc = None
            m2 = re.match(r"^\s*([\w-]+)\s*:\s*(.*)$", ligne)
            if not m2:
                continue
            cle, valeur = m2.group(1), m2.group(2)
        else:
            courante, bloc = None, None
            continue
        if cle == "run":
            if valeur.startswith(("|", ">")):
                bloc = indent if m else len(ligne) - len(ligne.lstrip())
            elif valeur:
                courante["run"].append(valeur.strip())
        elif cle == "working-directory":
            courante["dossier"] = valeur.strip().strip("\"'").strip("/") + "/"
        elif cle == "if":
            courante["if"] = valeur.strip()
    return trouvees


def suites_lancees(texte: str) -> set:
    """Chemins des suites lancées par un « run: » actif, rapportés à la racine (working-directory compris)."""
    lancees = set()
    for e in etapes(texte):
        if re.match(r"""^["']?(\$\{\{\s*)?false\b""", e["if"]):
            continue
        for ligne in e["run"]:
            for chemin in LANCE_SUITE.findall(ligne):
                lancees.add(chemin if chemin.startswith(("outils/", "AgoraMesh-MD/")) else e["dossier"] + chemin)
    return lancees


def version_exacte(paquet: str, texte: str, outil: str) -> bool:
    nom = paquet.strip("\"'")
    if outil == "pip":
        return bool(re.search(r"==\d+\.\d+\.\d+[\w.+-]*$", nom))
    m = re.search(r".@([^@/\s]+)$", nom)
    if not m:
        return False
    v = m.group(1)
    var = re.fullmatch(r"\$\{(\w+)\}|\$(\w+)|\$\{\{\s*env\.(\w+)\s*\}\}", v)
    if var:
        nom_var = next(g for g in var.groups() if g)
        d = re.search(rf"^\s*{nom_var}\s*:\s*[\"']?([^\"'\s#]*)", texte, re.M)
        return bool(d and VERSION_EXACTE.match(d.group(1)))
    return bool(VERSION_EXACTE.match(v))


def bloc_racine(texte: str, cle: str) -> list:
    lignes = texte.splitlines()
    for i, l in enumerate(lignes):
        if re.match(rf"^{cle}\s*:", l):
            reste = l.split(":", 1)[1].strip()
            corps = [reste] if reste else []
            for suite in lignes[i + 1:]:
                if suite.strip() and not suite[0].isspace():
                    break
                if sans_commentaire(suite).strip():
                    corps.append(sans_commentaire(suite).strip())
            return corps
    return []


def ecarts(texte: str, exiger_canari: bool = True) -> list:
    """Écarts aux règles 2 à 6 dans un workflow (liste vide : conforme)."""
    trouves = []
    for n, brute in enumerate(texte.splitlines(), 1):
        code = sans_commentaire(brute)
        if CONTINUE.match(code):
            trouves.append(f"l. {n} : continue-on-error, la CI ne peut plus échouer")
        m = USES.match(brute)
        if m and code and not m.group(1).startswith("./"):
            if not EPINGLE.match(m.group(1)):
                trouves.append(f"l. {n} : action non épinglée par empreinte ({m.group(1)})")
            elif not COMMENTAIRE_VERSION.search(m.group(2)):
                trouves.append(f"l. {n} : version lisible absente en commentaire ({m.group(1)})")
        if re.match(r"^\s+permissions\s*:", code) and "write" in code:
            trouves.append(f"l. {n} : permissions de job en écriture")
        if re.match(r"^\s+[\w-]+\s*:\s*write\b", code) and _sous_permissions(texte, n):
            trouves.append(f"l. {n} : permission en écriture ({code.strip()})")
    for e in etapes(texte):
        script = e["run"]
        lance = any(LANCE_SUITE.search(l) for l in script)
        if lance and any(re.match(r"^set\s+\+\w*e", l) for l in script):
            trouves.append("« set +e » dans une étape qui lance une suite, son échec serait avalé")
        for ligne in script:
            m = LANCE_SUITE.search(ligne)
            if m and AVALE.search(ligne[m.end():]):
                trouves.append(f"« {ligne} » : la suite de tests est suivie d'un enchaînement qui peut avaler son échec")
            for motif, outil in ((NPM, "npm"), (PIP, "pip")):
                mm = motif.search(ligne)
                if not mm:
                    continue
                jetons = re.split(r"\s*(?:\|\||&&|;|\|)\s*", mm.group(1), maxsplit=1)[0].split()
                if outil == "npm" and not ({"-g", "--global"} & set(jetons)):
                    continue
                for p in (j for j in jetons if not j.startswith("-")):
                    if not version_exacte(p, texte, outil):
                        trouves.append(f"{outil} install sans version exacte ({p.strip(chr(34))})")
    if bloc_racine(texte, "permissions") != ["contents: read"]:
        trouves.append("permissions du jeton absentes ou autres que « contents: read » seul")
    if exiger_canari and not re.search(r"^\s*schedule:\s*\n\s*-\s*cron:", texte, re.M):
        trouves.append("canari hebdomadaire (schedule) absent")
    return trouves


def _sous_permissions(texte: str, n: int) -> bool:
    """La ligne n (1-based) est-elle dans un bloc « permissions: » indenté ?"""
    lignes = texte.splitlines()
    indent = len(lignes[n - 1]) - len(lignes[n - 1].lstrip())
    for l in reversed(lignes[: n - 1]):
        c = sans_commentaire(l)
        if not c.strip():
            continue
        i = len(c) - len(c.lstrip())
        if i < indent:
            return bool(re.match(r"^\s*permissions\s*:\s*$", c))
    return False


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
        # Le canari n'est exigé que du workflow des tests ; les permissions, de tous.
        for nom, texte in workflows().items():
            with self.subTest(workflow=nom):
                self.assertEqual(ecarts(texte, exiger_canari=(nom == "tests.yml")), [])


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
        e = self.altere("          sudo apt-get install -y -q bubblewrap socat ripgrep\n",
                        "          sudo apt-get install -y -q bubblewrap socat ripgrep\n          pip install requests\n")
        self.assertTrue(any("pip install sans version" in x for x in e), e)
        e = self.altere("          sudo apt-get install -y -q bubblewrap socat ripgrep\n",
                        "          sudo apt-get install -y -q bubblewrap socat ripgrep\n          pip install requests==2.*\n")
        self.assertTrue(any("pip install sans version" in x for x in e), e)
        e = self.altere("          sudo apt-get install -y -q bubblewrap socat ripgrep\n",
                        "          sudo apt-get install -y -q bubblewrap socat ripgrep\n          pip install requests==2.32.3\n")
        self.assertFalse([x for x in e if "pip" in x], e)

    def test_npm_variantes(self):
        avant = '"@anthropic-ai/sandbox-runtime@${SRT_VERSION}"'
        for ligne in ("npm i -g @anthropic-ai/sandbox-runtime", "npm install @anthropic-ai/sandbox-runtime -g",
                      "npm install -g @anthropic-ai/sandbox-runtime@latest",
                      "npm install -g @anthropic-ai/sandbox-runtime@^0.0.83"):
            with self.subTest(ligne=ligne):
                e = self.altere(f'npm install -g {avant}', ligne)
                self.assertTrue(any("npm install sans version" in x for x in e), e)
        e = self.altere('SRT_VERSION: "0.0.83"', 'SRT_VERSION: ""')
        self.assertTrue(any("npm install sans version" in x for x in e), e)

    def test_suite_avalee(self):
        for fin in (" || true", " ||true", " || :", "; true", " || exit 0", " | tee log.txt"):
            with self.subTest(fin=fin):
                e = self.altere("run: python -B outils/tests_skills.py", "run: python -B outils/tests_skills.py" + fin)
                self.assertTrue(any("avaler" in x for x in e), e)

    def test_redirection_permise(self):
        e = self.altere("run: python -B outils/tests_skills.py", "run: python -B outils/tests_skills.py > log.txt 2>&1")
        self.assertEqual(e, [])

    def test_set_plus_e(self):
        e = self.altere("        run: python -B outils/tests_skills.py\n",
                        "        run: |\n          set +e\n          python -B outils/tests_skills.py\n          echo fini\n")
        self.assertTrue(any("set +e" in x for x in e), e)
        e = self.altere("        run: python -B outils/tests_skills.py\n",
                        "        run: |\n          set +eo pipefail\n          python -B outils/tests_skills.py\n")
        self.assertTrue(any("set +e" in x for x in e), e)

    def test_permissions_elargies(self):
        for apres in ("permissions:\n  contents: write\n", "permissions:\n  contents: read\n  pull-requests: write\n",
                      "permissions: write-all\n"):
            with self.subTest(apres=apres):
                e = self.altere("permissions:\n  contents: read\n", apres)
                self.assertTrue(any("permission" in x for x in e), e)
        for job in ("    permissions: {contents: write}\n", "    permissions:\n      contents: write\n"):
            with self.subTest(job=job):
                e = self.altere("    timeout-minutes: 10\n", "    timeout-minutes: 10\n" + job)
                self.assertTrue(any("écriture" in x for x in e), e)

    def test_continue_on_error_variantes(self):
        for ajout in ("    'continue-on-error': true\n", "    continue-on-error: ${{ true }}\n"):
            with self.subTest(ajout=ajout):
                e = self.altere("    timeout-minutes: 10\n", "    timeout-minutes: 10\n" + ajout)
                self.assertTrue(any("continue-on-error" in x for x in e), e)

    def test_canari_retire(self):
        e = self.altere('  schedule:\n    - cron: "17 5 * * 1"\n', "")
        self.assertTrue(any("canari" in x for x in e), e)

    def test_suite_oubliee(self):
        self.assertIn("outils/tests_skills.py", suites_lancees(self.texte))
        etape = ("      - name: Format des skills (en-têtes, gabarit, cas de déclenchement)\n        env:\n"
                 "          PYTHONUTF8: \"1\"\n        run: python -B outils/tests_skills.py\n")
        self.assertIn(etape, self.texte)
        commentee = "".join("      # " + l.lstrip() + "\n" for l in etape.splitlines())
        variantes = {
            "étape retirée": self.texte.replace("run: python -B outils/tests_skills.py", "run: echo rien", 1),
            "étape commentée": self.texte.replace(etape, commentee, 1),
            "chemin dans le nom": self.texte.replace("run: python -B outils/tests_skills.py",
                                                     "run: echo python -B outils/tests_skills.py", 1),
            "étape désactivée": self.texte.replace(etape, etape.replace("        env:", "        if: false\n        env:"), 1),
            "étape désactivée entre guillemets": self.texte.replace(
                etape, etape.replace("        env:", "        if: 'false'\n        env:"), 1),
            "étape désactivée par expression": self.texte.replace(
                etape, etape.replace("        env:", "        if: false && github.event_name == 'push'\n        env:"), 1),
        }
        for nom, texte in variantes.items():
            with self.subTest(variante=nom):
                self.assertNotIn("outils/tests_skills.py", suites_lancees(texte))

    def test_suite_absente(self):
        lancees = suites_lancees(self.texte.replace("outils/tests_skills.py", "outils/tests_absent.py", 1))
        self.assertIn("outils/tests_absent.py", lancees)
        self.assertFalse((RACINE / "outils/tests_absent.py").is_file())

    def test_working_directory(self):
        self.assertIn("AgoraMesh-MD/100-equipe/outil-veille-inbox/tests_veille.py", suites_lancees(self.texte))


if __name__ == "__main__":
    sys.exit(0 if unittest.main(exit=False, verbosity=1).result.wasSuccessful() else 1)
