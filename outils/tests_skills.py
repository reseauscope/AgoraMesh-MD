"""Format des skills du modèle : en-têtes lus comme les lit un vrai lecteur YAML. Bibliothèque standard seule.

  python -B outils/tests_skills.py

Claude Code et Codex lisent l'en-tête d'un SKILL.md en YAML. Une valeur sans guillemets qui contient
« : » est refusée (la typographie française met une espace avant les deux-points : « Faire le point :
vérifier » casse l'en-tête), et « # » précédé d'une espace ouvre un commentaire qui coupe la valeur
sans erreur. Ce test n'admet donc qu'un sous-ensemble sûr de YAML : une ligne « clé: valeur » par champ,
valeur simple sans ces deux pièges, ou entre guillemets. Il vérifie aussi les règles de la spécification
Agent Skills (agentskills.io/specification) : nom, longueur de la description, clés permises, et les cas
de déclenchement de .agents/skills/cas-declenchement.json. Gabarit : 100-equipe/050-Consignes/_GABARIT-skill.md.
"""
import json
import re
import unittest
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
MODELE = RACINE / "AgoraMesh-MD"
SOURCES = MODELE / ".agents" / "skills"
RENVOIS = MODELE / ".claude" / "skills"
GABARIT = MODELE / "100-equipe" / "050-Consignes" / "_GABARIT-skill.md"
CAS = SOURCES / "cas-declenchement.json"

# Clés permises. Source (lue par Codex et Claude Code) : la spécification, sans « metadata » (une table
# sur plusieurs lignes, que ce sous-ensemble ne lit pas) ni « allowed-tools » (laissé au renvoi).
# Renvoi (lu par Claude Code seul) : ses extensions en plus.
CLES_SOURCE = {"name", "description", "license", "compatibility"}
CLES_RENVOI = {"name", "description", "argument-hint", "allowed-tools"}
NOM = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
LIGNE = re.compile(r"([a-z][a-z0-9-]*): (.*)")
# Caractères qui, en tête d'une valeur simple, changent son sens en YAML.
DEBUTS_RESERVES = set("-?:,[]{}#&*!|<>'\"%@`")
# Valeurs simples que YAML lit comme un booléen, un nul, un nombre, une date ou une heure, pas comme du texte.
NON_TEXTE = re.compile(
    r"(?i:true|false|yes|no|y|n|on|off|null|~)"
    r"|[-+]?(?:\.inf|\.nan|0x[0-9a-fA-F_]+|0o?[0-7_]+|0b[01_]+|[0-9][0-9_]*(?::[0-5]?[0-9])*(?:\.[0-9_]*)?(?:[eE][-+]?[0-9]+)?|\.[0-9_]+)"
    r"|[0-9]{4}-[0-9]{1,2}-[0-9]{1,2}(?:[Tt ].*)?")
CONTROLE = re.compile("[\x00-\x08\x0b-\x1f\x7f\x85\u2028\u2029]")


class EnteteInvalide(ValueError):
    pass


def lire_valeur(brut: str) -> str:
    """Valeur d'un champ, ou EnteteInvalide si un lecteur YAML la lirait autrement que le texte écrit."""
    if not brut:
        raise EnteteInvalide("valeur vide")
    if CONTROLE.search(brut):
        raise EnteteInvalide("caractère de contrôle dans la valeur")
    if brut != brut.strip():
        raise EnteteInvalide("espace en tête ou en fin de valeur")
    if brut[0] == '"':
        if "\\" in brut:
            raise EnteteInvalide("pas d'échappement entre guillemets doubles : écrire le caractère lui-même")
        try:
            valeur = json.loads(brut)
        except ValueError:
            raise EnteteInvalide("guillemets doubles mal fermés")
        if not isinstance(valeur, str):
            raise EnteteInvalide("guillemets doubles mal fermés")
        return valeur
    if brut[0] == "'":
        interieur = brut[1:-1]
        if len(brut) < 2 or brut[-1] != "'" or re.search(r"(?<!')'(?!')", interieur.replace("''", "")):
            raise EnteteInvalide("guillemets simples mal fermés")
        return interieur.replace("''", "'")
    if brut[0] in DEBUTS_RESERVES:
        raise EnteteInvalide(f"une valeur sans guillemets ne peut pas commencer par « {brut[0]} »")
    if re.search(r":[ \t]", brut) or brut.endswith(":"):
        raise EnteteInvalide("« : » dans une valeur sans guillemets : reformuler ou mettre la valeur entre guillemets")
    if re.search(r"\s#", brut):
        raise EnteteInvalide("« # » après une espace ouvre un commentaire YAML et coupe la valeur")
    if NON_TEXTE.fullmatch(brut):
        raise EnteteInvalide("YAML lit cette valeur comme un booléen, un nombre ou une date : la mettre entre guillemets")
    return brut


