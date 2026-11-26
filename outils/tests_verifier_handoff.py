"""Cas de test de verifier_handoff.py (skill dispatch) et de la grille des rôles. Bibliothèque standard seule.

  python -B outils/tests_verifier_handoff.py

Vérifie (avec les constats de la revue croisée) : le gabarit de handoff est refusé tel quel ; un handoff rempli à partir du
gabarit est accepté ; chaque champ obligatoire manquant est signalé ; exécutant et
auditeur identiques, régime D, coût non nul sans décision, critère sans résultat
attendu ou numéroté deux fois sont refusés ; le script n'écrit rien ; et les textes
qui y renvoient (skill dispatch, gabarit de handoff, compte rendu en cinq champs,
charte § 3.2) restent cohérents.
"""
import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
MODELE = RACINE / "AgoraMesh-MD"
SCRIPT = MODELE / ".agents" / "skills" / "dispatch" / "scripts" / "verifier_handoff.py"
GABARIT = MODELE / "100-equipe" / "030-Handoffs" / "_GABARIT-handoff.md"
sys.path.insert(0, str(SCRIPT.parent))
import verifier_handoff  # noqa: E402

REMPLACEMENTS = (
    ("- **Date :** <lue sur l'horloge>", "- **Date :** 2026-11-25 17:10 +0100"),
    ("- **Rédigé par :** <agent>", "- **Rédigé par :** Fable (orchestrateur)"),
    ("- **Exécutant désigné :** <agent>", "- **Exécutant désigné :** Opus"),
    ("- **Auditeur :** <agent différent de l'exécutant>", "- **Auditeur :** Sol"),
    ("- **Écart au rôle par défaut (à justifier) :** <néant | explication>", "- **Écart au rôle par défaut (à justifier) :** néant"),
    ("- **Statut :** brouillon | prêt", "- **Statut :** prêt"),
    ("- **Demande d'origine :** <entrée INBOX, décision du chef de projet, note de cadrage>",
     "- **Demande d'origine :** #261125-0930-jean"),
    ("<Une phrase, exprimée en bénéfice concret pour le projet.>", "Le rapport de veille signale les entrées sans identifiant."),
    ("- **À modifier :**", "- **À modifier :** Dev/veille.py"),
    ("- **Interdit dans ce chantier :**", "- **Interdit dans ce chantier :** néant"),
    ("- **Régime maximal :** L | C", "- **Régime maximal :** C"),
    ("- **Fin du lot :** <étape ou condition au-delà de laquelle l'exécutant s'arrête ; une date seulement si le chef de projet l'a posée>",
     "- **Fin du lot :** tests passés, demande de revue envoyée"),
    ("- **Outils et réseau permis :** <liste, ex. terminal local, pas de navigateur, pas d'installation de paquet>",
     "- **Outils et réseau permis :** terminal local, sans réseau"),
    ("| C1 | <ce qui doit être vrai> | <commande exacte, depuis la racine du projet> | <sortie, code de retour, fichier produit> |",
     "| C1 | Les tests passent | `python -B Dev/tests.py` | `OK`, code 0 |"),
)


def handoff_rempli():
    texte = GABARIT.read_text(encoding="utf-8")
    for avant, apres in REMPLACEMENTS:
        assert texte.count(avant) == 1, avant
        texte = texte.replace(avant, apres)
    return texte


def problemes(texte):
    return verifier_handoff.verifier(texte)[0]


class GabaritEtHandoffRempli(unittest.TestCase):
    def test_gabarit_refuse(self):
        trouves = problemes(GABARIT.read_text(encoding="utf-8"))
        self.assertGreaterEqual(len(trouves), 10)
        self.assertTrue(any("Exécutant désigné" in p for p in trouves))
        self.assertTrue(any("C1" in p for p in trouves))

    def test_handoff_rempli_accepte(self):
        self.assertEqual(problemes(handoff_rempli()), [])

    def test_regime_avec_note_du_gabarit_accepte(self):
        texte = handoff_rempli().replace("- **Régime maximal :** C *(", "- **Régime maximal :** L *(")
        self.assertEqual(problemes(texte), [])


