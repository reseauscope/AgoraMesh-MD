# AgoraMesh-MD 0.3.0 — Modèle de projet piloté par une équipe d'agents

**AgoraMesh-MD** est un modèle neutre d'orchestration agentique autonome, multi-IDE, piloté par fichiers Markdown et INBOX, pour un projet mené par un chef de projet et une équipe d'agents IA (un superviseur-planificateur, un orchestrateur, un développeur, un auditeur, un consultant optionnel, des agents ponctuels), chacun dans sa session d'IDE. Il fixe les règles de travail, les droits par répertoire, le canal d'échange (INBOX), le protocole des points à trancher, la veille de l'INBOX et les gabarits de handoff, revue et décision. Il ne contient aucune donnée d'un projet particulier.

## Nouveautés de la version 0.2.0 (par rapport à 0.1.2)

**Changement d'organisation, incompatible avec les projets instanciés en 0.1.x** (rôles, droits et champs `{{...}}` renommés).

| Correction / amélioration | Où |
|---|---|
| **Équipe à six rôles** : chef de projet, superviseur-planificateur, orchestrateur, développeur, auditeur, consultant (optionnel), plus les agents ponctuels. L'ancien « lead » est réparti entre superviseur-planificateur, orchestrateur et développeur ; le « relecteur croisé » devient l'auditeur, qui ne code plus. | `AGENTS.md` § 4 ; charte § 3 |
| **Petite équipe à trois agents par défaut** : l'orchestrateur tient aussi le rôle de superviseur-planificateur ; l'auditeur est de préférence chez un autre éditeur que le développeur. Superviseur séparé et consultant en équipe complète. | `AGENTS.md` § 4 ; charte § 3 |
| **Échange direct entre développeur et auditeur**, orchestrateur en copie : demande de revue, corrections, contre-vérification. | `AGENTS.md` § 4 ; charte § 3 ; consigne 002 |
| **Répartition des tâches** écrite : qui fait, qui valide. | charte § 3.1 |
| **Droits par rôle** : le développeur écrit dans `Dev/` ; seul l'orchestrateur commite, après le GO de l'auditeur et le feu vert du chef de projet ; agents ponctuels dans `Dev/` sur dispatch tracé seulement (contradiction des versions précédentes levée). | `AGENTS.md` § 4, § 5, § 11, § 12 ; consigne 001 |
| **Un nom unique par agent, une session par agent** ; plusieurs agents dans un même IDE grâce à `AGENT_NOM` ; auditeur indépendant du développeur (autre session, autre éditeur de préférence). | `AGENTS.md` § 4 et § 7 ; `agents-ide.json` |
| **Un message de reprise par rôle**, et un message unique pour l'orchestrateur d'une petite équipe ; émargement avec IDE et modèle. | consigne 002 ; charte § 8 |
| **Veille refondue** après sept relectures croisées : chaque entrée de l'INBOX porte un **identifiant unique et stable** (`--nouvel-id` ; aujourd'hui dans le champ `id`), et une réponse la désigne par cet identifiant (aujourd'hui le champ `répond à`) ; clôture par statut final seulement (`FAIT`, `LOT CLOS`, `PRÊT POUR LA REVUE`, `REFUS`) ; noms comparés en entier ; pointeurs sans collision ; un bloc de code ne masque jamais une entrée ; contrôle d'effet avant tout archivage, pour toute l'équipe (`--controle-archivage`) ; 290 cas de test de la veille (`tests_veille.py`) à cette version. **Format de l'INBOX incompatible avec les versions 0.1.x.** | `100-equipe/outil-veille-inbox/veille_inbox.py`, `tests_veille.py` ; `AGENTS.md` § 7 ; `010-INBOX.md` |
| **Règle de numérotation précisée** pour les versions `0.x`. | `LISEZ-MOI.md` § Versions |

Historique complet : `CHANGELOG.md`.

## Ce que le modèle apporte
- `VERSION` : numéro de la version du modèle dont part le projet (la version du projet lui-même est dans `ETAT-DU-PROJET.md`).
- `CHANGELOG.md` : historique des versions du modèle.
- `AGENTS.md` : source de vérité unique (rôles, droits, méthode, INBOX, points à trancher, interdictions).
- `CLAUDE.md` : une ligne, `@AGENTS.md`, pour que Claude Code charge `AGENTS.md` même si un `CLAUDE.md` est ajouté (voir Prérequis). Aucune règle.
- `REVIEW.md` : consignes de revue de l'auditeur, classes de constats Important, Mineur et Préexistant.
- `APPROBATIONS.md` : politique d'approbation, qui approuve quoi et la preuve écrite à retrouver ; aucun service payant sans décision du chef de projet.
- `ETAT-DU-PROJET.md` : état courant (version, code, équipe, chantiers, attente du chef de projet).
- `Log_Works.md` : registre des changements.
- `100-equipe/000-CHARTE-EQUIPE.md` : fonctionnement de l'équipe, cycle d'un chantier, émargement.
- `100-equipe/010-INBOX.md` : canal d'échange en ajout seul.
- `100-equipe/005-A-TRANCHER-CHEF-DE-PROJET.md` : ce qui attend une décision, au format du protocole.
- Gabarits : `030-Handoffs/` (handoff, suivi d'étapes, journal de chantier), `040-Revues/`, `050-Consignes/` (accueil, reprise de session, ajout d'un skill), `060-Etats-des-lieux/`, `090-Decisions/`, `000-Cadrage/`. Fichier vivant de `000-Cadrage/` : le lexique du projet (`LEXIQUE.md`), qui ne se copie pas.
- `100-equipe/outil-veille-inbox/` : veille de l'INBOX par agent (`veille_inbox.py`), adaptateur de hooks (`veille_hook.py`) et son lanceur (`veille.sh`, qui trouve Python), table IDE → agent (`agents-ide.json`), cas de test (`tests_veille.py`).
- `.claude/`, `.codex/`, `.agents/` : déclencheurs de veille pour Claude Code, Codex (ChatGPT) et Antigravity ; dans `.claude/settings.json`, en plus, l'accord humain demandé avant les commandes irréversibles courantes.
- Procédures pas à pas (skills) : `.agents/skills/` (Codex) et `.claude/skills/` (Claude Code, renvois vers les premiers) : émargement, réponse à une tâche, dispatch, revue croisée, archivage de l'INBOX, point d'avancement vérifié du plan d'action (`suivi-avancement`, avec son script `plan_stats.py`). Table de déclenchement : `AGENTS.md` § 6 ; pour en ajouter un : `100-equipe/050-Consignes/_GABARIT-skill.md`.
- `Dev/` : arborescence de code théorique et adaptable.

## Utilisation

### Phase A : le chef de projet seul, avant d'ouvrir les IDE

1. Copier le **contenu** du dossier `AgoraMesh-MD/` à la racine du nouveau projet : `AGENTS.md`, `.claude/`, `.codex/`, `.agents/` et `100-equipe/` doivent se trouver directement à la racine, sinon les déclencheurs de veille ne sont pas trouvés. Garder `LICENSE-AgoraMesh-MD` : les fichiers du modèle sont sous licence PolyForm Noncommercial 1.0.0 (usage non commercial seulement), et la licence doit accompagner toute copie ; le projet choisit librement la licence de ses propres fichiers.
2. Choisir l'équipe : pour chaque agent, un **nom unique**, un rôle et un IDE. Par défaut, trois agents : orchestrateur, développeur, et auditeur chez un autre éditeur que le développeur (exemples dans la charte § 9.1). Noms réservés, à ne pas donner à un agent : `cc`, `Tous`, `équipe`, `all`. Petite équipe : donner le même nom à `{{SUPERVISEUR}}` et `{{ORCHESTRATEUR}}`, et ne garder qu'une ligne pour cet agent dans les tableaux d'équipe (`AGENTS.md` § 4, charte § 3 et § 8, `ETAT-DU-PROJET.md`).
3. Copier chaque gabarit de consigne et de brief vers un fichier daté (`AAAAMMJJ-...`), dans le même dossier. Les fichiers `_GABARIT-*` restent tels quels : ils servent de modèles pendant tout le projet.
4. Renseigner les champs `{{...}}` (tableau ci-dessous) dans tous les fichiers, sauf les `_GABARIT-*`, `LISEZ-MOI.md` et `CHANGELOG.md`. Pour les repérer :

   PowerShell :
   ```powershell
   Get-ChildItem -Recurse -File -Include *.md,*.json | Where-Object { $_.Name -notlike '_GABARIT-*' -and $_.Name -notin 'LISEZ-MOI.md','CHANGELOG.md' } | Select-String -SimpleMatch '{{'
   ```
   bash :
   ```bash
   grep -rn "{{" --include=*.md --include=*.json --exclude="_GABARIT-*" --exclude=LISEZ-MOI.md --exclude=CHANGELOG.md .
   ```
   Une fois les champs remplis, la commande ne doit plus afficher que des `{{A_RENSEIGNER}}`, qui se complètent pendant la phase B.
   Vérifier ensuite la taille d'`AGENTS.md` : le modèle est livré à moins de 200 octets de la limite de 30 000, et des descriptions longues la font dépasser. Au-delà, le rapport de veille affiche une alerte « `AGENTS.md` pèse … octets » : Codex tronquerait le fichier sans le dire. Raccourcir les descriptions, ou déplacer du détail vers la charte avec l'accord du chef de projet.
5. Retirer les sections marquées *(optionnel)* qui ne concernent pas le projet (consultant, reprise de code, plusieurs postes). Sans agent ponctuel prévu au démarrage : retirer leurs lignes, ou écrire « aucun pour l'instant ».
6. Renseigner `100-equipe/outil-veille-inbox/agents-ide.json` : l'agent par défaut de chaque IDE, la clé `orchestrateur` (le nom de l'orchestrateur, le même que `{{ORCHESTRATEUR}}` partout ; sans elle, `ANNULÉ`, `SUSPENDU` et `REPRIS` restent sans effet), la clé `auditeur` (sans elle, pas de garde de rôle), et la liste `equipe` de tous les membres (à compléter à l'arrivée d'un agent ponctuel). Si plusieurs agents partagent un IDE, suivre « Plusieurs agents dans le même IDE » ci-dessous. Dans Codex, approuver les hooks du projet (`/hooks` en ligne de commande, « Review hooks » dans l'application), ou ceux du plugin `agoramesh` s'il remplace `.codex/` (« Prérequis »). Dans Antigravity, vérifier que la règle `veille-inbox` est active et autoriser l'exécution automatique de la commande de veille.

### Phase B : avec les agents

7. Démarrer chaque agent avec son message de la consigne 002. Chacun lit `AGENTS.md`, `ETAT-DU-PROJET.md` et la charte, puis émarge dans la charte (§ 8) avant toute mission.
8. Arbitrer les points `EN ATTENTE` de `005-A-TRANCHER` (périmètre, dépôt git, choix techniques, seuils…), que les agents posent dans le chat selon le protocole § 7 bis.
9. L'orchestrateur consigne l'instanciation dans `090-Decisions/AAAAMMJJ-decision-001-instanciation.md` et dans la première ligne de `Log_Works.md`.
10. Le superviseur-planificateur rédige la note de cadrage à partir de `100-equipe/000-Cadrage/_GABARIT-note-de-cadrage.md`, complète le lexique du projet (`100-equipe/000-Cadrage/LEXIQUE.md`, déjà présent et ouvert à la phase A : sigles, noms courts et noms de code que le chef de projet emploie, validés par lui ; charte § 4.14), puis met à jour `ETAT-DU-PROJET.md`.
11. Le développeur adapte `Dev/` à la pile technique choisie (ou y copie le code reçu, avec manifeste SHA-256).

### Plusieurs agents dans le même IDE

La veille reconnaît l'agent d'une session à la variable `AGENT_NOM`, lue au lancement de la session. Sans elle, la session prend l'agent par défaut de l'IDE (`agents-ide.json`) : deux agents du même IDE partageraient alors le même pointeur de lecture, et la lecture de l'un masquerait les nouveautés à l'autre.

1. Ouvrir **un terminal par agent**, dans le dossier du projet.
2. Dans chaque terminal, donner le nom de l'agent puis lancer l'IDE en ligne de commande. PowerShell :
   ```powershell
   $env:AGENT_NOM = "<Nom>"; claude
   ```
   bash :
   ```bash
   AGENT_NOM="<Nom>" claude
   ```
3. Vérifier le nom, dans le même terminal avant de lancer l'IDE, ou en demandant à l'agent de lancer la commande :
   ```
   python 100-equipe/outil-veille-inbox/veille_inbox.py --ide claude --sans-maj
   ```
   La première ligne doit porter le nom de l'agent : `# Veille INBOX : <Nom>`. Sans nom après les deux-points, la session n'a ni `AGENT_NOM` ni agent par défaut.
4. Après le premier démarrage, `100-equipe/outil-veille-inbox/` contient un pointeur par agent (fichiers cachés) : `.inbox-lastread-<nom en minuscules>` pour un nom simple (`.inbox-lastread-fable`). Un fichier `.inbox-lastread-ide-claude` signale une session lancée sans nom alors que `agents-ide.json` n'est pas renseigné.

Limites :

- **La variable appartient au terminal.** Elle se définit avant de lancer l'IDE ; une session déjà ouverte ne la prend pas. Dans un nouveau terminal, elle est à redéfinir.
- **Les onglets ou conversations d'une même fenêtre d'application portent tous le même nom** `[supposé]` : ils héritent de l'environnement de l'application, où la variable n'a qu'une valeur. Pour plusieurs agents d'un même éditeur, utiliser des terminaux séparés.
- `[vérifié]` le 2026-11-19 sous Windows avec Claude Code en ligne de commande, au démarrage de la session : un pointeur par nom, pointeur de l'IDE sans nom. `[supposé]` pour Codex et Antigravity (même variable, non essayé) : remplacer `claude` par la commande et le nom de l'IDE.

## Champs à renseigner

| Champ | Sens |
|---|---|
| `{{NOM_PROJET}}` | Nom du projet |
| `{{DATE_CREATION}}` | Date et heure lues sur l'horloge à la création, au format `AAAA-MM-JJ HH:MM +zzzz` |
| `{{CHEF_DE_PROJET}}` | Personne qui arbitre |
| `{{SUPERVISEUR}}` | Agent superviseur-planificateur : cadrage, lots, état du projet. Petite équipe : même nom que `{{ORCHESTRATEUR}}`, et même IDE |
| `{{ORCHESTRATEUR}}` | Agent orchestrateur : handoffs, INBOX, git |
| `{{DEVELOPPEUR}}` | Agent développeur : code et tests |
| `{{AUDITEUR}}` | Agent auditeur : revue croisée, sans écriture de code |
| `{{CONSULTANT}}` | Agent conseil ou relecture finale, sans écriture de code (optionnel) |
| `{{IDE_SUPERVISEUR}}`, `{{IDE_ORCHESTRATEUR}}`, `{{IDE_DEVELOPPEUR}}`, `{{IDE_AUDITEUR}}`, `{{IDE_CONSULTANT}}` | Environnement de chaque agent (ex. Claude Code, ChatGPT, Antigravity) |
| `{{AGENT_PONCTUEL_1}}`, `{{AGENTS_PONCTUELS}}` | Agents appelés à la demande (optionnel : retirer la ligne, ou écrire « aucun pour l'instant ») |
| `{{SEUIL_FICHIERS}}` | Nombre de fichiers modifiés par script au-delà duquel l'accord du chef de projet est requis. Valeur provisoire à l'instanciation, confirmée par le point 4 de `005-A-TRANCHER` |
| `{{SEUIL_INBOX}}` | Déclencheur de l'archivage de l'INBOX (par défaut 100 Ko ou 50 entrées), confirmé par le point 5 de `005-A-TRANCHER` |
| `{{DOSSIER_CODE_RECU}}` | Dossier du code reçu, gelé (reprise de code, optionnel) |
| `{{CORPUS_LOCAL}}` | Dossier de données réelles locales, en lecture seule (optionnel) |
| `{{DESCRIPTION_DU_PROJET_EN_TROIS_LIGNES}}`, `{{DESCRIPTION_DU_PROJET_EN_CINQ_LIGNES}}`, `{{MISSION_DU_PROJET}}` | Description du projet |
| `{{DONNEES_SENSIBLES_DU_PROJET}}` | Données à ne pas sortir du projet |
| `{{DESCRIPTION_DES_POSTES_ET_SUPPORTS}}` | Postes et supports utilisés |
| `{{A_RENSEIGNER}}` | Point qui se complète pendant le projet, après un arbitrage ou le cadrage (phase B). N'empêche pas l'émargement |

## Vocabulaire

| Mot | Sens dans ce modèle |
|---|---|
| **Chantier**, **lot** | Un chantier est un travail à mener ; il se découpe en lots courts (`L0`, `L1`…), relus un par un. |
| **Handoff** | Fiche de passage de relais : ce qu'il faut faire, sur quels fichiers, avec quelles contraintes. |
| **Dispatch** | Entrée de l'INBOX par laquelle l'orchestrateur attribue un travail à un agent. |
| **INBOX** | Fichier `100-equipe/010-INBOX.md` : le canal d'échange de l'équipe, complété par ajout seulement. |
| **Veille** | Outil qui indique à chaque agent ses tâches ouvertes et les nouveautés de l'INBOX. |
| **Hook** | Réglage d'un IDE qui lance la veille tout seul, au démarrage ou à la lecture de l'INBOX. |
| **Émargement** | Ligne que chaque agent coche dans la charte pour dire qu'il a lu les règles. |
| **Régime L, C, D** | Niveau de risque d'une action : réversible, visible hors du dépôt, irréversible (`AGENTS.md` § 6). |

## Prérequis
- Veille et hooks : Python 3.9 ou plus, accessible par la commande `python3`, `python` ou `py` (essayées dans cet ordre par `100-equipe/outil-veille-inbox/veille.sh`), lancés depuis la racine du projet (dossier qui contient `AGENTS.md`). Sans Python utilisable, l'agent lit « VEILLE INBOX EN PANNE » et toute écriture qui nomme `010-INBOX.md` est refusée ; l'arrêt d'urgence (`STOP.md`) reste appliqué, par le lanceur lui-même.
- Codex en ligne (environnement cloud d'OpenAI) : d'après son image de référence `codex-universal`, lue mais pas lancée (l'environnement réel peut différer) `[supposé]`, Python 3.10 à 3.14 seulement, 3.14 par défaut. La version minimale du modèle (3.9) ne s'y règle donc pas par `CODEX_ENV_PYTHON_VERSION`. Une version demandée et absente de l'image n'arrête pas le démarrage : après un message d'erreur, la session ouvre son shell avec la version par défaut, et les réglages des autres langages ne sont pas appliqués non plus. Un agent qui doit tester sous 3.9 passe par `uv run --no-project --python 3.9 python -B …` (`uv` est dans l'image ; il faut que l'environnement ait accès au réseau), puis recopie dans son journal la sortie de `uv run --no-project --python 3.9 python -VV`, pas la version qu'il a demandée.
- Commandes à taper soi-même (`python 100-equipe/outil-veille-inbox/…` dans ce fichier et dans les skills) : `python` y désigne l'interpréteur du poste. Sur un Mac ou un Linux qui n'a que `python3`, taper `python3` ; sous Windows, `python` ou `py`.
- Claude Code : version 2.1.295 ou plus (le contrôle avant écriture refuse aussi quand le hook lui-même tombe en panne, réglage `onFailure`). **Sous Windows, Git for Windows est requis** : Claude Code lance les hooks par Git Bash, et sans lui par PowerShell, qui ne lit pas la commande `sh` des hooks. Codex sous Windows lance `commandWindows`, qui appelle `python` directement.
- Claude Code : hooks de `.claude/settings.json`. Codex (ligne de commande, application ChatGPT) : hooks de `.codex/hooks.json`, chargés seulement si le projet est approuvé ; **vérifier sur le poste que l'extension IDE les exécute** (la documentation d'OpenAI ne cite que la ligne de commande et l'application). Antigravity : pas de hook, règle `.agents/rules/` (ne pas créer de `GEMINI.md` à la racine : il primerait sur `AGENTS.md`).
- Claude Code ne charge `AGENTS.md` de lui-même que si le projet n'a pas de `CLAUDE.md`. Le modèle fournit donc un `CLAUDE.md` qui se borne à l'importer (`@AGENTS.md`) : ne pas retirer cette ligne et n'y écrire aucune règle, même après un `/init`. Les réglages et notes propres à un poste (`.claude/settings.local.json`, `CLAUDE.local.md`) sont ignorés par git.
- Claude Code demande l'accord de l'humain avant les commandes irréversibles les plus courantes (`rm -r` et ses variantes, `git reset --hard`, `git clean`, `git checkout .`, `git restore .`, push forcé, et `git -C <dossier>` suivi de `reset --hard`, `clean` ou `push --force`) : règles `permissions.ask` de `.claude/settings.json`, application du régime D (`AGENTS.md` § 6). Les mêmes familles sont listées pour l'outil PowerShell (`Remove-Item -Recurse` ou `-Force`, `rmdir /s`, `Format-Volume`, `Clear-Disk`, git destructeur) `[supposé]` : la forme `PowerShell(…)` de la règle n'a pas été essayée dans une session Windows. Ce n'est qu'un filet : seules les formes listées dans `.claude/settings.json` sont couvertes ; la règle lit le texte de la commande, et `bash -c "…"`, `find -delete`, une option inhabituelle ou un script qui supprime lui échappent ; en mode `bypassPermissions`, ne pas compter dessus ; le régime D s'applique toujours. Codex n'a pas d'équivalent dans `.codex/hooks.json`.
- Codex et Claude Code, autre possibilité : le **plugin `agoramesh`**, publié dans le dépôt du modèle (`plugins/agoramesh/`, hors du dossier à copier), un seul plugin pour les deux. Il apporte les mêmes hooks sans les copier dans le projet. Codex : `codex plugin marketplace add reseauscope/AgoraMesh-MD --ref main --sparse .agents/plugins --sparse plugins`, puis `codex plugin add agoramesh@agoramesh-md`, puis approuver ses hooks avec `/hooks` ; à chaque mise à jour du plugin, Codex redemande l'approbation. Claude Code : `/plugin marketplace add reseauscope/AgoraMesh-MD`, puis `/plugin install agoramesh@agoramesh-md`. Dans chaque IDE, ne garder que le plugin ou les hooks du projet (`.codex/hooks.json`, clé `hooks` de `.claude/settings.json`), sinon la veille se déclenche deux fois. Détails dans `plugins/agoramesh/README.md` du dépôt.
- Relire le travail d'un agent : `python 100-equipe/outil-veille-inbox/veille_inbox.py --trace "#<identifiant>"` (tout ce qui porte un identifiant INBOX) et `python 100-equipe/outil-veille-inbox/extraire_session.py <session.jsonl>` (extrait d'une session Codex ou Claude Code, clés masquées, avec l'empreinte du fichier ; la session reste sur le poste). Lecture seule, sans dépendance.
- Savoir qui relancer : `python 100-equipe/outil-veille-inbox/veille_inbox.py --relance` liste, pour chaque membre, ses tâches non closes, bloquées d'abord puis les plus anciennes, avec leur ancienneté ; « dormante » au-delà de 48 h (clé `relance_heures` d'`agents-ide.json`). Les tâches suspendues par l'orchestrateur sont à part. Lecture seule.
- Retrouver les questions laissées ouvertes : `python 100-equipe/outil-veille-inbox/veille_inbox.py --marqueurs` liste les marqueurs `A-TRANCHER(<n>)` laissés dans `Dev/`, les handoffs, chantiers, consignes et briefs, avec le statut de la question `<n>` de `005-A-TRANCHER` ; code 1 si une question est déjà tranchée (appliquer la réponse, retirer le marqueur), introuvable, en double ou sans statut lisible. Un fichier lié hors du projet est nommé, pas suivi. Lecture seule.
- Savoir si la veille a pu tourner : `python 100-equipe/outil-veille-inbox/veille_inbox.py --agent "<Nom>" --etat` affiche `{"etat": "ok"}`, `"alerte"` avec les motifs, ou `"panne"`, avec le code 0, 1 ou 2 ; pointeur inchangé.
- Quatre gardes de bonne foi, dans les mêmes hooks (refus ou demande d'accord motivés, pas une barrière) : **arrêt d'urgence**, tant que `STOP.md` existe à la racine du projet, toute écriture et commande est refusée, la lecture reste permise, même si `veille_inbox.py` ne se charge plus (le chef de projet le crée et le supprime lui-même ; aucun agent ne peut l'écrire, et son contenu n'a aucune autorité) ; **garde de rôle**, l'agent nommé par la clé `auditeur` d'`agents-ide.json` ne peut pas écrire dans `Dev/` ni dans `outil-veille-inbox/` (outils de fichiers, correctifs, et commandes shell qui y écrivent : redirection, `rm`, `mv`, `touch`, `tee`, `sed -i`, `Set-Content`, `Remove-Item` ; la copie qui sort de la zone et la lecture passent ; un script qui écrit lui-même n'est pas vu) ; **commit réservé**, quand la clé `orchestrateur` d'`agents-ide.json` est renseignée, un `git commit` ou un `git push` lancé par un autre agent n'est pas refusé mais soumis au chef de projet dans la session (Claude Code ; Codex : `[supposé]`, la demande y est peut-être sans effet), parce que seul l'orchestrateur commite et pousse (`AGENTS.md` § 4 et § 11) : l'accord vaut dérogation, pas routine. Un refus (arrêt, rôle, ajout seul de l'INBOX) l'emporte toujours sur cette demande. Ne sont pas vus : `git merge`, `revert`, `cherry-pick`, `pull` et `rebase`, un alias git, un commit fait par un script, une variable ou un outil MCP, et une session sans nom d'agent ou lancée sous le nom de l'orchestrateur (donner à chaque session son `AGENT_NOM`) ; **rappel de fin de tour** (événement Stop), une seule fois par session, si l'agent a des tâches ouvertes et n'a signé aucune entrée depuis le début de la session : il demande l'entrée `FAIT`, `EN COURS` ou `BLOQUÉ` et le Point de reprise. Ce rappel ne commite jamais rien et laisse finir en cas de doute.
- Les hooks de veille ne bloquent jamais l'agent. En cas d'erreur, ils ne se taisent pas : l'agent reçoit `VEILLE INBOX EN PANNE (<motif>)` et lit l'INBOX lui-même (`AGENTS.md` § 7). L'encadré en tête de `AGENTS.md` et de l'INBOX reste le filet de sécurité.
- La veille signale, sans modèle ni jeton, les secrets probables de l'INBOX (valeurs masquées), les dates impossibles et les feux verts cités par un agent. Avant un commit : `python 100-equipe/outil-veille-inbox/veille_inbox.py --controle-secrets` (`AGENTS.md` § 9 et § 11), qui parcourt `100-equipe/`, `Log_Works.md` et le code de `Dev/`.
- Un hook avant outil (`PreToolUse`) refuse toute réécriture de `010-INBOX.md`, qui est en ajout seul : outil d'écriture, correctif, redirection `>` (aussi `1>`, `2>`, `&>`, `>|`), `sed -i`, effacement. L'ajout en fin de fichier passe, comme le remplacement par copie du rituel d'archivage. Dans Codex, ce hook a le même filtre que le plugin : les commandes shell, les correctifs `apply_patch` et les outils de fichiers si Codex en expose. Il voit aussi les outils des serveurs MCP (`mcp__…`), par leurs seuls arguments de chemin ou de commande (voir « Limites connues »).
- Pour que la veille relève bien les tâches, chaque entrée de l'INBOX commence, sous son titre `## AAAA-MM-JJ HH:MM ±zzzz : OBJET`, par un bloc de champs : `- id :`, `- de :`, `- à :`, et pour une réponse `- répond à : #<identifiant>` et `- statut :` (`AGENTS.md` § 7). `veille_inbox.py --agent "<Nom>" --modele-entree` donne le squelette, heure et identifiant compris.

## Confiner les agents (facultatif)
Le modèle ne fournit aucun bac à sable et n'en exige aucun : c'est un réglage du poste. Il borne au niveau du système ce que les commandes d'un agent peuvent lire, écrire et joindre sur le réseau, ce que les règles de `permissions.ask` (qui lisent le texte d'une commande) ne savent pas faire. Il fait respecter la portée d'autonomie du handoff : la liste « domaines réseau permis » se recopie telle quelle dans `sandbox.network.allowedDomains` du poste de l'exécutant (vide : aucun réseau), et se retire à la fin du lot.
- **Claude Code** a un bac à sable intégré, bâti sur [sandbox-runtime](https://github.com/anthropics/sandbox-runtime) d'Anthropic : rien à installer sous macOS ; sous Linux et WSL2, les paquets `bubblewrap` et `socat`. **Sous Windows natif, il n'y en a pas** (les commandes tournent sans bac à sable) : lancer Claude Code dans WSL2. L'activer dans `~/.claude/settings.json` (tous les projets) ou dans `.claude/settings.local.json` (ce poste et ce projet, ignoré par git), **jamais dans `.claude/settings.json`**, qui est partagé : `outils/tests_reglages_bac_a_sable.py` (dépôt du modèle) n'y admet que des clés qui resserrent. Exemple : `{"sandbox": {"enabled": true, "network": {"allowedDomains": ["github.com"]}}}` ; ajouter `"failIfUnavailable": true` pour refuser de démarrer sans bac à sable au lieu de continuer sans. La commande `/sandbox` montre l'état et les dépendances manquantes.
- **Ce qu'il couvre** : les commandes shell de l'agent (Bash, PowerShell) et leurs sous-processus. Les outils de fichiers (Read, Edit, Write) suivent les règles de permission ; **les hooks, donc la veille, et les serveurs MCP tournent hors du bac à sable**. Les règles `permissions.ask` du régime D restent appliquées aux commandes confinées (ce sont des règles à motif : l'approbation automatique des commandes confinées ne saute que les règles `Bash` nues).
- **Codex** a son propre bac à sable (réglage `sandbox_mode`), à régler dans `~/.codex/config.toml`, jamais en `danger-full-access` dans un fichier du projet.
- **La veille elle-même** n'a besoin d'aucun réseau et n'écrit que dans `100-equipe/outil-veille-inbox/` : la CI du dépôt du modèle le vérifie sous sandbox-runtime, réseau fermé : la veille marche avec ce seul droit d'écriture, et aucun autre fichier ne change quand on lui ouvre tout le projet (`outils/essai_bac_a_sable.py`, sauté sur un poste sans `srt`).

## Relire une session d'IDE
L'exécutant cite ses sessions dans son journal de chantier (ligne « Sessions » : IDE, identifiant, commit de départ) ; l'auditeur y retrouve les preuves du journal (`AGENTS.md` § 6 et § 9, gabarit de revue). Les fichiers restent sur le poste :
- Codex : `~/.codex/sessions/AAAA/MM/JJ/rollout-*.jsonl` ; l'identifiant et le commit de départ sont dans la première ligne (`session_meta`).
- Claude Code : `~/.claude/projects/<dossier du projet>/<identifiant>.jsonl`.

Pour parcourir une session Codex, le lecteur open source [euphony](https://github.com/openai/euphony) convient, à quatre conditions : ouvrir un **fichier local** (jamais une URL publique avec `?path=`, qui suppose une session publiée) ; ne pas activer la **traduction** (elle envoie le texte à l'API d'OpenAI) ; ne lancer son serveur que sur `127.0.0.1` ; ne pas utiliser le **mode éditeur** sur une pièce de revue. Il ne montre ni les tours interrompus (`turn_aborted`) ni les compactages de contexte (`compacted`) : les chercher dans le fichier lui-même. Il ne lit pas les sessions Claude Code.

## Limites connues
Le modèle est un travail en cours. Dire ce qu'il ne garantit pas évite de s'y fier plus qu'il ne faut (idée reprise de la section « Acknowledging open problems » de la constitution de Claude, `anthropics/claude-constitution`).
- **Les règles se lisent, elles ne s'exécutent pas.** Un agent peut mal lire `AGENTS.md` ou le suivre à moitié ; la veille et les hooks n'en attrapent que la part mécanique ; le reste, seules la revue croisée, le feu vert et l'essai à blanc (`outils/essai-a-blanc/`, dans le dépôt du modèle) le rattrapent, et l'essai se note à la main, faute de modèle gratuit en CI.
- **Les hooks sont des garde-fous, pas des barrières** (`AGENTS.md` § 7) : ils ne voient que les écritures et les commandes qu'ils savent reconnaître. Un outil d'un serveur MCP n'a pas de forme connue : la garde ne regarde que ses arguments de chemin ou de commande (`path`, `file`, `command`, `uri`…). Elle le refuse tant que `STOP.md` existe s'il en porte un, et quand l'un d'eux nomme `010-INBOX.md` ; un outil sans chemin ni commande, un message au chef de projet par exemple, passe toujours. C'est un filtre sur des noms : un chemin découpé ou encodé, ou un argument d'un autre nom, lui échappe ; la garde de rôle de l'auditeur ne voit pas ces outils, la protection de `STOP.md` lui-même n'en voit que les commandes, et un éditeur qui ne passe pas ses outils MCP aux hooks n'est pas couvert (Codex : `[supposé]`). Antigravity n'a pas de hook, seulement la règle `.agents/rules/veille-inbox.md` et le workflow `/veille`.
- **La veille lit le texte sans le comprendre.** Elle signale feux verts cités, auteurs à vérifier, doublons et secrets par motif ; une consigne cachée dans un document reçu ou une demande trompeuse bien formée ne se voient qu'à la lecture par l'agent (`AGENTS.md` § 2, « Contenus sans autorité »).
- **La revue croisée est plus indépendante entre deux éditeurs.** Deux sessions du même modèle partagent leurs angles morts ; le modèle recommande un autre éditeur pour l'auditeur, sans pouvoir l'imposer (`AGENTS.md` § 4).
- **Les raisons du § 12 sont une lecture, pas une exception** (charte § 9.5) : un agent qui jugerait une raison périmée doit toujours passer par le chef de projet, et une règle peut se révéler mal faite. Le signaler, par un point à trancher, fait partie du travail.
- **L'INBOX ne supporte pas deux écritures simultanées** : le chef de projet relance les sessions l'une après l'autre (charte § 9.4). Aucun verrou ne protège le fichier : deux ajouts au même instant peuvent s'écraser. La veille le voit après coup (alerte « la partie déjà lue de l'INBOX a changé ») mais ne l'empêche pas.

## Principes à conserver
Ajout seul sur les fichiers communs, un fichier par agent, exécutant différent de l'auditeur, un nom unique et une session par agent, faits marqués `[vérifié]` ou `[supposé]`, dates lues sur l'horloge, échéances jamais imposées, chemins relatifs, tâche attribuée toujours traitée, question au chef de projet toujours posée dans le chat avec trois options, décisions du chef de projet consignées dans `090-Decisions/`.

## Versions
- `0.3.0` : cette version, en cours, non livrée (voir `CHANGELOG.md`).
- `0.2.0` (2026-11-26) : (équipe à six rôles tenus par défaut par trois agents, répartition des tâches, droits par rôle, un nom et une session par agent).
- `0.1.2` (2026-11-19) : (règle de rangement des versions, présentation sans numéro).
- `0.1.1` (2026-11-19) : (clôture des tâches fiabilisée, `VERSION`, `CHANGELOG.md`, dossier de version à plat).
- `0.1.0` (2026-11-19) : première version sous le nom AgoraMesh-MD et en numérotation `x.y.z` (correctifs veille INBOX / hooks, `grep` JSON, `.gitignore`, fins de ligne `LF`).
- Versions datées antérieures, archivées hors de ce dossier :
  - `20261118` : veille multi-IDE, composition de référence, `.gitattributes` ;
  - `20261116` : hook de démarrage seul pour Claude Code ;
  - `20260930` : première version de la lignée.

### Règle de numérotation

Numéro `MAJEUR.MINEUR.CORRECTIF`, décidé par le chef de projet à chaque livraison du modèle :

| Changement | Exemple | Numéro |
|---|---|---|
| **Correctif** : bug ou coquille, sans effet sur un projet déjà instancié | erreur de la veille, faute dans un gabarit | `0.1.0` → `0.1.1` |
| **Mineure** : ajout compatible, qu'un projet instancié peut reprendre sans migration | nouveau gabarit, nouvelle règle, nouvel IDE pris en charge | `0.1.1` → `0.2.0` |
| **Majeure** : changement qui oblige à migrer un projet instancié | format des titres de l'INBOX, droits par répertoire, chemins, hooks | `0.2.0` → `1.0.0` |

- Tant que le numéro commence par `0.`, le modèle est en mise au point. La `1.0.0` est livrée après une recette complète sur un projet réel. Avant elle, un changement qui oblige à migrer un projet instancié incrémente le chiffre du milieu (`0.1.2` → `0.2.0`) et est signalé comme incompatible dans `CHANGELOG.md`.
- **Rangement.** Le modèle de travail est le dossier `AgoraMesh-MD/`, sans numéro dans son nom ; le numéro de la version en cours est dans le fichier `VERSION`. La présentation `AgoraMesh-MD.html` est placée à côté du dossier du modèle.
- **Ouvrir une version** : passer `VERSION` au numéro suivant et ouvrir son entrée « non livrée » en tête de `CHANGELOG.md`.
- **Livrer une version** : dater son entrée dans `CHANGELOG.md`, réunir le modèle et sa présentation dans une archive `AgoraMesh-MD_<x.y.z>.zip`, produire son empreinte SHA-256 (`AgoraMesh-MD_<x.y.z>.zip.sha256`), puis vérifier l'archive contre les fichiers. Dans le dépôt du modèle, le commit livré reçoit en plus l'étiquette git `<x.y.z>`. Archives et empreintes sont rangées hors du modèle, dans le dossier d'archives du chef de projet : elles ne sont jamais copiées dans un projet instancié.
- **Une version livrée n'est plus modifiée** : son archive fait foi ; toute correction ultérieure produit une nouvelle version.
- Un projet instancié note la version du modèle dont il part (décision 001 et première ligne de `Log_Works.md`).

## Langue
Le modèle est rédigé en français.
