"""Taille et ordre d'AGENTS.md : le fichier doit être lu en entier par tous les IDE.

Codex ne lit que les 32 Kio d'AGENTS.md (DEFAULT_PROJECT_DOC_MAX_BYTES de codex-rs) : au-delà, la fin
du fichier est coupée sans avertissement. Le modèle garde donc AGENTS.md sous 30 Ko (30 000 octets),
avec une marge, et place les interdictions absolues en tête, pour qu'elles soient lues quoi qu'il
arrive. Le détail de certaines règles est tenu ailleurs, sous le titre « règle d'AGENTS.md » (§ 2) :
ce test vérifie aussi que chaque renvoi mène à un passage qui existe. Bibliothèque standard seule.

  python -B outils/tests_agents_md.py
"""
import re
import sys
import unittest
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
MODELE = RACINE / "AgoraMesh-MD"
AGENTS = MODELE / "AGENTS.md"
LIMITE = 30_000  # octets ; Codex en lit 32 768
AVIS = 500  # octets de marge sous lesquels le test prévient, sans échouer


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
        if LIMITE - taille < AVIS:
            print(f"avis : AGENTS.md est à {LIMITE - taille} octets du plafond de {LIMITE} ; les champs {{{{...}}}} "
                  "remplis à la création d'un projet l'allongent encore (la veille le signale dans le projet).",
                  file=sys.stderr)

    def test_readme_et_page_suivent_le_meme_plan(self):
        """Le README et AgoraMesh-MD.html présentent le modèle en parties numérotées portant le même nom."""
        readme = re.findall(r"^## (\d)\. ([^:\n]+?)(?: :|$)", texte(RACINE / "README.md"), flags=re.M)
        page = re.findall(r"<span>(\d) · ([^<]+)</span>", texte(RACINE / "AgoraMesh-MD.html"))
        self.assertTrue(readme, "README.md : aucune partie « ## N. Titre : » trouvée")
        self.assertEqual(readme, page, "README.md et AgoraMesh-MD.html n'ont pas les mêmes parties numérotées")

    def test_interdictions_absolues_en_tete(self):
        titres = re.findall(r"^## (.+)$", texte(AGENTS), flags=re.M)
        self.assertTrue(titres, "aucun titre de section dans AGENTS.md")
        self.assertEqual(titres[0], "12. Interdictions absolues")

    def test_aucun_numero_de_section_en_double(self):
        # Un renvoi titré du même numéro qu'une section se lirait comme une section distincte.
        titres = re.findall(r"^##+ (\d+(?: bis)?)\.", texte(AGENTS), flags=re.M)
        self.assertEqual(sorted({n for n in titres if titres.count(n) > 1}), [])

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

    # Un renvoi mal numéroté lu en pleine action est pire qu'aucun renvoi (repris d'anthropics/oncall-kit,
    # qui cite ses règles par numéro et par nom) : chaque « § n » cité doit mener à une section qui existe.
    def _fichiers_cites(self):
        for base in (MODELE, RACINE / "plugins", RACINE / "outils", RACINE / "README.md"):
            chemins = [base] if base.is_file() else base.rglob("*")
            for chemin in chemins:
                if chemin.is_file() and chemin.suffix in (".md", ".py", ".json") and "__pycache__" not in chemin.parts:
                    yield chemin

    def test_renvois_numerotes_vers_agents_md(self):
        titres = set(re.findall(r"^##+ (\d+(?: bis)?)\.", texte(AGENTS), flags=re.M))
        for chemin in self._fichiers_cites():
            corps = texte(chemin)
            cites = set(re.findall(r"AGENTS\.md`? § (\d+(?: bis)?)(?![\d.]\d)", corps))
            if chemin == AGENTS:  # dans AGENTS.md, un « § n » nu renvoie à AGENTS.md, sauf après « charte »
                cites |= {m.group(1) for m in re.finditer(r"(?<!charte )§ (\d+(?: bis)?)(?![\d.]\d)", corps)}
            for n in sorted(cites - titres):
                with self.subTest(fichier=str(chemin.relative_to(RACINE)), section=n):
                    self.fail(f"renvoi à AGENTS.md § {n}, section absente")

    def test_renvois_numerotes_vers_la_charte(self):
        charte = texte(MODELE / "100-equipe" / "000-CHARTE-EQUIPE.md")
        titres = set(re.findall(r"^##+ (\d+(?:\.\d+)?)\.? ", charte, flags=re.M))
        for chemin in self._fichiers_cites():
            for n in sorted(set(re.findall(r"charte`? § (\d+(?:\.\d+)?)", texte(chemin))) - titres):
                with self.subTest(fichier=str(chemin.relative_to(RACINE)), section=n):
                    self.fail(f"renvoi à la charte § {n}, section absente")

    def test_renvois_vers_les_lignes_d_approbations(self):
        lignes = set(re.findall(r"^\| (A\d+) \|", texte(MODELE / "APPROBATIONS.md"), flags=re.M))
        for chemin in self._fichiers_cites():
            for n in sorted(set(re.findall(r"APPROBATIONS\.md`?,? (A\d+)\b", texte(chemin))) - lignes):
                with self.subTest(fichier=str(chemin.relative_to(RACINE)), ligne=n):
                    self.fail(f"renvoi à la ligne {n} d'APPROBATIONS.md, ligne absente")

    def test_en_tetes_des_fichiers_communs(self):
        for chemin in (MODELE / "Log_Works.md", MODELE / "100-equipe" / "005-A-TRANCHER-CHEF-DE-PROJET.md"):
            with self.subTest(fichier=chemin.name):
                self.assertIn("règle d'AGENTS.md § ", texte(chemin))


