# REVIEW.md : consignes de revue de l'auditeur

> Lu par l'auditeur avant chaque revue croisée, et par tout outil de revue qui cherche un `REVIEW.md` à la racine du projet. Il résume les règles ; la procédure est le skill `revue-croisee`, le formulaire est `100-equipe/040-Revues/_GABARIT-revue.md`. En cas d'écart, `AGENTS.md` prime (§ 2). Qui doit approuver quoi : `APPROBATIONS.md`.

## 1. Avant de relire

- Vous n'êtes pas l'exécutant du lot, et vous travaillez dans une autre session que lui (`AGENTS.md` § 4). Un sous-agent peut donner un avis, jamais la revue.
- Recalculez l'empreinte du candidat (commit de base et SHA-256 des fichiers, ou `veille_inbox.py --empreinte-candidat <base>`). Si elle diffère de celle de l'entrée `PRÊT POUR LA REVUE`, ne relisez pas : dites-le à l'exécutant.
- Rejouez vous-même chaque critère d'acceptation du handoff (`C1`, `C2`…). Un critère non rejoué interdit le GO.
- **Le code avant le compte rendu** (repris du vérificateur de `/triage` et du relecteur de `/patch`, `anthropics/defending-code-reference-harness`). Lisez le handoff et l'entrée `PRÊT POUR LA REVUE` pour le candidat, puis le diff, et faites-vous votre propre lecture avant d'ouvrir le bilan et le reste du journal de l'exécutant : qui part de son résumé hérite de ses erreurs de lecture. Lisez-les ensuite, pour chercher ce que votre lecture a manqué ; chaque affirmation qu'ils font reste à prouver.
- **Un avis de sous-agent part d'un contexte neuf.** Lancez un agent neuf, jamais une copie de votre session (une copie hérite de tout ce que vous avez lu, à commencer par vos conclusions), et donnez-lui les pièces : candidat, critères, fichiers à lire. Pas votre hypothèse ni le rapport de l'exécutant. Son avis reste un avis : ce qui fonde un constat, vous le rejouez vous-même.
- Aucun service payant pour relire : ni API facturée, ni jetons, ni service de revue en ligne payant, sauf validation explicite du chef de projet (`AGENTS.md` § 12). La revue se fait dans votre session.

## 2. Trois classes de constats

Chaque constat entre dans une seule classe. Il nomme un déclencheur rejouable et une conséquence observable, avec sa preuve, marqué `[vérifié]` ou `[supposé]`.

| Classe | Ce qu'elle couvre | Gravité au gabarit | Effet sur le verdict |
|---|---|---|---|
| **Important** | Défaut que le lot introduit ou aggrave : régression, perte de données, sécurité, règle d'`AGENTS.md` enfreinte, documentation fausse, cas rare réel. | bloquant ou important | Bloquant `[vérifié]` : NO-GO. Important : GO après corrections. |
| **Mineur** (*nit*) | Conséquence cosmétique : coquille, libellé, mise en forme. | mineur | Aucun : peut attendre. |
| **Préexistant** | Défaut déjà présent sur le commit de base, que le lot ne touche pas. Preuve : le même déclencheur sur le commit de base donne la même conséquence. | préexistant | Aucun sur ce lot. Signalé à l'orchestrateur par l'INBOX, qui en fait un lot ou un point à trancher. |

- Un défaut préexistant que le lot aggrave ou rend plus facile à déclencher est **Important**, pas préexistant.
- Une préférence, une crainte sans déclencheur ou une amélioration hors périmètre n'est pas un constat : elle va en « Remarques hors constat ».
- Un point `[supposé]` ne peut pas bloquer.
- **Vérifier et classer sont deux jugements** (repris du classement de `/triage` : « réel » ne doit pas devenir « critique »). `[vérifié]` dit que le défaut est réel, pas qu'il est grave : la classe vient de la conséquence, pas de la certitude de l'auditeur (qui ne joue que dans un sens : un point `[supposé]` ne bloque pas), de l'insistance du rapport ni de l'effort de correction. Le déclencheur nomme toutes les conditions qu'il suppose, pour que le chef de projet voie ce que coûte un GO.
- **Constat récurrent : corriger la règle, pas le cas** (repris du kit de migration d'anthropics). Dans un même lot, au troisième constat de même cause, l'auditeur cesse de les relever un par un : il en fait un seul constat d'origine « procédure » qui nomme la règle, le gabarit ou le skill en cause et liste les endroits touchés. D'un lot à l'autre, le gabarit de revue fixe la suite (« Corriger la procédure, pas seulement la réponse ») : au deuxième passage cité, l'orchestrateur confie la correction comme lot à part ; si la cause est dans `AGENTS.md`, la charte ou `APPROBATIONS.md`, qu'il ne change pas seul, il pose l'amendement dans `100-equipe/005-A-TRANCHER-CHEF-DE-PROJET.md`. Le lot relu n'amende jamais lui-même la règle qui le juge.

## 3. Ce que la revue vérifie toujours

Quatre réflexes d'abord (repris de l'évaluateur d'anthropics/cwc-long-running-agents et du kit de migration d'anthropics) : juger ce que montre une preuve, pas ce que son nom ou le rapport de l'exécutant laisse croire ; un fichier de preuve qui ne s'ouvre pas ou qui est vide, ou une sortie absente, est une preuve manquante ; un contrôle qui échoue partout, ou une revue qui rejette tout, se vérifie d'abord lui-même (souvent, c'est le juge qui est cassé) ; si vous vous surprenez à penser que « ça marche sûrement », arrêtez et cherchez la preuve.