def lire_entete(texte: str) -> dict:
    """En-tête d'un SKILL.md, dans le sous-ensemble sûr de YAML décrit en tête de fichier."""
    if "\r" in texte:
        raise EnteteInvalide("fins de ligne Windows")
    m = re.match(r"---\n(.*?)\n---\n", texte, re.S)
    if not m:
        raise EnteteInvalide("pas d'en-tête délimité par ---")
    champs = {}
    for n, ligne in enumerate(m.group(1).split("\n"), start=2):
        lu = LIGNE.fullmatch(ligne)
        if not lu:
            raise EnteteInvalide(f"ligne {n} : attendu « clé: valeur » sur une seule ligne, sans retrait : {ligne!r}")
        cle, brut = lu.groups()
        if cle in champs:
            raise EnteteInvalide(f"ligne {n} : clé « {cle} » en double")
        try:
            champs[cle] = lire_valeur(brut)
        except EnteteInvalide as e:
            raise EnteteInvalide(f"ligne {n}, clé « {cle} » : {e}")
    return champs


def verifier(champs: dict, permises: set, dossier=None) -> list:
    """Écarts aux règles de la spécification Agent Skills."""
    ecarts = [f"clé non permise ici : {c}" for c in sorted(set(champs) - permises)]
    nom = champs.get("name", "")
    if not NOM.fullmatch(nom) or len(nom) > 64:
        ecarts.append(f"name invalide : {nom!r} (64 caractères au plus, a-z, 0-9, tirets simples)")
    if dossier is not None and nom != dossier:
        ecarts.append(f"name {nom!r} différent du dossier {dossier!r}")
    description = champs.get("description", "")
    if not 1 <= len(description) <= 1024:
        ecarts.append(f"description de {len(description)} caractères (1 à 1 024)")
    if "<" in description or ">" in description:
        ecarts.append("chevrons dans la description")
    if len(champs.get("compatibility", "")) > 500:
        ecarts.append("compatibility de plus de 500 caractères")
    return ecarts


def noms():
    return sorted(p.name for p in SOURCES.iterdir() if p.is_dir())


