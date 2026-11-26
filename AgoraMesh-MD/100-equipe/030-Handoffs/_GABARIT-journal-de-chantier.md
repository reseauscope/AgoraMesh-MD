# Journal de chantier : <chantier> · <agent>

> Gabarit. L'exécutant d'un handoff copie ce fichier en `AAAAMMJJ-journal-<chantier>-<agent>.md`, dans `030-Handoffs/`, dès qu'il commence le chantier ; ne pas modifier l'original. **Ce journal est le sien** : lui seul l'écrit (`AGENTS.md` § 6, non-modification du travail d'autrui). Le handoff de l'orchestrateur reste inchangé.
>
> **But : qu'une autre session reprenne le chantier avec ce journal et le handoff, sans rien d'autre.** Une session peut s'arrêter à tout moment (limite de contexte, relance du chef de projet, changement d'IDE) : le journal se tient à jour **pendant** le travail, pas à la fin.
>
> Règles d'écriture :
> - Les sections 1 à 3 se complètent par ajout, une ligne par fait, horodatée sur l'horloge (`AGENTS.md` § 8). Une ligne fausse ne s'efface pas : une nouvelle ligne la corrige.
> - Chaque constat est marqué `[vérifié]` ou `[supposé]` (`AGENTS.md` § 6), avec sa preuve : commande et sortie, chemin relatif, empreinte.
> - **À chaque reprise** (consigne 002) : ajouter sa ligne à « Sessions », lire le Point de reprise, lancer le contrôle de départ, repartir de l'état du dossier. Un contrôle de départ en échec que la session précédente n'avait pas noté va en « Surprises » ; le chantier passe `BLOQUÉ` dans l'INBOX avant toute autre modification. Ne pas rejouer un constat marqué `[vérifié]` ci-dessous, sauf si un fichier qu'il couvre a changé depuis le commit de départ de la session qui l'a établi (`git diff --stat <commit> -- <fichiers>`).
> - Le journal ne remplace pas l'INBOX : chaque étape faite donne toujours une entrée signée (`_GABARIT-etapes-coding.md`), qui renvoie à ce journal.

- **Handoff :** `030-Handoffs/<fichier du handoff>`
- **Demande d'origine :** `#<identifiant de l'entrée INBOX du dispatch>`
- **Exécutant :** <agent> · **Auditeur :** <agent>
- **Sessions :** <une ligne par session de travail, ajoutée à chaque reprise (la *n*-ième ligne est la reprise n° *n*) : poste · IDE · identifiant de session · commit de départ · contrôle de départ (résultat des commandes des critères du handoff, § 5, qui sont des tests ou des contrôles automatiques, lancées une fois avant toute modification, par exemple `527 OK` ou `2 échecs : C3` ; `git status` propre ou non s'il n'y a pas de tests). Un changement de poste ou d'IDE se voit ainsi d'une ligne à l'autre. Pas de chemin : l'identifiant suffit pour retrouver le fichier sur le poste. La session reste sur le poste (`AGENTS.md` § 9).>
- **Point de reprise :** <une phrase, tenue à jour : où en est le chantier et quelle est la prochaine action concrète>

## 1. Avancement

Une ligne par pas accompli, ou par pas partiellement accompli (dire alors ce qui reste). Les pas suivent les livrables et les critères d'acceptation du handoff.

| Date et heure | Pas | État | Preuve |
|---|---|---|---|
| <AAAA-MM-JJ HH:MM +zzzz> | <ce qui a été fait> | fait / partiel : <reste> | <commande et résultat, chemin> |

## 2. Surprises et découvertes

Ce que le handoff ne prévoyait pas : comportement inattendu, bogue rencontré, hypothèse démentie, contrainte de l'environnement. Chacune avec sa preuve et son effet sur le chantier. Un écart au handoff ou au cadrage est aussi signalé dans l'INBOX (`AGENTS.md` § 3) ; une question qui demande l'arbitrage du chef de projet suit le § 7 bis.

- <AAAA-MM-JJ HH:MM +zzzz> · <constat> [vérifié | supposé] · Preuve : <…> · Effet : <…>

## 3. Journal des décisions

Les choix faits par l'exécutant **dans son périmètre** (structure du code, nommage, ordre des pas, solution retenue entre deux possibles), pour que la session suivante ne les remette pas en cause sans raison. Une décision qui dépasse le périmètre du handoff n'est pas prise ici : elle va au chef de projet (§ 7 bis) ou à l'orchestrateur (INBOX).

- <AAAA-MM-JJ HH:MM +zzzz> · Décision : <…> · Raison : <…> · Alternatives écartées : <…>

## 4. Bilan

Rempli à la demande de revue (`PRÊT POUR LA REVUE`), complété après la levée des réserves. L'auditeur le lit après s'être fait sa propre lecture du diff, pour y chercher ce qu'il a manqué (`REVIEW.md` § 1).

- **Livré :** <fichiers créés ou modifiés, chemins relatifs>
- **Candidat livré :** commit de base `<empreinte courte>` ; empreinte SHA-256 de chaque fichier livré, ou empreinte unique donnée par `python 100-equipe/outil-veille-inbox/veille_inbox.py --empreinte-candidat <base>` (`git diff` et fichiers non suivis, hors INBOX, revues et `Log_Works.md`). La même empreinte figure dans l'entrée `PRÊT POUR LA REVUE` ; elle change à chaque correction.
- **Sessions :** <reprendre la ligne d'en-tête ; elle figure aussi dans le corps de l'entrée `PRÊT POUR LA REVUE`, pas dans son bloc de champs.>
- **Critères d'acceptation :** tableau recopié du § 5 du handoff **dès la création du journal**, une ligne par critère, toutes à « non rejoué ». Une ligne ne change d'état qu'avec la commande lancée et sa sortie. Pas de `PRÊT POUR LA REVUE` tant qu'une ligne reste « non rejoué » sans raison écrite.

  | Critère | Commande lancée | Résultat obtenu | État |
  |---|---|---|---|
  | C1 | | | non rejoué / conforme / échec / impossible à rejouer |
- **Écarts au handoff :** <néant | lesquels, et pourquoi>
- **Reste à faire, limites connues :** <…>
- **Leçons pour les prochains lots :** <…>
