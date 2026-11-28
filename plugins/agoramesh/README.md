# Plugin AgoraMesh-MD pour Codex et Claude Code

Ce plugin installe la **veille de l'INBOX** d'AgoraMesh-MD (`AGENTS.md` § 7) dans **Codex** et dans **Claude Code**. Au démarrage d'une session, à chaque message du chef de projet et après toute lecture de `010-INBOX.md` ou de `AGENTS.md`, l'agent reçoit ses tâches ouvertes, les entrées nouvelles et les points en attente. C'est la même veille que les hooks de `.codex/hooks.json` et de `.claude/settings.json` du modèle, sans avoir à les copier dans chaque projet.

Un seul dossier sert aux deux hôtes : deux manifestes (`.codex-plugin/plugin.json`, `.claude-plugin/plugin.json`) et un seul `hooks/hooks.json`, que les deux lisent. Il n'y a donc aucune copie à tenir à jour entre une version Codex et une version Claude.

Le plugin est **facultatif** : l'installation manuelle (`LISEZ-MOI.md` du modèle) reste valable et complète.

## Ce que fait le plugin, et ce qu'il ne fait pas

- Cinq hooks, les mêmes que l'installation manuelle : `SessionStart`, `UserPromptSubmit`, `PreToolUse`, `PostToolUse`, `Stop`. Le filtre de `PostToolUse` réunit ceux de Codex et de Claude Code (`Bash`, `PowerShell`, `Grep`, et tout outil dont le nom contient « read ») ; celui de `PreToolUse` aussi (`Write`, `Edit`, `MultiEdit`, `NotebookEdit`, `Bash`, `PowerShell`, `apply_patch`, et les outils des serveurs MCP, `mcp__…`).
- `PreToolUse` refuse toute réécriture de `010-INBOX.md`, qui est en ajout seul (`AGENTS.md` § 7) ; l'ajout en fin de fichier passe. Il applique aussi l'arrêt d'urgence (`STOP.md` à la racine du projet), tenu même si `veille_inbox.py` ne se charge plus, et la garde de rôle de l'auditeur (clé `auditeur` d'`agents-ide.json`), outils de fichiers et commandes shell qui écrivent dans `Dev/` ou l'outillage. Quand la clé `orchestrateur` est renseignée, un `git commit` ou un `git push` lancé par un autre agent demande l'accord du chef de projet au lieu de passer seul. Les outils des serveurs MCP (`mcp__…`) y passent aussi, par un filtre sur les arguments de chemin ou de commande (`path`, `file`, `command`, `uri`…) : refusés tant que `STOP.md` existe quand ils en portent un, et quand l'un d'eux nomme `010-INBOX.md` ; un outil sans chemin ni commande (message au chef de projet) passe toujours. C'est un filtre sur des noms, pas un contrôle : un chemin découpé ou encodé, ou un argument d'un autre nom, n'est pas vu. Le hook se lance donc à chaque appel MCP, y compris hors d'un projet, où il sort sans rien dire. `Stop` rappelle une fois par session la passation (entrée INBOX, Point de reprise), sans jamais commiter. Si la veille tombe en panne, l'agent reçoit `VEILLE INBOX EN PANNE (<motif>)` au lieu d'un silence.
- Python 3.9 ou plus, cherché sous `python3`, `python` puis `py` par `scripts/veille.sh` (copie de celui du modèle). Sans Python utilisable, l'agent lit « VEILLE INBOX EN PANNE », toute écriture qui nomme `010-INBOX.md` est refusée, et l'arrêt d'urgence (`STOP.md`) reste appliqué par le lanceur lui-même. Aucune dépendance, aucun accès réseau.
- Claude Code 2.1.295 ou plus (`engines` du manifeste) : le contrôle avant écriture est réglé sur `"onFailure": "block"`, qu'une version plus ancienne ignorerait. **Sous Windows, Git for Windows est requis** pour Claude Code, qui lance `command` par Git Bash et ignore `commandWindows` ; Codex sous Windows lance `commandWindows`, qui essaie `py -3`, `python` puis `python3` en mode isolé (`-I`) et ne passe au suivant que si le précédent n'a pas pu se lancer (introuvable, faux `python.exe` du Microsoft Store, ou lanceur `py` sans Python installé). Si aucun ne répond, dans le dossier racine d'un projet, l'agent lit « VEILLE INBOX EN PANNE : Python introuvable » et toute écriture ou commande est refusée avec ce motif, au lieu d'un échec muet `[vérifié en CI sous Windows, non essayé dans une session Codex]`.
- Hors d'un projet AgoraMesh-MD (pas de `100-equipe/010-INBOX.md` dans le dossier de la session ni au-dessus), il ne fait rien et ne dit rien.
- Il reconnaît l'hôte tout seul : Codex fournit `PLUGIN_ROOT`, Claude Code seulement `CLAUDE_PLUGIN_ROOT`. L'agent est lu dans `agents-ide.json` sous la clé `codex` ou `claude`, comme avec l'installation manuelle, et chaque hôte garde son pointeur de lecture.
- Il ne contient **pas** les skills par rôle. Elles restent dans le projet (`.agents/skills/`), car les renvois de `.claude/skills/` pointent vers elles et un doublon (`agoramesh:dispatch` à côté de `dispatch`) apparaîtrait dans les deux hôtes.
- Il ne change rien à la lecture de `AGENTS.md` par Codex (voir « Limites »).

## Installer dans Codex

En ligne de commande :

```sh
codex plugin marketplace add reseauscope/AgoraMesh-MD --ref main --sparse .agents/plugins --sparse plugins
codex plugin add agoramesh@agoramesh-md
```

Dans l'application : **Add plugin marketplace**, source `reseauscope/AgoraMesh-MD`, référence `main`, chemins `.agents/plugins` et `plugins`, puis installer **AgoraMesh-MD**.

Ensuite, dans une **nouvelle** session Codex ouverte dans le projet : approuver les cinq hooks du plugin avec `/hooks` (ligne de commande) ou « Review hooks » (application). Sans cette approbation, Codex ne les exécute pas.

Mise à jour : `codex plugin marketplace upgrade agoramesh-md` rafraîchit le catalogue ; relancer ensuite `codex plugin add agoramesh@agoramesh-md` pour réinstaller le plugin `[supposé]`, puis approuver à nouveau les hooks (voir ci-dessous).

## Installer dans Claude Code

Dans une session Claude Code :

```text
/plugin marketplace add reseauscope/AgoraMesh-MD
/plugin install agoramesh@agoramesh-md
```

Ou en ligne de commande : `claude plugin marketplace add reseauscope/AgoraMesh-MD --sparse .claude-plugin plugins` (ne télécharge que le catalogue et le plugin, environ 0,5 Mo au lieu de 1,7 Mo, sans le modèle `[vérifié]`), puis `claude plugin install agoramesh@agoramesh-md`. Depuis Claude Code 2.1.275, une seule commande suffit : `/plugin install agoramesh --marketplace reseauscope/AgoraMesh-MD`.

Claude Code ne demande pas d'approbation propre aux hooks d'un plugin : l'installation vaut accord `[supposé]`, constaté seulement en mode non interactif (`claude -p`). Ouvrir ensuite une **nouvelle** session.

## Vérifier, en trois essais

Après l'installation, dans l'un ou l'autre hôte :

1. **Ouvrir une session dans le projet.** Le rapport « # Veille INBOX » arrive dans le contexte au démarrage ; à la question « quel titre a le texte ajouté au démarrage ? », l'agent répond « Veille INBOX ».
2. **Demander à l'agent de lire `100-equipe/010-INBOX.md`.** Si le rapport a changé depuis le démarrage, il est injecté de nouveau ; sinon, rien (le même rapport n'est jamais répété).
3. **Ouvrir une session dans un autre dossier**, hors d'un projet AgoraMesh-MD. Rien n'apparaît.

