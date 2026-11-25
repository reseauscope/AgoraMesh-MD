"""Cas de test du skill suivi-avancement (AgoraMesh-MD/.agents/skills/suivi-avancement/). Bibliothèque standard seule.

  python -B outils/tests_suivi_avancement.py

Vérifie : lecture des estimations, pourcentage pondéré et option --statut (formes reconnues, faux positifs écartés) ; cases ignorées
dans les blocs de code et les commentaires HTML ; plan enregistré avec BOM ; reste estimé,
tâches bloquées à part ; sortie UTF-8 quel que soit le terminal ; aucune écriture ; et la
cohérence des skills du modèle (renvoi Claude Code, table d'AGENTS.md, fichiers cités).
"""
import json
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
SKILL = MODELE / ".agents" / "skills" / "suivi-avancement"
SCRIPT = SKILL / "scripts" / "plan_stats.py"
sys.path.insert(0, str(SCRIPT.parent))
import plan_stats  # noqa: E402


def lignes(texte):
    return plan_stats.analyser_lignes(texte.splitlines(keepends=True))


def lancer(*args, env=None):
    return subprocess.run([sys.executable, "-B", str(SCRIPT), *args], capture_output=True, env=env)


def entete(chemin: Path) -> dict:
    texte = chemin.read_text(encoding="utf-8")
    m = re.match(r"---\n(.*?)\n---\n", texte, re.S)
    assert m, f"pas d'en-tête dans {chemin}"
    champs = {}
    for ligne in m.group(1).splitlines():
        cle, _, valeur = ligne.partition(":")
        champs[cle.strip()] = valeur.strip()
    return champs


class Estimations(unittest.TestCase):
    def test_formes_reconnues(self):
        cas = {
            "(2h)": 2, "(2 h)": 2, "(2h30)": 2.5, "(1h 30min)": 1.5, "(30min)": 0.5, "(45 mn)": 0.75,
            "(1j)": 7, "(1,5j)": 10.5, "(1.5 jours)": 10.5, "(2 days)": 14, "(1 sem)": 35,
            "~3h": 3, "≈ 2h": 2, "est: 4h": 4, "Est : 4h": 4, "estimation : 1j": 7,
        }
        for forme, attendu in cas.items():
            with self.subTest(forme=forme):
                self.assertEqual(plan_stats.estimation(f"Tâche {forme} de test"), attendu)

    def test_faux_positifs_ecartes(self):
        for texte in ("Livrer (3 jours de retard)", "Relancer le test: 2h de plus", "Version (v2h)",
                      "Prévoir 2h", "Lire (2 hommes)", "Barré ~~3h~~ ou pas", "(1j 30)"):
            with self.subTest(texte=texte):
                self.assertIsNone(plan_stats.estimation(texte))

    def test_premiere_estimation_retenue(self):
        self.assertEqual(plan_stats.estimation("A (2h) puis B (1j)"), 2)