class RaisonsDesInterdictions(unittest.TestCase):
    """Chaque interdiction absolue a sa raison dans la charte § 9.5 (repris d'anthropics/claude-constitution :
    une règle expliquée s'applique mieux hors des cas prévus)."""

    def test_une_raison_par_interdiction(self):
        # le § 12, en tête, jusqu'à l'encadré du déclencheur de veille (les lignes « Créé », « Équipe »… suivent)
        tete = texte(AGENTS).split("\n## ", 2)[1].split("\n> ", 1)[0]
        interdictions = re.findall(r"^- (.+)$", tete, flags=re.M)
        charte = texte(MODELE / "100-equipe" / "000-CHARTE-EQUIPE.md")
        section = charte.split("\n### 9.5 ", 1)
        self.assertEqual(len(section), 2, "charte § 9.5 absente")
        section = section[1].split("\n### ", 1)[0].split("\n## ", 1)[0]
        lignes = [l for l in re.findall(r"^\| (.+?) \| .+ \|$", section, flags=re.M)
                  if l not in ("Interdiction",) and not l.startswith("---")]
        self.assertEqual(
            len(lignes), len(interdictions),
            f"{len(interdictions)} interdictions au § 12, {len(lignes)} raisons dans la charte § 9.5 : "
            "ajouter ou retirer la ligne correspondante, dans le même ordre.")
        # Même ordre : le premier mot de chaque ligne (verbe, ou rôle) se retrouve dans l'interdiction de même
        # rang. Contrôle grossier : deux interdictions qui commencent par le même mot peuvent s'échanger.
        for rang, (ligne, interdiction) in enumerate(zip(lignes, interdictions), 1):
            mot = re.match(r"[\w-]+", ligne).group(0).lower()
            with self.subTest(rang=rang, raison=ligne):
                self.assertIn(mot, interdiction.lower(),
                              f"la raison n° {rang} ne suit pas l'interdiction de même rang : {interdiction}")

    def test_decisions_avec_motif(self):
        # Chaque décision dit pourquoi (repris d'anthropics/claude-constitution : expliquer la règle).
        dossier = MODELE / "100-equipe" / "090-Decisions"
        self.assertRegex(texte(dossier / "_GABARIT-decision.md"), r"(?m)^- \*\*Motif :\*\* ")
        for chemin in sorted(dossier.glob("*-decision-*.md")):
            with self.subTest(decision=chemin.name):
                motif = re.search(r"(?m)^- \*\*Motif :\*\* *(.*)$", texte(chemin))
                self.assertIsNotNone(motif, "ligne « - **Motif :** » absente")
                valeur = motif.group(1).strip()
                self.assertTrue(valeur and not valeur.startswith(("<", "*(")),
                                "motif vide ou laissé au gabarit (écrire « non donné » à défaut)")

    def test_renvoi_depuis_le_paragraphe_12(self):
        tete = texte(AGENTS).split("\n## ", 2)[1]
        self.assertIn("charte § 9.5", tete)


