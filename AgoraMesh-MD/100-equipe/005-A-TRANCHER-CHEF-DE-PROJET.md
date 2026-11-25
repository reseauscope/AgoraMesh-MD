# À trancher par le chef de projet

- **Créé :** {{DATE_CREATION}}
- **Tenu par :** {{SUPERVISEUR}}. Tout agent y ajoute ses propres questions. Un point qui attend le chef de projet est inscrit ici, pas seulement dans l'INBOX.
- **Protocole :** `AGENTS.md` § 7 bis. Chaque question porte la date, l'auteur, le contexte technique, la question, trois options (la première recommandée) et un statut `EN ATTENTE` ou `RÉSOLU`. La question est **posée aussitôt dans le chat de l'IDE** au chef de projet. Il répond sous la question, sur une ligne `>> {{CHEF_DE_PROJET}} :`. Seul l'auteur d'une question change son statut. Une question résolue reste à sa place ; une ligne de synthèse est ajoutée dans « Tranché récemment ». Une réponse qui engage l'architecture, le périmètre ou les rôles est aussi consignée dans `090-Decisions/`.

**Protocole (règle d'AGENTS.md § 7 bis).** Ce paragraphe fait partie d'`AGENTS.md` (`AGENTS.md` § 2) : il a son rang et ne change que comme lui. En cas d'écart, `AGENTS.md` prime. Étape 1 : inscrire la question ici, au format du modèle ci-dessous. Puis :

2. **Notification immédiate dans le chat de l'IDE.** L'agent pose la question au chef de projet sans attendre la fin de sa tâche si elle bloque la suite ; sinon, en récapitulatif immédiat à la fin de l'étape en cours. Rien ne reste en attente en silence.
3. **Trois options numérotées.**
   - **Option 1 (recommandée)** : la solution conseillée techniquement, détaillée : justification technique, impacts sur le code et l'architecture, avantages.
   - **Options 2 et 3** : deux alternatives viables, plus concises, avec leurs principaux compromis.
   - S'il n'existe réellement que deux approches viables, l'agent le dit au lieu d'inventer une troisième option.
   - Dans un IDE qui dispose d'un outil de questions (Claude Code : questions à choix), la question est posée avec cet outil, option 1 en premier, marquée « (Recommandé) ». Plusieurs questions indépendantes peuvent être posées ensemble.
4. **Après arbitrage.** La réponse du chef de projet est consignée sous la question, sur une ligne `>> {{CHEF_DE_PROJET}} : <réponse>` (avec l'heure et le canal, par exemple « réponse en session Claude Code »). **L'auteur de la question** passe alors son statut à `RÉSOLU (<date>) : option <n> : <résumé>. Justification : <…>`, puis poursuit l'implémentation. Une réponse qui engage l'architecture, le périmètre ou les rôles donne en plus lieu à une décision dans `100-equipe/090-Decisions/` et, si besoin, à un amendement d'`AGENTS.md` (§ 13).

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
>> {{CHEF_DE_PROJET}} : « <option retenue> », réponse en session <IDE> le <date heure>.
- **Statut :** RÉSOLU (<date heure>) : option <n> : <résumé>. Justification : <…> ; décision <NNN> si structurante.
```

## Bloquant / urgent

### 1. Périmètre de la première version
- **Date :** {{DATE_CREATION}}
- **Posée par :** {{SUPERVISEUR}}
- **Contexte technique :** {{A_RENSEIGNER}}
- **Question :** que contient la première version utilisable ?
- **Options proposées :** 1 (recommandée) {{A_RENSEIGNER}}. 2 {{A_RENSEIGNER}}. 3 {{A_RENSEIGNER}}.
- **Statut :** EN ATTENTE

## Cette semaine

### 2. Dépôt git et emplacement du code
- **Date :** {{DATE_CREATION}}
- **Posée par :** {{SUPERVISEUR}}
- **Contexte technique :** le code vit dans `Dev/` (`AGENTS.md` § 11) ; l'orchestrateur ne peut pas commiter avant cette décision.
- **Question :** faut-il un dépôt distant, lequel, et quelle branche principale ?
- **Options proposées :** 1 (recommandée) Dépôt privé sur la forge interne, branche `main` protégée, push par l'orchestrateur seul. 2 Dépôt local seul, sauvegarde par archive datée. 3 Autre hébergement, à préciser.
- **Statut :** EN ATTENTE

### 3. Choix techniques principaux
- **Date :** {{DATE_CREATION}}
- **Posée par :** {{SUPERVISEUR}}
- **Contexte technique :** {{A_RENSEIGNER}}. Pour les choix structurants, solliciter l'avis de chaque agent concerné, structuré ainsi : **avantages, risques, justification technique, sources de référence**.
- **Question :** {{A_RENSEIGNER}}
- **Options proposées :** 1 (recommandée) {{A_RENSEIGNER}} ; versions des dépendances figées dans un fichier de verrouillage. 2 {{A_RENSEIGNER}}. 3 {{A_RENSEIGNER}}.
- **Statut :** EN ATTENTE

### 4. Seuil de modification automatique de fichiers
- **Date :** {{DATE_CREATION}}
- **Posée par :** {{SUPERVISEUR}}
- **Contexte technique :** `AGENTS.md` § 6 et charte § 4.3.
- **Question :** à partir de combien de fichiers modifiés par un script faut-il l'accord du chef de projet ?
- **Options proposées :** 1 (recommandée) 10 fichiers. 2 20 fichiers. 3 Tout script de modification en masse, quel que soit le nombre.
- **Statut :** EN ATTENTE

### 5. Archivage de l'INBOX
- **Date :** {{DATE_CREATION}}
- **Posée par :** {{SUPERVISEUR}}
- **Contexte technique :** `AGENTS.md` § 7 ; la veille ne liste que les 15 dernières entrées nouvelles (`MAX_NOUVELLES` dans `veille_inbox.py`).
- **Question :** quel déclencheur pour la remise au propre ?
- **Options proposées :** 1 (recommandée) Dès 100 Ko ou 50 entrées, et au moins une fois par mois. 2 Chaque semaine. 3 À la clôture de chaque version.
- **Statut :** EN ATTENTE

### 6. Données sensibles
- **Date :** {{DATE_CREATION}}
- **Posée par :** {{SUPERVISEUR}}
- **Contexte technique :** `AGENTS.md` § 9.
- **Question :** quelles données ne doivent jamais sortir du projet ni entrer dans le dépôt ?
- **Options proposées :** 1 (recommandée) {{DONNEES_SENSIBLES_DU_PROJET}} hors du dépôt ; seuls des jeux synthétiques ou anonymisés sont versionnés. 2 Même liste, et des données réelles autorisées dans `100-Confidentiel/` pour les tests locaux. 3 Liste à compléter par le chef de projet.
- **Statut :** EN ATTENTE

### 7. Statut des agents ponctuels
- **Date :** {{DATE_CREATION}}
- **Posée par :** {{SUPERVISEUR}}
- **Contexte technique :** `AGENTS.md` § 4 et § 5.
- **Question :** confirme-t-on leurs droits ?
- **Options proposées :** 1 (recommandée) Lecture seule sur `Dev/`, écriture dans leur dossier `030-Chantiers/<agent>/`, écriture dans `Dev/` sur dispatch de l'orchestrateur tracé dans l'INBOX (règle actuelle de `AGENTS.md`). 2 Lecture seule sur `Dev/` sans exception ; avis écrits dans `020-Audits/` et réponses dans l'INBOX (adapter alors le message de reprise des agents ponctuels, consigne 002). Seules deux options viables.
- **Statut :** EN ATTENTE

## Tranché récemment

*(rien pour l'instant ; une ligne par point tranché : date, sujet, option retenue, source)*
