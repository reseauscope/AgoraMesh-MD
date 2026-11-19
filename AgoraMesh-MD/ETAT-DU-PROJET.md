# ÉTAT DU PROJET : {{NOM_PROJET}}

- **Mis à jour :** {{DATE_CREATION}} par {{SUPERVISEUR}} (seul rédacteur)
- **À lire :** juste après `AGENTS.md`. Historique court des changements : `Log_Works.md`. Ce fichier donne l'état réel du moment ; en cas d'écart avec une décision, la décision prime. Mis à jour à chaque clôture de lot.

## Version
- **Actuelle :** {{A_RENSEIGNER}}
- **En préparation :** {{A_RENSEIGNER}} (décision <NNN>)

## Code
- `Dev/` : {{A_RENSEIGNER}} *(chaque ligne marquée [vérifié] ou [supposé])*
- Git : {{A_RENSEIGNER}} (branche, dernier commit, dépôt distant).
- Construction et tests : {{A_RENSEIGNER}} (outils et versions, nombre de tests passés).

## Équipe
Petite équipe : une seule ligne pour l'orchestrateur, qui est aussi superviseur-planificateur.

| Agent | Rôle | IDE | Émargé |
|---|---|---|---|
| {{SUPERVISEUR}} | Superviseur-planificateur | {{IDE_SUPERVISEUR}} | non |
| {{ORCHESTRATEUR}} | Orchestrateur, git | {{IDE_ORCHESTRATEUR}} | non |
| {{DEVELOPPEUR}} | Développeur | {{IDE_DEVELOPPEUR}} | non |
| {{AUDITEUR}} | Auditeur | {{IDE_AUDITEUR}} | non |
| {{CONSULTANT}} | Consultant, sans code | {{IDE_CONSULTANT}} | non |
| {{AGENT_PONCTUEL_1}} | Ponctuel *(une ligne par agent)* | | non |

## Chantiers
| Chantier | Exécutant | Auditeur | État |
|---|---|---|---|
| Instanciation du cadre | {{ORCHESTRATEUR}} | — | en cours |

## Défauts connus
- *(aucun relevé)*

## Veille
- Veille déclenchée à la lecture de `010-INBOX.md` ou `AGENTS.md` : hooks Claude Code (`.claude/settings.json`) et Codex (`.codex/hooks.json`, approuvés : oui / non), règle Antigravity (`.agents/rules/veille-inbox.md`, active : oui / non).
- Table IDE → agent : `100-equipe/outil-veille-inbox/agents-ide.json`.

## En attente du chef de projet
- Points `EN ATTENTE` de `100-equipe/005-A-TRANCHER-CHEF-DE-PROJET.md` : {{A_RENSEIGNER}} *(recopier les numéros et titres)*.
