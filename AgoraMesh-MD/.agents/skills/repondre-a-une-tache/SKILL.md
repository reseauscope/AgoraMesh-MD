---
name: repondre-a-une-tache
description: Écrire une entrée dans l'INBOX d'AgoraMesh-MD, en particulier pour répondre à une tâche attribuée (FAIT, EN COURS, BLOQUÉ, REFUS, PRÊT POUR LA REVUE). À utiliser par tout agent avant chaque ajout dans 100-equipe/010-INBOX.md.
---

# Répondre à une tâche dans l'INBOX

Règle : `AGENTS.md` § 7. L'INBOX se complète par ajout seul, en fin de fichier.

1. Relancer la veille : `python 100-equipe/outil-veille-inbox/veille_inbox.py --agent "<votre nom>"`, puis relire dans l'INBOX l'entrée d'origine (le rapport n'est qu'un index). Noter son identifiant, entre crochets dans le rapport.
2. Obtenir le squelette, avec l'heure lue sur l'horloge et un identifiant neuf :
   `python 100-equipe/outil-veille-inbox/veille_inbox.py --agent "<votre nom>" --modele-entree`
3. Remplir le bloc de champs, juste sous le titre, sans ligne vide entre les champs :
   - `- à :` les destinataires, séparés par des virgules (chacun reçoit une tâche) ; `- cc :` les copies, ou retirer la ligne.
   - `- répond à : #<identifiant de la tâche>` ; plusieurs tâches : identifiants séparés par des virgules.
   - `- statut :` un seul libellé. `FAIT`, `LOT CLOS`, `PRÊT POUR LA REVUE`, `REFUS` closent la tâche ; `EN COURS`, `BLOQUÉ` la laissent ouverte. Un commentaire vient après un point : `FAIT. Tests passés.` Qui écrit quel statut, et ce qu'il clôt : `AGENTS.md` § 7, « Cycle de vie d'une tâche ».
   - Retirer toute ligne laissée `<…>` : sinon l'entrée est « à vérifier » et ne clôt rien.
4. Écrire le corps : faits marqués `[vérifié]` ou `[supposé]`, preuve (commande et sortie, chemin relatif, empreinte), ce qui reste. Pour `BLOQUÉ` : ce qui manque et qui peut débloquer. Pour `REFUS` : `- à :` l'auteur de l'entrée refusée, jamais seulement en copie (`AGENTS.md` § 7) ; dans le corps, pourquoi, et quel rôle devrait la recevoir si vous le savez.
5. Ajouter l'entrée en fin de fichier, sous le dernier `---`, signature seule sur la dernière ligne, puis `---`.
6. Relancer la veille : la tâche ne doit plus figurer parmi vos tâches ouvertes (ou figurer « en cours » si le statut n'est pas final). Si l'entrée est signalée hors format ou « à vérifier », écrire une nouvelle entrée correcte, sans modifier la première.

Ne pas faire : modifier une entrée existante, déclarer FAIT ce que vous n'avez pas exécuté, répondre par le silence (un refus se motive avec `REFUS`), écrire une date sans lire l'horloge, mettre un secret dans l'INBOX.
