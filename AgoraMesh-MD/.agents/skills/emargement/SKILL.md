---
name: emargement
description: Émarger dans la charte de l'équipe AgoraMesh-MD avant sa première mission. À utiliser par tout agent qui arrive sur le projet, y compris un agent ponctuel, avant d'exécuter quoi que ce soit. Une fois par agent ; pas pour reprendre une session ni pour répondre à une tâche.
license: PolyForm-Noncommercial-1.0.0, voir LICENSE du dépôt reseauscope/AgoraMesh-MD
compatibility: Python 3.9 ou plus (veille_inbox.py)
---

# Émargement

Règle : `AGENTS.md` § 1 (un agent qui n'a pas émargé n'exécute aucune mission) et charte § 8.

1. Lire, dans cet ordre : `AGENTS.md` en entier, `ETAT-DU-PROJET.md`, `100-equipe/000-CHARTE-EQUIPE.md`, `100-equipe/010-INBOX.md` en entier, `100-equipe/005-A-TRANCHER-CHEF-DE-PROJET.md`.
2. Vérifier que votre nom est unique dans l'équipe et n'est pas réservé (`cc`, `Tous`, `équipe`, `all`), sans virgule, point-virgule, parenthèse ni deux-points (`AGENTS.md` § 4).
3. Lire l'heure sur l'horloge : `date "+%Y-%m-%d %H:%M %z"` (PowerShell : `Get-Date -Format "yyyy-MM-dd HH:mm zzz"`).
4. Dans la charte, § 8, remplir **votre seule ligne** : IDE, modèle, case cochée, date lue, documents lus. Un agent ponctuel ajoute sa propre ligne en fin de tableau. Ne touchez à aucune autre ligne.
5. Lancer la veille : `python 100-equipe/outil-veille-inbox/veille_inbox.py --agent "<votre nom>"`. Vérifier que la première ligne du rapport porte votre nom ; sinon, relancer la session avec `AGENT_NOM` (`LISEZ-MOI.md`, « Plusieurs agents dans le même IDE »).
6. Traiter vos tâches ouvertes avant toute autre (skill `repondre-a-une-tache`).

Ne pas faire : émarger pour un autre agent, émarger sans avoir lu les cinq documents, commencer une mission avant l'émargement.