class RevueEtApprobations(unittest.TestCase):
    """REVIEW.md, APPROBATIONS.md, interdiction des services payants et clé « orchestrateur »."""

    def test_interdiction_service_payant(self):
        tete = texte(AGENTS).split("\n## ", 2)[1]  # le § 12, en tête
        self.assertRegex(tete, r"service payant \(abonnement, API ou jetons facturés\) sans validation explicite du chef de projet")

    def test_review_md_trois_classes(self):
        review = texte(MODELE / "REVIEW.md")
        for classe in ("**Important**", "**Mineur**", "**Préexistant**"):
            with self.subTest(classe=classe):
                self.assertIn(classe, review)
        self.assertIn("préexistant", texte(MODELE / "100-equipe" / "040-Revues" / "_GABARIT-revue.md"))

    def test_approbations_verifiables(self):
        lignes = [l for l in texte(MODELE / "APPROBATIONS.md").splitlines() if re.match(r"^\| A\d+ \|", l)]
        self.assertTrue(lignes, "aucune ligne A<n> dans la table d'APPROBATIONS.md")
        numeros = [l.split("|")[1].strip() for l in lignes]
        self.assertEqual(numeros, [f"A{i}" for i in range(1, len(numeros) + 1)], "numéros A<n> à la suite")
        for ligne in lignes:
            cellules = [c.strip() for c in ligne.strip("|").split("|")]
            with self.subTest(ligne=cellules[0]):
                self.assertEqual(len(cellules), 4)
                self.assertTrue(all(cellules), "chaque ligne nomme le changement, les approbations et la preuve")
        self.assertIn("Service payant", lignes[0])
        agents = texte(AGENTS)
        self.assertIn("`REVIEW.md`", agents)
        self.assertIn("`APPROBATIONS.md`", agents)

    def test_cle_orchestrateur_coherente(self):
        import json
        table = json.loads(texte(MODELE / "100-equipe" / "outil-veille-inbox" / "agents-ide.json"))
        self.assertEqual(table.get("orchestrateur"), table.get("claude"),
                         "composition par défaut : l'IDE claude porte l'orchestrateur")
        self.assertEqual(table.get("orchestrateur"), "{{ORCHESTRATEUR}}")
        self.assertIn(table["orchestrateur"], table.get("equipe", []))


