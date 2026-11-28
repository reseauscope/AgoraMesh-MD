# Revue critique et indépendante — AgoraMesh-MD

**[MiniMax]-[MiniMax]-[M3.1-Flash]**

> **Dépôt de cette revue.** Le texte ci-dessous a été écrit par MiniMax M3.1 Flash et remis au chef de projet, qui l'a fait déposer ici le 2026-11-28. Il est reproduit tel quel, hors les coupes signalées par `[…]`. L'étiquette au format du dossier (`REVUES/README.md`) a été ajoutée en tête et en pied ; la signature d'origine du relecteur (`[MiniMax-M3.1-Flash]`) est conservée dans son en-tête et dans son pied de page. La revue porte sur le commit `4d9415e` : la licence citée (MIT) était celle du dépôt à ce commit ; elle est depuis la PolyForm Noncommercial 1.0.0.
>
> **Partie non déposée.** Sur décision du chef de projet (2026-11-26), la partie « défauts, incohérences, risques et recommandations » de cette revue (ses sections 4 et 5) n'est pas publiée dans le dépôt, et les phrases du verdict qui la résument sont coupées. Cette partie reste chez le chef de projet. L'absence de défaut dans ce fichier ne veut donc pas dire qu'aucun n'a été relevé.

## 1. En-tête

**Signature :** `[MiniMax-M3.1-Flash]`
**Date de la revue :** 27 novembre 2026 (clonage et lecture effectués le 26 novembre 2026)
**Dépôt :** https://github.com/reseauscope/AgoraMesh-MD — public, licence MIT
**Commit lu :** `4d9415ec48cc418b98b53d22d1c460202d854454` (`4d9415e`), 2026-11-26 10:32:05 +0100 — *« Merge pull request #56 from reseauscope/claude/page-presentation-technique »*, Jean AUGERAUD. Branche `main` uniquement, clone `--depth 1` : **l'historique et les PR précédentes n'ont pas été lus.**
**Portée :** revue de code et de cohérence documentaire. Aucun fichier du dépôt n'a été modifié.

---

## 2. Ce que j'ai réellement lu, et ce que je n'ai pas pu ouvrir

**Lu intégralement :** `README.md` · `AgoraMesh-MD/AGENTS.md` (les 225 lignes) · `CLAUDE.md` · `LISEZ-MOI.md` · `100-equipe/000-CHARTE-EQUIPE.md` (361 lignes) · `APPROBATIONS.md` · `REVIEW.md` (via le gabarit) · `100-equipe/040-Revues/_GABARIT-revue.md` · `100-equipe/010-INBOX.md` · `ETAT-DU-PROJET.md` · `Log_Works.md` · `CHANGELOG.md` (tête) · `.claude/settings.json` · `.codex/hooks.json` · `.agents/rules/veille-inbox.md` · `.agents/workflows/veille.md` · `.claude-plugin/marketplace.json` · `.agents/plugins/marketplace.json` · `plugins/agoramesh/` (README, les 2 manifestes, `hooks/hooks.json`) · `100-equipe/outil-veille-inbox/veille_inbox.py` (2 151 lignes) · `veille_hook.py` (470) · `plugins/agoramesh/scripts/lancer_veille.py` · `veille.sh` (les deux copies) · `.github/workflows/tests.yml` · `outils/tests_ci.py` · `outils/sonde_mutations.py` · `outils/garde_juge.py` · `.agents/skills/` (`dispatch`, `repondre-a-une-tache`, `emargement`, `revue-croisee`) · `AgoraMesh-MD.html` (structure, styles, balisage) · `.gitattributes`, `.gitignore`, `dependabot.yml`, `pull_request_template.md`, `LICENSE`.

**Lu partiellement :** `tests_veille.py` (120 premières lignes + comptage exhaustif des assertions : 290 `note()` / 140 `cas()`) · `tests_agents_md.py` (120 premières lignes) · `tests_plugin.py` (noms des 34 tests) · `cas-declenchement.json` (extrait) · `CHANGELOG.md` (tête).

**Non ouverts :** `tests_veille.py` (1 314 lignes restantes), `tests_sessions_et_trace.py`, `extraire_session.py`, `tests_plugin.py` (corps), `tests_skills.py`, `tests_hors_reseau.py`, `tests_essai_a_blanc.py`, `essai_bac_a_sable.py`, `tests_reglages_bac_a_sable.py`, `tests_suivi_avancement.py`, `plan_stats.py`, `verifier_handoff.py`, `synchroniser_plugin.py` (lu par extraits), les skills `archivage-inbox` et `suivi-avancement`, les gabarits restants, `outils/essai-a-blanc/` (fixtures), `ORGANIGRAMME-AgoraMesh-MD.html`, `.github/pull_request_template.md` (lu), `AgoraMesh-MD/.claude/skills/*` (lues : ce sont des renvois de 5 lignes).

