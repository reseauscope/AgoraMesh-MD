"""Sonde de mutations : vérifie que les cas de test de la veille savent échouer.

Repris du kit de migration d'Anthropic (anthropics/code-migration-kit-with-claude-code, prompt
00b-judge-setup) : « un juge qu'on n'a pas testé est une supposition ». Le juge, ici, ce sont les
suites tests_veille.py et tests_sessions_et_trace.py. La sonde les rejoue sur une copie jetable du
modèle, d'abord intacte (elles doivent réussir : le code de référence passe son propre juge), puis
une fois par mutation : une règle de la veille cassée à la main, que les suites doivent attraper.
Une mutation qui survit est un trou dans les tests, pas une réussite.

Chaque mutation remplace un extrait exact de veille_inbox.py. Si l'extrait n'y figure pas une et
une seule fois (code remanié), la sonde s'arrête en erreur au lieu de tester autre chose sans le
dire : à la PR qui remanie le code de mettre la mutation à jour.

Aucun modèle appelé, aucun service payant, bibliothèque standard seule. Ne touche pas au dépôt.

  python -B outils/sonde_mutations.py            # toutes les mutations
  python -B outils/sonde_mutations.py --liste    # les mutations, sans rien exécuter
  python -B outils/sonde_mutations.py M3 M5      # seulement celles-ci

Code de sortie : 0 si les suites réussissent sur le code intact et échouent sur chaque mutation ;
1 si une mutation survit ou si le code intact échoue ; 2 si un extrait est introuvable ou ambigu.
"""
from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
MODELE = RACINE / "AgoraMesh-MD"
OUTIL = Path("100-equipe") / "outil-veille-inbox"
CIBLE = OUTIL / "veille_inbox.py"
SUITES = (OUTIL / "tests_veille.py", OUTIL / "tests_sessions_et_trace.py")
# Une suite bloquée par une mutation compte comme un échec : elle ne rend pas « réussi ». Les deux
# suites prennent moins de 20 s sur le code intact.
DELAI = 180

# (identifiant, règle cassée, extrait exact, remplacement). Une règle par mutation, choisie parmi
# celles dont la panne serait silencieuse en usage : la veille continuerait de répondre « ok ».
MUTATIONS = (
    ("M1", "un dossier lien symbolique entre le fichier et la racine n'est plus refusé",
     "            if _est_lien(dossier):\n                return False\n",
     "            if False:\n                return False\n"),
    ("M2", "deux statuts différents dans une entrée la rendent finale",
     "    if len(set(libelles)) > 1:\n",
     "    if len(set(libelles)) > 99:\n"),
    ("M3", "un identifiant déjà pris peut être redonné",
     "    while ident in pris:\n",
     "    while False:\n"),
    ("M4", "un secret trouvé est affiché en entier",
     '    return valeur[:4] + "…" + valeur[-2:] if len(valeur) > 8 else "…"\n',
     '    return valeur\n'),
    ("M5", "les chaînes aléatoires (secrets sans préfixe connu) ne sont plus repérées",
     "    return classes == 3 and _entropie(mot) >= SEUIL_ENTROPIE\n",
     "    return classes == 4 and _entropie(mot) >= SEUIL_ENTROPIE\n"),
    ("M6", "un identifiant en double n'est plus signalé",
     '            if k not in retirees and compte[e["id"]] > 1 and e["id"] in recents]\n',
     '            if k not in retirees and compte[e["id"]] > 2 and e["id"] in recents]\n'),
    # Première mutation qui a survécu (2026-11-25) : aucun cas n'avait un § 5 vide suivi d'un titre.
    ("M7", "un § 5 de revue vide prend pour verdict le titre qui le suit",
     '                if suite.strip().startswith("#"):\n                    return ""\n',
     '                if False:\n                    return ""\n'),
    ("M8", "un marqueur A-TRANCHER(n) dont la question est tranchée passe pour en attente",
     '    if statut.startswith("EN ATTENTE"):\n        return None\n',
     '    if True:\n        return None\n'),
    ("M9", "le code de Dev/ n'est plus parcouru par le contrôle des secrets",
     "    for f in (_parcours(code, illisibles, racine) if code.is_dir() and not _est_lien(code) else []):\n",
     "    for f in ():\n"),
    ("M10", "un index Git qui ne porte pas le candidat relu passe pour prêt au commit",
     "                    elif hors_index:\n",
     "                    elif False:\n"),
    ("M12", "un dossier illisible ne fait plus manquer la preuve « secrets »",
     "        illisibles.append(f\"{nom}/ ({type(exc).__name__} : dossier non parcouru)\")\n",
     "        pass\n"),
    ("M13", "l'empreinte du candidat dépend à nouveau de l'index (fichier nouveau indexé compté autrement)",
     "                      | set(noms(\"diff\", \"--name-only\", \"--no-renames\", \"--relative\", \"--diff-filter=A\", \"-z\", base)))\n",
     "                      )\n"),
    ("M11", "un fichier illisible n'empêche plus la preuve « secrets »",
     "    elif illisibles:\n        preuves[\"secrets\"]",
     "    elif False:\n        preuves[\"secrets\"]"),
)


