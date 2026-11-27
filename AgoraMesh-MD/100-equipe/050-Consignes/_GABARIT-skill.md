# Gabarit : ajouter un skill au projet

> Pour l'orchestrateur ou le superviseur-planificateur qui ajoute une procédure pas à pas. Un skill applique `AGENTS.md` sans le changer (§ 2 et § 6) ; une règle nouvelle passe d'abord par `AGENTS.md` (§ 13). Format : spécification Agent Skills (agentskills.io/specification), lue par Codex et Claude Code. Ce gabarit vit ici, et non dans `.agents/skills/`, parce que Codex chargerait comme un skill tout dossier placé là.

## 1. Les trois fichiers à toucher

Un skill qui manque à l'un d'eux fait échouer `outils/tests_suivi_avancement.py` et `outils/tests_skills.py`.

1. **La source**, lue par Codex : `.agents/skills/nom-du-skill/SKILL.md` (et, au besoin, `scripts/` ou `references/` dans le même dossier).
2. **Le renvoi**, lu par Claude Code : `.claude/skills/nom-du-skill/SKILL.md`, même `name` et même `description` que la source, mot pour mot.
3. **La table d'`AGENTS.md` § 6** (« Procédures (skills) ») : une ligne `| \`nom-du-skill\` | qui | quand, obligatoirement |`. `AGENTS.md` doit rester sous 30 000 octets (`outils/tests_agents_md.py`) : une ligne courte, pas plus.

Ajouter aussi les cas de déclenchement du skill dans `.agents/skills/cas-declenchement.json` (§ 4).

## 2. En-tête de la source

```yaml
---
name: nom-du-skill
description: Faire telle chose dans AgoraMesh-MD, avec tel résultat. À utiliser par tel rôle quand tel moment arrive. Pas pour tel cas voisin (skill autre-skill).
license: PolyForm-Noncommercial-1.0.0, voir LICENSE du dépôt reseauscope/AgoraMesh-MD
---
```

La ligne `license` ci-dessus est celle des skills du modèle : un skill écrit pour un projet instancié porte la licence de ce projet.

Règles de l'en-tête (contrôlées par `outils/tests_skills.py`) :

- `name` : 64 caractères au plus, minuscules non accentuées, chiffres et tirets, sans tiret en tête, en fin ou doublé ; égal au nom du dossier.
- `description` : une seule ligne, de 1 à 1 024 caractères, sans chevrons. Elle dit **quoi**, **qui et quand** (avec les mots du chef de projet), et **quand s'abstenir** (« Pas pour… »). C'est le seul texte qu'un agent lit avant de choisir le skill.
- **Dans une valeur sans guillemets, ni « : » suivi d'une espace, ni « # » précédé d'une espace.** La typographie française met une espace avant et après les deux-points : « Faire le point : vérifier » est refusé par un lecteur YAML, et « voir #3 » est coupé en « voir ». Le test refuse aussi une valeur que YAML lit comme un booléen, un nombre ou une date (`oui` passe, `yes`, `3.9` ou `2026-11-25` seuls non). Reformuler, ou mettre toute la valeur entre guillemets droits.
- `license` (imposé par le test) ; `compatibility` (500 caractères au plus, imposé dès que le skill lance un script ou la veille) (« Python 3.9 ou plus (veille_inbox.py) »). Pas de bloc sur plusieurs lignes (`>` ou `|`), pas de `metadata`.

## 3. En-tête et corps du renvoi

```yaml
---
name: nom-du-skill
description: (la même que la source, mot pour mot)
---
```

Corps, mot pour mot :

> Ce skill est tenu dans `.agents/skills/nom-du-skill/SKILL.md`, source unique partagée avec Codex. Lire ce fichier en entier et suivre ses étapes.

Le renvoi peut ajouter les champs propres à Claude Code, `argument-hint` et `allowed-tools`. `allowed-tools` ne pré-autorise que des lectures et des commandes précises (voir le renvoi de `suivi-avancement`) : jamais `Bash` seul, `Edit` ni `Write`.

## 4. Corps de la source

Plan commun aux skills du modèle :

1. Un titre, puis une ligne **Règles :** qui cite les paragraphes d'`AGENTS.md` appliqués.
2. Les étapes, numérotées, à l'impératif, chacune avec la commande ou le fichier qu'elle touche. Dire pourquoi une étape compte quand ce n'est pas évident, plutôt qu'empiler des obligations.
3. **Ne pas faire :** les gestes interdits à ce moment-là.
4. Un passage qui porte une règle d'`AGENTS.md` est titré « (règle d'AGENTS.md § n) » : il prend le rang 2 et ne change que comme `AGENTS.md`.

Moins de 500 lignes. Un détail long va dans `references/`, à un seul niveau depuis `SKILL.md`, avec un renvoi qui dit quand le lire. Chemins des fichiers du projet : depuis la racine du projet ; fichiers du skill : depuis le dossier du skill.

Cas de déclenchement (`.agents/skills/cas-declenchement.json`) : au moins trois demandes qui doivent déclencher le skill et trois demandes voisines qui ne le doivent pas, avec le skill qui convient à la place (`plutot`), ou `aucun`. L'auditeur s'en sert pour relire un changement de description. Ils ne sont pas rejoués par un modèle : une mesure automatique consommerait des jetons, ce qui demande une décision du chef de projet (`AGENTS.md` § 12).
