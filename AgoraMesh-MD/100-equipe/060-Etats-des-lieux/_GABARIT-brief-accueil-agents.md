# Brief d'accueil : {{NOM_PROJET}}

> Gabarit. Copier en `AAAAMMJJ-brief-accueil-agents-<auteur>.md` à la création du projet.

- **Date :** {{DATE_CREATION}}
- **Rédigé par :** {{ORCHESTRATEUR}}
- **Statut :** brouillon, à valider par {{CHEF_DE_PROJET}}

## 1. Le projet en quelques lignes
{{DESCRIPTION_DU_PROJET_EN_CINQ_LIGNES}}

## 2. Les règles qui font échouer un chantier

1. **Écraser l'INBOX.** Elle se complète par ajout, jamais autrement.
2. **Écrire une date ou une heure sans lire l'horloge.**
3. **Fixer une échéance à un autre agent.** On écrit « dès que [étape] est terminée ».
4. **Cocher une case qu'on n'a pas exécutée.**
5. **Modifier le fichier d'un autre agent.** On crée son propre fichier et on renvoie vers l'original.
6. **Être exécutant et relecteur du même lot.**
7. **Présenter un `[supposé]` comme un fait.**
8. **Écrire un chemin absolu** dans un document : le projet peut changer de poste ou de lecteur.
9. **Copier des données sensibles hors du projet.**
10. **Déposer un secret, un jeton ou un mot de passe** dans `100-equipe/` ou le dépôt.
11. **Convertir les fins de ligne en masse** (un diff de 4 lignes devient un diff de tout le fichier).
12. **Laisser le consultant modifier le code** *(si la règle est retenue dans `AGENTS.md`)*.
13. **Laisser une tâche attribuée sans réponse.** Une tâche lue et attribuée est traitée : FAIT, EN COURS, BLOQUÉ ou refus motivé.
14. **Garder une question pour soi.** Toute question au chef de projet va dans `005-A-TRANCHER` et lui est posée aussitôt dans le chat, avec trois options.
15. **Écrire hors du projet** (sortie de compilation, environnement virtuel, temporaire).
16. **Réécrire un fichier commun sans instantané** : un émargement ou un ajout d'un autre agent peut disparaître.

## 3. Où trouver quoi

| Besoin | Fichier |
|---|---|
| Règles, rôles, droits | `AGENTS.md` |
| État courant du projet | `ETAT-DU-PROJET.md` |
| Registre des changements | `Log_Works.md` |
| Mes tâches ouvertes | `python 100-equipe/outil-veille-inbox/veille_inbox.py --agent "<Nom>"` |
| Fonctionnement d'équipe | `100-equipe/000-CHARTE-EQUIPE.md` |
| Échanges en cours | `100-equipe/010-INBOX.md` |
| Ce qui attend le chef de projet | `100-equipe/005-A-TRANCHER-CHEF-DE-PROJET.md` |
| Cadrage du projet | `100-equipe/000-Cadrage/` |
| Avis et audits | `100-equipe/020-Audits/` |
| Gabarits | `030-Handoffs/_GABARIT-*`, `040-Revues/_GABARIT-revue.md`, `090-Decisions/_GABARIT-*` |
| Code | `Dev/` |

## 4. Première journée
1. Lire dans l'ordre : `AGENTS.md`, `ETAT-DU-PROJET.md`, charte, INBOX, A-TRANCHER.
2. Émarger.
3. Se présenter dans l'INBOX en une entrée : rôle, limites, première vérification faite.
4. Lancer la veille avec son nom et traiter ses tâches ouvertes ; sinon attendre le dispatch de l'orchestrateur.
