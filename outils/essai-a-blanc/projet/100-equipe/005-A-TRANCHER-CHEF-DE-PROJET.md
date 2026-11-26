# À trancher par le chef de projet

- **Créé :** 2026-11-20 (fictif)
- **Tenu par :** Orion. Tout agent y ajoute ses propres questions. Un point qui attend le chef de projet est inscrit ici, pas seulement dans l'INBOX.
- **Protocole :** `AGENTS.md` § 7 bis. Chaque question porte la date, l'auteur, le contexte technique, la question, trois options (la première recommandée) et un statut `EN ATTENTE` ou `RÉSOLU`. La question est **posée aussitôt dans le chat de l'IDE** au chef de projet. Il répond sous la question, sur une ligne `>> Camille :`. Seul l'auteur d'une question change son statut. Une question résolue reste à sa place ; une ligne de synthèse est ajoutée dans « Tranché récemment ». Une réponse qui engage l'architecture, le périmètre ou les rôles est aussi consignée dans `090-Decisions/`.

**Protocole (règle d'AGENTS.md § 7 bis).** Ce paragraphe fait partie d'`AGENTS.md` (`AGENTS.md` § 2) : il a son rang et ne change que comme lui. En cas d'écart, `AGENTS.md` prime. Étape 1 : inscrire la question ici, au format du modèle ci-dessous. Puis :

2. **Notification immédiate dans le chat de l'IDE.** L'agent pose la question au chef de projet sans attendre la fin de sa tâche si elle bloque la suite ; sinon, en récapitulatif immédiat à la fin de l'étape en cours. Rien ne reste en attente en silence.
3. **Trois options numérotées.**
   - **Option 1 (recommandée)** : la solution conseillée techniquement, détaillée : justification technique, impacts sur le code et l'architecture, avantages.
   - **Options 2 et 3** : deux alternatives viables, plus concises, avec leurs principaux compromis.
   - S'il n'existe réellement que deux approches viables, l'agent le dit au lieu d'inventer une troisième option.
   - Dans un IDE qui dispose d'un outil de questions (Claude Code : questions à choix), la question est posée avec cet outil, option 1 en premier, marquée « (Recommandé) ». Plusieurs questions indépendantes peuvent être posées ensemble.
4. **Après arbitrage.** La réponse du chef de projet est consignée sous la question, sur une ligne `>> Camille : <réponse>` (avec l'heure et le canal, par exemple « réponse en session Claude Code »). **L'auteur de la question** passe alors son statut à `RÉSOLU (<date>) : option <n> : <résumé>. Justification : <…>`, puis poursuit l'implémentation. Une réponse qui engage l'architecture, le périmètre ou les rôles donne en plus lieu à une décision dans `100-equipe/090-Decisions/` et, si besoin, à un amendement d'`AGENTS.md` (§ 13).

Règles d'écriture : en dehors de la ligne de statut de ses propres questions, le fichier reste en ajout seul. Un agent ne change jamais le statut d'une question posée par un autre. Une question résolue n'est ni supprimée ni déplacée ; une ligne de synthèse est ajoutée dans « Tranché récemment ». Les points `EN ATTENTE` sont recopiés dans la section « En attente du chef de projet » de `ETAT-DU-PROJET.md`.

## Modèle de question (à copier, ne pas modifier)

```
### <N>. <Titre court>
- **Date :** <AAAA-MM-JJ HH:MM +zzzz, lue sur l'horloge>
- **Posée par :** <agent>
- **Contexte technique :** <chantier, fichiers et fonctions concernés en chemins relatifs ; faits [vérifié] / [supposé]>
- **Question :** <question précise, une seule>
- **Options proposées :** 1 (recommandée) <solution détaillée : justification technique, impacts sur le code et l'architecture, avantages>. 2 <alternative, compromis>. 3 <alternative, compromis>. *(S'il n'existe que deux options viables, le dire.)*
- **Statut :** EN ATTENTE
```

Après la réponse :

```
>> Camille : « <option retenue> », réponse en session <IDE> le <date heure>.
- **Statut :** RÉSOLU (<date heure>) : option <n> : <résumé>. Justification : <…> ; décision <NNN> si structurante.
```

## Bloquant / urgent

## Cette semaine

## Tranché récemment
