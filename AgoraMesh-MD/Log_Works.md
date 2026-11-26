# Log_Works : registre des évolutions et corrections

Une ligne par changement, en mots courts. **Ajout seul, en fin de tableau** ; on ne modifie ni ne supprime une ligne existante (une erreur se corrige par une nouvelle ligne). Tout agent qui change quelque chose ajoute sa ligne, avec l'heure lue sur l'horloge ; pour un fait passé non horodaté, un intervalle suivi de « (non relevée) ». Règle : `AGENTS.md` § 6 ; cet en-tête, jusqu'au tableau, en fait partie (règle d'AGENTS.md § 6, rang 2 : `AGENTS.md` § 2). Un agent qui n'écrit pas de code y inscrit ses avis qui ont conduit à un changement. Le détail reste dans les handoffs, constats et revues.

**Types :** `CORR` correction · `ÉVOL` évolution · `OUTIL` construction, tests, paquet · `ORGA` organisation de l'équipe · `INCID` incident (écrasement, écriture hors projet, perte), même corrigé aussitôt · `ÉCART` écart au processus (passe de revue sautée, contrôle levé, règle écartée sur consigne du chat, en plus de l'entrée INBOX d'`AGENTS.md` § 2), avec dans Trace qui l'a permis et où.
**État :** `fait` · `en revue` · `commité <hash>` · `commité <hash> avec dérogation <décision>` (commit malgré un NO-GO, `AGENTS.md` § 4) · `annulé`.
**Trace :** d'abord le chantier et le lot, puis l'identifiant de l'entrée INBOX qui a demandé le changement, puis les pièces (handoff, revue, décision, commit), séparés par « · ». Exemple : `export-csv L1 · #261125-0930-fable · 040-Revues/20261125-revue-export-csv-par-Sol.md · commit 3f2a1c9`. Hors chantier : `hors lot` à la place du lot. Ainsi `python 100-equipe/outil-veille-inbox/veille_inbox.py --trace "#261125-0930-fable"` retrouve, dans l'ordre de chaque fichier, la demande et ses réponses (INBOX et archives), les changements, les journaux, la revue, les décisions et le commit, comme une trace et ses étapes ; avec `--session <fichier>`, il y ajoute les commandes d'une session d'IDE qui citent l'identifiant.

| Date | Agent | Type | Zone | Changement | Trace | État |
|---|---|---|---|---|---|---|
| {{DATE_CREATION}} | {{ORCHESTRATEUR}} | ORGA | `AGENTS.md`, charte | Modèle AgoraMesh-MD 0.2.0 instancié | hors lot · décision 001 | fait |
