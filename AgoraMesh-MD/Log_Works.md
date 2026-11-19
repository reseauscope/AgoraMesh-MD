# Log_Works : registre des évolutions et corrections

Une ligne par changement, en mots courts. **Ajout seul, en fin de tableau** ; on ne modifie ni ne supprime une ligne existante (une erreur se corrige par une nouvelle ligne). Tout agent qui change quelque chose ajoute sa ligne, avec l'heure lue sur l'horloge ; pour un fait passé non horodaté, un intervalle suivi de « (non relevée) ». Règle : `AGENTS.md` § 6.

**Types :** `CORR` correction · `ÉVOL` évolution · `OUTIL` construction, tests, paquet · `ORGA` organisation de l'équipe · `INCID` incident (écrasement, écriture hors projet, perte), même corrigé aussitôt.
**État :** `fait` · `en revue` · `commité <hash>` · `annulé`.

| Date | Agent | Type | Zone | Changement | Trace | État |
|---|---|---|---|---|---|---|
| {{DATE_CREATION}} | {{ORCHESTRATEUR}} | ORGA | `AGENTS.md`, charte | Modèle AgoraMesh-MD 0.2.0 instancié | décision 001 | fait |
