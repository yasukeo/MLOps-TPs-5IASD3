| Critere              | Manuel (TP 3)     | H2O AutoML          | FLAML              |
|----------------------|-------------------|---------------------|--------------------|
| F1 sur le jeu test   | 0.8669            | 0.8613              | 0.8359             |
| Modele retenu        | foret 300 arbres  | Stacked Ensemble    | LightGBM           |
| Latence mediane      | 31 ms             | 57 a 59 ms          | 4.7 a 7.8 ms       |
| Latence p95          | 33 a 35 ms        | 69 ms               | 7 ms (pics a 32)   |
| Taille du modele     | 7.8 Mo            | 5.2 Mo              | 57 Ko (pkl 43 Ko)  |
| Dependances en prod  | Python            | Python + Java       | Python             |
|                      |                   | + serveur H2O       |                    |
| Explicabilite        | moyenne : 300     | faible : meta-      | bonne : un seul    |
|                      | arbres, mais      | modele sur 10       | modele de          |
|                      | importances       | modeles de base     | gradient boosting, |
|                      | lisibles          |                     | importances        |
| Reprise apres panne  | autonome          | perd le modele si   | autonome           |
|                      |                   | H2O redemarre       |                    |

Mesures : client `src/client.py` (50 appels, une transaction a 8 500 MAD), meme poste,
services `mlflow models serve --env-manager local`. La latence du TP 3 a ete mesuree en
servant `models/model.pkl` du TP 3 sur le port 8102 (copie MLflow dans `models/manuel_tp3`).
Tailles : dossier du modele dans `mlartifacts/` (H2O, FLAML) et fichier `model.pkl` (TP 3).

## Observations de l'etape 3 (H2O Flow)

- Projet `AutoML_1_20261030_105757` : 12 modeles (10 de base + 2 ensembles), validation
  croisee a 5 plis, graine 42. Deux lancements donnent exactement les memes AUC : la
  recherche est reproductible.
- Sous Windows, H2O ne propose pas XGBoost : le classement contient des GBM a la place.
  Le meilleur modele simple est `GBM_1` (AUC 0.9856).
- `GBM_1`, importance des variables : montant, freq_24h, anciennete, nuit.
- `GBM_1`, AUC en apprentissage 0.9965 contre 0.9856 en validation croisee : les metriques
  d'apprentissage sont optimistes car le modele a deja vu ces lignes ; seule la validation
  croisee (ou le jeu de test) mesure la generalisation.

## Conclusion

Le reglage manuel du TP 3 garde le meilleur F1, mais l'ecart avec H2O (0.006) n'est pas
significatif. Pour autoriser un paiement en temps reel, FLAML est le meilleur compromis :
environ 10 fois plus rapide que H2O, 100 fois plus petit, sans serveur Java a maintenir et
explicable, pour 0.03 de F1 en moins. H2O ajoute une dependance qui fait tomber le service
quand la plateforme redemarre (etape 7).