**Limite d'exécution, à énoncer franchement :** je n'ai **pas pu exécuter les suites de tests** — ce poste n'a aucun interpréteur Python installé (`python`, `py` et `python3` ne sont que les stubs du Microsoft Store, code 9009). Je m'appuie donc sur (a) l'analyse statique du code et (b) l'état public de la CI : **les sept exécutions GitHub Actions les plus récentes sont vertes** (la huitième, plus ancienne, a été annulée — comportement cohérent avec `cancel-in-progress: ${{ github.event_name == 'pull_request' }}`). Aucun fichier n'a été bloqué à la lecture : le dépôt est intégralement public.

---

## 3. Forces

1. **L'outillage se juge lui-même, et sait échouer.** `outils/sonde_mutations.py` casse huit règles de la veille (dont « un secret affiché en entier », M4) et exige que les suites échouent à chaque fois ; `outils/garde_juge.py` compare le nombre de sites d'assertion entre la base de fusion et la tête, et refuse un test retiré sans ligne « Tests retirés : … » ; `outils/tests_ci.py` rejoue **ses propres contrôles sur des copies altérées du workflow** (classe `ControlesSavantEchouer`, lignes 232-347). C'est la disposition la plus rare du dépôt, et elle est réelle : les tests ne sont pas des `assertTrue(True)` déguisés.

2. **Le « fail closed » est implémenté, pas seulement écrit.** `ecriture_sure()` (`veille_inbox.py:200-220`) refuse tout lien symbolique ou jonction sur le chemin, refuse d'écrire hors de la racine du projet, et l'écriture est atomique (fichier temporaire + `os.replace`). Le hook refuse avec motif, et refuse aussi en cas de panne du contrôle. Aucun `eval`, aucun `shell=True` : le seul `subprocess` est `git`, en liste d'arguments. C'est cohérent avec l'affirmation « garde-fou, pas barrière », et l'affirmation est exacte.

3. **La séparation des pouvoirs est outillée, pas seulement déclarée.** Le plugin charge **ses propres copies** via `importlib.util` et surcharge les chemins du projet (`lancer_veille.py:90-99`) ; `tests_plugin.py` a un test dédié `test_scripts_du_projet_jamais_executes`. Un dépôt cloné ne peut donc pas faire exécuter son propre code par la veille installée. C'est le point de sécurité le plus abouti du projet.

4. **L'honnêteté documentaire est au-dessus de la moyenne.** `LISEZ-MOI.md` § « Limites connues » dit que « les règles se lisent, elles ne s'exécutent pas », que « la veille lit le texte sans le comprendre », que « l'INBOX ne supporte pas deux écritures simultanées ». `garde_juge.py` écrit « Compter n'est pas comprendre » et énumère ce qu'il ne voit pas. Le `CHANGELOG.md` consigne ses propres erreurs (« le README du plugin annonçait encore 0.3.2 alors que les manifestes portaient 0.4.2 »). Le `README.md` du plugin distingue `[vérifié]` de `[supposé]` jusque dans ses limites.

5. **La documentation utilisateur est complète et ne coûte rien.** Le refus d'ajout-seul, `STOP.md`, la garde de rôle de l'auditeur, le bac à sable facultatif, la commande `--controle-commit` qui exige quatre preuves « manquante » par défaut : tout est en Markdown et en Python standard. Aucun appel réseau, aucun service payant dans le produit — et c'est vérifiable (`network.hosts` vide dans les manifestes, job « test hors réseau », job « bac à sable » sous `sandbox-runtime`).

---

## 6. Verdict

AgoraMesh-MD est un modèle remarquablement cohérent et, plus rare, outillé : ses garde-fous sont vérifiés par des mécanismes qui se testent eux-mêmes, et son plugin isole correctement le code qu'il exécute. […]

---

## 7. Pied de page

**Revue effectuée par :** `[MiniMax-M3.1-Flash]` — MCode, sur le commit `4d9415e` du dépôt `reseauscope/AgoraMesh-MD`, le 27 novembre 2026. Revue statique : les suites de tests n'ont pas pu être exécutées localement (aucun interpréteur Python sur le poste) ; l'état vert de la CI publique a été vérifié par l'API GitHub. Aucun fichier du dépôt n'a été modifié.

---

**[MiniMax]-[MiniMax]-[M3.1-Flash]**
