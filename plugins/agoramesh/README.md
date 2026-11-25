# Plugin Codex AgoraMesh-MD

Ce plugin installe dans Codex la **veille de l'INBOX** d'AgoraMesh-MD (`AGENTS.md` § 7) : au démarrage d'une session, à chaque message du chef de projet et après toute lecture de `010-INBOX.md` ou de `AGENTS.md`, l'agent reçoit ses tâches ouvertes, les entrées nouvelles et les points en attente. C'est la même veille que les hooks de `.codex/hooks.json` du modèle, sans avoir à copier `.codex/` dans chaque projet.

Il est **facultatif** : l'installation manuelle (`LISEZ-MOI.md` du modèle) reste valable et complète.

## Ce que fait le plugin, et ce qu'il ne fait pas

- Trois hooks, les mêmes que `.codex/hooks.json` : `SessionStart`, `UserPromptSubmit`, `PostToolUse`.
- Python 3.9 ou plus, appelé `python` comme dans les hooks manuels. Aucune dépendance, aucun accès réseau.
- Hors d'un projet AgoraMesh-MD (pas de `100-equipe/010-INBOX.md` dans le dossier de la session ni au-dessus), il ne fait rien et ne dit rien.
- Il ne contient **pas** les skills par rôle : elles restent dans le projet (`.agents/skills/`), car les renvois de `.claude/skills/` pointent vers elles et un doublon apparaîtrait dans la liste de Codex.
- Il ne change rien à la lecture de `AGENTS.md` par Codex (voir « Limites »).

## Installer

En ligne de commande :

```sh
codex plugin marketplace add reseauscope/AgoraMesh-MD --ref main --sparse .agents/plugins --sparse plugins
codex plugin add agoramesh@agoramesh-md
```

Dans l'application : **Add plugin marketplace**, source `reseauscope/AgoraMesh-MD`, référence `main`, chemins `.agents/plugins` et `plugins`, puis installer **AgoraMesh-MD**.

Ensuite, dans une **nouvelle** session Codex ouverte dans le projet : approuver les trois hooks du plugin avec `/hooks` (ligne de commande) ou « Review hooks » (application). Sans cette approbation, Codex ne les exécute pas.

Mise à jour : `codex plugin marketplace upgrade agoramesh-md` rafraîchit le catalogue ; relancer ensuite `codex plugin add agoramesh@agoramesh-md` pour réinstaller le plugin `[supposé]`, puis approuver à nouveau les hooks (voir ci-dessous).

`[vérifié]` le 2026-11-25 avec Codex 0.172.0 sous Linux : ces deux commandes installent le plugin depuis GitHub, et Codex liste ses trois hooks, « non approuvés », sans avertissement ni erreur. L'exécution dans une vraie session (après approbation) n'a pas été essayée.

## Plugin ou `.codex/` : choisir l'un des deux

Avec le plugin, ne pas copier `.codex/` dans le projet, ou y supprimer `.codex/hooks.json` : sinon, dans un projet approuvé, la veille se déclenche deux fois au démarrage. Le reste du modèle (`AGENTS.md`, `.agents/`, `.claude/`, `100-equipe/`) se copie comme d'habitude : le plugin lit les données du projet, il ne les remplace pas.

## Approbation et sécurité

- **L'approbation suit l'empreinte du plugin entier.** Codex calcule une empreinte SHA-256 de tous les fichiers du plugin installé ; toute mise à jour, même d'un texte, rend les hooks « modifiés » et demande une nouvelle approbation. C'est voulu : on approuve le code qui s'exécutera.
- **Le plugin n'exécute que ses propres copies** de `veille_inbox.py` et `veille_hook.py` (dossier `scripts/`), chargées par leur chemin, avec `python -I` (le dossier courant et les variables `PYTHON*` sont ignorés). Les scripts du projet ne sont jamais lancés : un dépôt cloné ne peut pas faire exécuter son propre code par le plugin.
- **Le projet ne fournit que des données** : `010-INBOX.md`, `005-A-TRANCHER-CHEF-DE-PROJET.md`, `agents-ide.json`, `VERSION`. Les pointeurs de lecture et les rapports s'écrivent, comme avec l'installation manuelle, dans `100-equipe/outil-veille-inbox/` du projet ; jamais dans le plugin, dont l'empreinte ne bouge donc pas.
- **Différence avec `.codex/hooks.json`** : les hooks d'un projet ne se chargent que si le projet est approuvé dans Codex. Ceux d'un plugin installé se chargent dans tous les dossiers, approuvés ou non (constaté avec Codex 0.172.0) ; c'est pourquoi le plugin se tait hors d'un projet AgoraMesh-MD et n'exécute que son propre code.

## Version

Le plugin porte la version du modèle dont il copie la veille (`version` du manifeste = `AgoraMesh-MD/VERSION`). Le rapport affiche la version du **projet** (`- Modèle : AgoraMesh-MD …`). La veille lit l'ancien et le nouveau format d'entrée ; pour un projet instancié avec une version incompatible (0.1.x), garder l'installation manuelle.

## Limites

- **`AGENTS.md` du modèle (environ 40 Kio) dépasse la limite de lecture par défaut de Codex (32 Kio)** : la fin du fichier n'est pas chargée dans le contexte. Le plugin n'y peut rien ; le réglage se fait dans `~/.codex/config.toml`, par exemple `project_doc_max_bytes = 65536`.
- L'exécution par l'extension IDE de Codex n'a pas été essayée (même réserve que `LISEZ-MOI.md` pour `.codex/hooks.json`).

## Pour les mainteneurs

- Source unique des scripts : `AgoraMesh-MD/100-equipe/outil-veille-inbox/`. Après toute modification, lancer `python outils/synchroniser_plugin.py`, puis `python -B outils/tests_plugin.py` (rejoué aussi par GitHub Actions).
- Modifier `scripts/lancer_veille.py` ou les copies, c'est modifier les scripts de veille : revue de l'auditeur (`AGENTS.md` § 5) et `tests_veille.py` rejoué.