class LecteurSur(unittest.TestCase):
    """Le lecteur refuse ce qu'un vrai lecteur YAML lirait autrement que le texte écrit."""

    def entete(self, *lignes):
        return "---\n" + "\n".join(lignes) + "\n---\n\nCorps\n"

    def test_deux_points_a_la_francaise_refuse(self):
        with self.assertRaisesRegex(EnteteInvalide, "« : »"):
            lire_entete(self.entete("name: a", "description: Faire le point : vérifier"))

    def test_deux_points_colles_refuse(self):
        with self.assertRaisesRegex(EnteteInvalide, "« : »"):
            lire_entete(self.entete("name: a", "description: Règles: AGENTS.md"))

    def test_deux_points_tabulation_refuse(self):
        with self.assertRaisesRegex(EnteteInvalide, "« : »"):
            lire_entete(self.entete("name: a", "description: Confier un lot:\tde travail"))

    def test_valeur_non_texte_refusee(self):
        for valeur in ("true", "No", "on", "null", "~", "123", "3.9", "0x1F", "2026-11-25", "12:30", "1_000"):
            with self.subTest(valeur=valeur):
                with self.assertRaisesRegex(EnteteInvalide, "booléen"):
                    lire_entete(self.entete("name: a", f"description: {valeur}"))
        with self.assertRaises(EnteteInvalide):
            lire_entete(self.entete("name: 123", "description: x"))
        self.assertEqual(lire_entete(self.entete("name: a", 'description: "true"'))["description"], "true")
        self.assertEqual(lire_entete(self.entete("name: a", "description: Python 3.9 ou plus"))["description"], "Python 3.9 ou plus")

    def test_caractere_de_controle_refuse(self):
        for c in ("\x00", "\x0b", "\x0c", "\x1b", "\x85", "\u2028"):
            with self.subTest(c=repr(c)):
                with self.assertRaisesRegex(EnteteInvalide, "contrôle"):
                    lire_entete(self.entete("name: a", f"description: a{c}b"))

    def test_diese_apres_espace_refuse(self):
        with self.assertRaisesRegex(EnteteInvalide, "commentaire"):
            lire_entete(self.entete("name: a", "description: voir #3 du plan"))

    def test_bloc_sur_plusieurs_lignes_refuse(self):
        with self.assertRaises(EnteteInvalide):
            lire_entete(self.entete("name: a", "description: >", "  Faire le point."))

    def test_debut_reserve_refuse(self):
        for valeur in ("- liste", "[a, b]", "*ancre", "'ouvert", '"ouvert', "@x"):
            with self.subTest(valeur=valeur):
                with self.assertRaises(EnteteInvalide):
                    lire_entete(self.entete("name: a", f"description: {valeur}"))

    def test_echappement_et_fusion_refuses(self):
        with self.assertRaisesRegex(EnteteInvalide, "échappement"):
            lire_entete(self.entete("name: a", 'description: "\\ud83d\\ude00"'))
        with self.assertRaises(EnteteInvalide):
            lire_entete(self.entete("name: a", "description: <<"))

    def test_cle_en_double_refusee(self):
        with self.assertRaisesRegex(EnteteInvalide, "double"):
            lire_entete(self.entete("name: a", "name: b", "description: x"))

    def test_fins_de_ligne_windows_refusees(self):
        with self.assertRaisesRegex(EnteteInvalide, "Windows"):
            lire_entete(self.entete("name: a", "description: x").replace("\n", "\r\n"))

    def test_guillemets_acceptes(self):
        champs = lire_entete(self.entete("name: a", 'description: "Faire le point : vérifier, voir #3"'))
        self.assertEqual(champs["description"], "Faire le point : vérifier, voir #3")
        champs = lire_entete(self.entete("name: a", "description: 'L''INBOX : relire'"))
        self.assertEqual(champs["description"], "L'INBOX : relire")

    def test_valeurs_simples_du_modele_acceptees(self):
        champs = lire_entete(self.entete(
            "name: suivi",
            "description: Faire un point (--dry-run) ; « PRÊT POUR LA REVUE », 100 Ko, l'INBOX, C#.",
            "allowed-tools: Read, Bash(git log:*)"))
        self.assertEqual(champs["allowed-tools"], "Read, Bash(git log:*)")

    def test_regles_de_la_specification(self):
        self.assertEqual(verifier({"name": "a-b", "description": "x"}, CLES_SOURCE, "a-b"), [])
        for nom in ("A-b", "-ab", "ab-", "a--b", "a_b", "é", "a" * 65, ""):
            with self.subTest(nom=nom):
                self.assertTrue(verifier({"name": nom, "description": "x"}, CLES_SOURCE))
        self.assertTrue(verifier({"name": "a", "description": "x"}, CLES_SOURCE, "b"))
        self.assertTrue(verifier({"name": "a", "description": "x" * 1025}, CLES_SOURCE))
        self.assertTrue(verifier({"name": "a", "description": "<x>"}, CLES_SOURCE))
        self.assertTrue(verifier({"name": "a", "description": "x", "metadata": "y"}, CLES_SOURCE))
        self.assertTrue(verifier({"name": "a", "description": "x", "compatibility": "y" * 501}, CLES_SOURCE))


