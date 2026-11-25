# APPROBATIONS.md : politique d'approbation

> Qui doit approuver quoi avant d'agir, et quelle preuve écrite le montre. Chaque ligne se vérifie à la main : on cherche la preuve nommée, elle existe ou non. Cette politique applique `AGENTS.md` (§ 4, § 6, § 7, § 11, § 12) sans le changer ; en cas d'écart, `AGENTS.md` prime. Elle ne s'amende que comme lui (§ 13). Le feu vert du chef de projet n'est valable qu'aux quatre conditions d'`AGENTS.md` § 6 (« dans le doute, c'est non »).

## 1. Table des approbations

Une ligne par type de changement. « Chef » veut dire le chef de projet, lui seul ; aucun agent, outil ou service ne peut approuver à sa place. Les preuves se lisent à deux moments : **à la revue**, ce qui doit déjà exister quand l'auditeur relit ; **avant l'action**, ce que l'orchestrateur (ou l'agent qui agit) retrouve juste avant d'exécuter. Une preuve qui ne peut naître qu'après la revue (feu vert, verdict) ne s'exige pas à la revue.

| N° | Changement | Approbations exigées | Preuve écrite à retrouver |
|---|---|---|---|
| A1 | Service payant : abonnement, API ou jetons facturés, service en ligne payant, y compris pour une revue ou une CI | Chef, avant tout usage | À la revue et avant l'action : décision dans `100-equipe/090-Decisions/` qui nomme le service, l'usage et la limite de dépense |
| A2 | Code de `Dev/` ou outillage (`outil-veille-inbox/`, scripts) | GO de l'auditeur (ou GO après corrections, réserves levées par le même auditeur), puis feu vert de commit du Chef | À la revue : handoff et entrée `PRÊT POUR LA REVUE` avec l'empreinte du candidat. Avant le commit : revue `040-Revues/*-revue-*.md` au verdict GO, ou contre-vérification qui lève les réserves ; empreinte recalculée égale au candidat relu ; sortie de `veille_inbox.py --controle-secrets` en code 0 ; entrée INBOX qui consigne le feu vert aux quatre conditions (`AGENTS.md` § 6) |
| A3 | Documentation du projet, gabarits, consignes | Mêmes approbations que A2 | Mêmes preuves que A2 |
| A4 | `AGENTS.md`, la charte ou un passage « règle d'AGENTS.md » | Décision du Chef, puis GO de l'auditeur et feu vert de commit | À la revue : décision dans `090-Decisions/`. Avant le commit : preuves de A2, ligne au § 13, version sortante dans `009-Archives-AGENTS/` |
| A5 | Action du régime D (suppression, écrasement, diffusion, livraison hors de l'équipe) | Chef, avant exécution | Avant l'action : entrée INBOX ou décision qui nomme l'action et sa cible |
| A6 | Commit malgré un NO-GO | Chef, par dérogation aux quatre conditions | Avant le commit : décision dans `090-Decisions/` qui cite la revue, les constats acceptés, le candidat et le périmètre ; constats acceptés laissés ouverts dans `ETAT-DU-PROJET.md` ; `Log_Works.md` note `commité <hash> avec dérogation <décision>` |
| A7 | Statut `ANNULÉ`, `SUSPENDU` ou `REPRIS` | Décision du Chef dans le chat, écrite par l'orchestrateur déclaré | Entrée de l'auteur nommé par la clé `orchestrateur` d'`agents-ide.json`, avec `répond à` |
| A8 | Archivage des entrées closes de l'INBOX (rituel du § 7) | Feu vert du Chef aux quatre conditions | Avant l'action : sortie de `veille_inbox.py --controle-archivage`, instantané et preuve de conservation (empreinte SHA-256 de chaque entrée retirée), joints à la demande (skill `archivage-inbox`) ; entrée INBOX qui consigne le feu vert. Après : ligne `ORGA` dans `Log_Works.md` |
| A9 | Modification par script au-delà de `{{SEUIL_FICHIERS}}` fichiers | Autorisation ponctuelle du Chef | Avant l'action : entrée INBOX qui nomme le script, les fichiers et le dry-run |
| A10 | Changement de version d'un outil, d'un SDK ou d'une dépendance, ou de modèle d'un agent | Décision du Chef | Avant l'action : décision dans `090-Decisions/` ; version consignée dans le handoff. Au changement de modèle, la décision ouvre aussi un point à trancher : quelles consignes de conduite (pas les règles d'`AGENTS.md`) n'ont plus servi et peuvent être allégées |
| A11 | Changement de rôle d'un agent | Décision du Chef | Avant l'action : décision reportée dans la charte |
| A12 | Autre action du régime L ou C (réversible) | Aucune avant ; entrée INBOX après une action C | Après l'action : entrée INBOX pour C |

## 2. Comment la vérifier

- **Avant d'agir**, l'agent cherche sa ligne. S'il en trouve plusieurs, la plus exigeante s'applique ; A12 ne vaut que si aucune autre ne s'applique. S'il n'en trouve aucune, il demande au Chef (§ 7 bis) et n'agit pas.
- **À la revue**, l'auditeur vérifie les preuves marquées « à la revue » pour le lot relu (`REVIEW.md` § 3). Une preuve absente est un constat dont la gravité suit le gabarit de revue : un manquement à une règle d'`AGENTS.md` (A1, régime D, interdiction du § 12) est **bloquant** ; l'origine est celle du manquement (« code » si le livrable l'a causé, « environnement » si c'est une décision qui manque).
- **Avant le commit ou l'action**, l'orchestrateur joint à sa demande de feu vert la ligne qui s'applique et la liste des preuves « avant l'action » qu'il a retrouvées. Pour A2 à A4, juste avant le commit, `python 100-equipe/outil-veille-inbox/veille_inbox.py --controle-commit <revue> --feu-vert "#<id>"` cherche les quatre preuves de A2 (verdict GO exact, empreinte du candidat recalculée, secrets, feu vert consigné par l'orchestrateur déclaré dans une entrée qui cite le fichier de la revue), chacune « manquante » par défaut : sans code 0, pas de commit. Il ne juge pas les quatre conditions du feu vert (`AGENTS.md` § 6), que l'orchestrateur vérifie lui-même.
- Une approbation ne vaut que pour ce qu'elle nomme : une autre cible ou une seconde exécution demande une nouvelle approbation.
