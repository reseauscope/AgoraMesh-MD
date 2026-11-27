---
name: suivi-avancement
description: Faire un point d'avancement vérifié du plan d'action d'un projet AgoraMesh-MD (100-equipe/000-Cadrage/PLAN_ACTION.md) en confrontant chaque tâche à l'état réel du dépôt, puis donner le pourcentage vérifié, le reste à faire estimé et les points clés restants avec prérequis et risques. À utiliser par le superviseur-planificateur quand le chef de projet demande où en est le plan, et à la clôture d'un lot avant la mise à jour d'ETAT-DU-PROJET.md. Un autre agent ne l'utilise qu'en lecture (--dry-run) ; pas pour fixer une date de fin ni pour modifier l'INBOX.
license: PolyForm-Noncommercial-1.0.0, voir LICENSE du dépôt reseauscope/AgoraMesh-MD
compatibility: Python 3.9 ou plus et git ; gh facultatif, pour les pull requests fusionnées
---

# Point d'avancement vérifié

Règles : `AGENTS.md` § 5 (droits), § 6 (fait vérifié, découpage en lots), § 8 (horodatage et échéances). Tu fais un point **factuel** : une tâche ne compte comme faite que si le dépôt le prouve. Réponds en français.

Arguments, s'il y en a : un chemin vers le plan (sinon recherche ci-dessous) ; `--dry-run` : n'écrire aucun fichier, afficher seulement le résumé et les changements proposés.

