---
name: suivi-avancement
description: Faire un point d'avancement vérifié du plan d'action d'un projet AgoraMesh-MD (100-equipe/000-Cadrage/PLAN_ACTION.md) en confrontant chaque tâche à l'état réel du dépôt, puis donner le pourcentage vérifié, le reste à faire estimé et les points clés restants avec prérequis et risques. À utiliser par le superviseur-planificateur quand le chef de projet demande où en est le plan, et à la clôture d'un lot avant la mise à jour d'ETAT-DU-PROJET.md. Un autre agent ne l'utilise qu'en lecture (--dry-run) ; pas pour fixer une date de fin ni pour modifier l'INBOX.
argument-hint: "[chemin du plan] [--dry-run]"
allowed-tools: Read, Grep, Glob, Bash(git status:*), Bash(git log:*), Bash(git branch --list:*), Bash(gh pr list:*), Bash(gh pr view:*), Bash(python .agents/skills/suivi-avancement/scripts/plan_stats.py:*), Bash(python3 .agents/skills/suivi-avancement/scripts/plan_stats.py:*)
---

Ce skill est tenu dans `.agents/skills/suivi-avancement/SKILL.md`, source unique partagée avec Codex. Lire ce fichier en entier et suivre ses étapes.

Arguments reçus : `$ARGUMENTS`

Lancement planifié (`/loop`, tâche planifiée) : depuis Claude Code 2.1.325, ce skill s'arrête sur une confirmation avant de tourner, parce qu'il déclare `allowed-tools`. Pour un point sans surveillance, le chef de projet ajoute lui-même `Skill(suivi-avancement)` à `permissions.allow` de ses réglages ; sinon, la confirmation reste.
