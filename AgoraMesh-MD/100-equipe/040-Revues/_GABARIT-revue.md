# Revue : <chantier> par <Agent>

> Gabarit. Copier ce fichier en `AAAAMMJJ-revue-<chantier>-par-<Agent>.md`, ne pas modifier l'original.

- **Date :** <lue sur l'horloge>
- **Auditeur :** <agent différent de l'exécutant>
- **Handoff relu :** <chemin relatif>
- **Candidat relu :** commit de base `<empreinte courte>` ; fichiers livrés et leur empreinte SHA-256 (tous les fichiers changés, sous la forme `` `chemin` : `<sha256>` ``), ou empreinte unique donnée par `veille_inbox.py --empreinte-candidat <base>` : `<…>`
- **Statut :** en cours | rendue | arbitrée

> **Règle du fait vérifié.** Chaque constat est marqué `[vérifié]` ou `[supposé]`. Un point `[supposé]` ne peut pas bloquer.
>
> **Règle du déclencheur et de la conséquence.** Un constat nomme un **déclencheur** réel (l'entrée, la commande, la situation qui provoque le défaut, rejouable par l'exécutant) et une **conséquence** observable (sortie fausse, perte, tâche masquée, règle de `AGENTS.md` enfreinte). Ne sont pas des constats, et vont au plus en remarque : un défaut qu'on ne sait pas déclencher (« pourrait poser problème »), une préférence de style ou de nommage, une amélioration hors du périmètre du handoff. Cette règle prolonge celle du fait vérifié : elle permet à l'exécutant de reproduire le défaut, et au chef de projet de savoir ce que coûte un GO.
>
> **Règle du candidat exact.** La revue porte sur le candidat nommé en en-tête, et sur lui seul. Avant de commencer, l'auditeur recalcule l'empreinte et vérifie qu'elle est celle de l'entrée `PRÊT POUR LA REVUE` ; si elle diffère, il le dit à l'exécutant et ne relit pas. Un fichier modifié après le verdict n'est pas couvert par lui (`AGENTS.md` § 4, « Commit »).

## 1. Critères d'acceptation

Une ligne par critère du handoff (`C1`, `C2`…, § 5 du handoff), **y compris ceux qui n'ont pas été rejoués**. L'auditeur rejoue lui-même la commande ; il ne recopie pas le résultat de l'exécutant. Le résultat attendu est celui du handoff : on ne le déduit jamais de ce que le code produit aujourd'hui.

| Critère | Commande rejouée | Résultat obtenu | Tests trouvés · exécutés · réussis · échoués · ignorés | État |
|---|---|---|---|---|
| C1 | | | <si suite de tests> | conforme / échec / non rejoué / impossible à rejouer |

- **Non rejoué** : l'auditeur ne l'a pas fait (le dire et pourquoi). **Impossible à rejouer** : l'environnement, un accès ou un outil manque (le nommer).
- Zéro test exécuté, ou une suite entièrement ignorée, compte comme **non rejoué**.

Points du handoff qui ne sont pas des critères (périmètre, interdits, livrables) :

| Point du handoff | Constat | Marqueur |
|---|---|---|
| | | [vérifié] / [supposé] |

## 2. Conformité aux contraintes
À re-vérifier soi-même, sans se fier au rapport de l'exécutant.

| Contrainte | Constat | Marqueur |
|---|---|---|
| Chemins relatifs | | |
| Aucun secret ni donnée personnelle | | |
| Données sensibles non copiées hors du projet | | |
| Seuil de modification automatique | | |
| Horodatages cohérents | | |
| Preuves retrouvées dans la session | <pour chaque preuve du journal (commande et sortie) : retrouvée ou non dans la session de l'exécutant ; « session non fournie » sinon> | |

**Preuves et sessions.** Le journal, l'INBOX et `Log_Works.md` sont écrits par l'exécutant ; sa session d'IDE est la seule trace qu'il n'écrit pas. Quand elle est fournie, l'auditeur y retrouve chaque preuve citée au journal : la commande a bien tourné, avec cette sortie. Une preuve introuvable dans la session est `[supposé]` et ne peut pas fonder un GO. L'auditeur lit la session sur le poste où elle se trouve et ne cite qu'un extrait, clés masquées, avec l'empreinte SHA-256 du fichier (`AGENTS.md` § 9). Une session non fournie ne bloque pas : la revue le dit au § 4.

## 3. Constats
Un constat par ligne. La gravité dépend de la conséquence, pas de l'effort de correction ni de la certitude du constat, qui la plafonne sans jamais l'élever (`REVIEW.md` § 2) :
- **Bloquant** : la conséquence touche une fonction existante (régression), les données, la sécurité, ou une règle de `AGENTS.md` (droits, ajout seul, horodatage, confidentialité). Il doit être `[vérifié]`.
- **Important** : la conséquence est réelle mais limitée (cas rare, contournement simple, documentation fausse), ou le constat reste `[supposé]`.
- **Mineur** : la conséquence est cosmétique.
- **Préexistant** : le défaut est déjà là sur le commit de base et le lot ne le touche pas (même déclencheur, même conséquence sur la base). Hors verdict ; signalé à l'orchestrateur par l'INBOX. S'il est aggravé par le lot, il est important ou bloquant (`REVIEW.md` § 2).

