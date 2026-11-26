# Sécurité

## Signaler une faille

Signalez toute faille **en privé**, par les GitHub Security Advisories du dépôt :

**Security → Report a vulnerability** (ou **Security advisories → New draft security advisory**)
depuis <https://github.com/reseauscope/AgoraMesh-MD/security/advisories>.

N'ouvrez **pas** une issue publique pour une faille : elle doit rester privée jusqu'à correction.
Ce dépôt ne publie aucune adresse de contact : tout le signallement passe par ce formulaire GitHub.

Merci d'y joindre, si vous les avez :

- le fichier et la ligne concernés ;
- les étapes pour reproduire, avec l'hôte (Codex, Claude Code) et le système ;
- l'impact attendu (exécution de code, fuite de donnée, écriture hors périmètre) ;
- toute correction suggérée.

## Périmètre

Sont concernés les composants qui **exécutent du code** :

- les scripts de la veille : `AgoraMesh-MD/100-equipe/outil-veille-inbox/` (`veille_inbox.py`, `veille_hook.py`, `veille.sh`, `extraire_session.py`) et leurs pointeurs/rapports ;
- les hooks du modèle : `AgoraMesh-MD/.claude/settings.json`, `AgoraMesh-MD/.codex/hooks.json` ;
- le plugin : `plugins/agoramesh/` (manifestes, `hooks/hooks.json`, `scripts/`) et les catalogues `.claude-plugin/`, `.agents/plugins/` ;
- les outils de contrôle : `outils/` (dont la passe hors réseau et la sonde de mutations).

Sont hors périmètre :

- les fichiers Markdown du modèle (`AGENTS.md`, charte, gabarits, consignes) : texte exécuté par personne ;
- `REVUES/` et les deux pages HTML ;
- les failles des outils tiers (Codex, Claude Code, GitHub Actions) : signalez-les à leur éditeur ;
- une amélioration de fonction ou une idée de règle : c'est une issue, pas une faille.

## Ce que vous pouvez attendre

- une lecture du signalement avant toute publication, et la coordination d'une correction avant divulgation ;
- la mention de votre pseudonyme GitHub si vous le souhaitez ;
- aucun service payant, aucun jeton facturé, du signalement à la correction.

Les règles de travail qui encadrent le code de ce dépôt sont dans `AgoraMesh-MD/AGENTS.md`,
notamment le § 12 (interdictions absolues) et le § 6 (régimes d'action, « dans le doute, c'est non »).