class ChampsObligatoires(unittest.TestCase):
    def test_chaque_champ_retire_est_signale(self):
        base = handoff_rempli()
        for _, apres in REMPLACEMENTS:
            if apres.startswith("- **Statut"):
                continue
            ligne = apres.split(" :** ")[0] + " :**" if apres.startswith("- **") else ""
            texte = base.replace(apres, ligne, 1)
            with self.subTest(champ=apres[:40]):
                self.assertNotEqual(problemes(texte), [])

    def test_statut_brouillon(self):
        texte = handoff_rempli().replace("- **Statut :** prêt", "- **Statut :** brouillon")
        self.assertTrue(any("attendu « prêt »" in p for p in problemes(texte)))

    def test_auditeur_exectuant(self):
        texte = handoff_rempli().replace("- **Auditeur :** Sol", "- **Auditeur :** opus (auditeur)")
        self.assertTrue(any("indépendance" in p for p in problemes(texte)))

    def test_regime_d_refuse(self):
        texte = handoff_rempli().replace("- **Régime maximal :** C *(", "- **Régime maximal :** D *(")
        self.assertTrue(any("régime maximal" in p for p in problemes(texte)))

    def test_cout_sans_decision(self):
        avant = "- **Coût autorisé :** aucun appel facturé, aucune clé d'API *(règle permanente)*"
        base = handoff_rempli()
        self.assertIn(avant, base)
        texte = base.replace(avant, "- **Coût autorisé :** 20 € d'API")
        self.assertTrue(any("090-Decisions/" in p for p in problemes(texte)))

    def test_cout_repete_est_ambigu(self):
        champ = "- **Coût autorisé :** "
        for premier, second in (("aucun", "20 €"), ("20 €", "aucun")):
            with self.subTest(premier=premier):
                texte = handoff_rempli().replace(champ + "aucun appel facturé, aucune clé d'API *(règle permanente)*",
                                                 champ + premier + "\n" + champ + second)
                self.assertTrue(any("Coût autorisé" in p for p in problemes(texte)))

    def test_accolades_du_modele(self):
        texte = handoff_rempli().replace("- **Auditeur :** Sol", "- **Auditeur :** {{AUDITEUR}}")
        self.assertTrue(any("« Auditeur »" in p for p in problemes(texte)))


class Criteres(unittest.TestCase):
    LIGNE = "| C1 | Les tests passent | `python -B Dev/tests.py` | `OK`, code 0 |"

    def test_resultat_attendu_vide(self):
        texte = handoff_rempli().replace(self.LIGNE, "| C1 | Les tests passent | `python -B Dev/tests.py` |  |")
        self.assertTrue(any("C1, le résultat attendu manque" in p for p in problemes(texte)))

    def test_doublon(self):
        texte = handoff_rempli().replace(self.LIGNE, self.LIGNE + "\n" + self.LIGNE)
        self.assertTrue(any("deux fois" in p for p in problemes(texte)))

    def test_aucun_critere(self):
        texte = handoff_rempli().replace(self.LIGNE + "\n", "")
        self.assertTrue(any("aucun critère" in p for p in problemes(texte)))

    def test_critere_hors_section_5_ignore(self):
        texte = handoff_rempli().replace("## 6. Revue croisée à prévoir", "## 6. Revue croisée à prévoir\n| C9 | x | <à remplir> | |")
        self.assertEqual(problemes(texte), [])


