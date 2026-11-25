# Log_Works : registre des évolutions et corrections

Une ligne par changement, en mots courts. **Ajout seul, en fin de tableau** ; on ne modifie ni ne supprime une ligne existante (une erreur se corrige par une nouvelle ligne). Tout agent qui change quelque chose ajoute sa ligne, avec l'heure lue sur l'horloge ; pour un fait passé non horodaté, un intervalle suivi de « (non relevée) ». Règle : `AGENTS.md` § 6.

**Types :** `CORR` correction · `ÉVOL` évolution · `OUTIL` construction, tests, paquet · `ORGA` organisation de l'équipe · `INCID` incident (écrasement, écriture hors projet, perte), même corrigé aussitôt.
**État :** `fait` · `en revue` · `commité <hash>` · `commité <hash> avec dérogation <décision>` (commit malgré un NO-GO, `AGENTS.md` § 4) · `annulé`.
**Trace :** d'abord le chantier et le lot, puis l'identifiant de l'entrée INBOX qui a demandé le changement, puis les pièces (handoff, revue, décision, commit), séparés par « · ». Exemple : `export-csv L1 · #261125-0930-fable · 040-Revues/20261125-revue-export-csv-par-Sol.md · commit 3f2a1c9`. Hors chantier : `hors lot` à la place du lot. Ainsi une recherche sur l'identifiant (`grep "#261125-0930-fable" Log_Works.md 100-equipe/*.md`) retrouve la demande, les changements, la revue et le commit, comme une trace et ses étapes.

| Date | Agent | Type | Zone | Changement | Trace | État |
|---|---|---|---|---|---|---|
| {{DATE_CREATION}} | {{ORCHESTRATEUR}} | ORGA | `AGENTS.md`, charte | Modèle AgoraMesh-MD 0.2.0 instancié | hors lot · décision 001 | fait |
