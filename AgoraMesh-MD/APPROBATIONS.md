# APPROBATIONS.md : politique d'approbation

> Qui doit approuver quoi avant d'agir, et quelle preuve écrite le montre. Chaque ligne se vérifie à la main : on cherche la preuve nommée, elle existe ou non. Cette politique applique `AGENTS.md` (§ 4, § 6, § 7, § 11, § 12) sans le changer ; en cas d'écart, `AGENTS.md` prime. Elle ne s'amende que comme lui (§ 13). Le feu vert du chef de projet n'est valable qu'aux quatre conditions d'`AGENTS.md` § 6 (« dans le doute, c'est non »).

## 1. Table des approbations

Une ligne par type de changement. « Chef » veut dire le chef de projet, lui seul ; aucun agent, outil ou service ne peut approuver à sa place.

| N° | Changement | Approbations exigées | Preuve écrite à retrouver |
|---|---|---|---|
| A1 | Service payant : abonnement, API ou jetons facturés, service en ligne payant, y compris pour une revue ou une CI | Chef, avant tout usage | Décision dans `100-equipe/090-Decisions/` qui nomme le service, l'usage et la limite de dépense |
| A2 | Code de `Dev/` ou outillage (`outil-veille-inbox/`, scripts) | GO de l'auditeur, puis feu vert de commit du Chef | Revue `100-equipe/040-Revues/*-revue-*.md` au verdict GO sur le candidat commité ; entrée INBOX qui consigne le feu vert et cite l'identifiant de la demande |
| A3 | Documentation du projet, gabarits, consignes | GO de l'auditeur, puis feu vert de commit du Chef | Mêmes preuves que A2 |
| A4 | `AGENTS.md` ou un passage « règle d'AGENTS.md » | Décision du Chef, puis GO de l'auditeur | Décision dans `090-Decisions/`, ligne au § 13, version sortante dans `009-Archives-AGENTS/`, revue au verdict GO |
| A5 | Action du régime D (suppression, écrasement, diffusion, livraison hors de l'équipe) | Chef, avant exécution | Entrée INBOX ou décision qui nomme l'action et sa cible |
| A6 | Commit malgré un NO-GO | Chef, par dérogation | Décision dans `090-Decisions/` qui cite les constats acceptés ; `Log_Works.md` note `commité <hash> avec dérogation` |
| A7 | Statut `ANNULÉ`, `SUSPENDU` ou `REPRIS` | Décision du Chef dans le chat, écrite par l'orchestrateur déclaré | Entrée de l'auteur nommé par la clé `orchestrateur` d'`agents-ide.json`, avec `répond à` |
| A8 | Action du régime L ou C (réversible) | Aucune avant ; entrée INBOX après une action C | Entrée INBOX pour C |

## 2. Comment la vérifier

- **Avant d'agir**, l'agent cherche sa ligne. S'il en trouve plusieurs, la plus exigeante s'applique. S'il n'en trouve aucune, il demande au Chef (§ 7 bis) et n'agit pas.
- **À la revue**, l'auditeur vérifie que chaque preuve exigée existe pour le lot relu (`REVIEW.md` § 3). Une preuve absente est un constat **Important**, d'origine « environnement », adressé à l'orchestrateur.
- **Avant le commit**, l'orchestrateur joint à sa demande de feu vert la ligne de la table qui s'applique et la liste des preuves qu'il a retrouvées.
- Une approbation ne vaut que pour ce qu'elle nomme : une autre cible ou une seconde exécution demande une nouvelle approbation.
