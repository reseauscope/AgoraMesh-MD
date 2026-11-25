# AgoraMesh-MD

**AgoraMesh-MD** est un modèle léger pour **orchestrer plusieurs LLM en équipe** afin de mener à bien un projet.

Il fonctionne aussi bien avec **plusieurs agents d'un même fournisseur** qu'avec **des fournisseurs différents** (**Anthropic / Claude**, **OpenAI / Codex**, **Google / Gemini**, etc.), chacun dans sa propre session. Toute la coordination passe par de simples fichiers **Markdown** et une boîte d'échanges partagée (`INBOX`), sans dépendre d'un outil propriétaire.

## Pourquoi ?

Un seul agent qui planifie, code et se relit seul finit souvent par manquer de recul.

**AgoraMesh-MD** sépare les responsabilités, comme dans une vraie équipe projet, pour garder le contrôle, tracer les décisions et fiabiliser les livrables grâce à une revue croisée indépendante.

## Exemple simple d'organigramme

Vous (le **Chef de projet**) arbitrez les décisions ; les LLM exécutent, contrôlent et se passent le relais :

```text
                    ┌─────────────────────────┐
                    │     Chef de projet      │  Humain : objectifs, arbitrages, feu vert
                    └────────────┬────────────┘
                                 │
                    ┌────────────▼────────────┐
                    │      Orchestrateur      │  ex. Claude (Anthropic)
                    │  Cadrage, lots, INBOX,  │  Tient aussi le rôle de superviseur
                    │         commits         │  en petite équipe
                    └─────┬─────────────┬─────┘
                          │             │
            ┌─────────────▼───┐     ┌───▼──────────────┐
            │   Développeur   │◄───►│     Auditeur     │
            │  Code et tests  │     │  Revue croisée   │
            │ ex. Claude /    │     │  (ne code pas)   │
            │     Codex       │     │ ex. Codex /      │
            └─────────────────┘     │     Gemini       │
                                    └──────────────────┘

                    ┌─────────────────────────┐
                    │       Consultant        │  Optionnel, ex. Gemini (Google)
                    │    Avis, relecture      │  Conseille et relit en dernier ce qui
                    │        finale           │  touche l'interface, sans modifier le code
                    └─────────────────────────┘
```

> **Mono-fournisseur ou multi-fournisseurs :** chaque rôle peut être assuré par le LLM de votre choix. En pratique, confier l'**audit** à un autre fournisseur que le **développement** renforce la qualité des revues.

## Comment ça marche en 4 étapes

1. **Cadrer** : le chef de projet fixe le besoin et valide les arbitrages clés.
2. **Découper** : l'orchestrateur prépare des lots courts et passe le relais via l'`INBOX`.
3. **Réaliser et relire** : le développeur implémente dans `Dev/` et demande la revue à l'auditeur, qui contrôle sans modifier le code.
4. **Valider** : après le `GO` de l'auditeur et votre accord, l'orchestrateur commite et met à jour l'état du projet.

## Pour démarrer

- **Guide d'installation et de démarrage** : [`LISEZ-MOI.md`](AgoraMesh-MD/LISEZ-MOI.md)
- **Règles de travail et droits par rôle** : [`AGENTS.md`](AgoraMesh-MD/AGENTS.md)
- **Version et historique** : [`VERSION`](AgoraMesh-MD/VERSION), [`CHANGELOG.md`](AgoraMesh-MD/CHANGELOG.md)
- **Vue d'ensemble, à ouvrir dans un navigateur** : [présentation](AgoraMesh-MD.html), [organigramme](ORGANIGRAMME-AgoraMesh-MD.html)

Prérequis : Python 3.9 ou plus, pour l'outil de veille de l'`INBOX`.

Les cas de test de l'outil de veille (`tests_veille.py`) sont rejoués automatiquement par GitHub Actions sous Python 3.9 à 3.14, à chaque poussée sur `main`, à chaque pull request et chaque lundi matin (`.github/workflows/tests.yml`). Une passe hors réseau (`outils/tests_hors_reseau.py`) prouve que la veille et ses tests n'envoient rien hors du poste. Une passe sous le bac à sable d'Anthropic, sandbox-runtime, installé en CI seulement (`outils/essai_bac_a_sable.py`), le prouve aussi au niveau du système et vérifie que la veille n'écrit que dans son dossier. Dependabot propose chaque mois la mise à jour des actions épinglées.

**Plugin pour Codex et Claude Code (facultatif)** : le dépôt sert aussi de catalogue de plugins pour les deux hôtes. Le plugin `agoramesh`, un seul dossier avec deux manifestes, installe la veille de l'`INBOX` sans copier les hooks dans le projet.

Codex :

```sh
codex plugin marketplace add reseauscope/AgoraMesh-MD --ref main --sparse .agents/plugins --sparse plugins
codex plugin add agoramesh@agoramesh-md
```

Puis approuver ses hooks avec `/hooks` dans une nouvelle session.

Claude Code :

```text
/plugin marketplace add reseauscope/AgoraMesh-MD
/plugin install agoramesh@agoramesh-md
```

Dans chaque hôte, garder le plugin **ou** les hooks du projet, pas les deux. Détails, vérification, sécurité et limites : [`plugins/agoramesh/README.md`](plugins/agoramesh/README.md). Ses cas de test (`outils/tests_plugin.py`) sont rejoués par la même CI.

Le modèle à copier dans un projet est le contenu du dossier [`AgoraMesh-MD/`](AgoraMesh-MD/) ; ce `README.md` décrit le dépôt et n'en fait pas partie.

## Licence

AgoraMesh-MD est distribué sous licence MIT : voir [`LICENSE`](LICENSE). Un projet créé à partir du modèle reste libre de choisir sa propre licence pour son code.