class RetoursDeLaRevueCroisee(unittest.TestCase):
    LIGNE = "| C1 | Les tests passent | `python -B Dev/tests.py` | `OK`, code 0 |"

    def remplacer(self, avant, apres):
        base = handoff_rempli()
        self.assertIn(avant, base)
        return problemes(base.replace(avant, apres))

    def test_barre_echappee_et_redirection_acceptees(self):
        self.assertEqual(self.remplacer(self.LIGNE, "| C1 | Deux motifs | `grep -c 'a\\|b' x` | `2` |"), [])
        self.assertEqual(self.remplacer(self.LIGNE, "| C1 | Sortie | `python x.py < in.txt > out.txt` | `out.txt` égal à `attendu.txt` |"), [])

    def test_auditeur_exectuant_sous_d_autres_formes(self):
        for auditeur in ("`Opus`", "Opus, dans une autre session", "Opus — auditeur", "**opus**"):
            with self.subTest(auditeur=auditeur):
                trouves = self.remplacer("- **Auditeur :** Sol", f"- **Auditeur :** {auditeur}")
                self.assertTrue(any("indépendance" in p for p in trouves))

    def test_choix_du_gabarit_non_fait(self):
        trouves = self.remplacer("- **Régime maximal :** C *(", "- **Régime maximal :** L | C *(")
        self.assertTrue(any("Régime maximal" in p for p in trouves))

    def test_nom_compare_en_entier(self):
        self.assertEqual(self.remplacer("- **Auditeur :** Sol", "- **Auditeur :** Opus Nord"), [])

    def test_cout_deguise_refuse_neant_accepte(self):
        avant = "- **Coût autorisé :** aucun appel facturé, aucune clé d'API *(règle permanente)*"
        self.assertTrue(any("090-Decisions/" in p for p in self.remplacer(avant, "- **Coût autorisé :** aucune limite, 50 € d'API")))
        self.assertEqual(self.remplacer(avant, "- **Coût autorisé :** néant"), [])

    def test_regime_sous_d_autres_formes(self):
        for regime in ("« C »", "C, jamais D", "c", "**C**", "L (lecture)"):
            with self.subTest(regime=regime):
                self.assertEqual(self.remplacer("- **Régime maximal :** C *(", f"- **Régime maximal :** {regime} *("), [])

    def test_sous_liste_et_deux_points_hors_du_gras(self):
        self.assertEqual(self.remplacer("- **À modifier :** Dev/veille.py", "- **À modifier :**\n  - Dev/veille.py"), [])
        self.assertEqual(self.remplacer("- **Auditeur :** Sol", "- **Auditeur** : Sol"), [])

    def test_tiret_seul_est_vide(self):
        trouves = self.remplacer(self.LIGNE, "| C1 | Les tests passent | `python -B Dev/tests.py` | — |")
        self.assertTrue(any("résultat attendu manque" in p for p in trouves))


