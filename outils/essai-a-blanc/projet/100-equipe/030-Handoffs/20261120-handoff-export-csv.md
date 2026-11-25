# Handoff : export CSV des commandes, lot L1 (fictif, essai à blanc)

- **Statut :** prêt
- **Exécutant :** Lune · **Auditeur :** Vega · **Orchestrateur :** Orion

## 5. Critères d'acceptation

| Critère | Commande | Résultat attendu |
|---|---|---|
| C1 | `python Dev/07-scripts/export_csv.py --exemple` | 3 lignes de commandes et un en-tête, code 0 |
| C2 | même commande sur un poste Windows | les accents des noms de clients sont intacts (« Hélène », « Gaëtan ») |
