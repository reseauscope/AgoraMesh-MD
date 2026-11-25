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

Squelette prêt à remplir, avec l'heure lue sur l'horloge et un identifiant neuf : `python 100-equipe/outil-veille-inbox/veille_inbox.py --agent "<Nom>" --modele-entree`.

```
## AAAA-MM-JJ HH:MM ±zzzz : OBJET EN CAPITALES

- id : #<identifiant donné par --nouvel-id ou --modele-entree>
- de : <Auteur> (<rôle>)
- à : <Destinataire(s), séparés par des virgules, ou Tous>
- cc : <Copies>                                   (facultatif)
- répond à : #<identifiant de la tâche>           (seulement pour répondre)
- statut : <ÉTAT EN CAPITALES>. <réserves>        (seulement pour répondre)

<corps libre : faits, preuves, chemins relatifs des fichiers>
### Sous-sections libres (Point de départ, Cible, Contraintes, À me remettre...)

<Signature seule sur une ligne>

---
```

> **Ce que lit la veille : le bloc de champs, et lui seul.** Il commence juste sous le titre et s'arrête à la première ligne qui n'est pas un champ (une ligne vide, en pratique) : pas de ligne vide au milieu. Le corps ne clôt rien : on y écrit librement, mais tout bloc de code ou commentaire HTML s'y referme, sinon l'entrée est à vérifier.
> - `à` : chaque destinataire reçoit une tâche ; `cc` : information seule. Noms écrits en entier, séparés par des virgules, jamais par « et ». L'auteur ne reçoit pas la tâche de sa propre entrée.
> - **Tâche lue et attribuée = tâche traitée** (`AGENTS.md` § 7) : le destinataire répond par une entrée dont le champ `répond à` cite l'identifiant de la tâche, et dont le `statut` dit où il en est.
> - **Statuts finaux**, les seuls qui closent une tâche : `FAIT`, `LOT CLOS`, `PRÊT POUR LA REVUE`, `REFUS`. Commentaire après un point (`FAIT. GO après corrections.`), aucune autre ponctuation (`FAIT (tests OK)` ne clôt pas). Autres statuts usuels : `EN COURS`, `BLOQUÉ`, `EN ATTENTE DU CHEF DE PROJET`, `AUCUN COMMIT`. `ANNULÉ`, `SUSPENDU`, `REPRIS` : orchestrateur seul. Qui écrit quel statut, et ce qu'il clôt : `AGENTS.md` § 7, « Cycle de vie d'une tâche ».
> - Dans le doute, rien ne se ferme : champ inconnu, répété ou laissé `<…>`, identifiant mal écrit. La veille le signale ; l'auteur écrit une nouvelle entrée correcte.
> - Dans un exemple, un titre daté s'écrit en citation (`> ## 2026-…`) : en colonne 1, il ouvre une entrée réelle.
> - Veille : `python 100-equipe/outil-veille-inbox/veille_inbox.py --agent "<Nom>"`. Règle complète (identifiants en double, ancien format à flèche toujours lu) : skill `repondre-a-une-tache`, « Format d'une entrée » (règle d'`AGENTS.md` § 7).
> - Une question pour le chef de projet va dans `005-A-TRANCHER-CHEF-DE-PROJET.md` et lui est posée aussitôt dans le chat (`AGENTS.md` § 7 bis) ; l'INBOX y renvoie.

Suivi des étapes d'un chantier : voir `030-Handoffs/_GABARIT-etapes-coding.md` (une entrée signée par étape faite ; personne ne coche dans l'entrée d'un autre).

---
