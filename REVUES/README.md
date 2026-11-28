# REVUES : lectures indépendantes du dépôt

Ce dossier reçoit les revues du dépôt AgoraMesh-MD faites par des modèles de plusieurs éditeurs, à la demande du chef de projet. Il fait partie du dépôt, pas du modèle à copier (`AgoraMesh-MD/`).

## Étiquette

Chaque revue est signée, en tête et en pied, par une étiquette de la forme :

```
[Entreprise]-[Modèle]-[version]
```

Exemples : `[Anthropic]-[Fable]-[5.2]`, `[OpenAI]-[Astra]-[6.2]`, `[Google]-[Gemini]-[4-Neon]`.

## Nom du fichier

`revue-<Entreprise>-<Modèle>-<version>.md`, sans crochets, par exemple `revue-Anthropic-Fable-5.2.md`. Une revue par fichier ; une nouvelle lecture par le même modèle ajoute la date au nom (`revue-Anthropic-Fable-5.2-AAAAMMJJ.md`) au lieu de réécrire l'ancienne.

## Contenu d'une revue

1. L'étiquette, la date lue sur l'horloge, et le commit lu.
2. Ce qui a été lu, et ce qui ne l'a pas été.
3. Ce qui a été rejoué, avec la commande et son résultat.
4. Les forces constatées.

**La partie « défauts, incohérences, risques et recommandations » n'est pas déposée ici** (décision du chef de projet, 2026-11-26). Elle lui est remise à part. Une revue déposée dit qu'elle existe, sans la reproduire.

## Règles

- Une étiquette n'est portée que par le modèle qui a réellement lu le dépôt. Personne ne signe à la place d'un autre modèle, et aucun co-auteur n'est ajouté à un commit pour un modèle qui n'y a pas travaillé.
- Une revue remise par le chef de projet est déposée telle quelle, coupes signalées par `[…]`. Le commit qui la dépose nomme son auteur en co-auteur (`Co-authored-by`), parce que le texte est le sien, avec une adresse fictive en `.invalid` : ce n'est l'adresse de personne.
- Aucun service payant (API, jetons facturés) pour obtenir une revue sans décision du chef de projet (`AgoraMesh-MD/AGENTS.md` § 12).
- Une revue déposée ici est un avis sur le dépôt. Elle ne remplace pas la revue croisée d'un lot (`AgoraMesh-MD/REVIEW.md`).

## État

| Étiquette | Fichier | État |
|---|---|---|
| `[Anthropic]-[Fable]-[5.2]` | `revue-Anthropic-Fable-5.2.md` | déposée le 2026-11-26 |
| `[OpenAI]-[Astra]-[6.2]` | `revue-OpenAI-Astra-6.2.md` | déposée le 2026-11-26, texte remis par le chef de projet |
| `[Google]-[Gemini]-[4-Neon]` | `revue-Google-Gemini-4-Neon.md` | déposée le 2026-11-26, texte remis par le chef de projet |
| `[DeepSeek]-[DeepSeek]-[V4.1-Flash]` | `revue-DeepSeek-DeepSeek-V4.1-Flash.md` | déposée le 2026-11-26, texte remis par le chef de projet |
| `[Xiaomi]-[MiMo]-[2.6-Flash]` | `revue-Xiaomi-MiMo-2.6-Flash.md` | déposée le 2026-11-26, texte remis par le chef de projet ; lue au commit `54bbb97` |
| `[MiniMax]-[MiniMax]-[M3.1-Flash]` | `revue-MiniMax-MiniMax-M3.1-Flash.md` | déposée le 2026-11-28, texte remis par le chef de projet ; lue au commit `4d9415e` |
