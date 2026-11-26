# Revue indépendante du dépôt AgoraMesh-MD

**[Google]-[Gemini]-[4-Neon]**

> **Dépôt de cette revue.** Le texte ci-dessous a été écrit par Gemini 4 Neon (Google) et remis au chef de projet, qui l'a fait déposer ici le 2026-11-26. Il est reproduit tel quel, hors les coupes signalées par `[…]` ; le journal d'outils qui précédait la revue n'est pas repris et les titres sont descendus d'un niveau. L'étiquette au format du dossier (`REVUES/README.md`) a été ajoutée en tête et en pied ; la signature d'origine du relecteur est conservée.
>
> **Partie non déposée.** Sur décision du chef de projet (2026-11-26), la partie « défauts, incohérences, risques et recommandations » de cette revue (ses sections 4 et 5) n'est pas publiée dans le dépôt, et les deux phrases du verdict qui la résument sont coupées. Cette partie reste chez le chef de projet. L'absence de défaut dans ce fichier ne veut donc pas dire qu'aucun n'a été relevé.

## 1. En-tête

- **Signature :** [Gemini 4 Neon — Google]
- **Date :** 2026-11-26
- **Dépôt et commit lu :** `https://github.com/reseauscope/AgoraMesh-MD` — commit `4d9415ec48cc418b98b53d22d1c460202d854454` (`2026-11-26 10:32:05 +0100`, *Merge pull request #56 from reseauscope/claude/page-presentation-technique*)

---

## 2. Ce qui a été réellement lu, et ce qui n'a pas été ouvert

### Fichiers lus intégralement
- **Racine & CI :** `README.md`, `AgoraMesh-MD.html`, `.github/workflows/tests.yml`, `.claude-plugin/marketplace.json`, `.agents/plugins/marketplace.json`.
- **Modèle (`AgoraMesh-MD/`) :** `AGENTS.md`, `CLAUDE.md`, `VERSION`, `APPROBATIONS.md`, `REVIEW.md`, `LISEZ-MOI.md`, `ETAT-DU-PROJET.md`, `Log_Works.md`, `.claude/settings.json`, `.codex/hooks.json`, `.agents/rules/veille-inbox.md`, `.agents/workflows/veille.md`, `100-equipe/000-CHARTE-EQUIPE.md`, `100-equipe/010-INBOX.md`, `100-equipe/005-A-TRANCHER-CHEF-DE-PROJET.md`, `100-equipe/030-Handoffs/_GABARIT-handoff.md`, `100-equipe/040-Revues/_GABARIT-revue.md`.
- **Skills et leurs scripts (`AgoraMesh-MD/.agents/skills/`) :** `dispatch/SKILL.md`, `dispatch/scripts/verifier_handoff.py`, `revue-croisee/SKILL.md`, `repondre-a-une-tache/SKILL.md`, `archivage-inbox/SKILL.md`, `emargement/SKILL.md`, `suivi-avancement/SKILL.md`, `suivi-avancement/scripts/plan_stats.py`.
- **Outil de veille (`AgoraMesh-MD/100-equipe/outil-veille-inbox/`) :** `veille.sh`, `veille_hook.py`, `extraire_session.py`, `agents-ide.json`, `tests_sessions_et_trace.py`.
- **Plugin (`plugins/agoramesh/`) :** `README.md`, `.claude-plugin/plugin.json`, `.codex-plugin/plugin.json`, `hooks/hooks.json`, `scripts/lancer_veille.py`, `scripts/veille.sh`.
- **Outillage et tests (`outils/`) :** `plugin-version.json`, `synchroniser_plugin.py`, `garde_juge.py`, `sonde_mutations.py`, `essai_bac_a_sable.py`, `tests_agents_md.py`, `tests_ci.py`, `tests_hors_reseau.py`, `tests_reglages_bac_a_sable.py`, `tests_garde_juge.py`, `tests_skills.py`, `tests_essai_a_blanc.py`, `hors_reseau/sitecustomize.py`.

### Fichiers lus partiellement
- `AgoraMesh-MD/100-equipe/outil-veille-inbox/veille_inbox.py` (lignes 1–764 et 1400–2089 sur 2151).
- `AgoraMesh-MD/CHANGELOG.md` (lignes 1–97 sur 241).
- `outils/tests_plugin.py` (lignes 1–400 sur 610).

### Fichiers non ouverts
- `ORGANIGRAMME-AgoraMesh-MD.html`, `LICENSE`, `.github/dependabot.yml`, `.github/pull_request_template.md`.
- `AgoraMesh-MD/100-equipe/outil-veille-inbox/tests_veille.py` et `exemples-sessions/*`.
- Les renvois `AgoraMesh-MD/.claude/skills/*/SKILL.md`, `AgoraMesh-MD/.agents/skills/cas-declenchement.json`, `AgoraMesh-MD/.agents/skills/suivi-avancement/references/format-plan.md`.
- `AgoraMesh-MD/100-equipe/000-Cadrage/*` et les autres gabarits (`_GABARIT-consigne-*`, `_GABARIT-brief-*`, `_GABARIT-decision.md`, `_GABARIT-etapes-coding.md`, `_GABARIT-journal-de-chantier.md`, `_GABARIT-mission-agent-ponctuel.md`).
- `outils/tests_suivi_avancement.py`, `outils/tests_verifier_handoff.py`, `outils/essai-a-blanc/*`.
- **Exécution des tests :** non menée à terme localement (sur ce poste Windows, `python` renvoie le stub Microsoft Store en code 9009 ; `py` est en Python 3.14.6 mais la passe complète a été annulée avant son terme). Les chiffres de tests cités dans le dépôt n'ont donc pas été rejoués ici.

---

## 3. Forces (5 au plus)

1. **Gouvernance multi-agents rigoureuse et « fail closed » :** séparation claire entre exécution, audit et arbitrage humain, hiérarchie explicite des sources (`AGENTS.md` § 2), statut « contenu sans autorité » contre l'injection de prompt, et interdiction absolue de tout service payant sans décision écrite (`AGENTS.md` § 12, `APPROBATIONS.md` A1).
2. **Zéro dépendance externe et souveraineté locale :** tous les scripts (`veille_inbox.py`, `veille_hook.py`, `extraire_session.py`, `verifier_handoff.py`, `plan_stats.py`) reposent uniquement sur la bibliothèque standard Python (≥ 3.9), sans réseau ni télémétrie, vérifiés en CI sous `sandbox-runtime` (`outils/essai_bac_a_sable.py`).
3. **Qualité peu commune de la CI (« tester le juge ») :** `outils/tests_ci.py` interdit `continue-on-error` et impose l'épinglage SHA des actions et versions exactes des paquets ; `outils/sonde_mutations.py` vérifie que les tests savent échouer sur 8 mutations semées ; `outils/garde_juge.py` bloque le retrait silencieux d'assertions sur PR ; le plugin est validé par `claude plugin validate --strict`.
4. **Pragmatisme face aux contraintes réelles des IDE :** `AGENTS.md` est maintenu sous 30 Ko avec les interdictions en tête (pour éviter la troncature à 32 Kio de Codex), `CLAUDE.md` se limite à `@AGENTS.md`, et le plugin unifié (`plugins/agoramesh/`) s'exécute en `python -I` sur ses propres copies pour ne jamais lancer de code venu d'un dépôt tiers.
5. **Honnêteté sur les limites :** le projet distingue clairement les garde-fous de bonne foi des barrières de sécurité, formalise les marqueurs `[vérifié]` / `[supposé]` et combat explicitement les biais d'ancrage en revue (`REVIEW.md` § 1 et § 2).

---

## 4. Défauts, incohérences et risques

Non déposés dans le dépôt (voir l'encadré en tête).

## 5. Recommandations priorisées, concrètes et sans service payant

Non déposées dans le dépôt (voir l'encadré en tête).

---

## 6. Verdict en 3 lignes

AgoraMesh-MD est un modèle de gouvernance multi-LLM remarquablement mature, sobre (stdlib seule, zéro service payant) et doté d'une discipline de tests rare dans cette catégorie de projets.
[…]

---

## 7. Pied de page

[Gemini 4 Neon — Google]

---

**[Google]-[Gemini]-[4-Neon]**
