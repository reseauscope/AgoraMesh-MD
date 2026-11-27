---
name: revue-croisee
description: Faire la revue croisée d'un lot dans AgoraMesh-MD et rendre un verdict GO, GO après corrections, NO-GO ou arbitrage requis. À utiliser par l'auditeur à chaque demande « PRÊT POUR LA REVUE », et pour une contre-vérification. Pas pour corriger le lot relu ni pour relire son propre travail.
license: PolyForm-Noncommercial-1.0.0, voir LICENSE du dépôt reseauscope/AgoraMesh-MD
---

# Revue croisée

Règles : `AGENTS.md` § 4 (indépendance de l'auditeur, échange direct), § 6 (fait vérifié), § 12 (l'auditeur n'écrit pas dans `Dev/`).

1. Vérifier l'indépendance : vous n'êtes pas l'exécutant du lot, et vous travaillez dans une autre session que lui. Un sous-agent interne peut donner un avis, jamais la revue ; lancé neuf, jamais en copie de votre session, il reçoit les pièces, pas votre conclusion (`REVIEW.md` § 1).
2. Lire le handoff et l'entrée `PRÊT POUR LA REVUE` (candidat, empreinte), puis le diff, et se faire sa propre lecture **avant** le bilan et le reste du journal de chantier de l'exécutant : partir de son résumé, c'est hériter de ses erreurs de lecture (`REVIEW.md` § 1). Lire ensuite le compte rendu en cinq champs qui ouvre l'entrée (skill `repondre-a-une-tache`), puis le journal, s'il existe. Un champ du compte rendu absent ou vide n'est pas comblé par déduction : la revue le note comme une remarque, traite le compte rendu comme de confiance basse et rejoue elle-même ce qu'il aurait dû prouver. Une demande sans compte rendu du tout suit la même règle : tous ses champs sont absents. Si le journal cite ses sessions d'IDE (ligne « Sessions »), demander à l'exécutant de vous les rendre lisibles sur le poste, sans les copier dans le projet.
3. Relire `REVIEW.md` (classes de constats) et la ligne d'`APPROBATIONS.md` qui s'applique au lot. Copier `100-equipe/040-Revues/_GABARIT-revue.md` en `AAAAMMJJ-revue-<chantier>-par-<votre nom>.md`.
4. Rejouer vous-même : tests, critères d'acceptation, contraintes du handoff. Ne vous fiez pas au rapport de l'exécutant. Exécuter les tests est permis, modifier le code versionné ne l'est pas. Si la session est fournie, y retrouver chaque preuve citée au journal ; une preuve introuvable est `[supposé]` et ne fonde pas un GO (gabarit de revue, « Preuves et sessions »).
5. Écrire chaque constat avec sa preuve, marqué `[vérifié]` ou `[supposé]`. Un constat nomme ce qui déclenche le défaut et ce qu'il provoque ; une préférence ou une crainte sans déclencheur va en remarque. Un point `[supposé]` ne peut pas bloquer.
6. Remplir « Ce que la revue n'a PAS couvert », y compris une session non fournie ou non relue.
7. Rendre le verdict par une entrée INBOX (skill `repondre-a-une-tache`) avec `- répond à : #<identifiant de la demande de revue>` et `- statut : FAIT. <verdict>.` :
   - « GO après corrections » ou NO-GO : `- à :` l'exécutant, `- cc :` l'orchestrateur ;
   - GO ou « arbitrage requis » : `- à :` l'orchestrateur, `- cc :` l'exécutant.
   - **Deuxième NO-GO sur le même lot** : le verdict est « arbitrage requis », pas un troisième tour de corrections. L'orchestrateur pose alors un point dans `005-A-TRANCHER-CHEF-DE-PROJET.md` (§ 7 bis) avec trois options : redécouper le lot, changer d'exécutant, ou accepter avec réserves par dérogation écrite (§ 4). Compter les NO-GO dans les revues du lot (`040-Revues/`).
8. Contre-vérification : après des corrections, vous seul constatez la levée des réserves, par une nouvelle entrée ; le commit attend ce constat. Partez de la réponse de l'exécutant, une ligne par constat corrigé (fichiers changés, comment l'annuler, `REVIEW.md` § 4) : une correction qui n'y figure pas n'est pas couverte, et une ligne sans « comment l'annuler » se fait compléter avant de relire.

Ne pas faire : corriger le code vous-même, valider un lot dont vous êtes l'exécutant, rendre un NO-GO sans constat vérifié qui le fonde.

## Règles de la revue (règle d'AGENTS.md § 4 et § 6)

Ce paragraphe fait partie d'`AGENTS.md` (§ 2) : il a son rang et ne change que comme lui. En cas d'écart, `AGENTS.md` prime.

- **Échange direct entre développeur et auditeur.** Le développeur adresse sa demande de revue à l'auditeur, par une entrée `Statut : PRÊT POUR LA REVUE` qui répond au dispatch, avec l'orchestrateur en copie (`cc`) ; le corps donne le candidat à relire : commit de base et empreinte SHA-256 des fichiers livrés (ou celle de `veille_inbox.py --empreinte-candidat <base>`). L'auditeur adresse son verdict : au développeur, orchestrateur en copie, s'il demande des corrections (« GO après corrections », NO-GO) ; à l'orchestrateur, développeur en copie, pour un GO ou un « arbitrage requis ». Corrections et contre-vérification suivent le même chemin. L'orchestrateur ne relaie pas ces messages ; il garde le dispatch, tout changement de périmètre et le commit. Tout passe par l'INBOX.
- **Fait vérifié.** Chaque constat est marqué `[vérifié]` ou `[supposé]`. Un point `[supposé]` ne peut pas bloquer. L'exécutant cite ses sessions d'IDE dans son journal ; l'auditeur y retrouve les preuves du journal, et une preuve introuvable reste `[supposé]` (`040-Revues/_GABARIT-revue.md`).
- **Constat de revue.** Un constat nomme un déclencheur réel, que l'exécutant peut rejouer, et une conséquence observable ; un défaut qu'on ne sait pas déclencher, ou une préférence, va en remarque et n'entre pas dans le verdict. Seul un constat bloquant `[vérifié]` fonde un NO-GO (`040-Revues/_GABARIT-revue.md`). Chaque constat dit son origine (code, test, handoff, environnement, procédure), qui désigne son destinataire ; un défaut causé par un skill, un gabarit ou une consigne fait corriger ce fichier, pas seulement le lot.
- **Critères rejoués.** La revue rend une ligne par critère d'acceptation du handoff (`C1`, `C2`…), rejoué ou non, et porte sur un candidat exact, nommé par son empreinte. Un critère non rejoué ou impossible à rejouer interdit le GO : le verdict est alors « arbitrage requis ». Le résultat attendu d'un critère est fixé dans le handoff avant l'exécution, jamais d'après la sortie du code.
