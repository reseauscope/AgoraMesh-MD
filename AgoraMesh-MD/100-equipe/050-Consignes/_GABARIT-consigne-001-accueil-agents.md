# Consigne 001 : accueil d'un agent

> Gabarit. Copier en `AAAAMMJJ-consigne-001-accueil-agents.md` à la création du projet.

- **Date :** {{DATE_CREATION}}
- **Rédigée par :** {{ORCHESTRATEUR}}, à valider par {{CHEF_DE_PROJET}}
- **Statut :** brouillon

## Principe : recevoir, travailler, rendre

### 1. Recevoir
1. Lire `AGENTS.md` (racine), puis `ETAT-DU-PROJET.md`, puis `100-equipe/000-CHARTE-EQUIPE.md`.
2. Lire `100-equipe/010-INBOX.md` en entier, puis `100-equipe/005-A-TRANCHER-CHEF-DE-PROJET.md`.
3. Lire `100-equipe/060-Etats-des-lieux/` (brief d'accueil), la note de cadrage de `100-equipe/000-Cadrage/` et le lexique du projet (`100-equipe/000-Cadrage/LEXIQUE.md`) : un terme du projet qu'on ne connaît pas ne se devine pas (charte § 4.14).
4. Émarger dans la charte (§ 8), sur sa propre ligne uniquement.
5. Lire la veille (elle se déclenche à la lecture de `AGENTS.md` ou de l'INBOX ; sinon `python 100-equipe/outil-veille-inbox/veille_inbox.py --agent "<Nom>"`) et **traiter d'abord les tâches qui vous sont attribuées** (`AGENTS.md` § 7). Sinon, attendre un dispatch de l'orchestrateur ou une demande du chef de projet. Aucune mission avant l'émargement.

### 2. Travailler
- Vérifier l'état réel avant de commencer : l'INBOX, les handoffs et revues existants, la date de modification des fichiers.
- Travailler dans son propre fichier, nommé avec son nom d'agent.
- Marquer chaque constat `[vérifié]` ou `[supposé]`.
- Lire l'horloge avant toute date ou heure écrite.
- Ne modifier ni supprimer le travail d'un autre agent.
- Toute sortie (compilation, environnement virtuel, temporaire) reste dans le dossier du projet.
- Une question pour le chef de projet : inscription dans `005-A-TRANCHER-CHEF-DE-PROJET.md` et question posée aussitôt dans le chat, avec trois options dont la première recommandée (`AGENTS.md` § 7 bis).
- S'arrêter, refuser une demande hors périmètre (par une entrée motivée, adressée à l'auteur de la demande) ou rendre vide est toujours permis.

### 3. Rendre
- Déposer le livrable au chemin convenu (handoff, revue, note) et ajouter une entrée à l'INBOX au format à champs (`AGENTS.md` § 7) : `- id :`, `- de :`, `- à :` sous le titre, et, si elle répond à une tâche, `- répond à : #<identifiant de la tâche>` et `- statut :`. Squelette prêt à remplir : `python 100-equipe/outil-veille-inbox/veille_inbox.py --agent "<Nom>" --modele-entree`.
- Indiquer le statut de la mission : **FAIT**, **BLOQUÉ** ou **EN COURS**, avec une preuve vérifiable (chemin, empreinte, sortie de commande).
- Ajouter une ligne à `Log_Works.md` pour tout changement de code, d'outillage ou d'organisation ; sa trace commence par le chantier, le lot et l'identifiant de l'entrée INBOX d'origine.
- Ne déclarer FAIT que ce qu'on a exécuté soi-même.

## Droits d'écriture par agent (à adapter)

Petite équipe : superviseur-planificateur et orchestrateur sont le même agent ; fusionner les deux premières lignes.

| Agent | Écriture |
|---|---|
| {{SUPERVISEUR}} (superviseur-planificateur) | `000-Cadrage/`, `ETAT-DU-PROJET.md` ; pas de code, pas de git |
| {{ORCHESTRATEUR}} (orchestrateur) | `100-equipe/` (handoffs, consignes, charte, archivage), git ; pas de code |
| {{DEVELOPPEUR}} (développeur) | `Dev/`, `030-Chantiers/{{DEVELOPPEUR}}/` ; pas de commit |
| {{AUDITEUR}} (auditeur) | `040-Revues/` ; lecture seule sur `Dev/` |
| {{CONSULTANT}} (consultant) | avis dans `040-Revues/` ou `020-Audits/` ; pas de modification de code *(règle à conserver ou retirer)* |
| Agents ponctuels | lecture seule sur `Dev/` ; écriture dans leur dossier `030-Chantiers/<agent>/` ; écriture dans `Dev/` seulement sur dispatch de l'orchestrateur tracé dans l'INBOX |
| Tous | ajout en fin de `010-INBOX.md`, `005-A-TRANCHER-CHEF-DE-PROJET.md` et `Log_Works.md` |

## Format de statut
```
- statut : FAIT | LOT CLOS | PRÊT POUR LA REVUE | REFUS | EN COURS | BLOQUÉ      (dans le bloc de champs)

Preuve : <chemin relatif, empreinte SHA-256, sortie de commande>                 (dans le corps)
Reste : <ce qui n'est pas fait, sans date butoir>
```

Le champ `répond à` ne porte que des identifiants, séparés par des virgules. Seuls `FAIT`, `LOT CLOS`, `PRÊT POUR LA REVUE` et `REFUS` closent une tâche pour la veille. Un commentaire vient après un point : `statut : FAIT. Tests passés.` et non `statut : FAIT (tests passés)`.

Pour relancer un agent en cours de projet : `050-Consignes/_GABARIT-consigne-002-reprise-session-agents.md`.
