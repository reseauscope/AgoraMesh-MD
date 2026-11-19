# INBOX : {{NOM_PROJET}}

> **Déclencheur de veille, pour tout agent et tout IDE.** Dès que vous lisez ce fichier, lancez :
> `python 100-equipe/outil-veille-inbox/veille_inbox.py --agent "<votre nom>"` (ou `--ide claude|codex|antigravity`),
> puis traitez vos tâches ouvertes avant toute autre et posez dans le chat vos points `EN ATTENTE` (`AGENTS.md` § 7 et § 7 bis).
> Dans Claude Code et Codex, un hook le fait déjà ; dans Antigravity, la règle `.agents/rules/veille-inbox.md`.

> **Ce fichier se complète par ajout. Il ne se réécrit jamais, il ne se restructure jamais, il ne se résume jamais.**
>
> - On ajoute en fin de fichier, sous le dernier séparateur `---`.
> - On ne touche jamais aux entrées des autres, on ne réordonne rien.
> - On ne déclare `FAIT` que ce qu'on a exécuté soi-même.
> - Toute entrée est signée dès sa première ligne.
> - Heure : lue sur l'horloge du poste juste avant l'ajout, jamais estimée.
> - Aucun jeton, mot de passe ni donnée personnelle.
> - Au début de chaque session, et surtout si le projet est utilisé sur plusieurs postes ou par plusieurs IDE : relire la fin de l'INBOX et vérifier sa date de modification.

> **Archives et sources**
> - Archives : `010-INBOX-archive-AAAA-MM.md` (à créer au premier archivage). Seule exception à l'ajout seul : le retrait des entrées closes à l'archivage, par l'orchestrateur, sur feu vert du chef de projet (`AGENTS.md` § 7).
> - Instantanés : `099-INBOX-snapshots/`.
> - L'ordre de vérité est l'ordre dans le fichier, pas l'heure du titre.
> - L'INBOX sert aux échanges ; l'état d'un chantier est dans son handoff.

## Modèle d'entrée (à copier, ne pas modifier)

```
## AAAA-MM-JJ HH:MM - <Auteur> (<rôle>) -> <Destinataire(s)>[, cc <Copies>][, avec le chef de projet] : TITRE EN CAPITALES [#identifiant]

Répond à : #<identifiant de l'entrée d'origine>

<corps : faits, preuves, chemins relatifs des fichiers>
### Sous-sections libres (Point de départ, Cible, Contraintes, À me remettre...)

Statut : <ÉTAT EN CAPITALES>. <réserves>.

<Signature seule sur une ligne>

---
```

Statuts usuels : `LOT CLOS`, `PRÊT POUR LA REVUE`, `FAIT`, `EN COURS`, `BLOQUÉ`, `EN ATTENTE DU CHEF DE PROJET`, `AUCUN COMMIT`. **Statuts finaux**, les seuls qui closent une tâche pour la veille : `FAIT`, `LOT CLOS`, `PRÊT POUR LA REVUE` ou `REFUS`. Le libellé s'arrête au premier point (`Statut : FAIT. GO après corrections.`) ; aucune autre ponctuation (`FAIT (tests OK)` ne clôt pas) ; un seul statut par entrée, en début de ligne. La ligne `Répond à` ne figure que si l'entrée répond à une tâche ; elle porte l'identifiant et rien d'autre. Règle complète (tolérances, exemples et blocs de code jamais lus, identifiants en double, destinataires ambigus) : `AGENTS.md` § 7.

> **Destinataires et tâches**
> - Le titre nomme les destinataires après `->` (noms d'agents écrits en entier et séparés par des virgules, jamais par « et », ou `Tous`), puis les copies après `cc`. Un destinataire reçoit une tâche ; une copie, l'information seule. L'outil de veille s'en sert pour relever les tâches ouvertes de chacun.
> - **Tâche lue et attribuée = tâche traitée** (`AGENTS.md` § 7) : le destinataire répond par une entrée `FAIT`, `EN COURS`, `BLOQUÉ` ou un refus motivé, en citant, en début de ligne, l'identifiant de l'entrée d'origine (`Répond à : #<identifiant>`, une ligne par tâche, rien d'autre sur la ligne). Seul l'identifiant désigne une entrée. Sans statut final, la tâche reste dans la veille.
> - Veille : `python 100-equipe/outil-veille-inbox/veille_inbox.py --agent "<Nom>"`.
> - « Opus et Sol », sans virgule, est signalé une fois à Opus et à Sol comme destinataire ambigu, sans tâche : l'auteur réémet l'entrée avec une virgule.
> - Dans un exemple, un titre daté s'écrit en citation (`> ## 2026-…`) : en colonne 1, il ouvre une entrée réelle. Un bloc de code se referme dans l'entrée qui l'ouvre ; pas de commentaire HTML.
> - **Identifiant** : avant d'écrire une entrée, lancer `python 100-equipe/outil-veille-inbox/veille_inbox.py --agent "<Nom>" --nouvel-id` et coller le résultat, `[#…]`, au bout du titre. Il est unique et ne change jamais.
> - Une question pour le chef de projet va dans `005-A-TRANCHER-CHEF-DE-PROJET.md` et lui est posée aussitôt dans le chat (`AGENTS.md` § 7 bis) ; l'INBOX y renvoie.

Suivi des étapes d'un chantier : voir `030-Handoffs/_GABARIT-etapes-coding.md` (une entrée signée par étape faite ; personne ne coche dans l'entrée d'un autre).

---