class Inventaire(unittest.TestCase):
    def test_statuts_sections_et_niveaux(self):
        t = lignes("# Plan\n## Lot 1\n- [x] a\n  - [~] b\n* [-] c\n1. [!] d\n2) [ ] e\n- [?] f\n- pas une tâche\n")
        self.assertEqual([x["statut_declare"] for x in t],
                         ["fait", "en_cours", "en_cours", "bloque", "a_faire", "inconnu"])
        self.assertEqual(t[0]["section"], "Lot 1")
        self.assertEqual([x["niveau"] for x in t[:2]], [0, 1])
        self.assertEqual(t[0]["ligne"], 3)

    def test_blocs_de_code_ignores(self):
        t = lignes("- [ ] avant\n```\n- [ ] dans backticks\n```\n~~~md\n- [ ] dans tildes\n```\n- [ ] encore dedans\n~~~\n"
                   "````\n```\n- [ ] fence plus longue\n````\n- [ ] après\n")
        self.assertEqual([x["texte"] for x in t], ["avant", "après"])

    def test_titre_dans_un_bloc_ignore(self):
        t = lignes("## Vrai\n```\n## Faux\n```\n- [ ] a\n")
        self.assertEqual(t[0]["section"], "Vrai")

    def test_commentaires_html_ignores(self):
        t = lignes("<!-- avancement:debut -->\n_bloc_\n<!-- avancement:fin -->\n<!--\n- [ ] commentée\n-->\n"
                   "- [ ] visible <!-- note -->\n<!-- x --> - [ ] après commentaire\n")
        self.assertEqual([x["texte"] for x in t], ["visible"])

    def test_plan_avec_bom(self):
        with tempfile.TemporaryDirectory() as d:
            plan = Path(d) / "PLAN_ACTION.md"
            plan.write_bytes("- [ ] première (1h)\n".encode("utf-8-sig"))
            self.assertEqual(len(plan_stats.analyser(plan)), 1)

    def test_fins_de_ligne_windows(self):
        t = lignes("# Plan\r\n- [x] a (2h)\r\n")
        self.assertEqual((t[0]["section"], t[0]["texte"], t[0]["estimation_h"]), ("Plan", "a (2h)", 2))

    def test_reste_et_bloque_a_part(self):
        s = plan_stats.synthese("p", lignes("- [x] a (8h)\n- [ ] b (2h)\n- [~] c (4h)\n- [!] d (1j)\n- [ ] e\n"))
        self.assertEqual(s["reste_estime_h_declare"], 4.0)   # 2 + 4/2
        self.assertEqual(s["reste_bloque_h_declare"], 7.0)
        self.assertEqual(s["verifie"]["taches_sans_estimation_restantes"], 1)
        self.assertEqual(s["pct_declare"], 20.0)
        self.assertEqual(s["par_statut_declare"]["a_faire"], 2)

    def test_plan_vide(self):
        s = plan_stats.synthese("p", [])
        self.assertEqual((s["total"], s["pct_declare"]), (0, 0))

    def test_exemple_du_format_conseille(self):
        texte = (SKILL / "references" / "format-plan.md").read_text(encoding="utf-8")
        exemple = re.search(r"```markdown\n(.*?)\n```", texte, re.S).group(1)
        s = plan_stats.synthese("exemple", lignes(exemple))
        self.assertEqual(s["total"], 7)
        self.assertEqual(s["par_statut_declare"], {"fait": 1, "en_cours": 1, "a_faire": 4, "bloque": 1})
        self.assertEqual(s["taches_avec_estimation"], 7)
        self.assertIn(f"{s['par_statut_declare']['fait']}/{s['total']} tâches", exemple)


PLAN_ESSAI = """# Plan
## Chantier 1
- [x] L1 (1h)
- [x] L2 (2h)
- [x] L3 (30min)
- [ ] L4 (1j)
- [x] L5 (3h)
## Chantier 2
- [x] L1 (1j)
- [x] L2 (3h)
- [~] L3 (4h)
- [x] L4 (1j)
## Chantier 3
- [ ] L1 (30min)
- [ ] L2 (1j)
- [!] L3 (2j)
- [x] L4 (3j)
"""