class ChargementParClaudeCode(unittest.TestCase):
    """Claude Code ne charge AGENTS.md de lui-même que si le projet n'a pas de CLAUDE.md : le CLAUDE.md du
    modèle l'importe (@AGENTS.md) et ne porte aucune règle. Réglages du poste ignorés ; régime D demandé."""

    def test_claude_md_importe_agents_md(self):
        claude = MODELE / "CLAUDE.md"
        self.assertTrue(claude.is_file(), "CLAUDE.md manque : un /init en créerait un sans AGENTS.md")
        lignes = [l.strip() for l in texte(claude).splitlines()]
        self.assertIn("@AGENTS.md", lignes, "CLAUDE.md doit importer AGENTS.md sur une ligne à lui")
        self.assertLess(claude.stat().st_size, 1_000, "CLAUDE.md ne porte aucune règle : AGENTS.md seul fait foi (§ 2)")

    def test_fichiers_du_poste_ignores(self):
        import subprocess
        for chemin in (".claude/settings.local.json", "CLAUDE.local.md"):
            with self.subTest(fichier=chemin):
                r = subprocess.run(["git", "check-ignore", "-q", f"AgoraMesh-MD/{chemin}"], cwd=RACINE)
                if r.returncode == 128:
                    self.skipTest("pas de dépôt git")
                self.assertEqual(r.returncode, 0, f"{chemin} serait commité")

    def test_regime_d_demande_accord(self):
        import json
        regles = json.loads(texte(MODELE / ".claude" / "settings.json")).get("permissions", {}).get("ask", [])
        for commande in ("rm -r", "rm -rf", "rm -rfv", "git reset --hard", "git clean", "git checkout .",
                        "git checkout -- .", "git restore .", "git push --force"):
            with self.subTest(commande=commande):
                self.assertIn(f"Bash({commande}:*)", regles)
        for joker in ("git push -f*", "git push * +*", "git -C * reset --hard*"):
            with self.subTest(joker=joker):
                self.assertIn(f"Bash({joker})", regles)
        # Même filet pour l'outil PowerShell (Windows) : suppression récursive ou forcée, disque, git destructeur.
        for joker in ("Remove-Item -Recurse*", "Remove-Item * -Recurse*", "Remove-Item -Force*", "rm -r*", "rmdir /s*",
                      "Format-Volume*", "Clear-Disk*", "git reset --hard*", "git clean*", "git push --force*", "git push -f*"):
            with self.subTest(powershell=joker):
                self.assertIn(f"PowerShell({joker})", regles)
        self.assertTrue(all(isinstance(r, str) and r.startswith(("Bash(", "PowerShell(")) and r.endswith(")") for r in regles))


class LexiqueDuProjet(unittest.TestCase):
    """Lexique du projet (repris du plugin productivity d'anthropics/knowledge-work-plugins) : un seul
    fichier, trois tableaux, lu à l'accueil, sans rang de règle ni fiche de personne (charte § 4.14)."""

    LEXIQUE = MODELE / "100-equipe" / "000-Cadrage" / "LEXIQUE.md"
    TABLEAUX = (("## 1. Termes et sigles", ["Terme", "Sens dans ce projet", "Proposé par", "Validé"]),
                ("## 2. Noms courts et surnoms", ["Nom court", "Désigne", "Rôle dans le projet", "Proposé par", "Validé"]),
                ("## 3. Noms de code", ["Nom de code", "Ce qu'il désigne", "Dossier ou fichier", "Proposé par", "Validé"]))

    @staticmethod
    def section(texte_complet: str, titre: str) -> str:
        morceaux = texte_complet.split(titre, 1)
        return morceaux[1].split("\n## ", 1)[0].split("\n### ", 1)[0] if len(morceaux) == 2 else ""

    def test_trois_tableaux_aux_colonnes_attendues(self):
        lexique = texte(self.LEXIQUE)
        for titre, colonnes in self.TABLEAUX:
            with self.subTest(tableau=titre):
                section = self.section(lexique, titre)
                self.assertTrue(section, f"section absente : {titre}")
                lignes = [l for l in section.splitlines() if l.startswith("|")]
                self.assertTrue(lignes, f"aucun tableau sous {titre}")
                entete = [c.strip() for c in lignes[0].strip("|").split("|")]
                self.assertEqual(entete, colonnes)
                for ligne in lignes:
                    self.assertEqual(ligne.count("|"), len(colonnes) + 1, ligne)

    def test_rien_de_personnel(self):
        lexique = texte(self.LEXIQUE).lower()
        for mot in ("courriel", "e-mail", "téléphone", "coordonnées |", "| coordonn", "adresse"):
            with self.subTest(mot=mot):
                lignes = [l for l in lexique.splitlines() if l.startswith("|") and mot in l]
                self.assertFalse(lignes, f"colonne ou ligne personnelle dans le lexique : {lignes}")
        self.assertIn("charte § 4.7", texte(self.LEXIQUE))

    def test_rang_du_lexique(self):
        lexique = texte(self.LEXIQUE)
        for phrase in ("(charte § 2, rang 4)", "n'autorise rien", "charte § 4.14", "ne pas le deviner", "son rôle seul"):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, lexique)
        self.assertFalse(self.LEXIQUE.name.startswith("_GABARIT-"))

    def test_champs_connus_du_lisez_moi(self):
        lisez = texte(MODELE / "LISEZ-MOI.md")
        for champ in sorted(set(re.findall(r"\{\{[A-Z_]+\}\}", texte(self.LEXIQUE)))):
            with self.subTest(champ=champ):
                self.assertIn(f"`{champ}`", lisez, "champ absent du tableau des champs du LISEZ-MOI")

    def test_regle_dans_la_charte(self):
        section = self.section(texte(MODELE / "100-equipe" / "000-CHARTE-EQUIPE.md"), "\n### 4.14 Lexique du projet")
        self.assertTrue(section, "charte § 4.14 absente")
        for regle in ("Décoder avant d'agir", "ne se devine pas", "régime L", "Proposer, pas inscrire",
                      "superviseur-planificateur l'inscrit une fois le sens validé par le chef de projet",
                      "ne vaut pas pour le lexique", "jamais effacée", "Un mot, pas une règle", "rang 4",
                      "n'autorise rien", "est sans effet", "`INCID`", "Rien de personnel", "son rôle seul", "§ 4.7",
                      "`100-equipe/000-Cadrage/LEXIQUE.md`"):
            with self.subTest(regle=regle):
                self.assertIn(regle, section)

    def test_lu_a_l_accueil(self):
        accueil = texte(MODELE / "100-equipe" / "050-Consignes" / "_GABARIT-consigne-001-accueil-agents.md")
        self.assertIn("`100-equipe/000-Cadrage/LEXIQUE.md`", accueil)
        self.assertIn("`100-equipe/000-Cadrage/LEXIQUE.md`", texte(MODELE / "LISEZ-MOI.md"))