def copie(dossier: Path) -> Path:
    """Copie jetable du modèle (sans caches), dans laquelle les suites s'exécutent. La présentation
    AgoraMesh-MD.html est copiée à côté, comme dans le dépôt : sans elle, quatre cas ne sont pas rejoués."""
    cible = dossier / "AgoraMesh-MD"
    shutil.copytree(MODELE, cible, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    if (RACINE / "AgoraMesh-MD.html").is_file():
        shutil.copyfile(RACINE / "AgoraMesh-MD.html", dossier / "AgoraMesh-MD.html")
    return cible


def suites_reussissent(projet: Path) -> tuple[bool, str]:
    """Vrai si toutes les suites sortent en code 0 ; sinon, la dernière ligne de la première qui échoue."""
    env = dict(os.environ, PYTHONUTF8="1", PYTHONDONTWRITEBYTECODE="1")
    for suite in SUITES:
        try:
            r = subprocess.run([sys.executable, "-B", str(suite)], cwd=projet, env=env, capture_output=True,
                               text=True, encoding="utf-8", errors="replace", timeout=DELAI)
        except subprocess.TimeoutExpired:
            return False, f"{suite.name} : délai de {DELAI} s dépassé (suite bloquée)"
        if r.returncode != 0:
            lignes = [l for l in (r.stdout + r.stderr).splitlines() if l.strip()]
            return False, f"{suite.name} : {lignes[-1] if lignes else 'code ' + str(r.returncode)}"
    return True, ""


def appliquer(projet: Path, extrait: str, remplacement: str) -> None:
    chemin = projet / CIBLE
    source = chemin.read_text(encoding="utf-8")
    chemin.write_text(source.replace(extrait, remplacement, 1), encoding="utf-8", newline="")


def controler_extraits(choisies: list[tuple[str, str, str, str]]) -> list[str]:
    """Extraits absents ou présents plusieurs fois dans veille_inbox.py : la sonde ne peut pas s'y fier."""
    source = (MODELE / CIBLE).read_text(encoding="utf-8")
    return [f"{ident} : extrait trouvé {source.count(extrait)} fois au lieu d'une ({CIBLE.as_posix()})"
            for ident, _, extrait, _ in choisies if source.count(extrait) != 1]


def essayer(mutation: tuple[str, str, str, str]) -> tuple[str, str, bool, str]:
    ident, regle, extrait, remplacement = mutation
    with tempfile.TemporaryDirectory(prefix=f"sonde-{ident}-") as d:
        projet = copie(Path(d))
        appliquer(projet, extrait, remplacement)
        reussit, detail = suites_reussissent(projet)
    return ident, regle, not reussit, detail


def main(args: list[str]) -> int:
    if "--liste" in args:
        for ident, regle, _, _ in MUTATIONS:
            print(f"{ident}  {regle}")
        return 0
    voulues = [a for a in args if not a.startswith("-")]
    inconnues = [a for a in voulues if a not in {m[0] for m in MUTATIONS}]
    if inconnues:
        print("Mutations inconnues : " + ", ".join(inconnues), file=sys.stderr)
        return 2
    choisies = [m for m in MUTATIONS if not voulues or m[0] in voulues]
    erreurs = controler_extraits(choisies)
    if erreurs:
        print("ERREUR " + "\nERREUR ".join(erreurs), file=sys.stderr)
        print("Mettre la mutation à jour dans outils/sonde_mutations.py.", file=sys.stderr)
        return 2

    with tempfile.TemporaryDirectory(prefix="sonde-intact-") as d:
        reussit, detail = suites_reussissent(copie(Path(d)))
    print(("OK    " if reussit else "ÉCHEC ") + "code intact : les suites réussissent"
          + ("" if reussit else f"  -> {detail}"))
    if not reussit:
        print("Le juge échoue sur le code de référence : c'est le juge qu'il faut corriger d'abord.")
        return 1

    with ThreadPoolExecutor(max_workers=min(4, os.cpu_count() or 1)) as pool:
        resultats = list(pool.map(essayer, choisies))
    survivantes = 0
    for ident, regle, attrapee, detail in resultats:
        print(("OK    " if attrapee else "ÉCHEC ") + f"{ident} attrapée : {regle}"
              + (f"  ({detail})" if attrapee else "  -> les suites réussissent encore : test manquant"))
        survivantes += not attrapee
    print(f"\n{len(resultats) - survivantes}/{len(resultats)} mutations attrapées")
    return 1 if survivantes else 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main(sys.argv[1:]))