class AvancementVerifie(unittest.TestCase):
    def verifie(self, texte, statuts=None):
        taches = plan_stats.appliquer_statuts(lignes(texte), statuts or {})
        return plan_stats.synthese("p", taches)["verifie"], taches

    def test_sans_statut_la_case_fait_foi(self):
        v, taches = self.verifie("- [x] a (2h)\n- [~] b (2h)\n- [ ] c (4h)\n")
        self.assertEqual([t["statut_verifie"] for t in taches], ["fait", "partiel", "a_faire"])
        self.assertEqual(v["pct_pondere"], 37.5)          # (2 + 1) / 8
        self.assertEqual(v["reste_estime_h"], 5.0)         # 1 + 4

    def test_poids_un_sans_estimation(self):
        v, _ = self.verifie("- [x] a\n- [ ] b\n- [ ] c (2h)\n")
        self.assertEqual(v["pct_pondere"], 25.0)           # 1 / (1 + 1 + 2)
        self.assertEqual(v["taches_sans_estimation_restantes"], 1)

    def test_essai_reel_du_2026_11_25(self):
        # Plan de l'essai : 3 écarts corrigés, 2 tâches non vérifiables. Résultat calculé à la main : 63 %, dont 27 %.
        v, _ = self.verifie(PLAN_ESSAI, {6: "fait", 11: "fait", 12: "a_faire", 16: "non_verifiable", 17: "non_verifiable"})
        self.assertEqual(v["pct_pondere"], 63.0)
        self.assertEqual(v["pct_dont_non_verifiable"], 27.3)
        self.assertEqual(v["faites_verifiees"], 8)
        self.assertEqual(v["reste_estime_h"], 14.5)
        self.assertEqual(v["reste_bloque_h"], 14.0)       # le blocage non vérifiable reste compté à part
        self.assertEqual(v["par_statut_verifie"], {"fait": 8, "a_faire": 3, "non_verifiable": 2})

    def test_bloque_et_partiel_verifies(self):
        v, _ = self.verifie("- [x] a (2h)\n- [x] b (2h)\n", {1: "partiel", 2: "bloque"})
        self.assertEqual(v["pct_pondere"], 25.0)
        self.assertEqual((v["reste_estime_h"], v["reste_bloque_h"]), (1.0, 2.0))
        self.assertEqual(v["faites_verifiees"], 0)

    def test_ligne_sans_tache_refusee(self):
        with self.assertRaises(ValueError):
            plan_stats.appliquer_statuts(lignes("# Titre\n- [ ] a\n"), {1: "fait"})

    def test_plan_vide(self):
        v, _ = self.verifie("")
        self.assertEqual((v["pct_pondere"], v["reste_estime_h"]), (0, 0))


class LigneDeCommande(unittest.TestCase):
    def setUp(self):
        self.dossier = Path(tempfile.mkdtemp(prefix="suivi-avancement-"))
        self.plan = self.dossier / "PLAN_ACTION.md"
        self.plan.write_text("# Plan\n- [x] fait — ✅ Dev/a.py (1h)\n- [ ] reste (2h30)\n", encoding="utf-8")

    def tearDown(self):
        shutil.rmtree(self.dossier, ignore_errors=True)

    def test_sortie_json_utf8_meme_sous_cp1252(self):
        env = dict(os.environ, PYTHONIOENCODING="cp1252")
        env.pop("PYTHONUTF8", None)
        r = lancer(str(self.plan), env=env)
        self.assertEqual(r.returncode, 0, r.stderr.decode("utf-8", "replace"))
        d = json.loads(r.stdout.decode("utf-8"))
        self.assertEqual(d["total"], 2)
        self.assertIn("✅", d["taches"][0]["texte"])
        self.assertEqual(d["reste_estime_h_declare"], 2.5)

    def test_aucune_ecriture(self):
        avant = {p: p.read_bytes() for p in self.dossier.iterdir()}
        self.assertEqual(lancer(str(self.plan)).returncode, 0)
        self.assertEqual({p: p.read_bytes() for p in self.dossier.iterdir()}, avant)

    def test_fichier_absent_code_2(self):
        r = lancer(str(self.dossier / "absent.md"))
        self.assertEqual(r.returncode, 2)
        self.assertIn("lecture impossible", r.stderr.decode("utf-8", "replace"))
        self.assertEqual(r.stdout, b"")

    def test_usage_code_2(self):
        self.assertEqual(lancer().returncode, 2)
        self.assertEqual(lancer("a.md", "b.md").returncode, 2)

    def test_option_statut(self):
        r = lancer(str(self.plan), "--statut", "3=fait", "--statut", "2=non_verifiable")
        self.assertEqual(r.returncode, 0, r.stderr.decode("utf-8", "replace"))
        d = json.loads(r.stdout.decode("utf-8"))
        self.assertEqual([t["statut_verifie"] for t in d["taches"]], ["non_verifiable", "fait"])
        self.assertEqual(d["verifie"]["pct_pondere"], 100.0)
        self.assertEqual(d["verifie"]["pct_dont_non_verifiable"], 28.6)   # 1 h sur 3,5 h

    def test_option_statut_invalide_code_2(self):
        for args in (["--statut", "99=fait"], ["--statut", "3=ok"], ["--statut", "trois=fait"],
                     ["--statut", "3=fait", "--statut", "3=a_faire"]):
            with self.subTest(args=args):
                r = lancer(str(self.plan), *args)
                self.assertEqual(r.returncode, 2)
                self.assertEqual(r.stdout, b"")

    def test_fichier_non_utf8_code_2(self):
        self.plan.write_bytes(b"- [ ] caf\xe9\n")
        self.assertEqual(lancer(str(self.plan)).returncode, 2)