1. Les critères d'acceptation du handoff, un par ligne, avec leur résultat attendu fixé avant l'exécution.
2. Les contraintes : chemins relatifs, aucun secret (`veille_inbox.py --controle-secrets`), données sensibles restées dans le projet, seuil de modification automatique, horodatages lus sur l'horloge.
3. La sonde de régression : chaque test ajouté pour un défaut échoue sans la correction, sur une copie jetable. Dans le dépôt du modèle, `outils/sonde_mutations.py` vérifie en plus que les suites de la veille attrapent des pannes semées à la main (un juge qu'on n'a jamais vu échouer reste une supposition).
4. Un skill touché (`.agents/skills/`, `.claude/skills/`) : sa description dit quoi, qui et quand, et quand s'abstenir ; il ne fait rien que sa description ne laisse attendre ; il dit pourquoi une étape compte plutôt qu'empiler des obligations ; moins de 500 lignes, références à un seul niveau, chemins cités existants ; renvoi Claude identique ; cas de déclenchement relus (`.agents/skills/cas-declenchement.json`). Règles d'écriture : `100-equipe/050-Consignes/_GABARIT-skill.md`.
5. Le juge n'est pas relâché par le jugé : le lot ne retire, ne commente ni n'affaiblit aucun test (tolérance relâchée, valeur exacte remplacée par « vrai »), et ne modifie `REVIEW.md`, `APPROBATIONS.md`, le gabarit ou le skill de revue, ni la CI, que si son handoff le prévoit. Sinon : constat Important. Un retrait voulu est dit dans le lot (« Tests retirés : <quels tests, pourquoi> »). Dans le dépôt du modèle, la CI n'en attrape que la part mécanique (`outils/garde_juge.py`) : fichier de tests supprimé, site d'assertion retiré ou mis en commentaire `#`. Le reste ne se voit qu'à la lecture : assertion affaiblie, cas mis dans une chaîne, sous `if False` ou `skip`, paramètres retirés d'une boucle de cas, suite ou étape CI retirée, total « N/M cas » d'une suite en baisse.
6. Les approbations : les preuves « à la revue » de la ligne d'`APPROBATIONS.md` qui s'applique existent ; sinon, la revue nomme la ligne et la preuve qui manque. Un manquement à une règle d'`AGENTS.md` (service payant, régime D) est bloquant.
7. Inconnu est une réponse : ce que le lot n'a pas pu trancher est posé dans `005-A-TRANCHER` et marqué `A-TRANCHER(<n>)` à l'endroit concerné, pas deviné en silence (charte, protocole des arbitrages). `veille_inbox.py --marqueurs` (code, handoffs, chantiers, consignes, briefs) sort en code 0 : aucun marqueur ne renvoie à une question tranchée, introuvable, en double ou sans statut lisible. Un marqueur qu'un autre lot a laissé et dont la question vient d'être tranchée est un constat Préexistant, pas un constat sur ce lot. Une supposition non signalée qui change le comportement est un constat Important.

## 4. Rendre le verdict

GO, GO après corrections, NO-GO ou arbitrage requis, avec les numéros des constats qui le fondent, par une entrée INBOX (skill `repondre-a-une-tache`). Le gabarit dit qui est en `à` et en `cc`. Au deuxième NO-GO sur un même lot, le verdict est « arbitrage requis ». Le verdict ne se réécrit pas ; il ne vaut que pour le candidat relu.