class RevueSansAncrage(unittest.TestCase):
    """Repris d'anthropics/defending-code-reference-harness (skills triage, patch, dnr-hunt) : l'auditeur lit
    le code avant le compte rendu, un avis de sous-agent part d'un contexte neuf, vérifier n'est pas classer,
    un nombre cité vient d'une commande."""

    def test_review_md(self):
        review = texte(MODELE / "REVIEW.md")
        self.assertNotIn("Lisez-les d'abord", review)
        un, deux = review.split("\n## 2.", 1)[0], review.split("\n## 2.", 1)[1].split("\n## 3.", 1)[0]
        for phrase in ("**Le code avant le compte rendu**", "avant d'ouvrir le bilan", "hérite de ses erreurs de lecture",
                       "reste à prouver", "Lisez-les ensuite", "**Un avis de sous-agent part d'un contexte neuf.**",
                       "jamais une copie de votre session", "Pas votre hypothèse ni le rapport de l'exécutant",
                       "vous le rejouez vous-même"):
            with self.subTest(section=1, phrase=phrase):
                self.assertIn(phrase, un)
        for phrase in ("**Vérifier et classer sont deux jugements**", "pas qu'il est grave",
                       "pas de la certitude de l'auditeur", "ne joue que dans un sens", "toutes les conditions qu'il suppose"):
            with self.subTest(section=2, phrase=phrase):
                self.assertIn(phrase, deux)

    def test_ordre_de_lecture_du_skill_et_du_journal(self):
        skill = texte(MODELE / ".agents" / "skills" / "revue-croisee" / "SKILL.md")
        etape2 = skill.split("\n2. ", 1)[1].split("\n3. ", 1)[0]
        self.assertLess(etape2.index("puis le diff"), etape2.index("**avant** le bilan"))
        self.assertNotIn("journal", etape2.split("puis le diff", 1)[0], "le journal se lit après le diff")
        self.assertIn("hériter de ses erreurs de lecture", etape2)
        etape1 = skill.split("\n2. ", 1)[0]
        self.assertIn("jamais en copie de votre session", etape1)
        self.assertIn("pas votre conclusion", etape1)
        journal = texte(MODELE / "100-equipe" / "030-Handoffs" / "_GABARIT-journal-de-chantier.md")
        self.assertNotIn("avant de relire le code", journal)
        bilan = journal.split("## 4. Bilan", 1)[1].split("\n- ", 1)[0]
        self.assertNotRegex(bilan, r"en premier|d'abord|avant le diff")
        self.assertIn("après s'être fait sa propre lecture du diff", journal)
        self.assertIn("qui la plafonne sans jamais l'élever",
                      texte(MODELE / "100-equipe" / "040-Revues" / "_GABARIT-revue.md"))

    def test_charte(self):
        charte = texte(MODELE / "100-equipe" / "000-CHARTE-EQUIPE.md")
        fait = charte.split("### 4.1 Fait vérifié", 1)[1].split("\n### ", 1)[0]
        for phrase in ("la sortie d'une commande lancée dans la session, citée avec elle",
                       "dans un journal ou une entrée, il peut aussi être repris",
                       "déjà notée `[vérifié]` au journal de chantier", "Dans une revue, l'auditeur rejoue",
                       "y reste `[supposé]`", "ne s'estime jamais de mémoire", "dite comme telle"):
            with self.subTest(paragraphe="4.1", phrase=phrase):
                self.assertIn(phrase, fait)
        audit = charte.split("### 4.9 Auto-audit", 1)[1].split("\n### ", 1)[0]
        for phrase in ("Il ne valide jamais.", "part d'un contexte neuf", "pas d'une copie de la session",
                       "plutôt que la conclusion à confirmer"):
            with self.subTest(paragraphe="4.9", phrase=phrase):
                self.assertIn(phrase, audit)