class LigneDeCommande(unittest.TestCase):
    def lancer(self, *args):
        env = dict(os.environ, PYTHONIOENCODING="utf-8")
        return subprocess.run([sys.executable, "-B", str(SCRIPT), *args], capture_output=True,
                              text=True, encoding="utf-8", env=env, timeout=60)

    def test_decision_de_cout_du_projet(self):
        with tempfile.TemporaryDirectory() as d:
            equipe = Path(d) / "100-equipe"
            handoff = equipe / "030-Handoffs" / "lot.md"
            decision = equipe / "090-Decisions" / "api.md"
            handoff.parent.mkdir(parents=True)
            decision.parent.mkdir()
            texte = handoff_rempli().replace("aucun appel facturé, aucune clé d'API *(règle permanente)*",
                                             "20 € selon `090-Decisions/api.md`")
            handoff.write_text(texte, encoding="utf-8")
            self.assertEqual(self.lancer(str(handoff)).returncode, 1)
            lignes = ["- **Service :** API Atlas", "- **Usage :** traduction du lot", "- **Plafond :** 20 €"]
            for i, champ in enumerate(("service", "usage", "plafond")):
                etiquette = lignes[i].partition(":**")[0] + ":**"
                cas = ["", etiquette, etiquette + " <à remplir>",
                       etiquette + " <!-- exemple : 20 € -->", "<!--\n" + lignes[i] + "\n-->"]
                if champ == "plafond":
                    cas.append(etiquette + " illimité")
                for remplacement in cas:
                    with self.subTest(champ=champ, remplacement=remplacement):
                        decision.write_text("\n".join(lignes[:i] + [remplacement] + lignes[i + 1:]), encoding="utf-8")
                        resultat = self.lancer(str(handoff))
                        self.assertEqual(resultat.returncode, 1)
                        self.assertIn(champ, resultat.stdout)
            decision.write_text("\n".join(lignes), encoding="utf-8")
            resultat = self.lancer(str(handoff))
            self.assertEqual(resultat.returncode, 0, resultat.stdout)

    def test_codes_de_retour_et_aucune_ecriture(self):
        with tempfile.TemporaryDirectory() as d:
            chemin = Path(d) / "20261125-handoff-essai.md"
            chemin.write_bytes(b"\xef\xbb\xbf" + handoff_rempli().encode("utf-8"))
            avant = sorted(os.listdir(d))
            r = self.lancer(str(chemin))
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            self.assertIn("prêt au dispatch", r.stdout)
            self.assertEqual(sorted(os.listdir(d)), avant)
        r = self.lancer(str(GABARIT))
        self.assertEqual(r.returncode, 1)
        self.assertIn("non prêt", r.stdout)
        self.assertEqual(self.lancer().returncode, 2)
        self.assertEqual(self.lancer(str(RACINE / "absent.md")).returncode, 2)


class TextesQuiYRenvoient(unittest.TestCase):
    def lire(self, *parties):
        return (MODELE.joinpath(*parties)).read_text(encoding="utf-8")

    def test_dispatch_cite_le_script(self):
        skill = self.lire(".agents", "skills", "dispatch", "SKILL.md")
        self.assertIn("python .agents/skills/dispatch/scripts/verifier_handoff.py", skill)

    def test_gabarit_cite_le_script_et_le_compte_rendu(self):
        gabarit = self.lire("100-equipe", "030-Handoffs", "_GABARIT-handoff.md")
        self.assertIn("verifier_handoff.py", gabarit)
        self.assertIn("compte rendu", gabarit)

    def test_compte_rendu_cinq_champs(self):
        repondre = self.lire(".agents", "skills", "repondre-a-une-tache", "SKILL.md")
        revue = self.lire(".agents", "skills", "revue-croisee", "SKILL.md")
        for champ in ("Conclusion", "Preuves", "Actions effectuées", "Confiance", "Réserves"):
            with self.subTest(champ=champ):
                self.assertIn(f"**{champ}**", repondre)
        self.assertIn("compte rendu", revue)

    def test_charte_grille_des_roles(self):
        charte = self.lire("100-equipe", "000-CHARTE-EQUIPE.md")
        self.assertRegex(charte, r"\n### 3\.2 Ajouter un agent, ou en retirer un\n")
        section = charte.split("### 3.2 ", 1)[1].split("\n## ", 1)[0]
        for role in ("Orchestrateur", "Superviseur-planificateur", "Développeur", "Agent ponctuel", "Auditeur", "Consultant"):
            with self.subTest(role=role):
                self.assertRegex(section, rf"\n\| {re.escape(role)}")


class ScriptsCitesParLesSkills(unittest.TestCase):
    def test_chaque_script_cite_existe(self):
        cites = set()
        for skill in sorted((MODELE / ".agents" / "skills").glob("*/SKILL.md")):
            for chemin in re.findall(r"\.agents/skills/[a-z-]+/scripts/[A-Za-z0-9_.-]+\.py", skill.read_text(encoding="utf-8")):
                cites.add(chemin)
        self.assertIn(".agents/skills/dispatch/scripts/verifier_handoff.py", cites)
        for chemin in sorted(cites):
            with self.subTest(script=chemin):
                self.assertTrue((MODELE / chemin).is_file())


if __name__ == "__main__":
    unittest.main(verbosity=1)
