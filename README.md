# AgoraMesh-MD

Modèle léger pour **orchestrer plusieurs LLM en équipe** sur un projet : rôles séparés, boîte d'échanges partagée (`INBOX`), revue croisée et feu vert humain avant chaque commit. Tout passe par des fichiers **Markdown**, sans outil propriétaire ni service payant : le modèle et son outillage sont gratuits et sans dépendance. Les assistants que vous y branchez (Claude Code, Codex, Antigravity…) restent à votre charge, et toute dépense passe par une décision écrite du chef de projet.

Vue d'ensemble, à ouvrir dans un navigateur : [présentation](AgoraMesh-MD.html), [organigramme](ORGANIGRAMME-AgoraMesh-MD.html). Les deux suivent le même plan que ce fichier.

## Démarrage rapide

Cinq gestes pour un premier essai. Ils résument le guide [`LISEZ-MOI.md`](AgoraMesh-MD/LISEZ-MOI.md), qui fait foi.

1. **Copier le modèle** : copiez le **contenu** du dossier [`AgoraMesh-MD/`](AgoraMesh-MD/) à la racine de votre projet. `AGENTS.md`, `.claude/`, `.codex/`, `.agents/` et `100-equipe/` doivent se trouver directement à la racine.
2. **Choisir l'équipe** : pour chaque agent, un nom unique, un rôle et un IDE (par défaut trois agents : orchestrateur, développeur, auditeur). Renseignez les champs `{{...}}` des fichiers copiés, puis `100-equipe/outil-veille-inbox/agents-ide.json` (agent par défaut de chaque IDE, clés `orchestrateur` et `auditeur`, liste `equipe`).
3. **Vérifier la veille** : depuis la racine du projet, `python 100-equipe/outil-veille-inbox/veille_inbox.py --agent "<nom de l'agent>"` affiche ce qui attend cet agent. Dans Claude Code et Codex, un hook le fait à chaque session ; dans Codex, approuvez d'abord les hooks avec `/hooks`.
4. **Démarrer les agents** : ouvrez une session par agent avec son message de la consigne 002 (`100-equipe/050-Consignes/`). Chacun lit [`AGENTS.md`](AgoraMesh-MD/AGENTS.md), émarge dans la charte, puis traite ses tâches. Les tâches arrivent dans `100-equipe/010-INBOX.md` par l'orchestrateur : vous ne remplissez pas l'INBOX à la main.
5. **Premier cycle** : le développeur code dans `Dev/`, l'auditeur relit selon [`REVIEW.md`](AgoraMesh-MD/REVIEW.md), vous donnez le feu vert dans le chat, puis l'orchestrateur commite. [`APPROBATIONS.md`](AgoraMesh-MD/APPROBATIONS.md) dit qui approuve quoi.

## 1. Objectif : à quoi répond l'outil

- Un agent qui planifie, code et se relit seul manque de recul.
- Plusieurs agents sur un même dossier se marchent dessus : fichiers écrasés, tâches oubliées, questions perdues dans un chat.
- **AgoraMesh-MD** sépare exécution, contrôle et décision, comme dans une équipe projet, et trace chaque échange et chaque décision par écrit.
- Un ou plusieurs fournisseurs : **Anthropic / Claude**, **OpenAI / Codex**, **Google / Gemini**, chaque agent dans sa propre session.

## 2. Comment : une organisation

Vous (le **Chef de projet**) arbitrez ; les LLM exécutent, contrôlent et se passent le relais :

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

- Six rôles, **trois agents par défaut** : orchestrateur (aussi superviseur-planificateur), développeur, auditeur.
- Un nom unique par agent, une session par agent. Personne ne valide son propre travail.
- Confier l'**audit** à un autre fournisseur que le **développement** renforce la revue.

Rôles et droits : [`AGENTS.md`](AgoraMesh-MD/AGENTS.md) § 4 et § 5, organigramme détaillé : [`ORGANIGRAMME-AgoraMesh-MD.html`](ORGANIGRAMME-AgoraMesh-MD.html).

## 3. Avec quoi : méthode et process

1. **Cadrer** : le chef de projet fixe le besoin et tranche les points ouverts (`005-A-TRANCHER`).
2. **Découper** : l'orchestrateur prépare des lots courts et un handoff avec ses critères d'acceptation, puis les confie dans l'`INBOX`.
3. **Réaliser et relire** : le développeur code dans `Dev/` et demande la revue à l'auditeur, qui contrôle sans modifier le code (`REVIEW.md`).
4. **Valider** : après le `GO` de l'auditeur et votre feu vert (`APPROBATIONS.md`), l'orchestrateur commite et met à jour l'état du projet.

- **INBOX** (`100-equipe/010-INBOX.md`) : ajout seul, une entrée à champs par message ; tâche lue et attribuée = tâche traitée.
- **Veille** (`100-equipe/outil-veille-inbox/`) : rappelle à chaque agent ses tâches ouvertes, par hooks dans Claude Code et Codex, par règle dans Antigravity.
- **Garde-fous** : interdictions absolues en tête d'`AGENTS.md` (§ 12), arrêt d'urgence par `STOP.md`, aucun service payant sans décision écrite, régime D (irréversible) soumis au chef de projet.
- **Skills** par rôle dans `.agents/skills/` : émargement, réponse à une tâche, dispatch, revue croisée, archivage, suivi d'avancement.