class ReprisesClaudeShip(unittest.TestCase):
    """Idées reprises de Claude Ship (service payant non utilisé) : profondeur de revue sans niveau rapide,
    règle du commit de base, corrections annulables."""

    def test_profondeur_de_revue(self):
        un = texte(MODELE / "REVIEW.md").split("\n## 2.", 1)[0]
        for phrase in ("**Profondeur de revue : standard ou approfondie, jamais rapide**", "Il n'y a pas de niveau rapide",
                       "Dans le doute, approfondie", "**La règle qui juge est celle du commit de base**"):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, un)
        lignes = set(re.findall(r"^\| (A\d+) \|", texte(MODELE / "APPROBATIONS.md"), flags=re.M))
        for n in ("A1", "A4", "A5", "A6", "A8"):
            with self.subTest(ligne=n):
                self.assertIn(n, lignes)
                self.assertIn(n, un)
        self.assertIn("- **Profondeur de revue :** <standard | approfondie",
                      texte(MODELE / "100-equipe" / "030-Handoffs" / "_GABARIT-handoff.md"))

    def test_commit_de_base(self):
        self.assertIn("**La politique qui s'applique est celle du commit de base.**", texte(MODELE / "APPROBATIONS.md"))

    def test_corrections_annulables(self):
        quatre = texte(MODELE / "REVIEW.md").split("\n## 4.", 1)[1]
        self.assertIn("**pour chaque constat corrigé**", quatre)
        self.assertIn("comment l'annuler", quatre)
        self.assertIn("comment l'annuler", texte(MODELE / "100-equipe" / "040-Revues" / "_GABARIT-revue.md"))
        self.assertIn("comment l'annuler", texte(MODELE / ".agents" / "skills" / "revue-croisee" / "SKILL.md"))
        self.assertIn("candidat-relu.tgz", quatre)
        self.assertIn("ls-files -z --others", quatre)
        self.assertIn("--null -T -", quatre)
        self.assertIn("comment l'annuler", texte(MODELE / ".agents" / "skills" / "repondre-a-une-tache" / "SKILL.md"))


if __name__ == "__main__":
    unittest.main(verbosity=2)
