---
name: repondre-a-une-tache
description: Écrire une entrée dans l'INBOX d'AgoraMesh-MD, en particulier pour répondre à une tâche attribuée (FAIT, EN COURS, BLOQUÉ, REFUS, PRÊT POUR LA REVUE). À utiliser par tout agent avant chaque ajout dans 100-equipe/010-INBOX.md. Ne réécrit jamais une entrée existante ; pour confier un lot, skill dispatch.
license: PolyForm-Noncommercial-1.0.0, voir LICENSE du dépôt reseauscope/AgoraMesh-MD
compatibility: Python 3.9 ou plus (veille_inbox.py)
---

# Répondre à une tâche dans l'INBOX

Règle : `AGENTS.md` § 7. L'INBOX se complète par ajout seul, en fin de fichier.

1. Relancer la veille : `python 100-equipe/outil-veille-inbox/veille_inbox.py --agent "<votre nom>"`, puis relire dans l'INBOX l'entrée d'origine (le rapport n'est qu'un index). Noter son identifiant, entre crochets dans le rapport.
2. Obtenir le squelette, avec l'heure lue sur l'horloge et un identifiant neuf :
   `python 100-equipe/outil-veille-inbox/veille_inbox.py --agent "<votre nom>" --modele-entree`
3. Remplir le bloc de champs, juste sous le titre, sans ligne vide entre les champs :
   - `- à :` les destinataires, séparés par des virgules (chacun reçoit une tâche) ; `- cc :` les copies, ou retirer la ligne.
   - `- répond à : #<identifiant de la tâche>` ; plusieurs tâches : identifiants séparés par des virgules.
   - `- statut :` un seul libellé. `FAIT`, `LOT CLOS`, `PRÊT POUR LA REVUE`, `REFUS` closent la tâche ; `EN COURS`, `BLOQUÉ` la laissent ouverte. Un commentaire vient après un point : `FAIT. Tests passés.` Qui écrit quel statut, et ce qu'il clôt : « Cycle de vie d'une tâche », ci-dessous. Sens de chaque champ : « Format d'une entrée », ci-dessous.
   - Retirer toute ligne laissée `<…>` : sinon l'entrée est « à vérifier » et ne clôt rien.
4. Écrire le corps : faits marqués `[vérifié]` ou `[supposé]`, preuve (commande et sortie, chemin relatif, empreinte), ce qui reste. Pour `BLOQUÉ` : ce qui manque et qui peut débloquer. Pour `REFUS` : `- à :` l'auteur de l'entrée refusée, jamais seulement en copie (`AGENTS.md` § 7) ; dans le corps, pourquoi, et quel rôle devrait la recevoir si vous le savez.
   Pour `PRÊT POUR LA REVUE`, le corps commence par le **compte rendu en cinq champs** (forme reprise d'anthropics/single-agent-loop-kit, pour tout agent qui rend un lot confié), chacun sur sa ligne, même vide (l'auditeur lit un champ vide comme une preuve manquante) :
   - **Conclusion** : ce qui est livré, en une ou deux phrases ;
   - **Preuves** : chaque critère `C1`, `C2`… rejoué, avec la commande et ce qu'elle a rendu, puis le candidat (commit de base, empreinte SHA-256) ;
   - **Actions effectuées** : les fichiers créés ou modifiés, et toute action hors du dépôt (« aucune » sinon) ;
   - **Confiance** : haute, moyenne ou basse, en un mot, puis la raison si elle n'est pas haute ;
   - **Réserves** : ce qui n'a pas été vérifié, ce qui changerait la conclusion, « Contraintes du handoff : toutes vérifiées » ou la liste de celles qui ne le sont pas ; « néant » s'il n'y a rien.
   Viennent ensuite, si besoin, les sessions d'IDE et le reste.