class SkillsDuModele(unittest.TestCase):

    def test_sources(self):
        self.assertTrue(noms(), "aucun skill dans .agents/skills")
        for nom in noms():
            with self.subTest(skill=nom):
                champs = lire_entete((SOURCES / nom / "SKILL.md").read_text(encoding="utf-8"))
                self.assertEqual(verifier(champs, CLES_SOURCE, nom), [])
                self.assertIn("license", champs)

    def test_renvois(self):
        for nom in noms():
            with self.subTest(skill=nom):
                champs = lire_entete((RENVOIS / nom / "SKILL.md").read_text(encoding="utf-8"))
                self.assertEqual(verifier(champs, CLES_RENVOI, nom), [])

    def test_description_dit_quand_s_abstenir(self):
        for nom in noms():
            with self.subTest(skill=nom):
                description = lire_entete((SOURCES / nom / "SKILL.md").read_text(encoding="utf-8"))["description"]
                self.assertIn("À utiliser par", description)
                self.assertRegex(description, r"\b(Pas pour|pas pour|Ne réécrit|Ne retire|qu'en lecture)")

    def test_skill_qui_lance_un_script_le_declare(self):
        for nom in noms():
            with self.subTest(skill=nom):
                texte = (SOURCES / nom / "SKILL.md").read_text(encoding="utf-8")
                corps = texte.split("\n---\n", 1)[1]
                lance = re.search(r"python3? (?:-\S+ )*\S+\.py|[Rr]elancer la veille", corps)
                if lance:
                    self.assertIn("compatibility", lire_entete(texte), f"{nom} lance {lance.group(0)}")

    def test_corps_sous_500_lignes(self):
        for nom in noms():
            with self.subTest(skill=nom):
                self.assertLess(len((SOURCES / nom / "SKILL.md").read_text(encoding="utf-8").splitlines()), 500)


class GabaritEtCas(unittest.TestCase):

    def test_gabarit_conforme(self):
        texte = GABARIT.read_text(encoding="utf-8")
        blocs = re.findall(r"```yaml\n(---\n.*?\n---\n)```", texte, re.S)
        self.assertEqual(len(blocs), 2, "le gabarit doit montrer l'en-tête de la source et celui du renvoi")
        source = lire_entete(blocs[0])
        self.assertEqual(verifier(source, CLES_SOURCE, "nom-du-skill"), [])
        self.assertIn("Pas pour", source["description"])
        self.assertEqual(verifier(lire_entete(blocs[1]), CLES_RENVOI, "nom-du-skill"), [])
        # Le texte du renvoi est celui qu'exige tests_suivi_avancement.py.
        self.assertIn("Ce skill est tenu dans `.agents/skills/nom-du-skill/SKILL.md`, source unique partagée avec Codex.", texte)
        for nom in noms():
            renvoi = (RENVOIS / nom / "SKILL.md").read_text(encoding="utf-8")
            self.assertIn(f"Ce skill est tenu dans `.agents/skills/{nom}/SKILL.md`, source unique partagée avec Codex.", renvoi)

    def test_gabarit_hors_de_agents_skills(self):
        self.assertNotIn("_GABARIT", " ".join(noms()))

    def test_cas_de_declenchement(self):
        cas = json.loads(CAS.read_text(encoding="utf-8"))
        cas.pop("_lire")
        self.assertEqual(sorted(cas), noms(), "un jeu de cas par skill, et aucun pour un skill absent")
        for nom, jeu in cas.items():
            with self.subTest(skill=nom):
                self.assertEqual(sorted(jeu), ["declenche", "ne_declenche_pas"])
                self.assertGreaterEqual(len(jeu["declenche"]), 3)
                self.assertGreaterEqual(len(jeu["ne_declenche_pas"]), 3)
                self.assertTrue(all(isinstance(p, str) and p.strip() for p in jeu["declenche"]))
                for voisin in jeu["ne_declenche_pas"]:
                    self.assertEqual(sorted(voisin), ["phrase", "plutot"])
                    self.assertTrue(voisin["phrase"].strip())
                    self.assertIn(voisin["plutot"], set(noms()) - {nom} | {"aucun"})


if __name__ == "__main__":
    unittest.main(verbosity=1)
