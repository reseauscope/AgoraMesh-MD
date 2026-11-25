# REVIEW.md : consignes de revue de l'auditeur

> Lu par l'auditeur avant chaque revue croisée, et par tout outil de revue qui cherche un `REVIEW.md` à la racine du projet. Il résume les règles ; la procédure est le skill `revue-croisee`, le formulaire est `100-equipe/040-Revues/_GABARIT-revue.md`. En cas d'écart, `AGENTS.md` prime (§ 2). Qui doit approuver quoi : `APPROBATIONS.md`.

## 1. Avant de relire

- Vous n'êtes pas l'exécutant du lot, et vous travaillez dans une autre session que lui (`AGENTS.md` § 4). Un sous-agent peut donner un avis, jamais la revue.
- Recalculez l'empreinte du candidat (commit de base et SHA-256 des fichiers, ou `veille_inbox.py --empreinte-candidat <base>`). Si elle diffère de celle de l'entrée `PRÊT POUR LA REVUE`, ne relisez pas : dites-le à l'exécutant.
- Rejouez vous-même chaque critère d'acceptation du handoff (`C1`, `C2`…). Un critère non rejoué interdit le GO.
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
- **Constat récurrent : corriger la règle, pas le cas** (repris du kit de migration d'anthropics). Au troisième constat de même cause, dans ce lot ou d'un lot à l'autre, l'auditeur cesse de le traiter cas par cas : il nomme la règle, le gabarit ou le skill qui le produit, et le signale à l'orchestrateur, qui pose dans `100-equipe/005-A-TRANCHER-CHEF-DE-PROJET.md` l'amendement proposé et la liste des endroits à reprendre. Le lot relu n'amende pas lui-même la règle qui le juge.

## 3. Ce que la revue vérifie toujours

Trois réflexes d'abord (repris de l'évaluateur d'anthropics/cwc-long-running-agents) : juger ce que montre une preuve, pas ce que son nom ou le rapport de l'exécutant laisse croire ; un fichier de preuve qui ne s'ouvre pas ou qui est vide, ou une sortie absente, est une preuve manquante ; un contrôle qui échoue partout, ou une revue qui rejette tout, se vérifie d'abord lui-même (souvent, c'est le juge qui est cassé) ; si vous vous surprenez à penser que « ça marche sûrement », arrêtez et cherchez la preuve.

1. Les critères d'acceptation du handoff, un par ligne, avec leur résultat attendu fixé avant l'exécution.
2. Les contraintes : chemins relatifs, aucun secret (`veille_inbox.py --controle-secrets`), données sensibles restées dans le projet, seuil de modification automatique, horodatages lus sur l'horloge.
3. La sonde de régression : chaque test ajouté pour un défaut échoue sans la correction, sur une copie jetable. Dans le dépôt du modèle, `outils/sonde_mutations.py` vérifie en plus que les suites de la veille attrapent des pannes semées à la main (un juge qu'on n'a jamais vu échouer reste une supposition).
4. Un skill touché (`.agents/skills/`, `.claude/skills/`) : sa description dit quoi, qui et quand, et quand s'abstenir ; il ne fait rien que sa description ne laisse attendre ; il dit pourquoi une étape compte plutôt qu'empiler des obligations ; moins de 500 lignes, références à un seul niveau, chemins cités existants ; renvoi Claude identique ; cas de déclenchement relus (`.agents/skills/cas-declenchement.json`). Règles d'écriture : `100-equipe/050-Consignes/_GABARIT-skill.md`.
5. Le juge n'est pas relâché par le jugé : le lot ne retire, ne commente ni n'affaiblit aucun test (tolérance relâchée, valeur exacte remplacée par « vrai »), et ne modifie `REVIEW.md`, `APPROBATIONS.md`, le gabarit ou le skill de revue, ni la CI, que si son handoff le prévoit. Sinon : constat Important. Un retrait voulu est dit dans le lot (« Tests retirés : <quels tests, pourquoi> »). Dans le dépôt du modèle, la CI le contrôle (`outils/garde_juge.py`) ; une assertion affaiblie sans être retirée ne se voit qu'à la lecture.
6. Les approbations : les preuves « à la revue » de la ligne d'`APPROBATIONS.md` qui s'applique existent ; sinon, la revue nomme la ligne et la preuve qui manque. Un manquement à une règle d'`AGENTS.md` (service payant, régime D) est bloquant.

## 4. Rendre le verdict

GO, GO après corrections, NO-GO ou arbitrage requis, avec les numéros des constats qui le fondent, par une entrée INBOX (skill `repondre-a-une-tache`). Le gabarit dit qui est en `à` et en `cc`. Au deuxième NO-GO sur un même lot, le verdict est « arbitrage requis ». Le verdict ne se réécrit pas ; il ne vaut que pour le candidat relu.
