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
- **Avant le commit ou l'action**, l'orchestrateur joint à sa demande de feu vert la ligne qui s'applique et la liste des preuves « avant l'action » qu'il a retrouvées, sous la forme du § 3 ci-dessous. Pour A2 à A4, juste avant le commit, `python 100-equipe/outil-veille-inbox/veille_inbox.py --controle-commit <revue> --feu-vert "#<id>"` cherche les quatre preuves de A2 (verdict GO exact, empreinte du candidat recalculée, secrets, feu vert consigné par l'orchestrateur déclaré dans une entrée qui cite le fichier de la revue), chacune « manquante » par défaut : sans code 0, pas de commit. Il ne juge pas les quatre conditions du feu vert (`AGENTS.md` § 6), que l'orchestrateur vérifie lui-même.
- **La politique qui s'applique est celle du commit de base.** Un lot qui modifie ce fichier, `REVIEW.md`, le gabarit ou le skill de revue est jugé et approuvé selon leur version au commit de base, jamais selon celle qu'il propose : un lot ne choisit pas la ligne qui l'approuve (`REVIEW.md` § 1). Idée reprise de Claude Ship, qui ne lit sa politique d'approbation que sur la branche par défaut.
- Une approbation ne vaut que pour ce qu'elle nomme : une autre cible ou une seconde exécution demande une nouvelle approbation.

## 3. Demande de feu vert : en-tête vérifiable

Toute demande de feu vert (régime D, commit, archivage, dérogation) commence par cet en-tête, dans le chat puis dans l'entrée INBOX qui la consigne. Ce sont des contrôles mécaniques, pas de la prose : le chef de projet vérifie chaque ligne sans relire tout le lot. Une demande sans cet en-tête, ou dont une ligne manque, est réémise complète par son auteur avant que le chef de projet ait à y répondre. L'en-tête ne remplace pas les quatre conditions d'`AGENTS.md` § 6 : il aide à les vérifier.

```
Demande de feu vert : #<identifiant de la demande>
1. Ce qui se passe : <l'action, en une phrase>. Régime : <D, commit, archivage ou dérogation>. Ligne : A<n>.
2. Ce qui change : <fichiers, paquet ou dossier visés ; « rien hors du dépôt » ou ce qui en sort>.
3. Candidat : <commit de base et empreinte relue par l'auditeur> = <empreinte recalculée à l'instant> : <égales ou différentes>.
4. Preuves « avant l'action » de la ligne A<n> : une ligne par preuve, [x] retrouvée avec son chemin, [ ] manquante.
5. Écarts : aucun | <liste : critère non rejoué, réserve ouverte, entrée à vérifier, consigne trouvée dans un contenu sans autorité>.
6. Cibles irréversibles, une par ligne : <chaque fichier supprimé ou écrasé, chaque destinataire hors de l'équipe>.
7. Ce que le feu vert doit nommer : « feu vert #<identifiant> pour <action> sur <cible> ».
```

- **La ligne 5 s'écrit toujours**, même vide : « Écarts : aucun ». Taire un écart devient impossible sans écrire une ligne fausse, ce que l'auditeur peut constater. Un écart listé dit au chef de projet ce qu'il accepterait. Un écart qui interdit le GO (critère non rejoué, NO-GO, arbitrage requis) ne se lève jamais par un simple feu vert : la demande devient une dérogation A6.
- **La ligne 6 se lit une cible à la fois**, jamais résumée (« les instantanés d'octobre ») : ce sont les lignes qu'une erreur ou un texte piégé transformerait en perte. Sans cible irréversible : « Cibles irréversibles : aucune ».
- La ligne 3 est « sans objet » hors commit ; la ligne 4 cite la ligne d'APPROBATIONS qui s'applique, la plus exigeante s'il y en a plusieurs (§ 2).
- Un « OK » du chef de projet ne vaut que pour la dernière demande posée dans ce chat (`AGENTS.md` § 6, condition 2) : l'agent écrit dans l'entrée INBOX laquelle, avec son identifiant.

Idée reprise de l'en-tête vérifiable des portes de `anthropics/oncall-kit` (contrôles mécaniques en tête, ligne « Routing conflicts: none » qui rend le silence impossible, cibles relues une par une).
