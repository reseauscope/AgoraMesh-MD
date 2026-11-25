#!/usr/bin/env python3
"""Inventaire des tâches d'un plan d'action Markdown (skill suivi-avancement).

  python .agents/skills/suivi-avancement/scripts/plan_stats.py <plan.md> [--statut LIGNE=STATUT ...]

Sortie : JSON sur la sortie standard, en UTF-8 : chaque tâche (ligne, section,
niveau, statut déclaré, statut vérifié, texte, estimation en heures), les totaux
déclarés et les totaux vérifiés (pourcentage pondéré, reste estimé).

--statut LIGNE=STATUT (répétable) donne le statut vérifié de la tâche de cette
ligne : fait, partiel, a_faire, bloque ou non_verifiable. Sans --statut, le statut
vérifié d'une tâche est son statut déclaré ([~] = partiel).

Pourcentage pondéré : chaque tâche pèse son estimation en heures, ou 1 sans
estimation ; fait = 100 %, partiel = 50 %, a_faire et bloque = 0 %. Une tâche
non_verifiable compte selon son statut déclaré, et sa part est aussi donnée à part.
Le script lit le plan et n'écrit rien sur disque. Bibliothèque standard seule,
Python 3.9 ou plus. Code 0 : inventaire produit ; code 2 : usage, fichier illisible
ou --statut invalide (ligne sans tâche, statut inconnu).

Ne sont pas comptées les cases placées dans un bloc de code (``` ou ~~~)
ou dans un commentaire HTML (<!-- ... -->).
"""
import argparse
import json
import re
import sys

HEURES_PAR_JOUR = 7.0
JOURS_PAR_SEMAINE = 5

TACHE = re.compile(r"^(\s*)(?:[-*+]|\d+[.)])\s+\[(.)\]\s+(.*)$")
TITRE = re.compile(r"^ {0,3}(#{1,6})\s+(.*?)\s*#*\s*$")
CLOTURE = re.compile(r"^ {0,3}(`{3,}|~{3,})")
COMMENTAIRE = re.compile(r"^ {0,3}<!--")

# Une durée : « 2h », « 2h30 », « 1 h 30 min », « 30min », « 1,5j », « 2 semaines ».
_NOMBRE = r"\d+(?:[.,]\d+)?"
_UNITE = r"min|mn|h|heures?|j|jours?|d|days?|sem|semaines?|w|weeks?"
DUREE = (
    r"(" + _NOMBRE + r")\s*(" + _UNITE + r")"
    r"(?:\s*(\d{1,2})\s*(?:min|mn)?)?"
)
# Formes reconnues, et elles seules (un nombre suivi d'un mot ne suffit pas) :
#   « (2h) » : la parenthèse ne contient que la durée ;
#   « ~3h » ou « ≈ 3h » ;
#   « est: 4h », « estimation : 1j » (mot entier, pas « test: 2h »).
ESTIM = re.compile(
    r"\(\s*" + DUREE + r"\s*\)"
    r"|(?:(?<!~)~(?!~)|≈)\s*" + DUREE + r"(?![\w])"
    r"|(?<![\w])(?:est|estimation)\s*:\s*" + DUREE + r"(?![\w])",
    re.IGNORECASE,
)
STATUTS = {
    " ": "a_faire",
    "x": "fait",
    "X": "fait",
    "~": "en_cours",
    "-": "en_cours",
    "/": "en_cours",
    "!": "bloque",
}

# Statut déclaré → statut vérifié, quand l'agent n'a rien précisé.
VERIFIE_PAR_DEFAUT = {
    "fait": "fait",
    "en_cours": "partiel",
    "a_faire": "a_faire",
    "bloque": "bloque",
    "inconnu": "a_faire",
}
STATUTS_VERIFIES = ("fait", "partiel", "a_faire", "bloque", "non_verifiable")
AVANCEMENT = {"fait": 1.0, "partiel": 0.5, "a_faire": 0.0, "bloque": 0.0}


