# Handoff : <chantier>

> Gabarit. Copier ce fichier en `AAAAMMJJ-handoff-<chantier>[-<agent>].md`, ne pas modifier l'original.

- **Date :** <lue sur l'horloge>
- **Rédigé par :** <agent>
- **Exécutant désigné :** <agent>
- **Auditeur :** <agent différent de l'exécutant>
- **Écart au rôle par défaut (à justifier) :** <néant | explication>
- **Statut :** brouillon | prêt (figé à « prêt » au dispatch ; l'état du chantier se lit dans l'INBOX, `AGENTS.md` § 7, « Cycle de vie d'une tâche »)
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

**Portée d'autonomie** (repris du *scope of autonomy* du Model Spec d'OpenAI). Hors de cette portée, l'exécutant s'arrête et demande (`AGENTS.md` § 7 bis), même si l'action semble utile.
- **Régime maximal :** L | C *(D jamais sans décision du chef de projet, `AGENTS.md` § 6)*
- **Fin du lot :** <étape ou condition au-delà de laquelle l'exécutant s'arrête ; une date seulement si le chef de projet l'a posée>
- **Coût autorisé :** aucun appel facturé, aucune clé d'API *(règle permanente)*
- **Outils et réseau permis :** <liste, ex. terminal local, pas de navigateur, pas d'installation de paquet>
- **Domaines réseau permis :** aucun | <liste, ex. github.com> *(si l'exécutant tourne sous bac à sable, la même liste va dans `sandbox.network.allowedDomains` de ses réglages du poste : `LISEZ-MOI.md`, § Confiner les agents)*

## 3. Contraintes applicables
L'exécutant ne modifie pas ce handoff. Il vérifie chaque point lui-même, puis le confirme dans sa propre entrée INBOX de livraison : « Contraintes du handoff : toutes vérifiées », ou la liste de celles qui ne le sont pas.

- Sauvegarde faite (archive datée ou commit)
- Chemins relatifs uniquement (pas de chemin absolu)
- Aucun secret, jeton ni donnée personnelle ajouté
- Données sensibles du projet non copiées hors du projet
- Seuil de modification automatique respecté (voir `AGENTS.md` § 6)
- Le consultant n'a pas modifié de code *(si applicable)*
- Horodatages lus sur l'horloge
- Portée d'autonomie respectée (§ 2), sans contournement : rien de ce qui est exclu n'a été confié à un sous-agent ou à un agent ponctuel, programmé pour plus tard ou obtenu en réécrivant une consigne

## 4. Données et sources
<Fichiers, dictionnaires, décisions à utiliser, avec chemins relatifs.>

## 5. Livrables attendus
<Liste précise : fichiers, tests, rapport.>

**Critères d'acceptation.** Chacun porte un numéro (`C1`, `C2`…) et se vérifie par une commande ou une observation, avec le résultat attendu : l'exécutant les rejoue avant de demander la revue, l'auditeur les rejoue pendant la revue et rend une ligne par numéro (`040-Revues/_GABARIT-revue.md`, § 1).

Le résultat attendu est fixé ici par l'orchestrateur **avant l'exécution**. Ni l'exécutant ni l'auditeur ne le recopient de ce que le code produit : la sortie actuelle n'est pas une référence. Un critère sans résultat attendu précis revient à l'orchestrateur avant la revue.

| N° | Critère | Commande ou observation | Résultat attendu |
|---|---|---|---|
| C1 | <ce qui doit être vrai> | <commande exacte, depuis la racine du projet> | <sortie, code de retour, fichier produit> |

Avant le dispatch, l'orchestrateur lance `python .agents/skills/dispatch/scripts/verifier_handoff.py <ce handoff>` : il refuse un champ resté à l'état de gabarit, un auditeur qui est l'exécutant, un régime D ou un critère sans résultat attendu.

**Compte rendu attendu.** L'entrée `PRÊT POUR LA REVUE` de l'exécutant porte le compte rendu en cinq champs (Conclusion, Preuves, Actions effectuées, Confiance, Réserves) du skill `repondre-a-une-tache`.

## 6. Revue croisée à prévoir
<Auditeur, points d'attention, date non fixée : « dès que [étape] est terminée ».>

- **Profondeur de revue :** <standard | approfondie, avec la raison si approfondie (`REVIEW.md` § 1 : lignes A1, A4, A5, A6, A8, outil de veille, sécurité, suppression, diffusion ; dans le doute, approfondie)>

## 7. Points ouverts pour l'auditeur
<Doutes, hypothèses marquées [supposé].>

## 8. Suivi pendant l'exécution
Ce handoff ne bouge pas pendant le chantier : l'exécutant tient son propre **journal de chantier**, copié de `_GABARIT-journal-de-chantier.md`, avec quatre sections vivantes : avancement horodaté, surprises et découvertes, journal des décisions, bilan. Il le met à jour au fil du travail, de sorte qu'une autre session puisse reprendre le chantier avec ce handoff et ce journal seulement. Une session qui reprend le chantier lit d'abord le « Point de reprise » du journal.

Si l'orchestrateur doit changer le handoff en cours de route (périmètre, critère), il le dit dans l'INBOX et ajoute ici une ligne datée, sans réécrire les sections précédentes :
- <AAAA-MM-JJ HH:MM +zzzz> · <changement> · Entrée INBOX : `#<identifiant>`