**Qui écrit.** Seul le superviseur-planificateur (l'orchestrateur dans la petite équipe) modifie le plan, qui est dans `000-Cadrage/` (§ 5). Tout autre agent travaille en `--dry-run`, même sans l'avoir demandé, et peut seulement déposer son point dans `100-equipe/110-Communications/`. `Dev/`, l'INBOX et `ETAT-DU-PROJET.md` ne sont jamais modifiés par ce skill.

## 1. Trouver le plan

Prendre la première source qui existe :
1. le chemin passé en argument ;
2. `100-equipe/000-Cadrage/PLAN_ACTION.md` ;
3. un autre `PLAN_ACTION.md` du dossier du projet, sans tenir compte de la casse (`plan_action.md`), hors `.git`, `node_modules`, `vendor`, `dist`, `099-INBOX-snapshots` et `009-Archives-AGENTS` ;
4. un plan donné dans la conversation (liste de tâches, étapes numérotées).

L'INBOX (`100-equipe/010-INBOX.md`) n'est pas un plan : c'est la liste des tâches confiées. Pour la relier au plan, lire les tâches ouvertes avec `python 100-equipe/outil-veille-inbox/veille_inbox.py --json`, sans jamais réécrire l'INBOX.

Si aucun plan n'existe : le dire en une phrase et proposer de créer `100-equipe/000-Cadrage/PLAN_ACTION.md` au format de `references/format-plan.md`, à partir des chantiers d'`ETAT-DU-PROJET.md`, des handoffs de `030-Handoffs/` et de ce que décrit le chef de projet. S'arrêter là tant qu'il n'a pas répondu.

## 2. Inventorier les tâches

Depuis la racine du projet :

```
python .agents/skills/suivi-avancement/scripts/plan_stats.py <chemin-du-plan>
```

(`python3` si `python` n'existe pas sur le poste.) Le script renvoie en JSON chaque tâche (ligne, section, statut déclaré, estimation en heures) et les totaux déclarés ; il n'écrit rien. Il ignore les cases placées dans un bloc de code ou un commentaire HTML. Pour un plan venu de la conversation, faire cet inventaire soi-même.

Statuts : `[ ]` à faire, `[~]` ou `[-]` en cours, `[x]` fait, `[!]` bloqué. Estimations lues : `(2h)`, `(2h30)`, `(30min)`, `(1j)`, `~3h`, `est: 4h`. Une parenthèse qui contient autre chose que la durée (« (3 jours de retard) ») n'est pas une estimation.

## 3. Vérifier chaque tâche dans le dépôt

Pour **chaque** tâche, cochée ou non, chercher une preuve. Commencer par le contexte récent : `git status`, `git log --oneline -30`, `git branch --list`, la fin de `Log_Works.md`, les verdicts de `100-equipe/040-Revues/` et, si le dépôt a un hébergement à pull requests, les PR fusionnées (`gh pr list --state merged`, ou les commits « Merge pull request » de `git log`).

Selon la nature de la tâche :
- **Code** : le fichier, la fonction ou la route existe dans `Dev/` et n'est pas un squelette (`TODO`, `pass`, corps vide, `NotImplementedError`).
- **Tests** : des tests couvrent l'élément. Ne les lancer que s'ils sont rapides et que la commande est écrite dans le projet ; sinon noter « tests non exécutés ».
- **Lot** : un lot n'est fait qu'avec une preuve de revue et d'intégration, l'une ou l'autre :
  - un verdict GO dans `040-Revues/` et un commit noté dans `Log_Works.md` ;
  - une pull request **fusionnée** dans la branche principale (numéro et commit de fusion), quand le projet fait ses revues sur des PR. Une PR ouverte, en brouillon ou fermée sans fusion ne prouve rien.
  Un lot codé sans l'une de ces preuves est `partiel`.
- **Configuration, documentation** : le fichier ou la section existe.
- **Hors code** (réunion, décision, achat, envoi) : chercher la décision dans `090-Decisions/` ou l'entrée INBOX ; à défaut, garder le statut déclaré et marquer « non vérifiable ».

Statut vérifié de chaque tâche :

| Statut vérifié | Condition | Marque (§ 6) |
|---|---|---|
| `fait` | preuve trouvée et complète (pour un lot : GO et commit, ou PR fusionnée) | `[vérifié]` |
| `partiel` | début de réalisation, TODO restants, tests ou revue manquants | `[vérifié]` |
| `à faire` | aucune trace | `[vérifié]` |
| `bloqué` | dépendance manquante ou blocage écrit (INBOX `BLOQUÉ`, point à trancher) | `[vérifié]` |
| `non vérifiable` | hors code ; statut déclaré conservé | `[supposé]` |

Noter pour chaque tâche la preuve en une ligne (`Dev/src/auth.py:42`, commit `a1b2c3d`, `040-Revues/<fichier>`, `PR #18 (2f6e3fb)`) ou la raison de l'écart. Relever les **écarts** : coché sans preuve, ou fait dans le dépôt sans être coché.

Plus de 25 tâches : vérifier d'abord les tâches cochées et en cours, puis les autres section par section.

## 4. Calculer

Ne pas calculer à la main : relancer le script avec le statut vérifié de chaque tâche dont le statut diffère de sa case, par son numéro de ligne :

```
python .agents/skills/suivi-avancement/scripts/plan_stats.py <chemin-du-plan> --statut 12=fait --statut 14=a_faire --statut 23=non_verifiable
```

Statuts : `fait`, `partiel`, `a_faire`, `bloque`, `non_verifiable`. Une tâche sans `--statut` garde le statut de sa case (`[~]` = `partiel`). Le bloc `verifie` de la sortie donne les chiffres à reprendre tels quels :

**Pourcentage vérifié** (`pct_pondere`), pondéré par l'estimation quand elle existe (sinon poids 1) : `fait` 100 %, `partiel` 50 %, `à faire` et `bloqué` 0 %. Les `non vérifiable` comptent selon leur statut déclaré et sont affichés à part (`pct_dont_non_verifiable`, « dont X % non vérifiable »). Donner aussi le compte brut : `faites_verifiees` sur `total`.

**Reste à faire estimé**, en heures ou jours de travail effectif (1 j = 7 h) :
1. somme des estimations des tâches non terminées, les `partiel` pour moitié (`reste_estime_h`) ;
2. tâches sans estimation (`taches_sans_estimation_restantes`) : les estimer d'après leur taille réelle dans ce dépôt, en le signalant (« estimation de l'agent ») ;
3. tâches bloquées : à part (`reste_bloque_h`), car leur durée dépend de la levée du blocage ;
4. une fourchette (optimiste, réaliste), jamais un chiffre unique.

**Pas de date de fin.** `AGENTS.md` § 8 interdit toute date estimée et toute échéance fixée par un agent : écrire « dès que <étape nommée> est terminée », jamais « fin probable le … ». Seules les dates butoir du chef de projet font foi ; s'il en a fixé une, dire si le reste estimé tient avant elle.

## 5. Mettre à jour le plan

Sauf `--dry-run`, et seulement par le superviseur-planificateur :
- corriger les cases selon le statut vérifié (`[x]`, `[~]`, `[ ]`, `[!]`). Ne décocher qu'après une recherche sérieuse, en ajoutant ` ⚠️ non retrouvé dans le dépôt` en fin de ligne plutôt que d'effacer quoi que ce soit ;
- ajouter en fin de ligne une preuve courte quand elle aide : ` — ✅ Dev/src/api/users.py` ;
- **ne réécrire ni** le texte des tâches, **ni** leur ordre, **ni** les sections ;
- remplacer (ou créer en tête du fichier) le bloc entre `<!-- avancement:debut -->` et `<!-- avancement:fin -->` : date et heure **lues sur l'horloge** juste avant l'écriture (`date "+%Y-%m-%d %H:%M %z"`, PowerShell : `Get-Date -Format "yyyy-MM-dd HH:mm zzz"`), pourcentage vérifié, reste estimé, nombre de tâches. Un seul bloc ;
- tracer le changement : une ligne dans `Log_Works.md` (type `ORGA`), et une entrée INBOX (skill `repondre-a-une-tache`) si des tâches ont été décochées, car c'est une modification de fond du cadrage (§ 5).

Le plan est versionné : il ne contient aucun secret (§ 9).

## 6. Rendre le point

Structure courte, à reprendre telle quelle :

```
## Point d'avancement — <date et heure lues sur l'horloge>

**1. Avancement vérifié : 62 %** (13 tâches faites et vérifiées sur 21 · 3 partielles)
██████░░░░ 62 %

**2. Reste à faire estimé : 3 à 5 jours** de travail effectif
(dont 1 j d'estimation de l'agent ; 2 j bloqués hors de ce total)

**3. Points clés restants**
1. <tâche> — <pourquoi elle compte>
   Prérequis : <ce qui doit exister avant>
   Risque : <ce qui peut mal tourner ou bloquer>
2. …

**Écarts corrigés dans le plan**
- « <tâche> » : cochée sans preuve → décochée
- « <tâche> » : faite (`chemin`) → cochée

**Non vérifiable** : <liste courte, ou « aucune »>
```

Points clés : 3 à 7, classés par ce qu'ils débloquent (chemin critique en premier). Un risque est concret : dépendance externe, migration de données, tests absents, secret manquant, lot sans auditeur, tâche floue. **Pas de priorité imposée** : le superviseur-planificateur ne fixe ni priorité ni date (§ 4) ; il signale le chemin critique, le chef de projet tranche.

Terminer par une phrase : la prochaine action proposée, et à qui elle revient.

Ne pas faire : cocher une tâche sans preuve, modifier `Dev/`, l'INBOX ou `ETAT-DU-PROJET.md` depuis ce skill, écrire une date estimée ou une échéance, écrire le plan sans être superviseur-planificateur.
