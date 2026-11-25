# Sessions d'exemple

Sessions **fictives**, écrites à la main, pour `tests_extraire_session.py`. Jamais une vraie session ici (`AGENTS.md` § 9) : une vraie session contient les sorties de toutes les commandes et reste sur le poste.

- `codex-exemple.jsonl` : commande réussie, patch, commande en échec, tour interrompu, compactage, un type d'événement inconnu, une commande restée sans sortie.
- `claude-exemple.jsonl` : même parcours au format Claude Code (Bash, Edit, erreur, interruption, compactage, type inconnu).
- `format-inconnu.jsonl` : ni Codex ni Claude Code, doit être refusé.

Quand un IDE change son format, ajouter un exemple plutôt que modifier ceux-ci.
