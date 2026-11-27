---
name: dispatch
description: Confier un lot de travail dans AgoraMesh-MD, avec un handoff et une entrée INBOX de dispatch. À utiliser par l'orchestrateur avant toute exécution par le développeur ou un agent ponctuel, et pour l'arrêter, le suspendre ou le reprendre sur décision du chef de projet. Pas pour répondre à une tâche reçue (skill repondre-a-une-tache) ; seul l'orchestrateur confie un lot.
license: PolyForm-Noncommercial-1.0.0, voir LICENSE du dépôt reseauscope/AgoraMesh-MD
compatibility: Python 3.9 ou plus (veille_inbox.py)
---

# Dispatch d'un lot

Règles : `AGENTS.md` § 4 (sous-traitance, échange direct développeur et auditeur), § 6 (cycle d'un chantier, découpage en lots), charte § 3.1.

1. Vérifier l'état réel : relire l'INBOX, lister `030-Handoffs/` et `040-Revues/`, constater que le lot n'est pas déjà fait ou en cours. Si c'est le cas, le dire en une ligne avec la preuve.
2. Faire la sauvegarde (archive datée, ou commit s'il a reçu le feu vert).
3. Rédiger le handoff : copier `100-equipe/030-Handoffs/_GABARIT-handoff.md` en `AAAAMMJJ-handoff-<chantier>[-<agent>].md`. Nommer un exécutant et un auditeur différents ; périmètre exact (à créer, à modifier, interdit) ; portée d'autonomie (régime maximal, fin du lot, coût autorisé, outils permis) ; livrables ; critères d'acceptation avec commande et résultat attendu, s'ils sont prévus par le gabarit. Passer le statut à « prêt », puis lancer `python .agents/skills/dispatch/scripts/verifier_handoff.py 100-equipe/030-Handoffs/<handoff>.md` : tant qu'il liste un problème (code 1), corriger le handoff et relancer ; le dispatch attend le code 0. Ce que l'exécutant ne peut pas deviner va dans un champ, pas dans la prose : un fait laissé dans un paragraphe libre peut être oublié sans que rien ne le signale.
4. Écrire l'entrée de dispatch (skill `repondre-a-une-tache` pour le format) : `- à :` un seul nom, celui de l'exécutant désigné du handoff (`AGENTS.md` § 7). Deux exécutants : deux lots, deux handoffs, deux dispatchs, sur des fichiers disjoints ; `- cc :` l'auditeur, et le développeur dès qu'un agent ponctuel touche `Dev/` ; dans le corps, le chemin du handoff, les fichiers confiés et, pour un chantier de code, la liste d'étapes de `030-Handoffs/_GABARIT-etapes-coding.md`.
5. Ne pas relayer ensuite la revue : la demande de revue, le verdict et les corrections s'échangent directement entre l'exécutant et l'auditeur, vous en copie. Vous gardez le périmètre et le commit.
6. Ajouter une ligne à `Log_Works.md` (type `ORGA`).
7. Arrêter ou mettre en pause un lot déjà confié, sur décision du chef de projet donnée dans le chat : entrée avec `- répond à : #<identifiant du dispatch>`, `- à :` ses destinataires, et `- statut : ANNULÉ. <motif>` (la tâche est close pour tous), `SUSPENDU. <motif>` (elle sort des tâches à traiter) ou, plus tard, `REPRIS`. Le corps cite la décision (heure et canal). La veille n'applique ces statuts que si vous êtes l'orchestrateur déclaré dans `agents-ide.json` (clé `orchestrateur`) ; sinon elle les signale « sans effet ». L'entrée ne crée de tâche pour personne. Relancer la veille pour vérifier l'effet.

Ne pas faire : annuler ou suspendre un lot sans décision du chef de projet, nommer deux exécutants dans le même `à`, fixer une date ou une priorité (réservé au chef de projet), écrire le code, confier à un agent ponctuel des fichiers que le développeur modifie au même moment, commiter sans le GO de l'auditeur et le feu vert du chef de projet.

## Sous-traitance (règle d'AGENTS.md § 4)

Ce paragraphe fait partie d'`AGENTS.md` (§ 2) : il a son rang et ne change que comme lui. En cas d'écart, `AGENTS.md` prime.

- **Sous-traitance.** L'orchestrateur peut confier du code à un agent ponctuel. Chaque dispatch est tracé dans l'INBOX (agent, périmètre, fichiers concernés) avant l'exécution ; le chef de projet n'a pas à le valider au préalable. Dès que le dispatch touche `Dev/`, le développeur est en copie (`cc`) et les fichiers confiés sont ceux qu'il ne modifie pas au même moment. Le code d'un agent ponctuel est relu par l'auditeur, comme celui du développeur. S'il est resté dans `030-Chantiers/<agent>/`, c'est le développeur qui l'intègre dans `Dev/`, sur une entrée INBOX de l'orchestrateur, et l'auditeur relit la version intégrée.
