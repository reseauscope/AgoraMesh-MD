# Handoff : <chantier>

> Gabarit. Copier ce fichier en `AAAAMMJJ-handoff-<chantier>[-<agent>].md`, ne pas modifier l'original.

- **Date :** <lue sur l'horloge>
- **Rédigé par :** <agent>
- **Exécutant désigné :** <agent>
- **Auditeur :** <agent différent de l'exécutant>
- **Écart au rôle par défaut (à justifier) :** <néant | explication>
- **Statut :** brouillon | prêt | en exécution | en revue | clos
- **Demande d'origine :** <entrée INBOX, décision du chef de projet, note de cadrage>
- **Journal de l'exécutant :** `030-Handoffs/AAAAMMJJ-journal-<chantier>-<agent>.md` (créé par l'exécutant à partir de `_GABARIT-journal-de-chantier.md`, voir § 8)

## 1. Objectif
<Une phrase, exprimée en bénéfice concret pour le projet.>

## 2. Périmètre exact
- **À créer :**
- **À modifier :**
- **Ressources à consulter (chemins relatifs) :**
- **Interdit dans ce chantier :**
- **Nombre de fichiers touchés (estimé) :**

## 3. Contraintes applicables
L'exécutant ne modifie pas ce handoff. Il vérifie chaque point lui-même, puis le confirme dans sa propre entrée INBOX de livraison : « Contraintes du handoff : toutes vérifiées », ou la liste de celles qui ne le sont pas.

- Sauvegarde faite (archive datée ou commit)
- Chemins relatifs uniquement (pas de chemin absolu)
- Aucun secret, jeton ni donnée personnelle ajouté
- Données sensibles du projet non copiées hors du projet
- Seuil de modification automatique respecté (voir `AGENTS.md` § 6)
- Le consultant n'a pas modifié de code *(si applicable)*
- Horodatages lus sur l'horloge

## 4. Données et sources
<Fichiers, dictionnaires, décisions à utiliser, avec chemins relatifs.>

## 5. Livrables attendus
<Liste précise : fichiers, tests, rapport.>

**Critères d'acceptation.** Chacun se vérifie par une commande ou une observation, avec le résultat attendu : l'exécutant les rejoue avant de demander la revue, l'auditeur les rejoue pendant la revue.

| Critère | Commande ou observation | Résultat attendu |
|---|---|---|
| <ce qui doit être vrai> | <commande exacte, depuis la racine du projet> | <sortie, code de retour, fichier produit> |

## 6. Revue croisée à prévoir
<Auditeur, points d'attention, date non fixée : « dès que [étape] est terminée ».>

## 7. Points ouverts pour l'auditeur
<Doutes, hypothèses marquées [supposé].>

## 8. Suivi pendant l'exécution
Ce handoff ne bouge pas pendant le chantier : l'exécutant tient son propre **journal de chantier**, copié de `_GABARIT-journal-de-chantier.md`, avec quatre sections vivantes : avancement horodaté, surprises et découvertes, journal des décisions, bilan. Il le met à jour au fil du travail, de sorte qu'une autre session puisse reprendre le chantier avec ce handoff et ce journal seulement. Une session qui reprend le chantier lit d'abord le « Point de reprise » du journal.

Si l'orchestrateur doit changer le handoff en cours de route (périmètre, critère), il le dit dans l'INBOX et ajoute ici une ligne datée, sans réécrire les sections précédentes :
- <AAAA-MM-JJ HH:MM +zzzz> · <changement> · Entrée INBOX : `#<identifiant>`