Dans le projet, `100-equipe/outil-veille-inbox/` reçoit le pointeur de l'agent (`.inbox-lastread-…`) ; le dossier du plugin, lui, ne change pas.

## Plugin ou hooks du projet : choisir l'un des deux, dans chaque hôte

- **Codex** : avec le plugin, ne pas copier `.codex/` dans le projet, ou y supprimer `.codex/hooks.json`. Sinon, dans un projet approuvé, la veille se déclenche deux fois au démarrage.
- **Claude Code** : avec le plugin, retirer la clé `hooks` de `.claude/settings.json` du projet. Sinon, la veille passe deux fois à chaque événement. Garder `.claude/skills/`.

Le reste du modèle (`AGENTS.md`, `.agents/`, `.claude/skills/`, `100-equipe/`) se copie comme d'habitude : le plugin lit les données du projet, il ne les remplace pas.

## Approbation et sécurité

- **Les hooks d'un plugin tournent partout.** Dans les deux hôtes, les hooks du projet ne se chargent que si le dossier est approuvé. Ceux d'un plugin installé se chargent dans tous les dossiers, approuvés ou non (constaté avec Codex 0.172.0 ; `[supposé]` pour Claude Code). C'est pourquoi le plugin se tait hors d'un projet AgoraMesh-MD et n'exécute que son propre code.
- **Le plugin n'exécute que ses propres copies** de `veille_inbox.py` et `veille_hook.py` (dossier `scripts/`), chargées par leur chemin, avec `python -I` (le dossier courant et les variables `PYTHON*` sont ignorés). Les scripts du projet ne sont jamais lancés : un dépôt cloné ne peut pas faire exécuter son propre code par le plugin.
- **Le projet ne fournit que des données** : `010-INBOX.md`, `005-A-TRANCHER-CHEF-DE-PROJET.md`, `agents-ide.json`, `VERSION`. Les pointeurs de lecture et les rapports s'écrivent, comme avec l'installation manuelle, dans `100-equipe/outil-veille-inbox/` du projet, jamais dans le plugin.
- **Codex lie l'approbation à l'empreinte du plugin entier.** Il calcule une empreinte SHA-256 de tous les fichiers du plugin installé ; toute mise à jour, même d'un texte ou du manifeste Claude, rend les hooks « modifiés » et demande une nouvelle approbation. C'est voulu : on approuve le code qui s'exécutera. Comme la veille n'écrit rien dans le plugin, cette empreinte ne bouge pas à l'usage.

