# Format conseillé de PLAN_ACTION.md

Emplacement dans un projet AgoraMesh-MD : `100-equipe/000-Cadrage/PLAN_ACTION.md`, tenu par le superviseur-planificateur (`AGENTS.md` § 5). Le skill `suivi-avancement` lit n'importe quelle liste de cases Markdown, mais ce format donne les meilleurs résultats : estimations lues par le script, prérequis et blocages explicites, lots reliés aux handoffs.

```markdown
# Plan d'action : <nom du projet>

<!-- avancement:debut -->
_Dernier point : 2026-11-25 14:05 +0100 (heure lue sur l'horloge) · Avancement vérifié : 4 % · Reste estimé : 5 à 7 j · 1/7 tâches_
<!-- avancement:fin -->

## Chantier 1 : fondations
- [x] L0 : constater l'état de référence (1h)
- [~] L1 : configurer la base de données (3h) — prérequis : choix de l'hébergeur (point à trancher n° 4)
- [ ] L2 : authentification par e-mail (1j)

## Chantier 2 : fonctionnalités
- [ ] L1 : page de profil (4h) — prérequis : chantier 1, L2
- [!] L2 : paiement (2j) — bloqué : compte marchand non validé

## Chantier 3 : mise en production
- [ ] L1 : tests de bout en bout (1j)
- [ ] L2 : déploiement (2h30) — risque : variables d'environnement à définir
```

## Conventions

| Case | Signification |
|---|---|
| `[ ]` | à faire |
| `[~]` ou `[-]` | en cours ou partiel |
| `[x]` | fait : preuve dans le dépôt (et, pour un lot, verdict GO et commit) |
| `[!]` | bloqué |

**Estimations lues** : `(30min)`, `(2h)`, `(2h30)`, `(1j)`, `(1,5j)`, `(1 sem)`, `~3h`, `est: 4h`. Une journée = 7 h de travail effectif, une semaine = 5 jours. La parenthèse ne doit contenir que la durée : « (3 jours de retard) » n'est pas lu comme une estimation.

**Prérequis, risques, blocages** : texte libre après un tiret, avec les mots `prérequis :`, `risque :`, `bloqué :`.

**Dates** : le bloc d'avancement porte la date et l'heure lues sur l'horloge au moment du point. Jamais de date de fin estimée ni d'échéance écrite par un agent (`AGENTS.md` § 8) : seules les dates butoir du chef de projet font foi.

Une case placée dans un bloc de code ou dans un commentaire HTML n'est pas comptée.