class CoherenceDesSkills(unittest.TestCase):
    """Chaque skill de .agents/skills a son renvoi dans .claude/skills et sa ligne dans AGENTS.md."""

    def noms(self):
        return sorted(p.name for p in (MODELE / ".agents" / "skills").iterdir() if p.is_dir())

    def test_renvoi_claude_pour_chaque_skill(self):
        for nom in self.noms():
            with self.subTest(skill=nom):
                source = MODELE / ".agents" / "skills" / nom / "SKILL.md"
                renvoi = MODELE / ".claude" / "skills" / nom / "SKILL.md"
                self.assertTrue(renvoi.is_file(), f"renvoi manquant : {renvoi}")
                a, b = entete(source), entete(renvoi)
                self.assertEqual(a["name"], nom)
                self.assertEqual(b["name"], nom)
                self.assertEqual(a["description"], b["description"])
                self.assertIn(f"`.agents/skills/{nom}/SKILL.md`", renvoi.read_text(encoding="utf-8"))
        claude = sorted(p.name for p in (MODELE / ".claude" / "skills").iterdir() if p.is_dir())
        self.assertEqual(claude, self.noms())

    def test_table_des_skills_dans_agents_md(self):
        texte = (MODELE / "AGENTS.md").read_text(encoding="utf-8")
        for nom in self.noms():
            with self.subTest(skill=nom):
                self.assertRegex(texte, rf"\n\| `{re.escape(nom)}` \|")

    def test_fichiers_cites_existent(self):
        texte = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("python .agents/skills/suivi-avancement/scripts/plan_stats.py", texte)
        self.assertIn("references/format-plan.md", texte)
        self.assertTrue((SKILL / "references" / "format-plan.md").is_file())
        # La commande citée doit être celle que Claude Code autorise sans demander.
        outils = entete(MODELE / ".claude" / "skills" / "suivi-avancement" / "SKILL.md")["allowed-tools"]
        self.assertIn("Bash(python .agents/skills/suivi-avancement/scripts/plan_stats.py:*)", outils)

    def test_pas_d_ecriture_ni_de_python_libre_preautorises(self):
        outils = [o.strip() for o in
                  entete(MODELE / ".claude" / "skills" / "suivi-avancement" / "SKILL.md")["allowed-tools"].split(", ")]
        for interdit in ("Edit", "Write", "MultiEdit", "Bash", "Bash(python:*)", "Bash(python3:*)", "Bash(find:*)",
                         "Bash(git branch:*)", "Bash(gh:*)", "Bash(gh pr:*)"):
            self.assertNotIn(interdit, outils)

    def test_pr_fusionnee_comme_preuve_d_un_lot(self):
        texte = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("pull request **fusionnée**", texte)
        self.assertIn("Une PR ouverte, en brouillon ou fermée sans fusion ne prouve rien.", texte)
        outils = entete(MODELE / ".claude" / "skills" / "suivi-avancement" / "SKILL.md")["allowed-tools"]
        self.assertIn("Bash(gh pr list:*)", outils)
        self.assertNotIn("Bash(gh:*)", outils)

    def test_calcul_confie_au_script(self):
        texte = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("Ne pas calculer à la main", texte)
        for cle in ("pct_pondere", "pct_dont_non_verifiable", "reste_estime_h", "reste_bloque_h"):
            self.assertIn(f"`{cle}`", texte)
            self.assertIn(f'"{cle}"', SCRIPT.read_text(encoding="utf-8"))

    def test_pas_de_date_de_fin_estimee(self):
        # AGENTS.md § 8 : aucune date estimée ni échéance écrite par un agent.
        texte = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        self.assertNotIn("Fin probable", texte)
        self.assertIn("Pas de date de fin", texte)


if __name__ == "__main__":
    unittest.main(verbosity=1)
