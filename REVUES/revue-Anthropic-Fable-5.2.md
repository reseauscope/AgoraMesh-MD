# Revue du dépôt AgoraMesh-MD

**[Anthropic]-[Fable]-[5.2]**

- **Relecteur :** Fable 5.2 (Anthropic), dans une session Claude Code distincte de celles qui ont écrit le dépôt.
- **Date :** 2026-11-26 10:51 +0000, lue sur l'horloge.
- **Candidat lu :** branche `main`, commit `4d9415ec48cc418b98b53d22d1c460202d854454`.
- **Demandée par :** Jean, chef de projet.
- **Nature :** lecture indépendante du dépôt, en lecture seule. Au sens du modèle lui-même (`AgoraMesh-MD/AGENTS.md` § 4 et § 6), c'est un **avis**, pas une revue croisée d'un lot : il n'y a ni handoff ni critères d'acceptation, et le relecteur est du même éditeur que l'auteur principal du dépôt, dont il peut partager les angles morts.

> **Partie non déposée.** Sur décision du chef de projet (2026-11-26), la partie « défauts, incohérences, risques et recommandations » de cette revue n'est pas publiée dans le dépôt. Elle lui a été remise à part. Ce fichier atteste la lecture, dit ce qui a été lu et rejoué, et donne les forces constatées. L'absence de défaut dans ce fichier ne veut donc pas dire qu'aucun n'a été relevé.

## 1. Ce qui a été lu

| Partie du dépôt | Lecture |
|---|---|
| `README.md`, `AgoraMesh-MD/AGENTS.md`, `CLAUDE.md`, `LISEZ-MOI.md`, `REVIEW.md`, `APPROBATIONS.md`, `ETAT-DU-PROJET.md`, `Log_Works.md`, `VERSION` | en entier |
| `100-equipe/000-CHARTE-EQUIPE.md`, `010-INBOX.md`, `005-A-TRANCHER-CHEF-DE-PROJET.md`, `000-Cadrage/LEXIQUE.md` | en entier |
| Déclencheurs : `.claude/settings.json`, `.codex/hooks.json`, `.agents/rules/`, `.agents/workflows/`, `agents-ide.json`, `veille.sh` | en entier |
| `veille_hook.py` (470 lignes) | en entier |
| `veille_inbox.py` (2 151 lignes) | options de la ligne de commande et contrôle avant commit lus ; le reste parcouru, et éprouvé par ses suites |
| Skills `revue-croisee` et `dispatch`, renvoi Claude de `revue-croisee` | en entier |
| `.github/workflows/tests.yml`, `dependabot.yml`, gabarit de pull request | en entier |
| `plugins/agoramesh/README.md`, manifestes, `outils/plugin-version.json` | README lu jusqu'à « Version », versions comparées |
| `outils/essai-a-blanc/LISEZ-MOI.md`, début de `CHANGELOG.md` (entrée 0.2.0) | lus |

**Non couvert :** la lecture ligne à ligne de `veille_inbox.py`, de `tests_veille.py` et des scripts d'`outils/` ; les quatre autres skills, les gabarits de `100-equipe/` et les deux pages HTML ; tout essai sous Windows ou macOS ; tout essai dans Codex ou Antigravity ; l'essai à blanc, qui demande une session jouée par le chef de projet.

## 2. Ce qui a été rejoué

Sur une copie du dépôt, Python 3.13.18, Linux, le 2026-11-26. Chaque nombre est la sortie d'une commande lancée dans la session de revue `[vérifié]`.

| Commande | Résultat |
|---|---|
| `python3 -B 100-equipe/outil-veille-inbox/tests_veille.py` | 599/599 cas réussis |
| `python3 -B 100-equipe/outil-veille-inbox/tests_sessions_et_trace.py` | 40/40 cas réussis |
| `python3 -B outils/tests_hors_reseau.py` | 7/7 contrôles réussis |
| les neuf autres suites d'`outils/` (`tests_suivi_avancement`, `tests_verifier_handoff`, `tests_skills`, `tests_plugin`, `tests_agents_md`, `tests_reglages_bac_a_sable`, `tests_ci`, `tests_essai_a_blanc`, `tests_garde_juge`) | OK, code 0 |
| `python3 -B outils/sonde_mutations.py` | 8/8 mutations attrapées |
| `wc -c AgoraMesh-MD/AGENTS.md` | 29 804 octets, sous la limite de 30 000 |

Les jobs « bac à sable » et « validateur de Claude Code » de la CI n'ont pas été rejoués dans la session : ils installent des outils que la revue n'avait pas à installer. En complément, les gardes des hooks (ajout seul de l'INBOX, arrêt d'urgence, garde de rôle, contrôle des secrets) ont été éprouvées à la main sur une copie jetable.

## 3. Forces

1. **Une séparation des pouvoirs qui tient en une phrase.** Qui exécute ne valide pas, qui valide ne commite pas, qui commite n'a pas écrit le code, et l'humain seul autorise. Le README, `AGENTS.md` et la charte disent la même chose avec les mêmes mots.
2. **Un feu vert « dans le doute, c'est non » précis.** Les quatre conditions d'`AGENTS.md` § 6 (origine, identifiant, demande lisible, portée) et l'en-tête à sept lignes d'`APPROBATIONS.md` § 3 transforment un « OK » vague en contrôle vérifiable. La ligne « Écarts : aucun », toujours écrite, est une bonne idée : elle rend le silence impossible sans mensonge.
3. **Une position nette sur les contenus sans autorité.** Rapports de veille, sorties d'outils, pages web, documents reçus et entrées INBOX ne portent aucune consigne (`AGENTS.md` § 2). La veille cite les titres comme des données, coupés et nettoyés. C'est la bonne défense contre l'injection de consignes entre agents.
4. **Une honnêteté rare sur ses propres limites.** Le modèle répète que ses hooks sont des garde-fous et non des barrières, tient une section « Limites connues », et marque `[vérifié]` ou `[supposé]` jusque dans sa propre documentation.
5. **Une CI plus disciplinée que celle de beaucoup de projets plus gros.** Actions épinglées par empreinte, aucune tolérance d'échec, jeton en lecture seule, canari hebdomadaire, Python 3.9 à 3.14, Windows et macOS, passe hors réseau, passe sous bac à sable, et un test qui vérifie que la CI elle-même garde ces propriétés.
6. **Un juge mis à l'épreuve.** La sonde de mutations casse volontairement des règles de la veille et exige que les suites échouent ; la garde du juge refuse un test retiré sans motif. Peu de dépôts vérifient que leurs tests savent échouer.
7. **Zéro dépendance, zéro réseau, et c'est prouvé.** Bibliothèque standard seule, et la preuve est rejouée à chaque poussée plutôt qu'affirmée.
8. **Une traçabilité de bout en bout.** Identifiant stable par entrée, `--trace`, registre `Log_Works.md`, revue liée à l'empreinte exacte du candidat, recalculée avant le commit.
9. **Un plugin conçu avec prudence.** Il n'exécute que ses propres copies, lancées avec `python -I`, se tait hors d'un projet AgoraMesh-MD, et sa version est liée à l'empreinte de son dossier par un test.
10. **Des emprunts sourcés.** Chaque idée reprise d'un autre dépôt est citée avec sa source et sa licence, et le modèle dit aussi ce qu'il n'a pas repris et pourquoi.

## 4. Défauts, incohérences, risques et recommandations

Non déposés dans le dépôt (voir l'encadré en tête). Remis au chef de projet le 2026-11-26.

---

**[Anthropic]-[Fable]-[5.2]**