5. Ajouter l'entrée en fin de fichier, sous le dernier `---`, signature seule sur la dernière ligne, puis `---`.
6. Relancer la veille : la tâche ne doit plus figurer parmi vos tâches ouvertes (ou figurer « en cours » si le statut n'est pas final). Si l'entrée est signalée hors format ou « à vérifier », écrire une nouvelle entrée correcte, sans modifier la première.

Ne pas faire : modifier une entrée existante, déclarer FAIT ce que vous n'avez pas exécuté, répondre par le silence (un refus se motive avec `REFUS`), écrire une date sans lire l'horloge, mettre un secret dans l'INBOX.

Désaccord ou réserves sur une tâche : les dire dans l'entrée, de préférence avant de commencer, et rendre un `REFUS` motivé plutôt qu'un travail moindre ; ce qui n'a pas été fait ou vérifié s'écrit dans l'entrée (charte § 9.5, « Objection loyale »).

## Format d'une entrée (règle d'AGENTS.md § 7)

Ce paragraphe fait partie d'`AGENTS.md` (§ 2) : il a son rang et ne change que comme lui. En cas d'écart, `AGENTS.md` prime.

- **Format d'une entrée : un titre, un bloc de champs, un corps libre.** Seul le bloc de champs est lu par la veille : rien de ce qu'écrit le corps ne clôt ni ne remplace une tâche. Un bloc de code ou un commentaire HTML doit pourtant se refermer dans l'entrée qui l'ouvre : laissé ouvert, il rend l'entrée « à vérifier », car un titre en colonne 1 ouvre une entrée même à l'intérieur. Squelette prêt à remplir, heure lue sur l'horloge et identifiant neuf : `python 100-equipe/outil-veille-inbox/veille_inbox.py --agent "<Nom>" --modele-entree`.
  ```
  ## 2026-11-25 10:42 +0100 : LOT L1 À RELIRE

  - id : #261125-1042-opus
  - de : Opus (développeur)
  - à : Sol
  - cc : Fable
  - répond à : #261125-0930-fable
  - statut : PRÊT POUR LA REVUE

  Fichiers : Dev/… ; tests : 42/42.

  Opus
  ```
- **Titre** : `## AAAA-MM-JJ HH:MM ±zzzz : OBJET`, sur une ligne. Toute ligne qui commence, en colonne 1, par `## AAAA-MM-JJ` ouvre une entrée réelle, où qu'elle se trouve : dans un exemple, un titre fictif s'écrit en citation (`> ## 2026-…`).
- **Bloc de champs** : il commence à la première ligne non vide sous le titre, une ligne `- clé : valeur` par champ, et s'arrête à la première ligne qui n'est pas un champ (en pratique, une ligne vide). Une ligne vide au milieu coupe donc le bloc : un champ placé après n'est pas lu, et l'entrée est signalée « à vérifier ». Clés, sans tenir compte de la casse ni des accents :

  | Champ | Quand | Valeur |
  |---|---|---|
  | `id` | toujours | Identifiant de l'entrée, donné par `--nouvel-id` ou `--modele-entree` : unique, il ne change jamais, même après archivage. |
  | `de` | toujours | L'auteur, rôle entre parenthèses permis. L'auteur ne reçoit jamais la tâche de sa propre entrée. |
  | `à` | toujours | Les destinataires, chacun reçoit une tâche. Noms écrits en entier, séparés par des virgules, ou `Tous`. |
  | `cc` | si besoin | Les copies : information seule, aucune tâche. |
  | `répond à` | pour répondre | L'identifiant de la tâche à laquelle on répond ; plusieurs, séparés par des virgules. Seul l'identifiant désigne une entrée. |
  | `statut` | pour répondre | `FAIT`, `LOT CLOS`, `PRÊT POUR LA REVUE` ou `REFUS` closent la tâche. Un commentaire vient après un point (`FAIT. GO après corrections.`) ; aucune autre ponctuation (`FAIT (tests OK)` ne clôt pas). Tout autre statut (`EN COURS`, `BLOQUÉ`, `EN ATTENTE DU CHEF DE PROJET`…), ou aucun, laisse la tâche dans la veille. |
  | `remplace` | doublon seulement | L'empreinte `#?…` d'une entrée dont l'identifiant est en double (voir plus bas). |
- **Dans le doute, rien ne se ferme.** Un champ inconnu, répété ou non rempli (`<…>` du squelette) rend l'entrée « à vérifier » : elle reste une tâche pour ses destinataires, mais ses champs `répond à` et `remplace` sont sans effet. Un identifiant mal écrit dans `répond à` ne clôt rien. Une entrée sans `id`, `de` ou `à` valable est signalée hors format, sans que cela bloque la clôture qu'elle porte ; la veille lui donne un identifiant de secours `[#?…]`, à citer tel quel. « Opus et Sol », sans virgule, est un seul nom : la veille le signale une fois à Opus et à Sol comme destinataire ambigu, sans leur attribuer la tâche.
- **Identifiant en double.** Tant que deux entrées portent le même identifiant, une réponse ne peut clore ni l'une ni l'autre ; une clôture acquise avant l'arrivée du doublon reste acquise. L'auteur de l'entrée en trop la réémet, du même auteur, aux mêmes destinataires, sous un identifiant neuf, avec le champ `remplace : #?<empreinte>` affichée par la veille. Sinon le remplacement est refusé, la veille dit pourquoi, et l'ancienne tâche reste visible. Changer de destinataire n'est pas un remplacement : c'est une nouvelle entrée.
- **Ancien format.** Les entrées écrites avant cette règle (destinataires dans le titre après `->`, identifiant au bout du titre, lignes `Répond à :` et `Statut :` dans le corps) restent lues à l'identique, avec leurs règles de la version 0.2.0, décrites en tête de `veille_inbox.py`. Un bloc de champs n'est lu que sous un titre au format à champs (sans `->` avant le premier ` : `) : sous un titre à l'ancien format, le corps se lit comme avant, et un bloc qui porte `répond à` ou `remplace` rend l'entrée « à vérifier ». Les deux formats se répondent : une réponse à champs clôt une tâche de l'ancien format, et inversement. Toute nouvelle entrée s'écrit au format à champs.
- `python 100-equipe/outil-veille-inbox/veille_inbox.py --json` donne les entrées de l'INBOX en JSON (identifiant, auteur, destinataires, copies, réponses, statut), pour un outil qui veut les lire. `horodatage` est sans fuseau ; `titre` est l'affichage de la veille, au format de l'ancien titre (sans fuseau pour une entrée à champs).

## Cycle de vie d'une tâche (règle d'AGENTS.md § 7)

Ce paragraphe fait partie d'`AGENTS.md` (§ 2) : il a son rang et ne change que comme lui. En cas d'écart, `AGENTS.md` prime.

**Ce tableau fait foi** ; `AGENTS.md` § 7, l'en-tête de `010-INBOX.md`, les consignes, les gabarits et les skills y renvoient. Un statut final clôt la tâche de celui qui répond ; seul `LOT CLOS` clôt le chantier. L'état d'un chantier se lit dans l'INBOX, au dernier statut de sa chaîne de réponses : le handoff ne le suit pas.

| Statut | Qui l'écrit | Ce qu'il clôt | Suite |
|---|---|---|---|
| aucun (dispatch, demande) | l'orchestrateur, ou tout auteur | rien : il ouvre une tâche par destinataire de `à` | la réponse du destinataire |
| `EN COURS`, `BLOQUÉ`, `EN ATTENTE DU CHEF DE PROJET` | le destinataire | rien : la tâche reste ouverte | une réponse au statut final |
| `REFUS`, motivé | le destinataire | sa tâche | l'auteur de la tâche la confie autrement ou pose un point à trancher (`AGENTS.md` § 7 bis) |
| `PRÊT POUR LA REVUE` | l'exécutant, `à` l'auditeur | sa tâche, pas le chantier ; il ouvre la revue | le verdict de l'auditeur |
| `FAIT. GO après corrections.`, `FAIT. NO-GO.` | l'auditeur, `à` l'exécutant | la revue demandée | corrections, puis contre-vérification par le même auditeur ; au 2e NO-GO du même lot, l'auditeur rend « arbitrage requis » |
| `FAIT. GO.`, `FAIT. Arbitrage requis.` | l'auditeur, `à` l'orchestrateur | la revue demandée | feu vert du chef de projet (`AGENTS.md` § 6), ou point à trancher (`AGENTS.md` § 7 bis) |
| `FAIT` | le destinataire de toute autre tâche | sa tâche | aucune |
| `LOT CLOS` | l'orchestrateur, après le commit | le chantier | mise à jour de `ETAT-DU-PROJET.md` |
| `ANNULÉ`, `SUSPENDU`, `REPRIS` | l'orchestrateur seul (clé `orchestrateur` d'`agents-ide.json`), sur décision du chef de projet dans le chat | la tâche désignée, pour tous ses destinataires (`ANNULÉ`) ; `SUSPENDU` la sort des tâches à traiter jusqu'à `REPRIS` | l'exécutant s'arrête et le note au journal ; détail : skill `dispatch` |

