#!/usr/bin/env python3
"""Vérifie qu'un handoff est prêt au dispatch (skill dispatch, étape 3).

  python .agents/skills/dispatch/scripts/verifier_handoff.py <handoff.md>

Idée reprise d'anthropics/single-agent-loop-kit : ce dont l'exécutant ne peut pas
se passer est un champ obligatoire du brief, et ce champ se contrôle par un
programme, pas par une relecture. Un fait laissé dans la prose peut être oublié.

Contrôles, sur un handoff copié de 030-Handoffs/_GABARIT-handoff.md :
  - champs d'en-tête remplis : date, rédacteur, exécutant, auditeur, écart au
    rôle par défaut, statut « prêt », demande d'origine ;
  - exécutant et auditeur différents (AGENTS.md § 4, indépendance de l'auditeur) ;
  - objectif écrit ; au moins un fichier à créer ou à modifier ; « Interdit »
    rempli (« néant » permis) ;
  - portée d'autonomie : régime maximal L ou C, fin du lot, coût autorisé
    « aucun » ou une décision Markdown dans 100-equipe/090-Decisions/ avec
    trois lignes renseignées : Service, Usage, Plafond chiffré (ou Limite de dépense) ;
  - au moins un critère d'acceptation, numérotés C1, C2… sans doublon, chacun
    avec sa commande et son résultat attendu.
Un champ encore à l'état de gabarit (« <…> », « {{…}} », choix « L | C » non fait,
ou « — ») compte comme vide ; un « <…> » entre accents graves est du code.

Le script lit le fichier et n'écrit rien. Bibliothèque standard seule, Python 3.9
ou plus. Code 0 : handoff prêt ; code 1 : au moins un problème, listé ; code 2 :
usage ou fichier illisible.
"""
import re
import sys
from pathlib import Path

GABARIT = re.compile(r"<[^<>\n]*>|\{\{[^{}\n]*\}\}")
CHAMP = re.compile(r"^\s*-\s*\*\*(?P<cle>[^*]+?)\s*(?::\s*\*\*|\*\*\s*:)(?P<valeur>.*)$")
SOUS_LISTE = re.compile(r"^\s{2,}[-*]\s+\S")
CODE = re.compile(r"`[^`\n]*`")
BARRE = re.compile(r"(?<!\\)\|")
SECTION = re.compile(r"^##\s+(?P<num>\d+)\.\s")
CRITERE = re.compile(r"^\|\s*(?P<num>C\d+)\s*\|")

EN_TETE = (
    "Date",
    "Rédigé par",
    "Exécutant désigné",
    "Auditeur",
    "Écart au rôle par défaut (à justifier)",
    "Statut",
    "Demande d'origine",
)
PORTEE = ("Régime maximal", "Fin du lot", "Coût autorisé", "Outils et réseau permis")


def vide(valeur):
    """Vrai si la valeur est absente ou encore celle du gabarit."""
    if valeur is None:
        return True
    # Un « <…> » dans du code entre accents graves est une redirection, pas un gabarit.
    hors_code = CODE.sub("code", valeur)
    reste = GABARIT.sub("", hors_code).strip(" .;:*—–-")
    # « L | C », « brouillon | prêt » : le choix du gabarit n'est pas fait.
    return not reste or bool(GABARIT.search(hors_code)) or bool(BARRE.search(hors_code))


def nom_agent(valeur):
    """« Sol (auditeur) », « `Sol` », « Sol, autre session », « Sol — x » -> « sol ».

    Le nom s'arrête à la première parenthèse, virgule, point-virgule, deux-points ou
    tiret isolé ; il est comparé en entier (« Sol » n'est pas « Sol Nord », charte § 9.1)."""
    nom = re.split(r"[(,;:]|\s[—–-]\s", valeur.replace("`", "").replace("*", ""), maxsplit=1)[0]
    return " ".join(nom.split()).casefold()


def lire_handoff(texte):
    """Champs « - **Clé :** valeur » par section (0 = en-tête), objectif et critères."""
    champs = {}
    en_attente = None  # champ vide dont la valeur peut suivre en sous-liste
    section = 0
    objectif = []
    criteres = []
    for ligne in texte.splitlines():
        m = SECTION.match(ligne)
        if m:
            section = int(m.group("num"))
            continue
        m = CHAMP.match(ligne)
        if m:
            cle = (section, m.group("cle").strip())
            if cle == (2, "Coût autorisé") and cle in champs:
                champs[cle] = None  # deux déclarations ne définissent pas un coût univoque
                en_attente = None
                continue
            champs.setdefault(cle, m.group("valeur").strip())
            en_attente = cle if not champs[cle] else None
            continue
        if en_attente and SOUS_LISTE.match(ligne):
            champs[en_attente] = (champs[en_attente] + " " + ligne.strip()[1:].strip()).strip()
            continue
        en_attente = None
        if section == 1 and ligne.strip():
            objectif.append(ligne.strip())
        if section == 5:
            m = CRITERE.match(ligne)
            if m:
                cellules = [c.strip() for c in BARRE.split(ligne.strip().strip("|"))]
                criteres.append((m.group("num"), cellules))
    return champs, " ".join(objectif), criteres


