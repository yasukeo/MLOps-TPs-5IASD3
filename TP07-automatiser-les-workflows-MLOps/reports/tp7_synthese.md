# TP 7 — Synthèse : Prefect, Node-RED et chaîne d'intégration continue

| Critère | Prefect (orchestrateur) | Node-RED (low-code) | Chaîne CI (GitHub Actions, GitLab CI) |
|---|---|---|---|
| Ce qui déclenche l'exécution | une planification (cron `0 6 * * 1`, chaque lundi à 6 h), un lancement manuel (interface, CLI) ou un appel à son API | un événement : un bouton (inject), une minuterie (toutes les 10 s), une erreur (catch), une requête HTTP entrante | un événement Git : push, merge request, tag, ou une planification |
| Qui peut le modifier | un développeur, en Python (`flow_mlops.py`), puis redéploiement | toute personne ayant accès à l'éditeur web, à la souris, sans code | un développeur, en YAML dans le dépôt, avec revue de code |
| En cas d'échec | tâche et flux en état `Failed`, réessais automatiques (2 sur le pipeline), journaux par tâche, exécution en rouge dans l'interface | le nœud `catch` récupère l'erreur ; on choisit la suite (journal horodaté `reports/alertes.log`, message dans Debug) ; sans `catch`, l'erreur est seulement affichée | le job échoue, le commit est marqué en rouge, la fusion est bloquée, l'auteur est notifié |
| Comment on le versionne | le fichier `flow_mlops.py` dans Git, comme tout le code | export JSON (`nodered/flows.json`) commité à la main dans Git : rien n'est versionné tant qu'on n'exporte pas | le fichier de pipeline (`.github/workflows/*.yml`) est déjà dans le dépôt |
| Tâche adaptée | traitements récurrents écrits en Python : réentraînement, pipeline DVC, contrôle qualité avec arrêt automatique | brancher ces traitements sur des événements sans code : bouton métier, surveillance d'un service, alertes | valider le CODE à chaque modification : tests, qualité, construction, déploiement |

## Mesures obtenues

- **Prefect 3.9.0** : le flux `reentrainement-fraude` en 4 tâches passe en `Completed` avec
  F1 = 0.8636 ≥ 0.82. Avec `max_depth: 2`, la tâche `valider` échoue
  (`F1 0.2013 < seuil 0.82 : modele refuse`) et le flux passe en `Failed`, sans
  promotion. Au retour à 12, DVC reprend le modèle dans son cache (`Stage 'entrainer' is
  cached`).
- **Planification** : déploiement `reentrainement-fraude/hebdomadaire` (cron `0 6 * * 1`)
  sur la file `pool-tp`, exécuté par un worker de type process.
- **Node-RED 5.0.9, flux 1** : un clic crée une exécution du déploiement par l'API Prefect,
  et le worker l'exécute jusqu'à `Completed`.
- **Node-RED, flux 2** : toutes les 10 s, « Transaction suspecte : 8500 MAD la nuit ». Service
  arrêté : une ligne par appel dans `reports/alertes.log`
  (`ALERTE service du modele indisponible : RequestError: connect ECONNREFUSED 127.0.0.1:8101`).
  Après la relance, les alertes cessent.

## Conclusion

Prefect exécute et surveille des TRAITEMENTS récurrents écrits en Python. Node-RED branche
ces traitements sur des événements (un bouton, une minuterie, une erreur) sans code. Une
chaîne CI valide le CODE à chaque modification. Les trois sont complémentaires : la CI garantit
que `flow_mlops.py` est correct avant d'être déployé, Prefect l'exécute à l'heure prévue et
arrête la chaîne si la qualité baisse, et Node-RED donne un bouton aux équipes métier et
surveille le modèle en service.