## Tâche lue et attribuée (règle d'AGENTS.md § 7)

Ce paragraphe fait partie d'`AGENTS.md` (§ 2) : il a son rang et ne change que comme lui. En cas d'écart, `AGENTS.md` prime.

**Tâche lue et attribuée = tâche traitée.** Toute tâche qu'un agent lit et qui lui est attribuée (il est nommé destinataire d'une entrée de l'INBOX, d'un dispatch, d'un handoff, d'une revue demandée ou d'un point à trancher) doit être traitée par lui. Traiter, c'est :
- l'exécuter et rendre le livrable avec une entrée `FAIT` ;
- ou, s'il ne peut pas la mener à terme dans la session, ajouter une entrée `EN COURS` ou `BLOQUÉ` qui dit ce qui manque.

**Demander aux agents de traiter leurs tâches.** Le chef de projet peut, à tout moment, coller dans le chat de chaque session la consigne de reprise (`050-Consignes/_GABARIT-consigne-002-reprise-session-agents.md`) : l'agent relit l'INBOX, relève ses tâches ouvertes, les traite une à une et rend compte dans l'INBOX.

## Répondre à un « GO après corrections » ou à un NO-GO

Avant de corriger, archivez le candidat relu hors de l'arbre du projet (commande dans `REVIEW.md` § 4) : c'est ce qui permet d'annuler une correction. Votre réponse à l'auditeur donne ensuite une ligne par constat corrigé, `Constat <n> : <fichiers changés> ; comment l'annuler : <commande>`, dit les constats que vous ne corrigez pas et pourquoi, puis le nouveau candidat. L'auditeur ne contre-vérifie que ce que cette liste nomme : une correction qui n'y figure pas n'est pas couverte par son constat.