def verifier_cout(cout, equipe):
    gratuit = cout.casefold().removesuffix("*(règle permanente)*").strip(" *«»`.")
    if gratuit in ("aucun", "aucune", "néant", "aucun appel facturé, aucune clé d'api"):
        return []

    references = re.findall(r"(?<![\w./\\-])(?:100-equipe/)?090-Decisions/([\w.-]+\.md)(?=$|[\s`),;])", cout)
    if len(references) != 1:
        return ["§ 2 : le coût doit citer un fichier Markdown de 090-Decisions/"]
    if equipe is None:
        return ["§ 2 : handoff payant hors de 100-equipe/"]
    dossier = equipe / "090-Decisions"
    try:
        if dossier.is_symlink():
            return ["§ 2 : dossier 090-Decisions/ du projet introuvable ou lié"]
        fichier = dossier / references[0]
        if fichier.is_symlink() or not fichier.is_file():
            return [f"§ 2 : décision absente ou non régulière : {fichier}"]
        decision = fichier.read_text(encoding="utf-8-sig")
    except (OSError, UnicodeError) as erreur:
        return [f"§ 2 : décision illisible : {erreur}"]

    champs = {}
    # Les notes de rédaction invisibles dans le Markdown ne renseignent aucun champ.
    decision = re.sub(r"<!--.*?(?:-->|\Z)", "", decision, flags=re.DOTALL)
    for ligne in decision.splitlines():
        cle, _, valeur = ligne.strip().removeprefix("- ").replace("**", "").partition(":")
        cle = cle.strip().casefold()
        if cle == "limite de dépense":
            cle = "plafond"
        if cle in ("service", "usage", "plafond"):
            champs.setdefault(cle, []).append(valeur.strip().strip("`"))
    problemes = []
    for cle in ("service", "usage", "plafond"):
        valeurs = champs.get(cle, [])
        if len(valeurs) != 1 or vide(valeurs[0]) or not any(c.isalnum() for c in valeurs[0]):
            problemes.append(f"§ 2 : {references[0]} doit renseigner une seule valeur pour « {cle} »")
        elif cle == "plafond" and not re.search(r"\d", valeurs[0]):
            problemes.append(f"§ 2 : {references[0]} doit indiquer un plafond chiffré")
    return problemes


def verifier(texte, equipe=None):
    """Liste des problèmes ; vide si le handoff est prêt au dispatch."""
    champs, objectif, criteres = lire_handoff(texte)
    problemes = []

    for cle in EN_TETE:
        if vide(champs.get((0, cle))):
            problemes.append(f"en-tête : « {cle} » n'est pas rempli")
    statut = champs.get((0, "Statut"), "")
    if not vide(statut) and not re.match(r"prêt\b", statut.strip(), re.IGNORECASE):
        problemes.append(f"en-tête : statut « {statut.split('(')[0].strip()} », attendu « prêt » au dispatch")
    executant = champs.get((0, "Exécutant désigné"))
    auditeur = champs.get((0, "Auditeur"))
    if not vide(executant) and not vide(auditeur) and nom_agent(executant) == nom_agent(auditeur):
        problemes.append("en-tête : l'auditeur est l'exécutant (AGENTS.md § 4, indépendance de l'auditeur)")

    if vide(objectif):
        problemes.append("§ 1 : l'objectif n'est pas écrit")
    if vide(champs.get((2, "À créer"))) and vide(champs.get((2, "À modifier"))):
        problemes.append("§ 2 : aucun fichier à créer ni à modifier")
    if vide(champs.get((2, "Interdit dans ce chantier"))):
        problemes.append("§ 2 : « Interdit dans ce chantier » n'est pas rempli (écrire « néant » s'il n'y a rien)")
    for cle in PORTEE:
        if vide(champs.get((2, cle))):
            problemes.append(f"§ 2, portée d'autonomie : « {cle} » n'est pas rempli")
    regime = champs.get((2, "Régime maximal"))
    premier = re.match(r"[\s«»\"`*]*(\w+)", re.sub(r"\*?\(.*?\)\*?", "", regime or ""))
    if not vide(regime) and (not premier or premier.group(1).upper() not in ("L", "C")):
        problemes.append(f"§ 2 : régime maximal « {regime} », attendu L ou C (D jamais sans décision, AGENTS.md § 6)")
    cout = champs.get((2, "Coût autorisé"))
    if not vide(cout):
        problemes.extend(verifier_cout(cout, equipe))

    if not criteres:
        problemes.append("§ 5 : aucun critère d'acceptation (lignes « | C1 | … | »)")
    vus = set()
    for num, cellules in criteres:
        if num in vus:
            problemes.append(f"§ 5 : le critère {num} est numéroté deux fois")
        vus.add(num)
        if len(cellules) != 4:
            problemes.append(f"§ 5 : le critère {num} n'a pas quatre colonnes")
            continue
        for nom, valeur in zip(("le critère", "la commande ou l'observation", "le résultat attendu"), cellules[1:]):
            if vide(valeur):
                problemes.append(f"§ 5 : {num}, {nom} manque")
    return problemes, len(criteres)


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    if len(argv) != 1 or argv[0] in ("-h", "--help"):
        print(__doc__.strip())
        return 0 if argv and argv[0] in ("-h", "--help") else 2
    try:
        with open(argv[0], encoding="utf-8-sig") as f:
            texte = f.read()
    except (OSError, UnicodeDecodeError) as e:
        print(f"Fichier illisible : {argv[0]} ({e})")
        return 2
    equipe = next((p for p in Path(argv[0]).resolve().parents if p.name == "100-equipe"), None)
    problemes, n = verifier(texte, equipe)
    if problemes:
        print(f"Handoff non prêt au dispatch : {len(problemes)} problème(s).")
        for p in problemes:
            print(f"- {p}")
        return 1
    print(f"Handoff prêt au dispatch : en-tête, périmètre, portée d'autonomie et {n} critère(s) d'acceptation remplis.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
