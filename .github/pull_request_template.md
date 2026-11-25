## Résumé

Ce que la PR change, en une ou deux phrases.

## Approbation

Ligne d'`AgoraMesh-MD/APPROBATIONS.md` qui s'applique (la plus exigeante s'il y en a plusieurs) : A…

## Avant la revue

Version courte : la règle complète est dans `AgoraMesh-MD/AGENTS.md`, `REVIEW.md` et `APPROBATIONS.md`. Un point qui n'est pas un oui franc : s'arrêter et demander (« dans le doute, c'est non »).

- [ ] Critères d'acceptation écrits avant l'exécution, chacun rejoué, avec son résultat
- [ ] Un test ajouté pour un défaut échoue sans la correction (sonde de régression)
- [ ] Aucun test retiré, commenté ni affaibli ; sinon une ligne « Tests retirés : <motif> » dans un commit (la CI en contrôle la part mécanique : `python -B outils/garde_juge.py --base origin/main`)
- [ ] Aucun service payant utilisé (abonnement, API, jetons facturés, service de revue ou de CI payant), ou décision A1 jointe
- [ ] `python 100-equipe/outil-veille-inbox/veille_inbox.py --controle-secrets` en code 0 (depuis `AgoraMesh-MD/`)
- [ ] `AGENTS.md` sous 30 000 octets, interdictions absolues en tête (`python -B outils/tests_agents_md.py`)
- [ ] Scripts de veille modifiés : copies du plugin resynchronisées (`python outils/synchroniser_plugin.py`)
- [ ] Revue croisée par une autre session que l'exécutant, verdict et constats joints
