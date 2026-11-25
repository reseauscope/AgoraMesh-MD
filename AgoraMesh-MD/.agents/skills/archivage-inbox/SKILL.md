---
name: archivage-inbox
description: Archiver les entrées closes de l'INBOX d'AgoraMesh-MD avec contrôle d'effet et preuve de conservation. À utiliser par l'orchestrateur quand l'INBOX dépasse le seuil (100 Ko ou 50 entrées par défaut), et au moins une fois par mois.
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
7. Après le feu vert seulement : remplacer l'INBOX par l'actif prévu, ajouter une ligne `ORGA` à `Log_Works.md`, et relancer la veille pour vérifier que rien n'a changé.

Ne pas faire : retirer une entrée encore ouverte pour un membre, réécrire ou résumer une entrée, archiver sans instantané, retirer quoi que ce soit avant le feu vert.
