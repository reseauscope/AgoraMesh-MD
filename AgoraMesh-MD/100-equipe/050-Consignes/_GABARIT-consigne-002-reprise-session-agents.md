# Consigne 002 : reprise de session et traitement des tâches attribuées

> Gabarit. Copier en `AAAAMMJJ-consigne-002-reprise-session-agents.md` à la création du projet. Les messages de la section 2 se collent tels quels dans le chat de l'IDE de chaque agent, par le chef de projet, au début d'une session ou à tout moment pour relancer l'équipe.

- **Date :** {{DATE_CREATION}}
- **Rédigée par :** {{ORCHESTRATEUR}}, à valider par {{CHEF_DE_PROJET}}
- **Statut :** brouillon
- **Règles appliquées :** `AGENTS.md` § 7 (« tâche lue et attribuée = tâche traitée », veille de l'INBOX) et § 7 bis (points à trancher).

## 1. Ce que fait l'agent à chaque reprise

1. **Veille.** Elle se déclenche d'elle-même à la lecture de `AGENTS.md` ou de l'INBOX (hooks Claude Code et Codex, règle Antigravity) ; sinon lancer `python 100-equipe/outil-veille-inbox/veille_inbox.py --agent "<Nom>"`. Puis relire dans `100-equipe/010-INBOX.md` chaque entrée signalée : le rapport de veille n'est qu'un index.
2. **Relevé.** Lister ses tâches ouvertes : entrées, dispatchs, handoffs, revues demandées et points à trancher qui le nomment et auxquels il n'a pas encore répondu. Pour un chantier déjà commencé, relire son journal de chantier (`030-Handoffs/AAAAMMJJ-journal-<chantier>-<agent>.md`), à commencer par le « Point de reprise ». Reprise n° *n* : la session ajoute sa ligne à « Sessions » en tête du journal (la *n*-ième), lance une fois, avant toute modification, les commandes des critères d'acceptation du handoff (§ 5, `C1`, `C2`…) qui sont des tests ou des contrôles automatiques (ou `git status` s'il n'y en a pas) et note son résultat sur cette ligne (contrôle de départ : on relève l'état réel, on ne rejoue pas un constat), repart de l'état du dossier et ne rejoue pas un constat marqué `[vérifié]` dans le journal, sauf si un fichier qu'il couvre a changé depuis le commit de départ de la session qui l'a établi (`git diff --stat <commit> -- <fichiers>`). Un poste ou un IDE différent de la ligne précédente se signale dans le journal (section 2). Un contrôle de départ en échec que la session précédente n'avait pas noté aussi, et le chantier passe `BLOQUÉ` avant tout autre travail : on ne bâtit pas sur une passation cassée.
3. **Traitement, une tâche après l'autre, dans l'ordre du fichier :**
   - l'exécuter et déposer le livrable au chemin convenu ;
   - ajouter une entrée INBOX au format à champs, avec `- répond à : #<identifiant de la tâche>` et `- statut : FAIT` dans son bloc de champs, puis, dans le corps, la preuve (chemin, empreinte, sortie de commande) et ce qui reste ;
   - s'il ne peut pas finir : entrée `EN COURS` ou `BLOQUÉ` qui dit ce qui manque et à qui ; la tâche reste dans sa veille jusqu'à une réponse au statut final ;
   - si la tâche sort de son périmètre : refus motivé dans l'INBOX (`- statut : REFUS`), adressé `à` l'auteur de la tâche et non en copie, jamais le silence ;
   - si l'orchestrateur a annulé ou suspendu la tâche (`ANNULÉ`, `SUSPENDU`, rubrique « Suspendues » de la veille) : s'arrêter, le noter au journal de chantier, ne rien livrer de plus jusqu'à `REPRIS`.
4. **Questions au chef de projet.** Toute ambiguïté rencontrée suit le protocole § 7 bis : inscription dans `005-A-TRANCHER-CHEF-DE-PROJET.md`, question posée aussitôt dans le chat avec trois options (la première recommandée et détaillée).
5. **Registre.** Une ligne dans `Log_Works.md` pour tout changement de code, d'outillage ou d'organisation, dont la trace commence par le chantier, le lot et l'identifiant de l'entrée INBOX d'origine.
6. **Fin de session.** Dernière entrée INBOX : ce qui est FAIT, EN COURS, BLOQUÉ, et Point de reprise du journal à jour. Relancer la veille pour vérifier qu'aucune tâche n'est arrivée entre-temps. Dans Claude Code et Codex, le hook Stop le rappelle une fois par session si l'agent a des tâches ouvertes et n'a rien signé ; il ne commite jamais.

## 2. Messages à coller dans le chat de chaque session

Une session par agent. Si plusieurs agents partagent un IDE, lancer chaque session depuis son propre terminal, avec sa variable `AGENT_NOM` (PowerShell : `$env:AGENT_NOM = "<Nom>"` avant de lancer l'IDE ; bash : `AGENT_NOM="<Nom>"` devant la commande) : les hooks de veille relèvent alors les tâches du bon agent. Contrôle : la première ligne du rapport de veille porte le nom de l'agent (`# Veille INBOX : <Nom>`). Les onglets d'une même fenêtre d'application portent tous le même nom. Marche à suivre complète : `LISEZ-MOI.md`, « Plusieurs agents dans le même IDE ». Petite équipe : l'orchestrateur reçoit le premier message ci-dessous, qui remplace les deux suivants.

### Pour {{ORCHESTRATEUR}}, orchestrateur d'une petite équipe ({{IDE_ORCHESTRATEUR}})
```
Reprise de session {{NOM_PROJET}}. Tu es {{ORCHESTRATEUR}}, orchestrateur, et tu tiens aussi le rôle de superviseur-planificateur.
Relis AGENTS.md et ETAT-DU-PROJET.md, puis lance
python 100-equipe/outil-veille-inbox/veille_inbox.py --agent "{{ORCHESTRATEUR}}"
Traite d'abord tes tâches ouvertes dans l'ordre de l'INBOX (FAIT / EN COURS / BLOQUÉ avec preuve).
Cadre le besoin, découpe en lots, et pose-moi aussitôt dans le chat chaque point à trancher EN ATTENTE
(3 options, la 1re recommandée). Rédige les handoffs, dispatche dans l'INBOX, mets à jour ETAT-DU-PROJET.md et Log_Works.md.
Tu ne fixes ni priorité ni date, tu n'écris pas le code. Tu ne commites qu'après le GO de l'auditeur et mon feu vert.
```

Équipe complète : les deux messages suivants, un par agent.

### Pour {{SUPERVISEUR}}, superviseur-planificateur ({{IDE_SUPERVISEUR}})
```
Reprise de session {{NOM_PROJET}}. Tu es {{SUPERVISEUR}}, superviseur-planificateur. Relis AGENTS.md et ETAT-DU-PROJET.md, puis lance
python 100-equipe/outil-veille-inbox/veille_inbox.py --agent "{{SUPERVISEUR}}"
Traite d'abord tes tâches ouvertes dans l'ordre de l'INBOX (FAIT / EN COURS / BLOQUÉ avec preuve).
Cadre le besoin, découpe en lots, et pose-moi aussitôt dans le chat chaque point à trancher EN ATTENTE
(3 options, la 1re recommandée). Mets à jour ETAT-DU-PROJET.md. Tu ne fixes ni priorité ni date, tu n'écris pas de code.
```

### Pour {{ORCHESTRATEUR}}, orchestrateur ({{IDE_ORCHESTRATEUR}})
```
Reprise de session {{NOM_PROJET}}. Tu es {{ORCHESTRATEUR}}, orchestrateur. Relis AGENTS.md et ETAT-DU-PROJET.md, puis lance
python 100-equipe/outil-veille-inbox/veille_inbox.py --agent "{{ORCHESTRATEUR}}"
Traite d'abord tes tâches ouvertes dans l'ordre de l'INBOX (FAIT / EN COURS / BLOQUÉ avec preuve).
Rédige les handoffs, dispatche dans l'INBOX ce qui revient aux autres agents, compile les revues, mets à jour Log_Works.md.
Tu n'écris pas le code. Tu ne commites qu'après le GO de l'auditeur et mon feu vert.
```

### Pour {{DEVELOPPEUR}}, développeur ({{IDE_DEVELOPPEUR}})
```
Reprise de session {{NOM_PROJET}}. Tu es {{DEVELOPPEUR}}, développeur. Relis AGENTS.md (§ 4 à § 7 bis) et ETAT-DU-PROJET.md, puis lance
python 100-equipe/outil-veille-inbox/veille_inbox.py --agent "{{DEVELOPPEUR}}"
Traite les handoffs et dispatchs qui te sont attribués et sans réponse de ta part : code et tests dans Dev/,
repars du Point de reprise de ton journal sans refaire ce qui y est [vérifié], sauf fichier changé depuis,
mais lance d'abord une fois les commandes des critères du handoff et note le résultat sur ta ligne « Sessions » (rouge non noté : BLOQUÉ),
tiens à jour ton journal de chantier dans 100-equipe/030-Handoffs/ (avancement, surprises, décisions, bilan),
puis entrée INBOX signée avec la preuve (tests passés, fichiers modifiés). Lot prêt : entrée « Statut : PRÊT POUR LA REVUE »
adressée à {{AUDITEUR}}, cc {{ORCHESTRATEUR}}. Tu ne commites pas et tu ne valides pas ton propre code.
Toute question au chef de projet : protocole § 7 bis, dans ce chat.
```

### Pour {{AUDITEUR}}, auditeur ({{IDE_AUDITEUR}})
```
Reprise de session {{NOM_PROJET}}. Tu es {{AUDITEUR}}, auditeur. Relis AGENTS.md (§ 4 à § 7 bis) et ETAT-DU-PROJET.md, puis lance
python 100-equipe/outil-veille-inbox/veille_inbox.py --agent "{{AUDITEUR}}"
Traite toutes les revues qui te sont attribuées et sans réponse de ta part : revue dans
100-equipe/040-Revues/ (verdict GO / GO après corrections / NO-GO / arbitrage requis ; chaque constat nomme
un déclencheur rejouable et une conséquence observée, les préférences vont en remarque), puis entrée INBOX signée :
corrections demandées ou NO-GO, à {{DEVELOPPEUR}}, cc {{ORCHESTRATEUR}} ; GO ou arbitrage requis, à {{ORCHESTRATEUR}}, cc {{DEVELOPPEUR}}.
Le verdict suit le statut final : « - statut : FAIT. GO. » ou « - statut : FAIT. GO après corrections. »,
avec « - répond à : #<identifiant de la demande de revue> », dans le bloc de champs de ton entrée.
Tu n'écris pas dans Dev/. Toute question au chef de projet : protocole § 7 bis, dans ce chat.
```

### Pour {{CONSULTANT}}, consultant ({{IDE_CONSULTANT}})
```
Reprise de session {{NOM_PROJET}}. Tu es {{CONSULTANT}}, consultant. Relis AGENTS.md (§ 4 à § 7 bis) et ETAT-DU-PROJET.md, puis lance
python 100-equipe/outil-veille-inbox/veille_inbox.py --agent "{{CONSULTANT}}"
Traite les relectures et avis qui te sont attribués et sans réponse de ta part : avis dans 100-equipe/040-Revues/
ou 100-equipe/020-Audits/, puis entrée INBOX signée. Tu n'écris jamais dans le code.
Toute question au chef de projet : protocole § 7 bis, dans ce chat.
```

### Pour un agent ponctuel
```
Session {{NOM_PROJET}}. Tu es <Nom>, agent ponctuel. Lis AGENTS.md en entier, ETAT-DU-PROJET.md et la charte (100-equipe/000-CHARTE-EQUIPE.md).
Si c'est ta première session : ajoute ta ligne au § 8 de la charte et émarge avant toute exécution. Puis lance
python 100-equipe/outil-veille-inbox/veille_inbox.py --agent "<Nom>"
Traite la mission qui t'est attribuée dans l'INBOX. Tu écris dans 100-equipe/030-Chantiers/<Nom>/ ;
dans Dev/ seulement si le dispatch de l'orchestrateur le dit, pour les fichiers qu'il nomme.
Rends compte par une entrée INBOX signée (FAIT / EN COURS / BLOQUÉ avec preuve).
```

### Pour toute l'équipe (relance générale)
Ordre de relance : `python 100-equipe/outil-veille-inbox/veille_inbox.py --relance` (bloquées d'abord, puis les plus anciennes). À coller dans une session à la fois : attendre qu'un agent ait fini d'écrire dans l'INBOX avant de relancer le suivant, pour que deux agents n'écrivent pas dans le même fichier au même moment.
```
Relance {{NOM_PROJET}} : chacun relève dans l'INBOX les tâches qui lui sont attribuées et sans réponse de sa part
(veille_inbox.py --agent "<ton nom>"), les traite avant toute autre, et répond dans l'INBOX par FAIT, EN COURS ou BLOQUÉ
avec preuve. Une tâche lue et attribuée est une tâche traitée.
```

## 3. Format de compte rendu dans l'INBOX
```
## AAAA-MM-JJ HH:MM ±zzzz : <OBJET EN CAPITALES>

- id : #<identifiant donné par --nouvel-id ou --modele-entree>
- de : <Agent> (<rôle>)
- à : <Destinataire>
- répond à : #<identifiant de l'entrée d'origine>
- statut : FAIT | LOT CLOS | PRÊT POUR LA REVUE | REFUS | EN COURS | BLOQUÉ

<ce qui a été fait, chemins relatifs>
Preuve : <chemin relatif, empreinte SHA-256, sortie de commande>
Reste : <ce qui n'est pas fait, sans date butoir>

<Agent>

---
```

- **Squelette** prêt à remplir, heure lue sur l'horloge et identifiant neuf : `python 100-equipe/outil-veille-inbox/veille_inbox.py --agent "<Nom>" --modele-entree`. L'identifiant d'une tâche à laquelle on répond est dans son champ `id`, et entre crochets dans le rapport de veille.
- **Seul le bloc de champs est lu** par la veille, de la ligne sous le titre à la première ligne vide ; le corps est libre.
- **`répond à`** : des identifiants seulement, séparés par des virgules.
- **Statuts finaux**, les seuls qui closent la tâche pour la veille : `FAIT`, `LOT CLOS`, `PRÊT POUR LA REVUE`, `REFUS`. Un commentaire vient après un point : `statut : FAIT. Tests passés.` et non `statut : FAIT (tests passés)`. Qui écrit quel statut, et ce qu'il clôt : `AGENTS.md` § 7, « Cycle de vie d'une tâche ».