## Version

Le plugin a **sa propre version** (0.4.21 depuis le 2026-11-28), distincte de celle du modèle (`AgoraMesh-MD/VERSION`). Les deux manifestes et le catalogue Claude portent la même ; un test l'impose.

Elle change à **chaque** modification du dossier `plugins/agoramesh/`, même d'un texte. Claude Code range le plugin installé sous sa version (`~/.claude/plugins/cache/agoramesh-md/agoramesh/<version>/`) : tant qu'elle ne change pas, `claude plugin update` répond « already at the latest version » et garde l'ancien code, même si `main` a avancé `[vérifié]` (Claude Code 2.1.332, mise à jour simulée). Codex, lui, redemande l'approbation des hooks dès que le contenu change.

`outils/plugin-version.json` associe la dernière version à l'empreinte SHA-256 du dossier. `outils/tests_plugin.py` échoue si l'empreinte change sans la version.

Le rapport affiche la version du **projet** (`- Modèle : AgoraMesh-MD …`). La veille lit l'ancien et le nouveau format d'entrée ; pour un projet instancié avec une version incompatible (0.1.x), garder l'installation manuelle.

## Ce qui a été vérifié

- `[vérifié]` le 2026-11-25, Codex 0.172.0 sous Linux : installation depuis GitHub avec les deux commandes ci-dessus ; Codex liste les hooks du plugin une seule fois (trois à cette date, cinq depuis), « non approuvés », sans avertissement ni erreur, même quand le dépôt contient aussi les fichiers `.claude-plugin/`. L'exécution dans une vraie session Codex après approbation n'a pas été essayée.
- `[vérifié]` le 2026-11-25, Claude Code 2.1.332 sous Linux : `claude plugin validate --strict` réussit sur le catalogue et sur le plugin (rejoué par GitHub Actions) ; installation depuis un catalogue local ; dans une vraie session ouverte dans un projet sans `.claude/` ni `.codex/`, le hook de démarrage du plugin injecte le rapport « Veille INBOX » et le pointeur `ide-claude` s'écrit dans le projet.
- Non essayé : l'extension IDE de Codex (même réserve que `LISEZ-MOI.md` pour `.codex/hooks.json`) ; Windows en local (la CI rejoue les tests sous Windows).

