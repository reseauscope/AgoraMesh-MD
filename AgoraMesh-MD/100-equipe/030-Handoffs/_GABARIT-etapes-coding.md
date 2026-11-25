# Suivi d'étapes d'un chantier de code

> Gabarit. L'orchestrateur colle cette liste dans l'entrée INBOX qui ouvre le chantier, pour mémoire. **Personne ne modifie cette entrée** (INBOX en ajout seul) : chaque étape faite donne une nouvelle entrée, signée par l'agent qui l'a exécutée, avec les champs `répond à` et `statut`.

```
Chantier <nom court> · Exécutant : <Agent> · Auditeur : <Agent différent>
 1. Handoff rédigé                                         orchestrateur
 2. Sauvegarde faite (archive datée ou commit)             orchestrateur
 3. Journal de chantier ouvert, puis tenu à jour           exécutant
    Exécution : dry-run passé (si script de masse)
 4. Exécution : appliquée (fichiers listés, décompte)      exécutant
 5. Tests exécutés (unitaires, intégration, cible)         exécutant
 6. Revue croisée, verdict                                 auditeur
 7. Corrections appliquées                                 exécutant
 8. Contre-vérification, levée des réserves                auditeur (le même)
 9. Relecture finale du consultant (si son domaine)        consultant, sans code
10. Feu vert                                               chef de projet
11. Commit                                                 orchestrateur
12. Livraison de la version de test (si décidée)           orchestrateur, sur accord du chef de projet
```

## Règles d'usage
- **Journal de chantier.** L'exécutant ouvre son journal (`_GABARIT-journal-de-chantier.md`) dès l'étape 3 et le tient à jour pendant tout le lot : avancement, surprises, décisions, puis bilan à la demande de revue (étape 5) et après les corrections (étape 7). Chaque entrée INBOX d'étape renvoie au journal au lieu d'en recopier le détail.
- **Revue croisée.** L'exécutant ne relit jamais son propre lot : le code du développeur, ou d'un agent ponctuel sur dispatch, est relu par l'auditeur. L'exécutant demande la revue directement à l'auditeur (`PRÊT POUR LA REVUE`, orchestrateur en copie) ; l'auditeur adresse ses demandes de correction à l'exécutant, et son GO à l'orchestrateur.
- **Verdicts.** GO, GO après corrections, NO-GO ou arbitrage requis. Après « GO après corrections » ou NO-GO, l'étape 8 est obligatoire avant le feu vert.
- **Sous-traitance.** L'orchestrateur peut confier du code à un agent ponctuel. Le dispatch est tracé dans l'INBOX avant l'exécution (agent, périmètre, fichiers), avec le développeur en copie dès que `Dev/` est touché. Le code resté dans `030-Chantiers/<agent>/` est intégré dans `Dev/` par le développeur, puis relu.
- **Commit.** Réservé à l'orchestrateur, après le verdict GO de l'auditeur et le feu vert du chef de projet.
- **Avis du consultant.** Sa relecture finale porte sur la version corrigée, après la levée des réserves ; un avis plus tôt reste possible, sans remplacer cette relecture. Il conseille, il n'écrit pas de code *(règle à conserver ou retirer dans `AGENTS.md`)*.