def en_heures(valeur, unite, minutes=None):
    """Convertit une durée lue en heures de travail effectif (1 j = 7 h, 1 sem. = 5 j)."""
    v = float(valeur.replace(",", "."))
    u = unite.lower()
    if u in ("min", "mn"):
        heures = v / 60
    elif u.startswith("h"):
        heures = v
    elif u.startswith(("sem", "w")):
        heures = v * JOURS_PAR_SEMAINE * HEURES_PAR_JOUR
    else:  # j, jour, d, day
        heures = v * HEURES_PAR_JOUR
    if minutes and u.startswith("h"):
        heures += int(minutes) / 60
    return heures


def estimation(texte):
    """Première estimation reconnue dans le texte d'une tâche, en heures, ou None."""
    for m in ESTIM.finditer(texte):
        groupes = m.groups()
        # Trois alternatives de trois groupes (valeur, unité, minutes) : on garde celle qui a répondu.
        for i in range(0, len(groupes), 3):
            val, unite, minutes = groupes[i:i + 3]
            if val is not None:
                if minutes and not unite.lower().startswith("h"):
                    break  # « (1j 30) » : forme douteuse, on l'ignore
                return round(en_heures(val, unite, minutes), 2)
    return None


def analyser_lignes(lignes):
    taches, section = [], None
    cloture = None          # marqueur du bloc de code ouvert, ou None
    dans_commentaire = False
    for num, ligne in enumerate(lignes, 1):
        brut = ligne.rstrip("\r\n")
        if cloture is not None:
            m = CLOTURE.match(brut)
            if m and m.group(1)[0] == cloture[0] and len(m.group(1)) >= len(cloture) \
                    and not brut.strip()[len(m.group(1)):].strip():
                cloture = None
            continue
        if dans_commentaire:
            # Bloc HTML : la ligne qui ferme le commentaire en fait encore partie.
            dans_commentaire = "-->" not in brut
            continue
        m = CLOTURE.match(brut)
        if m:
            cloture = m.group(1)
            continue
        if COMMENTAIRE.match(brut):
            # Une ligne qui commence par « <!-- » est un bloc HTML en entier, pas une tâche.
            dans_commentaire = "-->" not in brut[brut.index("<!--") + 4:]
            continue
        # Commentaires dans la ligne : on retire ceux qui ferment, et on repère celui qui reste ouvert.
        brut = re.sub(r"<!--.*?-->", "", brut)
        if "<!--" in brut:
            brut, _ = brut.split("<!--", 1)
            dans_commentaire = True
        t = TITRE.match(brut)
        if t:
            section = t.group(2).strip()
            continue
        m = TACHE.match(brut)
        if not m:
            continue
        texte = m.group(3).strip()
        taches.append({
            "ligne": num,
            "section": section,
            "niveau": len(m.group(1).expandtabs(4)) // 2,
            "statut_declare": STATUTS.get(m.group(2), "inconnu"),
            "texte": texte,
            "estimation_h": estimation(texte),
        })
    return taches


def analyser(chemin):
    # utf-8-sig : un plan enregistré avec BOM (Bloc-notes) garde sa première ligne.
    with open(chemin, encoding="utf-8-sig") as f:
        return analyser_lignes(f)


def appliquer_statuts(taches, statuts):
    """Ajoute à chaque tâche son statut vérifié. statuts : {ligne: statut vérifié}."""
    par_ligne = {t["ligne"]: t for t in taches}
    inconnues = sorted(set(statuts) - set(par_ligne))
    if inconnues:
        raise ValueError("aucune tâche à la ligne " + ", ".join(map(str, inconnues)))
    for t in taches:
        t["statut_verifie"] = statuts.get(t["ligne"], VERIFIE_PAR_DEFAUT[t["statut_declare"]])
    return taches


