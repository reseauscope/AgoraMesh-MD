# Contribuer à AgoraMesh-MD

Merci d'avance. Ce dépôt contient un **modèle de projet** (`AgoraMesh-MD/`), son **outil de veille**,
un **plugin** (`plugins/agoramesh/`) et deux pages de présentation. Les règles de travail du modèle
sont dans [`AgoraMesh-MD/AGENTS.md`](AgoraMesh-MD/AGENTS.md) : lisez-le (notamment le § 12, les
interdictions absolues, en tête du fichier) avant toute contribution.

## 1. Branche

- Partez toujours de `main`, dans une **branche à vous** : `correction/…`, `proposition/…`.
- Rien n'est fusionné directement sur `main` : tout passe par une pull request.
- Un commit, un objet clair ; signez-le avec votre nom.
- Si vous modifiez `AgoraMesh-MD/AGENTS.md`, le fichier reste sous **30 000 octets** (test en CI).
  L'archivage de la version sortante dans `100-equipe/009-Archives-AGENTS/` vaut pour les projets
  créés à partir du modèle ; dans ce dépôt, l'historique git en tient lieu.

## 2. Tests à lancer avant d'ouvrir la pull request

Python 3.9 ou plus, aucune dépendance à installer :

```sh
py -3 -B AgoraMesh-MD/100-equipe/outil-veille-inbox/tests_veille.py
py -3 -B AgoraMesh-MD/100-equipe/outil-veille-inbox/tests_sessions_et_trace.py
py -3 -B outils/tests_plugin.py
py -3 -B outils/tests_agents_md.py
py -3 -B outils/tests_skills.py
py -3 -B outils/tests_ci.py
py -3 -B outils/tests_hors_reseau.py
```

(`py -3` est le lanceur de Windows ; sous Linux et macOS, tapez `python3`.) Toute la liste des suites
`outils/tests_*.py` doit ressortir en code 0. GitHub Actions rejoue le même lot à chaque poussée et
à chaque pull request, sous Python 3.9 à 3.14, Windows et macOS compris.

Pour rejouer le lot sous chaque version sans les installer vous-même (facultatif, Linux et macOS), avec
[`uv`](https://docs.astral.sh/uv/), qui télécharge chaque interpréteur à la demande :

```sh
for v in 3.9 3.10 3.11 3.12 3.13 3.14; do
  for t in AgoraMesh-MD/100-equipe/outil-veille-inbox/tests_*.py outils/tests_*.py; do
    uv run -q --no-project --python "$v" python -B "$t" > /dev/null 2>&1 || echo "ÉCHEC $v $t"
  done
done
```

Aucune ligne affichée : tout passe. En cas d'`ÉCHEC`, relancez la ligne sans la redirection pour
voir la cause (`uv` absent ou pas de réseau donnent un `ÉCHEC` pour chaque suite). `uv` reste un
outil du poste ; le modèle et ses tests n'en dépendent pas. Les versions de Python de l'image
Docker `codex-universal` d'OpenAI ne suffisent pas : elle n'a pas la 3.9.

Si vous changez `AgoraMesh-MD/100-equipe/outil-veille-inbox/`, resynchronisez le plugin puis
revérifiez :

```sh
py -3 outils/synchroniser_plugin.py
py -3 -B outils/tests_plugin.py
```

Une modification du dossier `plugins/agoramesh/` fait passer sa `version` (les deux manifestes et
`.claude-plugin/marketplace.json`), puis `outils/synchroniser_plugin.py --enregistrer-version`.

## 3. Revue croisée

- Ouvrez la pull request avec le périmètre, les critères d'acceptation et les commandes rejouées.
- Elle est relue par un autre contributeur que son auteur : **personne ne valide son propre travail**
  (`AgoraMesh-MD/AGENTS.md` § 4 et § 6, `AgoraMesh-MD/REVIEW.md`).
- Une suggestion d'outil ou de service est accueillie, mais **aucun service payant** (API, jetons
  facturés) ne doit être requis pour contribuer, compiler ou tester le dépôt (`AGENTS.md` § 12).

## 4. Comment ce dépôt est tenu

- Le dépôt appartient à son chef de projet, Jean (compte `reseauscope`). Il décide du contenu, des
  priorités et de toute dépense.
- Par délégation écrite de sa part, **Claude (Anthropic) écrit, relit et fusionne** la plupart des
  pull requests : la revue croisée est faite par une session neuve de Claude, la fusion suit une CI
  verte. Ce n'est pas l'auditeur indépendant, d'un autre éditeur, que le modèle recommande
  (`AgoraMesh-MD/AGENTS.md` § 4) : l'écart est dit dans chaque pull request concernée.
- D'autres modèles relisent le dépôt (dossier [`REVUES/`](REVUES/)) et proposent leurs corrections
  dans leurs propres pull requests, branches `relecteur/<nom>` ; leurs commits sont fusionnés tels
  quels, et leur nom figure dans la section « Relecteurs » du [`README.md`](README.md).
- Aucun service payant ni clé d'API n'entre dans la tenue du dépôt.

## 5. Hors périmètre

- Les failles de sécurité : voir [`SECURITY.md`](SECURITY.md), signalement privé.
- Une question sur l'usage du modèle : une issue est la bienvenue.
- Un projet déjà instancié à partir du modèle : ses changements vivent dans son propre dépôt.

## 6. Licence des contributions

Le dépôt est sous licence PolyForm Noncommercial 1.0.0 (voir [`LICENSE`](LICENSE)). En proposant une
contribution, vous acceptez qu'elle soit diffusée sous cette même licence, et vous déclarez avoir le
droit de la proposer. Les contributions fusionnées avant le 2026-11-27 l'ont été sous licence MIT.
