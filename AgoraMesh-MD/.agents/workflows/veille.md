---
description: Veille de l'INBOX et traitement des tâches attribuées (consigne 002)
---

1. Lancer `python 100-equipe/outil-veille-inbox/veille_inbox.py --ide antigravity`.
2. Relire dans `100-equipe/010-INBOX.md` chaque entrée signalée.
3. Traiter les tâches ouvertes, une après l'autre, dans l'ordre du fichier ; déposer chaque livrable au chemin convenu.
4. Ajouter pour chacune une entrée INBOX signée, dont le titre se termine par un identifiant (`veille_inbox.py --agent "<Nom>" --nouvel-id`) : `Répond à : #<identifiant>`, `Statut : FAIT | LOT CLOS | PRÊT POUR LA REVUE | REFUS | EN COURS | BLOQUÉ`, preuve, reste.
5. Poser dans le chat les points `EN ATTENTE` ouverts par vous (`AGENTS.md` § 7 bis).
6. Relancer la commande de l'étape 1 pour vérifier qu'aucune tâche n'est arrivée entre-temps.
