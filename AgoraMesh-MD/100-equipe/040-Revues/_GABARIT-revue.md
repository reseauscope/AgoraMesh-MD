# Revue : <chantier> par <Agent>

> Gabarit. Copier ce fichier en `AAAAMMJJ-revue-<chantier>-par-<Agent>.md`, ne pas modifier l'original.

- **Date :** <lue sur l'horloge>
- **Auditeur :** <agent différent de l'exécutant>
- **Handoff relu :** <chemin relatif>
- **Statut :** en cours | rendue | arbitrée

> **Règle du fait vérifié.** Chaque constat est marqué `[vérifié]` ou `[supposé]`. Un point `[supposé]` ne peut pas bloquer.
>
> **Règle du déclencheur et de la conséquence.** Un constat nomme un **déclencheur** réel (l'entrée, la commande, la situation qui provoque le défaut, rejouable par l'exécutant) et une **conséquence** observable (sortie fausse, perte, tâche masquée, règle de `AGENTS.md` enfreinte). Ne sont pas des constats, et vont au plus en remarque : un défaut qu'on ne sait pas déclencher (« pourrait poser problème »), une préférence de style ou de nommage, une amélioration hors du périmètre du handoff. Cette règle prolonge celle du fait vérifié : elle permet à l'exécutant de reproduire le défaut, et au chef de projet de savoir ce que coûte un GO.

## 1. Conformité au handoff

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

## 3. Constats
Un constat par ligne. La gravité dépend de la conséquence, pas de l'effort de correction :
- **Bloquant** : la conséquence touche une fonction existante (régression), les données, la sécurité, ou une règle de `AGENTS.md` (droits, ajout seul, horodatage, confidentialité). Il doit être `[vérifié]`.
- **Important** : la conséquence est réelle mais limitée (cas rare, contournement simple, documentation fausse), ou le constat reste `[supposé]`.
- **Mineur** : la conséquence est cosmétique.

| N° | Gravité | Déclencheur (comment le reproduire) | Conséquence observée | Preuve (commande, sortie, chemin) | Marqueur |
|---|---|---|---|---|---|
| 1 | bloquant / important / mineur | | | | [vérifié] / [supposé] |

### Remarques hors constat
<Préférences, pistes d'amélioration, doutes sans déclencheur. Elles n'entrent pas dans le verdict.>

## 4. Ce que la revue n'a PAS couvert
<Périmètre non relu, fichiers non ouverts, tests non exécutés.>

## 5. Verdict
GO | GO après corrections | NO-GO | Arbitrage requis

- **NO-GO** : au moins un constat bloquant `[vérifié]`. Citer son numéro.
- **GO après corrections** : aucun bloquant, mais des constats importants à corriger avant le commit. Citer leurs numéros. La contre-vérification porte sur eux seuls, plus tout ce que les corrections ont touché.
- **GO** : aucun constat bloquant ni important ; les mineurs et les remarques peuvent attendre.
- **Arbitrage requis** : un constat dépend d'un choix qui revient au chef de projet (`AGENTS.md` § 7 bis).

Un NO-GO ou un « GO après corrections » qui ne cite aucun constat numéroté est incomplet : l'exécutant demande à l'auditeur de le compléter, sans corriger à l'aveugle.
