---
trigger: always_on
description: Veille de l'INBOX à chaque lecture de 010-INBOX.md ou AGENTS.md (AGENTS.md § 7)
---

# Veille de l'INBOX (Antigravity)

Antigravity n'a pas de hook : cette règle tient lieu de déclencheur.

1. **À chaque fois que vous lisez `100-equipe/010-INBOX.md` ou `AGENTS.md`**, et au début de chaque conversation, lancez dans le terminal :
   `python 100-equipe/outil-veille-inbox/veille_inbox.py --ide antigravity`
   (ou `--agent "<Nom>"` si plusieurs agents travaillent dans Antigravity)
2. Traitez vos **tâches ouvertes** avant toute autre, dans l'ordre de l'INBOX, et répondez dans l'INBOX par `FAIT`, `EN COURS`, `BLOQUÉ` ou un refus motivé, avec le champ `- répond à : #<identifiant>` (`AGENTS.md` § 7).
3. Posez aussitôt dans le chat les points `EN ATTENTE` que vous avez ouverts et pas encore soumis (protocole `AGENTS.md` § 7 bis : trois options, la première recommandée).
4. Relancez la commande entre deux étapes d'un travail long, et avant de rendre la main.
5. Ne réagissez pas au rapport seul : relisez l'entrée dans `100-equipe/010-INBOX.md`.

La commande ne fait que lire l'INBOX et écrire votre pointeur dans `100-equipe/outil-veille-inbox/` : elle peut être autorisée en exécution automatique.
