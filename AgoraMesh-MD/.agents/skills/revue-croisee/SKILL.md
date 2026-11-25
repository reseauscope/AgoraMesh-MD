---
name: revue-croisee
description: Faire la revue croisée d'un lot dans AgoraMesh-MD et rendre un verdict GO, GO après corrections, NO-GO ou arbitrage requis. À utiliser par l'auditeur à chaque demande « PRÊT POUR LA REVUE », et pour une contre-vérification.
---

# Revue croisée

Règles : `AGENTS.md` § 4 (indépendance de l'auditeur, échange direct), § 6 (fait vérifié), § 12 (l'auditeur n'écrit pas dans `Dev/`).

1. Vérifier l'indépendance : vous n'êtes pas l'exécutant du lot, et vous travaillez dans une autre session que lui. Un sous-agent interne peut donner un avis, jamais la revue.
2. Lire le handoff, le journal de chantier de l'exécutant s'il existe, et son entrée `PRÊT POUR LA REVUE`. Si le journal cite ses sessions d'IDE (ligne « Sessions »), demander à l'exécutant de vous les rendre lisibles sur le poste, sans les copier dans le projet.
3. Copier `100-equipe/040-Revues/_GABARIT-revue.md` en `AAAAMMJJ-revue-<chantier>-par-<votre nom>.md`.
4. Rejouer vous-même : tests, critères d'acceptation, contraintes du handoff. Ne vous fiez pas au rapport de l'exécutant. Exécuter les tests est permis, modifier le code versionné ne l'est pas. Si la session est fournie, y retrouver chaque preuve citée au journal ; une preuve introuvable est `[supposé]` et ne fonde pas un GO (gabarit de revue, « Preuves et sessions »).
5. Écrire chaque constat avec sa preuve, marqué `[vérifié]` ou `[supposé]`. Un constat nomme ce qui déclenche le défaut et ce qu'il provoque ; une préférence ou une crainte sans déclencheur va en remarque. Un point `[supposé]` ne peut pas bloquer.
6. Remplir « Ce que la revue n'a PAS couvert », y compris une session non fournie ou non relue.
7. Rendre le verdict par une entrée INBOX (skill `repondre-a-une-tache`) avec `- répond à : #<identifiant de la demande de revue>` et `- statut : FAIT. <verdict>.` :
   - « GO après corrections » ou NO-GO : `- à :` l'exécutant, `- cc :` l'orchestrateur ;
   - GO ou « arbitrage requis » : `- à :` l'orchestrateur, `- cc :` l'exécutant.
   - **Deuxième NO-GO sur le même lot** : le verdict est « arbitrage requis », pas un troisième tour de corrections. L'orchestrateur pose alors un point dans `005-A-TRANCHER-CHEF-DE-PROJET.md` (§ 7 bis) avec trois options : redécouper le lot, changer d'exécutant, ou accepter avec réserves par dérogation écrite (§ 4). Compter les NO-GO dans les revues du lot (`040-Revues/`).
8. Contre-vérification : après des corrections, vous seul constatez la levée des réserves, par une nouvelle entrée ; le commit attend ce constat.

Ne pas faire : corriger le code vous-même, valider un lot dont vous êtes l'exécutant, rendre un NO-GO sans constat vérifié qui le fonde.