L'**origine** dit qui peut corriger, donc à qui le constat est adressé :
- **code** : le livrable lui-même ; à l'exécutant ;
- **test** : le banc de test ou le jeu de données du lot ; à l'exécutant ;
- **handoff** : un critère faux, incomplet ou sans résultat attendu précis ; à l'orchestrateur, qui ajoute une ligne datée au § 8 du handoff ;
- **environnement** : poste, version, accès, outil ; à l'orchestrateur, ou au chef de projet s'il faut une décision.
- **procédure** : un skill, un gabarit ou une consigne a conduit l'exécutant au défaut (étape absente, ordre trompeur, exemple faux) ; à l'orchestrateur, qui propose la correction du fichier en cause, relue comme tout lot (`APPROBATIONS.md`, A3 ou A4).

**Corriger la procédure, pas seulement la réponse.** Un défaut corrigé dans le lot sans toucher la procédure qui l'a produit reviendra au lot suivant. Le constat d'origine « procédure » nomme le fichier et le passage. Si le même défaut revient d'un lot à l'autre (même passage cité dans deux revues de `040-Revues/`), la correction de la procédure n'est plus une option : l'orchestrateur la confie comme lot à part, et la revue suivante vérifie qu'elle a eu lieu.

L'auditeur ne remplace jamais un critère par un critère plus faible pour pouvoir conclure : un critère qu'il juge faux est un constat d'origine « handoff ».

| N° | Gravité | Origine | Déclencheur (comment le reproduire) | Conséquence observée | Preuve (commande, sortie, chemin) | Marqueur |
|---|---|---|---|---|---|---|
| 1 | bloquant / important / mineur / préexistant | code / test / handoff / environnement / procédure | | | | [vérifié] / [supposé] |

### Sonde de régression
Pour chaque test que le lot ajoute afin de couvrir un défaut : le test doit échouer sans la correction. L'auditeur le montre sur une **copie jetable**, hors du dépôt (dossier temporaire ou `git worktree` supprimé ensuite) : il y retire la correction, lance le test, constate l'échec, puis supprime la copie. Il ne touche jamais au code versionné (`AGENTS.md` § 12). Un échec de compilation ou d'import ne compte pas : c'est l'assertion visée qui doit échouer.

| Test | Correction retirée (fichier, lignes) | Résultat sans la correction | Copie supprimée |
|---|---|---|---|
| | | échoue comme attendu / passe quand même / non sondé (pourquoi) | oui / non |

Un test qui passe quand même est un constat (origine « test »).

### Remarques hors constat
<Préférences, pistes d'amélioration, doutes sans déclencheur. Elles n'entrent pas dans le verdict.>

## 4. Ce que la revue n'a PAS couvert
<Périmètre non relu, fichiers non ouverts, session de l'exécutant non fournie ou non relue. Les critères non rejoués figurent déjà au § 1 : les rappeler ici par leur numéro.>

## 5. Verdict
GO | GO après corrections | NO-GO | Arbitrage requis

- **Revues NO-GO déjà rendues sur ce lot :** <0 ou 1>. S'il y en a déjà une et que celle-ci conclurait encore au NO-GO, le verdict est « arbitrage requis » (skill `revue-croisee`).

- **NO-GO** : au moins un constat bloquant `[vérifié]`. Citer son numéro. La contre-vérification part, comme après « GO après corrections », de la liste des corrections de l'exécutant (`REVIEW.md` § 4).
- **GO après corrections** : aucun bloquant, mais des constats importants à corriger avant le commit. Citer leurs numéros. La contre-vérification porte sur eux seuls, plus tout ce que les corrections ont touché, et nomme le nouveau candidat relu. Elle part de la réponse de l'exécutant, une ligne par constat corrigé avec les fichiers changés et comment l'annuler (`REVIEW.md` § 4) : une correction absente de cette liste n'est pas couverte.
- **GO** : aucun constat bloquant ni important, et **tous les critères du § 1 conformes** ; les mineurs et les remarques peuvent attendre.
- **Arbitrage requis** : un constat dépend d'un choix qui revient au chef de projet (`AGENTS.md` § 7 bis), ou un critère est non rejoué ou impossible à rejouer, ou le lot aurait un deuxième NO-GO. Citer les numéros.

Un NO-GO ou un « GO après corrections » qui ne cite aucun constat numéroté est incomplet : l'exécutant demande à l'auditeur de le compléter, sans corriger à l'aveugle.

Le verdict ne se réécrit pas. Si le chef de projet décide de commiter malgré un NO-GO, c'est une **dérogation**, consignée à part dans `090-Decisions/` (`AGENTS.md` § 4, « Dérogation ») : la revue reste NO-GO.