def avancement_verifie(taches):
    """Totaux vérifiés : pourcentage pondéré, part non vérifiable, reste estimé."""
    poids_total = avance = avance_nv = 0.0
    reste = reste_bloque = 0.0
    compte = {}
    for t in taches:
        statut = t.get("statut_verifie") or VERIFIE_PAR_DEFAUT[t["statut_declare"]]
        compte[statut] = compte.get(statut, 0) + 1
        # Une tâche non vérifiable compte selon son statut déclaré.
        effectif = VERIFIE_PAR_DEFAUT[t["statut_declare"]] if statut == "non_verifiable" else statut
        poids = t["estimation_h"] if t["estimation_h"] is not None else 1.0
        poids_total += poids
        avance += poids * AVANCEMENT[effectif]
        if statut == "non_verifiable":
            avance_nv += poids * AVANCEMENT[effectif]
        if t["estimation_h"] is not None:
            if effectif == "bloque":
                reste_bloque += t["estimation_h"]
            elif effectif != "fait":
                reste += t["estimation_h"] * (0.5 if effectif == "partiel" else 1)
    return {
        "par_statut_verifie": compte,
        "faites_verifiees": compte.get("fait", 0),
        "pct_pondere": round(100 * avance / poids_total, 1) if poids_total else 0,
        "pct_dont_non_verifiable": round(100 * avance_nv / poids_total, 1) if poids_total else 0,
        "reste_estime_h": round(reste, 1),
        "reste_bloque_h": round(reste_bloque, 1),
        "taches_sans_estimation_restantes": sum(
            1 for t in taches if t["estimation_h"] is None
            and (t.get("statut_verifie") or VERIFIE_PAR_DEFAUT[t["statut_declare"]]) != "fait"),
    }


def synthese(chemin, taches):
    compte = {}
    for t in taches:
        compte[t["statut_declare"]] = compte.get(t["statut_declare"], 0) + 1

    def reste(statuts):
        return round(sum(
            t["estimation_h"] * (0.5 if t["statut_declare"] == "en_cours" else 1)
            for t in taches
            if t["estimation_h"] is not None and t["statut_declare"] in statuts
        ), 1)

    total = len(taches)
    return {
        "fichier": chemin,
        "total": total,
        "par_statut_declare": compte,
        "pct_declare": round(100 * compte.get("fait", 0) / total, 1) if total else 0,
        "taches_avec_estimation": sum(1 for t in taches if t["estimation_h"] is not None),
        # À faire et en cours (pour moitié) ; les tâches bloquées sont comptées à part,
        # car leur durée dépend de la levée du blocage.
        "reste_estime_h_declare": reste({"a_faire", "en_cours", "inconnu"}),
        "reste_bloque_h_declare": reste({"bloque"}),
        "verifie": avancement_verifie(taches),
        "taches": taches,
    }


def lire_statut(valeur):
    ligne, sep, statut = valeur.partition("=")
    if not sep or not ligne.strip().isdigit() or statut.strip() not in STATUTS_VERIFIES:
        raise argparse.ArgumentTypeError(
            f"« {valeur} » : attendu LIGNE=STATUT, STATUT parmi {', '.join(STATUTS_VERIFIES)}")
    return int(ligne), statut.strip()


class _Analyseur(argparse.ArgumentParser):
    def error(self, message):
        print(f"plan_stats : {message}\n\n{__doc__}", file=sys.stderr)
        sys.exit(2)


def main(argv=None):
    ap = _Analyseur(add_help=False)
    ap.add_argument("plan")
    ap.add_argument("--statut", action="append", default=[], type=lire_statut)
    ap.add_argument("-h", "--help", action="store_true")
    args = ap.parse_args(sys.argv[1:] if argv is None else argv)
    if args.help:
        print(__doc__, file=sys.stderr)
        return 2
    statuts = dict(args.statut)
    if len(statuts) != len(args.statut):
        print("plan_stats : une même ligne a reçu deux --statut", file=sys.stderr)
        return 2
    try:
        taches = analyser(args.plan)
    except (OSError, UnicodeDecodeError) as e:
        print(f"plan_stats : lecture impossible de {args.plan} : {e}", file=sys.stderr)
        return 2
    try:
        appliquer_statuts(taches, statuts)
    except ValueError as e:
        print(f"plan_stats : --statut invalide : {e}", file=sys.stderr)
        return 2
    sortie = json.dumps(synthese(args.plan, taches), ensure_ascii=False, indent=2) + "\n"
    # En UTF-8 quel que soit le terminal : une console Windows en cp1252 refuserait « ✅ ».
    sys.stdout.buffer.write(sortie.encode("utf-8"))
    sys.stdout.flush()
    return 0


if __name__ == "__main__":
    sys.exit(main())