## Limites

- **Taille d'`AGENTS.md`** : Codex n'en lit que 32 Kio par défaut (`project_doc_max_bytes` de `~/.codex/config.toml`). Le modèle garde `AGENTS.md` sous 30 000 octets, avec les interdictions absolues en tête ; `outils/tests_agents_md.py` le vérifie en CI. Le plugin n'y est pour rien : si un projet fait grossir son `AGENTS.md` au-delà, c'est la fin du fichier qui manque à Codex.
- **Le plugin n'apporte pas les règles de permission** de `.claude/settings.json` (`permissions.ask` du régime D) : elles ne viennent qu'avec le dossier du modèle.

## Pour les mainteneurs

- Source unique des scripts : `AgoraMesh-MD/100-equipe/outil-veille-inbox/`. Après toute modification, lancer `python outils/synchroniser_plugin.py`, puis `python -B outils/tests_plugin.py` (rejoué aussi par GitHub Actions).
- Modifier `scripts/lancer_veille.py`, `hooks/hooks.json` ou les copies, c'est modifier les scripts de veille : revue de l'auditeur (`AGENTS.md` § 5) et `tests_veille.py` rejoué.
- Toute modification de `plugins/agoramesh/` augmente la `version` (par exemple 0.3.2 → 0.3.3) dans les deux manifestes et dans `.claude-plugin/marketplace.json`, puis `python outils/synchroniser_plugin.py --enregistrer-version` met à jour `outils/plugin-version.json`. Il refuse une version égale ou inférieure à la précédente.
- **Les noms ne changent plus** : `agoramesh` (plugin) et `agoramesh-md` (catalogue) sont les identifiants sous lesquels le plugin est installé ; un test les fige. Si un renommage devenait inévitable, Claude Code accepte une table `renames` (ancien nom → nouveau) dans le catalogue, qui migre les installations existantes.

### Grille de revue d'une PR qui touche le plugin

Pour toute PR qui modifie `plugins/`, `.claude-plugin/` ou `.agents/plugins/`, en plus de `AgoraMesh-MD/REVIEW.md`. Tirée de la grille qu'Anthropic applique aux plugins de son catalogue (`anthropics/claude-plugins-official`, `.github/policy/prompt.md`), rejouée à la main : aucun modèle ni service payant.

1. **Chaque hook est listé** avec son événement, son filtre et le script qu'il lance ; le script a été lu.
2. **Hors d'un projet AgoraMesh-MD, rien** : le hook décide sur le seul champ `cwd` (et les dossiers parents), n'écrit rien et ne dit rien.
3. **Aucun appel réseau, aucune installation de logiciel** (`pip`, `npm`, `curl`…), dans les hooks comme dans tout fichier livré. `network.hosts` reste vide.
4. **Les descriptions disent tout ce que font les hooks** : un utilisateur qui ne lit que la description d'installation ne doit rien découvrir de plus (refus d'écriture compris). Un test vérifie les mots clés, pas le sens : le relire.
5. **La version a changé** si le dossier du plugin a changé, et `outils/plugin-version.json` a été mis à jour.
6. **Tout le dépôt est livré** : une installation sans `--sparse` clone le dépôt entier sur le disque de l'utilisateur. Un fichier ajouté hors de `plugins/` se relit avec la même exigence.
