# Journal des versions : AgoraMesh-MD

Toutes les évolutions du modèle, la plus récente en premier. Format inspiré de *Keep a Changelog* ; numérotation `MAJEUR.MINEUR.CORRECTIF` (règle dans `LISEZ-MOI.md`, § Versions). Ce journal concerne le **modèle** ; les changements d'un projet instancié vont dans son `Log_Works.md`.

## [0.2.0] : non livrée

**Incompatible avec les projets instanciés en 0.1.x** : rôles, droits et champs `{{...}}` changent.

### Modifié
- **Cycle de vie d'une tâche en un seul tableau** (repris de la spécification d'openai/symphony) : statut, qui l'écrit, ce qu'il clôt (la tâche de celui qui répond, ou le chantier pour `LOT CLOS` seul), suite possible. L'en-tête de `010-INBOX.md`, la consigne 002, le gabarit de handoff et le skill `repondre-a-une-tache` y renvoient. Le champ `Statut` du handoff se réduit à `brouillon | prêt`, figé au dispatch : il contredisait son § 8 (« ce handoff ne bouge pas pendant le chantier »). `AGENTS.md` § 7.
- **Consigne de reprise** (même source) : la session qui reprend un chantier ajoute sa ligne à « Sessions » (reprise n° *n*, avec le poste), repart de l'état du dossier et ne rejoue pas un constat `[vérifié]` du journal, sauf si un fichier qu'il couvre a changé depuis. Consigne 002 (§ 1 et message du développeur), gabarit de journal.
- **Sessions d'IDE comme pièce de revue** (repris du lecteur de sessions openai/euphony) : l'exécutant cite ses sessions dans son journal (IDE, identifiant, commit de départ) et dans le corps de `PRÊT POUR LA REVUE` ; l'auditeur y retrouve les preuves du journal, une preuve introuvable reste `[supposé]` et ne fonde pas un GO ; une session non fournie ne bloque pas. Les sessions restent sur le poste (régime D pour les partager), une revue n'en cite qu'un extrait masqué avec l'empreinte du fichier. `AGENTS.md` § 6 et § 9, gabarits de journal et de revue, skill `revue-croisee`, `LISEZ-MOI.md` (« Relire une session d'IDE », usage local d'euphony et ce qu'il ne montre pas).
- **Revue liée à un candidat exact** (repris de la vérification indépendante d'openai-codemod) : la revue nomme le commit de base et l'empreinte SHA-256 de ce qu'elle a relu ; l'orchestrateur la recompare juste avant le commit. Une ligne par critère d'acceptation (`C1`, `C2`…), rejoué ou non : un critère non rejoué interdit le GO. Chaque constat dit son origine (code, test, handoff, environnement), qui désigne son destinataire. Sonde de régression sur copie jetable. Le résultat attendu d'un critère est fixé avant l'exécution. `AGENTS.md` § 4 et § 6, gabarits de revue, de handoff et de journal.
- **Dérogation au NO-GO** : le chef de projet peut commiter malgré un NO-GO par une décision écrite qui cite les constats acceptés ; le verdict reste NO-GO, `Log_Works.md` note `commité <hash> avec dérogation`. `AGENTS.md` § 4.
- **Une seule INBOX fait foi** : celle du dossier ou de la branche principale ; une copie dans une branche, un worktree, le cloud ou la CI ne s'écrit pas. `AGENTS.md` § 7.
- **Routage des refus et des dispatchs** (repris de l'analyse d'openai/swarm) : une entrée `REFUS` est toujours adressée (`à`) à l'auteur de l'entrée refusée, jamais seulement en copie, sinon le lot reste sans propriétaire ; un dispatch ne nomme qu'un exécutant dans `à`, deux exécutants voulant deux lots sur des fichiers disjoints. Règle seule : la veille ne le contrôle pas encore. `AGENTS.md` § 7, skills `repondre-a-une-tache` et `dispatch`, consignes 001 et 002, charte.
- **Feu vert « dans le doute, c'est non »** (« fail closed », repris de l'approbation humaine de l'OpenAI Agents SDK) : une autorisation du régime D, de commit ou d'archivage ne vaut que si elle vient du chef de projet, désigne la demande par son identifiant, porte sur une demande lisible sans doute et ne couvre que ce qu'elle nomme. `AGENTS.md` § 6 et § 11 ; gabarit de décision (demande d'origine, régime, portée).
- **Équipe à six rôles** : chef de projet, superviseur-planificateur, orchestrateur, développeur, auditeur, consultant (optionnel), plus les agents ponctuels. L'ancien « lead » est réparti entre superviseur-planificateur (cadrage, lots, `ETAT-DU-PROJET.md`), orchestrateur (handoffs, INBOX, git) et développeur (code). Le « relecteur croisé » devient l'auditeur et ne code plus. `AGENTS.md` § 4, charte § 3.
- **Droits** : le développeur écrit dans `Dev/` (un agent ponctuel aussi, sur dispatch tracé seulement) ; seul l'orchestrateur commite, après le GO de l'auditeur et le feu vert du chef de projet. `AGENTS.md` § 5, § 11, § 12.
- **Champs renommés** : `{{LEAD}}` → `{{SUPERVISEUR}}`, `{{ORCHESTRATEUR}}`, `{{DEVELOPPEUR}}` selon le cas ; `{{RELECTEUR}}` → `{{AUDITEUR}}` ; `{{IDE_LEAD}}`, `{{IDE_RELECTEUR}}` → `{{IDE_SUPERVISEUR}}`, `{{IDE_ORCHESTRATEUR}}`, `{{IDE_DEVELOPPEUR}}`, `{{IDE_AUDITEUR}}`.
- **`Log_Works.md` relié aux identifiants**, à la manière des traces de l'OpenAI Agents SDK : la colonne « Trace » commence par le chantier et le lot, puis l'identifiant de l'entrée INBOX d'origine ; une recherche sur l'identifiant retrouve demande, changements, revue et commit. `Log_Works.md` (règle et exemple), `AGENTS.md` § 6.
- **Relance des sessions** par le chef de projet seul ; un message de reprise par rôle (consigne 002).
- **Règle de numérotation** : avant la `1.0.0`, un changement incompatible incrémente le chiffre du milieu.
- Présentation `AgoraMesh-MD.html` mise à jour (équipe, cycle, exemple d'INBOX).
- **Suivi d'étapes** (`_GABARIT-etapes-coding.md`) : une entrée INBOX signée par étape au lieu de cases cochées dans l'entrée d'un autre ; responsable de chaque étape ; contre-vérification et levée des réserves ajoutées.
- **Feu vert de commit** : une seule règle (dans le chat et consigné, ou décision écrite qui nomme le lot). `AGENTS.md` § 11.
- **Archivage de l'INBOX** : exception à l'ajout seul écrite ; preuve de conservation entrée par entrée.
- **Format d'entrée de l'INBOX à champs**, lisible par machine (comparatif avec l'OpenAI Agents SDK, 2026-11-25) : le titre ne porte plus que la date et l'objet (`## AAAA-MM-JJ HH:MM ±zzzz : OBJET`) ; un bloc `- clé : valeur` juste dessous porte `id`, `de`, `à`, `cc`, `répond à`, `statut`, `remplace`. **Seul ce bloc est lu par la veille** : le corps ne clôt rien, mais un bloc de code ou un commentaire HTML laissé ouvert rend l'entrée « à vérifier », comme à l'ancien format. Le bloc n'est lu que sous un titre à champs ; une ligne vide au milieu du bloc est signalée. Dans le doute, rien ne se ferme (champ inconnu, répété ou non rempli). `AGENTS.md` § 7 réécrit autour de ce format ; modèle de `010-INBOX.md`, consignes 001 et 002, règle et workflow Antigravity, `_GABARIT-etapes-coding.md`, `LISEZ-MOI.md` et présentation mis à jour.
- **Compatibilité** : l'ancien format (titre à flèche, `Répond à :` et `Statut :` dans le corps) reste lu à l'identique ; les deux formats se répondent. Les 290 cas existants de `tests_veille.py` passent sans modification.
- **Veille, nouvelles commandes** : `--modele-entree` (squelette d'entrée, heure lue sur l'horloge, identifiant neuf) et `--json` (entrées de l'INBOX en JSON, pour un autre outil). `tests_veille.py` : 337 cas (47 nouveaux sur le format à champs, les deux formats mêlés et les commandes).

### Ajouté
- **Garde-fous sans modèle dans la veille** (lot B de l'analyse d'openai-guardrails-python, transposés en bibliothèque standard) : secrets probables de l'INBOX signalés, valeurs masquées (préfixes connus `sk-`, `ghp_`, `AKIA`, `xox`, clés privées…, puis chaînes de 24 caractères et plus mêlant minuscules, majuscules et chiffres, d'entropie ≥ 4,0 ; adresses, chemins et noms de fichiers exemptés) ; nouvelle commande `--controle-secrets` sur `100-equipe/` (hors `100-Confidentiel/`) et `Log_Works.md`, jointe à la demande de feu vert de commit ; entrées nouvelles à date impossible ; entrées nouvelles qui citent un feu vert, avec rappel du § 6 (mots réglables par `mots_feu_vert` dans `agents-ide.json`). `AGENTS.md` § 7, § 10, § 11 ; `LISEZ-MOI.md` ; `tests_veille.py` (27 cas nouveaux).
- **Hiérarchie des sources à rangs et contenus sans autorité** (repris de la chaîne de commandement du Model Spec d'OpenAI) : rang 0 pour les règles de l'éditeur de l'IDE ; le chef de projet dans le chat l'emporte sur `AGENTS.md`, sauf sur le § 12 et le feu vert, et l'agent signale dans le chat la règle écartée puis consigne l'écart ; règle de résolution entre rangs ; rapports de veille, sorties d'outils, code reçu, pages web, citations et entrées INBOX (hors autorité du rôle de l'auteur) sans rang, avec tri en quatre cas selon les régimes L, C, D ; tentative de lever une règle par un texte = incident `INCID`. `AGENTS.md` § 2, charte § 2.
- **Portée d'autonomie dans le handoff** (repris du *scope of autonomy* du Model Spec d'OpenAI) : régime maximal (L ou C), fin du lot, coût autorisé (aucun appel facturé, aucune clé d'API), outils et réseau permis ; hors portée, l'exécutant s'arrête et demande. Interdiction du contournement (sous-agent, agent ponctuel, action programmée, consigne réécrite) et arrêt du chef de projet étendu aux sous-agents. `_GABARIT-handoff.md` § 2 et § 3, skill `dispatch`, `AGENTS.md` § 12.
- **Skill `suivi-avancement`** (repris du plugin maison `suivi-avancement` de claude-maison, corrigé et adapté au modèle) : point d'avancement vérifié de `100-equipe/000-Cadrage/PLAN_ACTION.md` contre le dépôt (une tâche n'est faite que si le dépôt le prouve ; un lot, qu'avec un GO et un commit), pourcentage vérifié, reste estimé en fourchette, points clés avec prérequis et risques. Respecte le modèle : plan modifié par le superviseur-planificateur seul, les autres en lecture ; aucune date de fin estimée (§ 8) ; marques `[vérifié]`/`[supposé]` ; INBOX, `Dev/` et `ETAT-DU-PROJET.md` jamais modifiés. Script `plan_stats.py` (stdlib, Python 3.9+) : estimations `(2h30)` lues, faux positifs « (3 jours de retard) » et « test: 2h » écartés, blocs `~~~` et commentaires HTML ignorés, BOM toléré, tâches bloquées comptées à part, sortie UTF-8 sous une console Windows. Côté Claude Code, aucune écriture ni commande Python libre pré-autorisée. `AGENTS.md` § 6 (table des skills), `LISEZ-MOI.md` ; `outils/tests_suivi_avancement.py` en CI. Après un premier essai réel : une PR fusionnée dans la branche principale prouve un lot au même titre qu'un GO dans `040-Revues/` suivi d'un commit (une PR ouverte ou fermée sans fusion ne prouve rien) ; `plan_stats.py --statut LIGNE=STATUT` reçoit les statuts vérifiés et calcule lui-même le pourcentage pondéré, la part non vérifiable et le reste estimé (bloc `verifie`), au lieu d'un calcul à la main.
- **Veille en panne visible et INBOX en ajout seul imposé** (repris de l'analyse d'openai-guardrails-python, qui laisse passer par défaut quand un contrôle plante) : en cas d'erreur, `veille_hook.py` (et le lanceur du plugin) écrit `VEILLE INBOX EN PANNE (<motif>)` dans le contexte de l'agent au lieu de la seule sortie d'erreur, toujours avec le code 0 ; `agents-ide.json` invalide donne une alerte qui nomme la ligne ; nouvel événement `ecriture`, branché en `PreToolUse` dans `.claude/settings.json`, `.codex/hooks.json` et le plugin, qui refuse toute réécriture de `010-INBOX.md` (outils `Write`, `Edit`, `MultiEdit`, correctif `apply_patch`, redirection `>`, `sed -i`, effacement) et laisse passer l'ajout en fin de fichier et la copie du rituel d'archivage ; contrôle en panne sur l'INBOX = refus. Sans modèle ni dépendance. `AGENTS.md` § 7, `LISEZ-MOI.md`, README du plugin ; `tests_veille.py` (57 cas nouveaux) et `outils/tests_plugin.py` (3 tests nouveaux).
- **Relire le travail d'un agent** (repris du lecteur de sessions openai/euphony) : `extraire_session.py` lit une session Codex ou Claude Code, en lecture seule, et en donne un extrait Markdown ou JSON à citer dans une revue : en-tête (IDE, identifiant, commit de départ), une ligne par commande avec code de sortie et bornes de la sortie, fichiers modifiés, tours interrompus et compactages (qu'euphony ne montre pas), identifiants INBOX cités, compte des événements non lus ; clés et jetons masqués, chemins rendus relatifs, empreinte SHA-256 du fichier. `veille_inbox.py --trace "#<id>"` (et `--session`) : tout ce qui porte un identifiant, INBOX et archives, `Log_Works.md`, journaux, revues, décisions, points à trancher ; fichiers liés hors du projet ignorés. Sessions fictives dans `exemples-sessions/`, 40 cas dans `tests_sessions_et_trace.py`, rejoués en CI. Plugin resynchronisé : il n'avait pas reçu la correction des liens symboliques.
- **Plugin `agoramesh` pour Codex et Claude Code** (facultatif) : les hooks de veille sans les copier dans le projet. Un seul dossier, deux manifestes (`.codex-plugin/`, `.claude-plugin/`) et un seul `hooks/hooks.json` lu par les deux hôtes, qui reconnaît l'hôte par ses variables d'environnement. Publié dans le dépôt, hors du modèle : `plugins/agoramesh/`, catalogues `.agents/plugins/marketplace.json` (Codex) et `.claude-plugin/marketplace.json` (Claude Code), une seule version partout. Il n'exécute que ses propres copies des scripts de veille (identiques au modèle, vérifiées par `outils/tests_plugin.py`), le projet ne fournissant que des données ; il se tait hors d'un projet AgoraMesh-MD. `LISEZ-MOI.md` (« Prérequis »), `README.md`, CI.
- **Règle du déclencheur et de la conséquence** pour les revues, sur le modèle des « Code Review Rules » de l'OpenAI Agents SDK : chaque constat nomme un déclencheur rejouable et une conséquence observée ; gravité définie par la conséquence ; un NO-GO cite un constat bloquant `[vérifié]`. `_GABARIT-revue.md` (tableau des constats, remarques hors constat, règles du verdict), `AGENTS.md` § 6, consigne 002.
- **Répartition des tâches** (qui fait, qui valide) : charte § 3.1.
- **Un nom unique par agent, une session par agent** ; plusieurs agents dans un même IDE avec `AGENT_NOM` ; indépendance de l'auditeur (autre session, autre éditeur de préférence). `AGENTS.md` § 4 et § 7, `agents-ide.json`.
- Compositions de référence à noms uniques (développeur dans Claude Code ou dans ChatGPT).
- **Skills par rôle**, sur le modèle de `.agents/skills/` et de la table « Mandatory skill routing » de l'OpenAI Agents SDK : `emargement`, `repondre-a-une-tache`, `dispatch`, `revue-croisee`, `archivage-inbox`. Source unique dans `.agents/skills/` (Codex), renvois dans `.claude/skills/` (Claude Code). Table de déclenchement obligatoire dans `AGENTS.md` § 6 ; droits § 5 ; `LISEZ-MOI.md`.
- **Identifiant d'entrée** : chaque titre de l'INBOX se termine par `[#AAMMJJ-HHMM-<agent>]`, donné par `veille_inbox.py --nouvel-id`.
- `tests_veille.py` : 149 cas de test de la veille (destinataires et noms composés, références par identifiant, archivage, statuts finaux et non finaux, clés de fichiers, exemple de la présentation, appels réels de la commande et du hook dans un dossier temporaire), à rejouer avant toute modification des scripts.
- Émargement avec IDE et modèle (charte § 8) ; table d'équipe avec IDE et agents ponctuels (`ETAT-DU-PROJET.md`).
- **Journal de chantier** (`030-Handoffs/_GABARIT-journal-de-chantier.md`), tenu par l'exécutant pendant le lot, sur le modèle du `PLANS.md` de l'OpenAI Agents SDK : point de reprise, avancement horodaté, surprises et découvertes, journal des décisions, bilan. But : qu'une autre session reprenne le chantier avec le handoff et le journal seuls. Le handoff gagne un tableau de critères d'acceptation (commande et résultat attendu) et une section « Suivi pendant l'exécution » ; renvois dans `_GABARIT-etapes-coding.md`, la charte (§ 6), `AGENTS.md` § 5 et la consigne 002.

### Corrigé
Relecture croisée de Codex du 2026-11-19 (verdict NO-GO, `REVUE-0.2.0-par-Codex-20261119.md`), corrections ci-dessous :
- **Veille, identité des agents** : destinataires et auteurs comparés par nom entier ; une tâche pour « Sol Nord » n'apparaît plus chez « Sol », et une tâche envoyée par « Sol Nord » à « Sol » n'est plus masquée. `veille_inbox.py`
- **Veille, pointeurs** : deux noms différents ne partagent plus leurs fichiers de pointeur et de rappel (« A+B » et « A B »).
- **Veille, clôture ambiguë** : une réponse ne clôt plus deux entrées du même auteur à la même heure ; le titre lève l'ambiguïté (`Répond à : <date heure> - <auteur> : <TITRE>`).
- **Veille, tâches en cours** : une réponse `EN COURS` ou `BLOQUÉ` ne fait plus disparaître la tâche ; rubrique « en cours ou bloquées » jusqu'à une réponse `FAIT`.
- Exemple d'INBOX de la présentation : titres sur une ligne, signature accordée.

Contre-vérification de Codex du 2026-11-19 (second NO-GO, `CONTRE-VERIFICATION-0.2.0-par-Codex-20261119.md`), corrections ci-dessous :
- **Veille, clôture** : logique reprise. Le fichier est lu dans l'ordre ; une ligne `Répond à` ne clôt qu'une tâche, déjà écrite et encore ouverte, et seulement si elle n'en vise qu'une (ou la plus ancienne de tâches indiscernables). Deux lots de même auteur, minute et titre ne sont plus clos par une seule réponse ; le titre seul commun à deux auteurs est sans effet ; une entrée ajoutée plus tard ne rouvre plus une tâche close.
- **Veille, statuts** : seuls les statuts finaux closent (`FAIT`, `LOT CLOS`, `PRÊT POUR LA REVUE`, `REFUS`). `EN ATTENTE DU CHEF DE PROJET`, tout autre statut ou l'absence de statut laissent la tâche visible. **Plus strict que les versions 0.1.x**, où toute réponse fermait la tâche.
- **Veille, noms** : un nom contenant « & », « / » ou « et » reste un seul nom (« R&D ») ; seuls la virgule et le point-virgule séparent les destinataires.
- **Veille, clés de fichiers** : un nom qui ressemble à une clé fabriquée ne peut plus partager le pointeur d'un autre agent.
- Commandes de veille des consignes : nom entre guillemets (`--agent "Sol Nord"`).
- Droits : seconde exception à la non-réécriture (archivage de l'INBOX) reportée dans le tableau des droits ; retrait de la règle du consultant : renvois complétés.

Seconde contre-vérification de Codex du 2026-11-19 (troisième NO-GO, `CONTRE-VERIFICATION-2-0.2.0-par-Codex-20261119.md`), corrections ci-dessous. Principe retenu : aucune tolérance ; dans le doute, rien ne se ferme et rien n'est attribué, la veille signale.
- **Veille, statuts finaux à l'identique** : `FAIT PARTIELLEMENT`, `REFUS EN DISCUSSION`, `CLOS` ou `TERMINÉ` ne closent plus. Commentaire permis après un point. Une entrée portant deux statuts différents ne clôt rien.
- **Veille, destinataires exacts** : « Opus et Sol » n'est plus une tâche pour Opus ni pour Sol, « R&D » n'en est plus une pour « R » ni « D ». Nouvelle rubrique du rapport, « Destinataires ambigus à vérifier », qui signale ces entrées sans les attribuer.
- **Veille, références** : la règle « la plus ancienne des tâches indiscernables » est retirée. Une référence n'a d'effet que si elle désigne exactement une tâche, parmi toutes celles déjà écrites, closes ou non. Les entrées de même heure, auteur et titre sont numérotées (`TITRE [1]`, `TITRE [2]`) et se référencent avec ce numéro. Une référence répétée ou une réponse rejouée ne clôt rien de plus ; un titre seul ne clôt plus la tâche homonyme d'un autre auteur.
- Agents ponctuels : intégration dans `Dev/` attribuée au développeur ; option 2 du point 7 de `005-A-TRANCHER` rendue applicable ; seuil technique du point 5 corrigé.
- **Droits des agents ponctuels sur `Dev/`** : `AGENTS.md`, la charte, la consigne 001 et `005-A-TRANCHER` se contredisaient (lecture seule ou écriture sur dispatch). Règle unique : écriture dans `Dev/` seulement sur dispatch de l'orchestrateur tracé dans l'INBOX.

Troisième contre-vérification de Codex du 2026-11-19 (quatrième NO-GO, `CONTRE-VERIFICATION-3-0.2.0-par-Codex-20261119.md`). Cause commune des défauts successifs : une entrée était désignée par du texte libre (heure, auteur, titre). **Refonte**, qui remplace les règles de référence décrites dans les paragraphes ci-dessus :
- **Identifiant stable par entrée**, au bout du titre ; `Répond à : #<identifiant>` est la seule référence reconnue. Les références par heure, auteur ou titre, et la numérotation `[1]`, `[2]`, sont retirées. L'archivage ne change plus le sens d'une réponse déjà écrite ; un titre ne peut plus se confondre avec un numéro.
- `Répond à` et `Statut` ne sont lus qu'en début de ligne, hors citation et hors bloc de code : une phrase qui les cite ne clôt plus rien.
- **Statuts** : la règle écrite décrit la comparaison réelle (libellé avant le premier point, casse et espaces indifférents, aucune autre ponctuation, accent de `PRÊT` indifférent).
- Identifiant en double ou absent : signalé par la veille ; identifiant de secours `[#?…]` pour une entrée qui n'en porte pas.
- Consignes 001 et 002 : les quatre statuts finaux et la règle du point y figurent (constat de l'audit Gemini du 2026-11-19).

Audit de Gemini du 2026-11-19 (`AUDIT-0.2.0-par-Gemini-20261119.md`), corrections ci-dessous :
- **Handoff** : l'exécutant ne coche plus de cases dans le handoff de l'orchestrateur ; il confirme les contraintes dans sa propre entrée INBOX. Dernières mentions de cases à cocher retirées (« ne déclarer FAIT que ce qu'on a exécuté »).
- **Agent ponctuel** : il émarge avant d'exécuter (un dispatch peut l'attendre) et ajoute lui-même sa ligne dans la charte ; le développeur est en copie de tout dispatch qui touche `Dev/` ; l'intégration se fait sur une entrée de l'orchestrateur ; nom de fichier de la fiche de mission.
- **Droits** : lignes ajoutées pour `AGENTS.md`, ses archives et la charte ; sauvegarde avant chantier et amendements attribués à l'orchestrateur ; l'auditeur ne code pas (il peut exécuter les tests).
- **Relances** : une session à la fois, pour que deux agents n'écrivent pas dans un fichier commun au même moment.
- **Mise en route** (`LISEZ-MOI.md`) : deux phases (chef de projet seul, puis avec les agents) ; copie du *contenu* du dossier ; gabarits copiés avant le remplissage des champs ; commande PowerShell à côté de `grep`, gabarits et documents du modèle exclus ; précisions sur les champs ; vocabulaire.

Essai du chef de projet du 2026-11-19 (deux sessions Claude Code lancées avec `AGENT_NOM` dans deux terminaux PowerShell) :
- **Hooks Claude Code** (`.claude/settings.json`) : la commande utilisait `$CLAUDE_PROJECT_DIR`, que seul bash remplace ; sous PowerShell et cmd, Python ne trouvait pas le script et aucune veille n'était lancée. La commande lit maintenant la variable depuis Python, ou remonte depuis le dossier courant, comme celle de Codex. Vérifiée sous bash, PowerShell et cmd.
- `tests_veille.py` : les commandes des hooks Claude Code et Codex sont lancées telles qu'écrites dans les réglages (149 cas).
- **Essai repris avec le hook corrigé** (13:41 +0100, Claude Code 2.1.326 en ligne de commande, copie de test) : `AGENT_NOM` = Fable puis Sonnet donnent `.inbox-lastread-fable` et `.inbox-lastread-sonnet` ; sans nom, `.inbox-lastread-ide-claude`. Seul le hook de démarrage a été exercé : les sessions n'ont pas pu se connecter. Lancement depuis bash, pas depuis PowerShell.
- **`AGENT_NOM` documenté** : marche à suivre, contrôle par la première ligne du rapport, pointeurs attendus et limites (variable propre au terminal, onglets d'une même fenêtre) dans `LISEZ-MOI.md` (« Plusieurs agents dans le même IDE ») ; renvois dans `AGENTS.md` § 7 et la consigne 002.

Décisions du chef de projet du 2026-11-19, sur les propositions de Gemini :
- **Petite équipe à trois agents par défaut** : orchestrateur (qui tient aussi le rôle de superviseur-planificateur et garde le nom « orchestrateur »), développeur, auditeur de préférence chez un autre éditeur. L'équipe complète (superviseur séparé, consultant) reste décrite ; la variante chez un seul éditeur aussi, avec sa limite. `AGENTS.md` § 4, charte § 3, § 5 et § 8, `LISEZ-MOI.md`, `ETAT-DU-PROJET.md`, consigne 001.
- **Échange direct entre développeur et auditeur** dans l'INBOX, orchestrateur en copie : demande de revue, corrections, contre-vérification ; le GO et l'« arbitrage requis » vont à l'orchestrateur. `AGENTS.md` § 4 et § 6, charte § 3 et § 3.1, `_GABARIT-etapes-coding.md`, consigne 002.
- **Message de reprise unique** pour l'orchestrateur d'une petite équipe. Consigne 002.
- **Organigramme** : trois boutons (petite équipe par défaut, deux équipes complètes) ; tableau et cycle adaptés à la composition ; étape « État du projet » ; échange direct ; Git du chef de projet « en dernier recours » ; `005-A-TRANCHER` retiré de la ligne du superviseur ; agents ponctuels dans `Dev/` sur dispatch ; vocabulaire ; lien vers la présentation. Le sous-titre « non livrée » reste jusqu'à la livraison.
- **Présentation** : cycle complet en onze étapes, identique à celui de l'organigramme ; « trois agents pour démarrer » à la place de « 5 rôles » ; exemple d'INBOX en échange direct (cas de test adapté : Fable en copie) ; rubriques de la veille ; mise en route ; lien vers l'organigramme.

Contre-vérification 4 de Codex du 2026-11-19 (NO-GO : `CONTRE-VERIFICATION-4-0.2.0-par-Codex-20261119.md`). Le circuit développeur, auditeur, orchestrateur est confirmé ; trois cas où une tâche se perdait ou revenait sont corrigés :
- **Exemples jamais lus (B1).** Les lignes actives sont déterminées sur le fichier entier, avant le découpage en entrées : citation, bloc de code à accents graves ou à tildes, ligne en retrait de quatre espaces ou d'une tabulation ne donnent ni titre, ni `Répond à`, ni `Statut`. Un bloc qui contient un titre daté et une barrière jamais refermée sont signalés. Les entrées nouvelles sont comptées sur ce même découpage.
- **Ligne `Répond à` entière (B2).** Un identifiant par ligne, rien d'autre ; une ligne mal formée suspend les clôtures de l'entrée (« RÉPONSE MAL FORMÉE, À VÉRIFIER »). Le cas de test qui attendait deux clôtures sur une ligne est retourné.
- **Contrôle d'effet avant archivage (B3).** `veille_inbox.py --controle-archivage <actif prévu> [--sauf "<chef de projet>"]` compare l'état de chaque entrée conservée, pour chaque agent, avant et après le retrait ; code 1 au moindre écart. Étape ajoutée au rituel (`AGENTS.md` § 7).
- **Identifiants (B5)** : une seule grammaire pour produire, lire un titre et lire une réponse (`Jean_Dupont` donne `…-jean-dupont`) ; `--nouvel-id` tient compte des archives.
- **Doublons (B4)** : régularisation en ajout seul par `Remplace : #?<empreinte>` ; l'entrée remplacée n'est plus une tâche, l'autre redevient closable ; règle temporelle écrite (une clôture acquise reste acquise).
- **Noms (B6)** : `cc`, `Tous`, `équipe`, `all` réservés, alerte dans le rapport ; titre sans destinataire principal signalé hors format. Espaces insécables devant « : » lus comme des espaces.
- **Documents (D1 à D4)** : relecture finale du consultant après la levée des réserves dans `_GABARIT-etapes-coding.md` ; levée des réserves aussi après « GO après corrections » dans le schéma de la charte ; notice de l'INBOX renvoyée à la règle unique d'`AGENTS.md` § 7 ; description d'`agents-ide.json` alignée sur la petite équipe.
- `tests_veille.py` : 217 cas (213 sans la présentation à côté du modèle).

Contre-vérification 5 de Codex du 2026-11-19 (NO-GO : `CONTRE-VERIFICATION-5-0.2.0-par-Codex-20261119.md`). Les réserves de la contre-vérification 4 sont levées ou interceptées ; trois cas faisaient encore disparaître une tâche. Aucune fonction ajoutée, trois règles resserrées :
- **Frontière des entrées.** Un titre daté en colonne 1 ouvre toujours une entrée réelle ; les blocs de code ne sont cherchés que dans le corps de chaque entrée. Une barrière orpheline ne peut plus masquer le titre suivant, et un ajout en fin de fichier ne change plus la lecture des entrées précédentes. **Ceci remplace la règle écrite après la contre-vérification 4** : un exemple dont le titre daté est en colonne 1 redevient une entrée ; il s'écrit en citation (`> ## 2026-…`). Une entrée dont le corps contient une barrière jamais refermée ou un commentaire HTML est « à vérifier » : elle ne clôt ni ne remplace rien.
- **`Remplace`** : appliqué seulement si la réémission est du même auteur, porte un identifiant neuf, garde les mêmes destinataires principaux et ne contient qu'une ligne `Remplace` ; sinon refusé, avec son motif dans le rapport, et l'ancienne tâche reste visible. Empreinte calculée sur le titre et le corps.
- **Contrôle d'archivage pour toute l'équipe** : liste `equipe` dans `agents-ide.json` ; un membre qui n'a rien écrit garde ses tâches adressées à `Tous` ; sans liste à jour, le retrait d'une entrée collective est refusé. Les entrées sont comparées en entier, lignes non lues comprises.
- Aussi : nom de champ approchant (`Répond a`, caractère invisible) traité comme une ligne mal formée ; identifiants limités à l'ASCII ; archives lues une à une par `--nouvel-id` ; exemples de verdict dans le message de reprise de l'auditeur.
- `tests_veille.py` : 257 cas (253 sans la présentation à côté du modèle).

Contre-vérification 6 de Codex du 2026-11-19 (NO-GO : `CONTRE-VERIFICATION-6-0.2.0-par-Codex-20261119.md`). Les trois réserves de la contre-vérification 5 sont levées ; six constats traités, sans fonction nouvelle :
- **Réponse fictive entre deux titres d'exemple (C-01)** : les entrées situées entre deux entrées qui laissent un bloc de code ou un commentaire HTML ouvert sont « à vérifier » et ne closent ni ne remplacent rien. La règle peut faire réapparaître une tâche, jamais en faire disparaître une.
- **Agent seulement en copie (C-02)** : les noms en copie comptent parmi les personnes contrôlées avant archivage.
- **Nom contenant « -cc- » (C-04)** : `cc` n'ouvre les copies qu'après une virgule, un point-virgule ou un espace.
- **Liste d'équipe partiellement renseignée (C-03)** : un champ `{{...}}` ou un nom réservé dans `equipe` fait refuser le retrait d'une entrée collective.
- **Deux lignes `Remplace` identiques (C-05)** : refusées comme deux lignes.
- **Archive indécodable (C-06)** : `--nouvel-id` échoue (code 2) si l'INBOX ou une archive n'est pas de l'UTF-8 valide.
- Documents : l'auteur d'une entrée n'en reçoit pas la tâche ; stabilité du découpage formulée pour « l'ajout d'une nouvelle entrée » ; notice de l'INBOX corrigée.
- `tests_veille.py` : 290 cas (286 sans la présentation à côté du modèle).

Compatibilité Python 3.9 (cartographie du dépôt du 2026-11-25) :
- **Veille sous Python 3.9** : `veille_inbox.py` ne se chargeait pas (`TypeError` sur l'annotation `datetime | None`), alors que 3.9 est le minimum annoncé ; le hook taisait l'erreur et aucun rapport n'arrivait. `from __future__ import annotations` ajouté en tête de `veille_inbox.py` et de `tests_veille.py`. 290 cas réussis sous Python 3.9, 3.10 et 3.13.

Sécurité (analyse d'openai/community-plugins du 2026-11-25) :
- **Sécurité de la veille : plus d'écriture à travers un lien symbolique.** Un dépôt cloné pouvait remplacer le rapport (`derniere-detection-*.md`), le pointeur (`.inbox-lastread-*`) ou la marque du hook (`.dernier-rappel-*`) par un lien vers un fichier hors du projet, que la veille écrasait alors. La veille refuse désormais d'écrire un fichier qui est un lien, un fichier spécial ou qui se trouve dans un dossier lié du projet ; elle ne lit pas non plus un pointeur ou une marque liés, et le rapport affiche une alerte. Écriture par fichier temporaire puis remplacement. `veille_inbox.py` (`ecriture_sure`, `ecrire_sur`), `veille_hook.py` ; `tests_veille.py` : 361 cas (9 nouveaux, « lien piégé »).

## [0.1.2] : 2026-11-19

Livrée le 2026-11-19 à 10:45 +0100, sur décision du chef de projet, **sans relecture croisée** : changements de documentation et de rangement seulement, aucun code modifié. Archive `AgoraMesh-MD_0.1.2.zip`, empreinte dans `AgoraMesh-MD_0.1.2.zip.sha256`.

### Modifié
- Règle de rangement des versions (`LISEZ-MOI.md` § Versions) alignée sur la pratique : un seul dossier de travail `AgoraMesh-MD/`, sans numéro ; numéro dans `VERSION` ; chaque livraison = archive `AgoraMesh-MD_<x.y.z>.zip` + empreinte SHA-256, rangées hors du modèle. Les étapes « ouvrir » et « livrer » une version sont décrites. Remplace la règle de la 0.1.1, qui prévoyait un dossier `AgoraMesh-MD_<x.y.z>/` par version.
- Présentation renommée `AgoraMesh-MD.html` (sans numéro) ; la version figure dans son titre.
- Mentions de version passées en `0.1.2`.

## [0.1.1] : 2026-11-19

Livrée le 2026-11-19 à 10:21 +0100, sur décision du chef de projet, **sans relecture croisée** : changements écrits et testés par Claude seul (7 cas de test de la veille sur copie temporaire, hooks Claude Code et Codex). Archive `AgoraMesh-MD_0.1.1.zip`, empreinte dans `AgoraMesh-MD_0.1.1.zip.sha256`.

### Corrigé
- **Clôture des tâches par la veille** : une ligne `Répond à : <date heure> - <auteur>` ne clôt plus que la tâche dont l'horodatage **et** l'auteur correspondent. Auparavant, deux tâches de même heure venant d'auteurs différents étaient closes ensemble (constat de la relecture Codex du 2026-11-19). En cas de doute, la tâche reste visible. `100-equipe/outil-veille-inbox/veille_inbox.py`

### Ajouté
- `VERSION` à la racine du modèle (numéro seul) ; la veille l'affiche dans son rapport (« Modèle : AgoraMesh-MD <version> »), pour repérer un projet parti d'une ancienne version.
- `CHANGELOG.md` (ce fichier) : l'historique quitte `LISEZ-MOI.md`, qui ne garde que la version courante.

### Modifié
- Dossier de version à plat : `AgoraMesh-MD_<x.y.z>/` est le modèle lui-même (plus de double imbrication) ; la présentation `AgoraMesh-MD_<x.y.z>.html` est placée à côté.
- Mentions de version passées en `0.1.1`.

## [0.1.0] : 2026-11-19

Première version sous le nom AgoraMesh-MD et en numérotation `x.y.z` ; reprend le travail daté `20261119`. Archive `AgoraMesh-MD_0.1.0.zip`, SHA-256 `591a3848cb892a0882f3fd96dbcb0607a4545afed6b0d1f4b774578999553c59`.

| Correction / amélioration | Où |
|---|---|
| **Identité et numérotation du modèle** : nom **AgoraMesh-MD**, seule graphie employée, dans les documents et les noms de dossiers ; numérotation `x.y.z` à partir de `0.1.0`, à la place des versions datées. | `LISEZ-MOI.md` ; `AGENTS.md` ; charte ; `Log_Works.md` ; présentation ; dossiers `AgoraMesh-MD_0.1.0/` |
| **Fiabilisation de la veille INBOX** : correspondance par mot entier pour `TOUS` (évite les faux positifs sur `"all"`), reconnaissance stricte de l'auteur (évite les collisions de préfixes), pointeur par IDE tant que `agents-ide.json` n'est pas rempli (`suffixe_lecteur`), tolérance à un fichier pointeur corrompu. | `100-equipe/outil-veille-inbox/veille_inbox.py` |
| **Dédoublonnage des hooks plus fidèle et propre** : prise en compte de tout le rapport hors horodatage (les entrées `cc` et alertes ne sont plus masquées) ; `sys.dont_write_bytecode = True` pour éviter `__pycache__/`. | `100-equipe/outil-veille-inbox/veille_hook.py` |
| **Instanciation et hygiène du dépôt** : ajout de `--include=*.json` dans la commande `grep` des champs `{{...}}` (pour inclure `agents-ide.json`), retrait de l'entrée obsolète `.claude/.inbox-lastread` dans `.gitignore`, uniformisation des fins de ligne en `LF`. | `LISEZ-MOI.md` ; `.gitignore` ; ensemble du modèle |
| **Hooks Codex indépendants du dossier courant** : la commande remonte depuis le dossier courant jusqu'à trouver `100-equipe/outil-veille-inbox/veille_hook.py` ; elle marche depuis un sous-dossier (`Dev/`…) et se tait (code 0) si l'outil est absent, au lieu d'échouer en code 2. | `.codex/hooks.json` |
| **Modèle neutre** : retrait de la mention du projet d'origine de la composition de référence ; `__pycache__/` ajouté au `.gitignore`. | `AGENTS.md` § 4 ; `.gitignore` |

## [20261118] : version datée

| Bonne pratique | Où |
|---|---|
| **Composition de référence de l'équipe** (Claude Code lead, ChatGPT/Codex relecteur croisé, Antigravity/Gemini relecture finale sans code) proposée par défaut, avec les droits qui en découlent (Codex seul rédacteur de `.codex-suivi/`, Gemini sans écriture dans le code) ; table IDE → agent pré-remplie. | `AGENTS.md` § 4 ; `100-equipe/outil-veille-inbox/agents-ide.json` ; charte § 3 |
| **Veille déclenchée à la lecture** pour tous les agents et tous les IDE (voir ci-dessous, lignes « Veille »), au lieu du seul hook de démarrage de Claude Code. | `AGENTS.md` § 7 |
| **Corpus ou données réelles locales en lecture seule** *(optionnel)* : jamais copiés dans le dépôt ni dans `100-equipe/`, jamais transmis à un service externe sans décision. | `AGENTS.md` § 5 et § 9 |
| **Versions de l'outillage figées** (verrouillage des dépendances, SDK épinglé) et **aucune conversion de fins de ligne** (`.gitattributes`). | `AGENTS.md` § 10 et § 11 ; `.gitattributes` |
| **Chaque amendement de `AGENTS.md` cite sa version sortante** archivée, au format `AGENTS_AAAAMMJJ_hhmm.md`. | `AGENTS.md` § 13 |

## [20261116] : version datée

Issues de la mise en œuvre du 2026-11-16 (instanciation d'une équipe Claude + Codex + Gemini sur une reprise de code) :

| Bonne pratique | Où |
|---|---|
| **Protocole des points à trancher** : question inscrite aussitôt dans `005-A-TRANCHER` (date, auteur, contexte technique, question, 3 options dont la 1re recommandée et détaillée, statut `EN ATTENTE`), posée immédiatement dans le chat de l'IDE, réponse `>> chef de projet :`, statut `RÉSOLU` par l'auteur seul, décision dans `090-Decisions/` si structurante. Pas de 3e option inventée. | `AGENTS.md` § 7 bis ; `005-A-TRANCHER-CHEF-DE-PROJET.md` (modèle de question, points de démarrage au format) ; charte § 4.2 |
| **Tâche lue et attribuée = tâche traitée** : FAIT, EN COURS, BLOQUÉ ou refus motivé, jamais le silence ; au début de chaque session, l'agent traite d'abord ses tâches ouvertes. | `AGENTS.md` § 1 et § 7 ; charte § 4.12 ; en-tête de l'INBOX |
| **Demande aux agents de traiter leurs tâches** : messages prêts à coller dans le chat de chaque IDE (lead, relecteur, consultant, relance générale) et format de compte rendu. | `100-equipe/050-Consignes/_GABARIT-consigne-002-reprise-session-agents.md` |
| **Veille déclenchée par la lecture de `010-INBOX.md` ou `AGENTS.md`, pour tous les agents et tous les IDE** : hooks Claude Code (démarrage, chaque message, après lecture) ; hooks Codex (mêmes moments, à approuver une fois) ; règle permanente et workflow `/veille` pour Antigravity ; encadré en tête des deux fichiers pour tout autre IDE. Un rappel identique n'est injecté qu'une fois. | `100-equipe/outil-veille-inbox/veille_hook.py`, `agents-ide.json` ; `.claude/settings.json` ; `.codex/hooks.json` ; `.agents/rules/veille-inbox.md`, `.agents/workflows/veille.md` ; `AGENTS.md` § 7 |
| **Veille par agent plus juste** : pointeur propre à chaque agent ; destinataires (tâche) distingués des copies `cc` (information) ; tâche close par une ligne `Répond à : <date heure> - <auteur>` ; tâches « ouvertes » et « à confirmer » ; points `EN ATTENTE` ; titres hors format signalés. | `100-equipe/outil-veille-inbox/veille_inbox.py` ; en-tête de l'INBOX |
| **`ETAT-DU-PROJET.md`** à la racine, tenu par le lead seul, lu juste après `AGENTS.md`, mis à jour à chaque clôture de lot. | racine |
| **`Log_Works.md`** : registre des évolutions et corrections, une ligne par changement, ajout seul, types `CORR` `ÉVOL` `OUTIL` `ORGA` `INCID`. | racine ; `AGENTS.md` § 6 |
| **Archivage de l'INBOX** déclenché à 100 Ko ou 50 entrées, au moins une fois par mois (au lieu de chaque semaine). | `AGENTS.md` § 7 |
| **Leçons d'incidents** : instantané avant toute réécriture d'un fichier commun (un émargement avait été écrasé à l'instanciation) ; aucune sortie de compilation, environnement ou temporaire hors du projet. | `AGENTS.md` § 5, § 6, § 12 ; charte § 4.5 et § 8 |
| **Plusieurs IDE sur un même dossier** : colonne « Environnement » dans les rôles, relecture de la fin de l'INBOX en début de session, jamais deux agents sur un même fichier. | `AGENTS.md` § 4 et § 10 ; charte § 3 et § 4.11 |
| **Revue croisée par lots** (`L0` constat de référence, puis `L1`…), contre-vérification après NO-GO, relecture finale du consultant pour l'interface. | `AGENTS.md` § 6 ; charte § 4.8 et § 5 |
| **Reprise de code existant** *(optionnel)* : code reçu gelé, copie dans `Dev/` contrôlée par manifeste SHA-256, premier commit = code reçu inchangé, non-régression. | `AGENTS.md` § 3, § 5, § 6, § 11 ; charte § 4.13 |
| Décisions numérotées (`AAAAMMJJ-decision-<NNN>-<sujet>.md`) ; `.gitignore` des pointeurs de veille. | `090-Decisions/_GABARIT-decision.md` ; `.gitignore` |

## [20260930] : version datée

Première version de la lignée.