## 4. Mise en place

- **Guide d'installation et de démarrage** : [`LISEZ-MOI.md`](AgoraMesh-MD/LISEZ-MOI.md). Le modèle à copier dans un projet est le **contenu** du dossier [`AgoraMesh-MD/`](AgoraMesh-MD/) ; ce `README.md` décrit le dépôt et n'en fait pas partie.
- **Règles de travail** : [`AGENTS.md`](AgoraMesh-MD/AGENTS.md) ; **version et historique** : [`VERSION`](AgoraMesh-MD/VERSION), [`CHANGELOG.md`](AgoraMesh-MD/CHANGELOG.md).
- Prérequis : Python 3.9 ou plus, pour l'outil de veille de l'`INBOX`.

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

Dans chaque hôte, garder le plugin **ou** les hooks du projet, pas les deux. Les deux voies n'offrent pas la même garantie : le plugin exécute ses propres copies des scripts, celles que l'hôte a fait approuver, alors que les hooks du projet exécutent les scripts du dossier du projet, qu'un agent du projet peut modifier. Détails, vérification, sécurité et limites : [`plugins/agoramesh/README.md`](plugins/agoramesh/README.md). Ses cas de test (`outils/tests_plugin.py`) sont rejoués par la même CI.

## Relecteurs

Le dépôt a été relu, aux commits `4d9415e` et `54bbb97`, par cinq modèles de cinq éditeurs. Chaque revue est signée et déposée dans [`REVUES/`](REVUES/README.md).

| Étiquette | Relecteur | Revue |
|---|---|---|
| `[Anthropic]-[Fable]-[5.2]` | Fable 5.2 (Anthropic) | [revue](REVUES/revue-Anthropic-Fable-5.2.md) |
| `[OpenAI]-[Astra]-[6.2]` | GPT-6.2 Astra (OpenAI) | [revue](REVUES/revue-OpenAI-Astra-6.2.md) |
| `[Google]-[Gemini]-[4-Neon]` | Gemini 4 Neon (Google) | [revue](REVUES/revue-Google-Gemini-4-Neon.md) |
| `[DeepSeek]-[DeepSeek]-[V4.1-Flash]` | DeepSeek V4.1 Flash (DeepSeek) | [revue](REVUES/revue-DeepSeek-DeepSeek-V4.1-Flash.md) |
| `[Xiaomi]-[MiMo]-[2.6-Flash]` | MiMo V2.6 Flash (Xiaomi) | [revue](REVUES/revue-Xiaomi-MiMo-2.6-Flash.md) |

Quatre relecteurs ont aussi écrit eux-mêmes une correction qu'ils avaient proposée, chacun dans sa pull request : GPT-6.2 Astra (#60, #64), Gemini 4 Neon (#61), DeepSeek V4.1 Flash (#62) et MiMo V2.6 Flash (#65). Mistral Medium a proposé la section « Démarrage rapide » (#68). Pour contribuer : [`CONTRIBUTING.md`](CONTRIBUTING.md) ; pour signaler une faille : [`SECURITY.md`](SECURITY.md).

## Licence

AgoraMesh-MD est distribué sous la licence **PolyForm Noncommercial 1.0.0** (identifiant SPDX `PolyForm-Noncommercial-1.0.0`) : voir [`LICENSE`](LICENSE), texte officiel en anglais, seul à faire foi.

En résumé, et sans remplacer le texte :

- **Permis, gratuitement** : tout usage personnel et privé (étude, essai, loisir, projets à vous) ; l'usage par une organisation caritative ou d'intérêt général, un établissement d'enseignement, un organisme public de recherche, de sécurité, de santé ou de protection de l'environnement, ou une administration, quelle que soit la source de son financement ; la modification et la redistribution, pour ces mêmes usages, avec le texte de la licence et la ligne `Required Notice:`.
- **Interdit** : tout usage à des fins commerciales (service payant, conseil, produit vendu, outil interne au service de l'activité d'une entreprise…). Un salarié qui s'en sert pour un projet personnel, hors de son travail, reste dans l'usage permis.
- Pour un usage commercial, demandez une licence à l'auteur : ouvrez une issue sur ce dépôt.

Ce n'est donc **pas** une licence « open source » au sens de l'Open Source Initiative : le code est visible et réutilisable, mais pas pour un usage commercial. Les versions publiées jusqu'au commit `dad08b3` inclus restent disponibles sous licence MIT, pour qui les a déjà comme pour qui les récupère dans l'historique ; la PolyForm Noncommercial s'applique à partir de la version suivante. Les fichiers d'un projet créé à partir du modèle et écrits par ce projet lui appartiennent ; les fichiers repris du modèle restent sous la présente licence, dont une copie, `AgoraMesh-MD/LICENSE-AgoraMesh-MD`, voyage avec eux.
