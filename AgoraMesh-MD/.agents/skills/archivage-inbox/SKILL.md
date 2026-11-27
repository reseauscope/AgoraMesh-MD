---
name: archivage-inbox
description: Archiver les entrées closes de l'INBOX d'AgoraMesh-MD avec contrôle d'effet et preuve de conservation (rituel de remise au propre). À utiliser par l'orchestrateur quand l'INBOX dépasse le seuil (100 Ko ou 50 entrées par défaut), et au moins une fois par mois. Ne retire rien de l'actif sans feu vert du chef de projet ; pas pour supprimer une entrée ni pour clore une tâche.
license: PolyForm-Noncommercial-1.0.0, voir LICENSE du dépôt reseauscope/AgoraMesh-MD
compatibility: Python 3.9 ou plus (veille_inbox.py)
---

# Archivage de l'INBOX

Règle : `AGENTS.md` § 7, « Rituel de remise au propre ». C'est la seule exception à l'ajout seul. **Aucune suppression** : uniquement des déplacements tracés, et le retrait de l'actif attend le feu vert du chef de projet.

1. Vérifier que `equipe` dans `100-equipe/outil-veille-inbox/agents-ide.json` liste tous les membres, sans champ `{{…}}` ni nom réservé.
2. Instantané intégral : copier `100-equipe/010-INBOX.md` dans `100-equipe/099-INBOX-snapshots/` (nom daté, heure lue sur l'horloge).
3. Copie conforme des entrées closes vers `100-equipe/010-INBOX-archive-AAAA-MM.md`, octet pour octet, dans l'ordre d'origine.
4. Préparer l'actif prévu sur une **copie** de l'INBOX, sans toucher à l'original, puis lancer :
   `python 100-equipe/outil-veille-inbox/veille_inbox.py --controle-archivage <copie> --sauf "<chef de projet>"`
   Code 0 : aucun état de tâche ne change. Code 1 : remettre dans l'actif prévu la réponse (ou l'entrée `remplace`) dont dépend chaque écart signalé, et relancer jusqu'au code 0.
5. Preuve de conservation : pour chaque entrée de l'instantané, son empreinte SHA-256 se retrouve à l'identique dans l'archive ou dans l'actif prévu. Consigner le résultat.
6. Demander le feu vert au chef de projet, en joignant la sortie du contrôle et la preuve de conservation.
7. Après le feu vert seulement, et juste avant de remplacer : l'INBOX a pu recevoir des entrées depuis l'instantané, à commencer par celle qui consigne le feu vert. Lancer
   `python 100-equipe/outil-veille-inbox/veille_inbox.py --ajouts-depuis <instantané> --vers <actif prévu>`
   (l'outil écrit lui-même dans l'actif prévu : la redirection `>>` de PowerShell changerait l'encodage). Ne la lancer qu'une fois : une seconde fois, elle ajouterait les mêmes entrées, ce que l'étape 4 refuserait.
   Code 0 : rien de nouveau. Code 1 : les entrées arrivées depuis ont été ajoutées telles quelles à la fin de l'actif prévu ; relancer le contrôle de l'étape 4. Code 2 : l'INBOX ne commence plus par l'instantané ; ne rien remplacer, reprendre à l'étape 2.
8. Remplacer l'INBOX par l'actif prévu, ajouter une ligne `ORGA` à `Log_Works.md`, et relancer la veille pour vérifier que rien n'a changé.

Ne pas faire : retirer une entrée encore ouverte pour un membre, réécrire ou résumer une entrée, archiver sans instantané, retirer quoi que ce soit avant le feu vert.

## Membres contrôlés (règle d'AGENTS.md § 7)

Ce paragraphe fait partie d'`AGENTS.md` (§ 2) : il a son rang et ne change que comme lui. En cas d'écart, `AGENTS.md` prime.

La veille calcule l'état des tâches sur l'actif seul : retirer une réponse peut rouvrir la tâche qu'elle fermait. Les membres sont ceux de la liste `equipe` d'`agents-ide.json`, que l'orchestrateur tient à jour, plus les noms présents dans l'INBOX : un agent qui n'a encore rien écrit garde ainsi ses tâches adressées à `Tous`. Sans cette liste, si elle contient un champ non renseigné ou un nom réservé, ou si elle omet un nom présent dans l'INBOX (auteur, destinataire ou copie), le retrait d'une entrée adressée à `Tous` est refusé. Un agent absent à la fois de la liste et de l'INBOX échappe au contrôle : la liste se complète dès l'arrivée d'un agent. `--sauf` ne vaut que pour le destinataire nommé ; les autres restent contrôlés.
