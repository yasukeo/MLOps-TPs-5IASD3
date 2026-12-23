# Compte-Rendu : TP 2 — Mettre en œuvre un pipeline MLOps simple

**Module :** Déploiement d'Applications Intelligentes · MLOps  
**Auteur :** Yasser Etebbai  
**Date :** 9 octobre 2026  

---

## 1. Schéma d'architecture du pipeline

```mermaid
flowchart TD
    subgraph DataIngestion ["0. Ingestion & Validation"]
        RawData[("data/transactions.csv")] --> Valider["src/valider.py<br/>(Défi 3 : Validation du contrat de données)"]
    end

    subgraph Pipeline ["Pipeline Orchestré (MLflow Parent Run)"]
        Valider --> Preparer["src/preparer.py<br/>(Découpage train / test)"]
        Preparer --> TrainData[("data/prepare/train.csv")]
        Preparer --> TestData[("data/prepare/test.csv")]
        
        TrainData --> Entrainer["src/entrainer.py<br/>(Entraînement RandomForest)"]
        Entrainer --> ModelArtifact[("models/model.pkl")]
        
        ModelArtifact --> Evaluer["src/evaluer.py<br/>(Calcul métriques & confusion)"]
        TestData --> Evaluer
        Evaluer --> MetricsReport[("reports/metrics.json<br/>reports/confusion.png")]

        ModelArtifact --> Mesurer["src/mesurer.py<br/>(Défi 1 : Taille & Latence)"]
        TestData --> Mesurer
        Mesurer --> MesuresReport[("reports/mesures.json")]
    end

    subgraph ValidationGate ["Garde-fou & Registre"]
        MetricsReport --> CheckRule{"F1 >= seuil_f1 (0.82) ?"}
        CheckRule -- "Oui" --> RegisterModel["Enregistrement MLflow Model Registry<br/>(fraude-tp2 v1 / v2)"]
        CheckRule -- "Non" --> RejectModel["Marquage statut=refuse<br/>Arrêt pipeline (exit 1)"]
    end

    subgraph Config ["Configuration Externalisée"]
        ParamsFile[("params.yaml")] -.-> Preparer
        ParamsFile -.-> Entrainer
        ParamsFile -.-> CheckRule
        ParamsFile -.-> Mesurer
    end
```

---

## 2. Réponses aux six questions du compte-rendu

### Question 1 : Pourquoi l'étape d'entraînement ne doit-elle jamais refaire elle-même le découpage train / test ?
1. **Garantie d'étanchéité et absence de fuite (*data leakage*) :**  
   L'étape d'évaluation (`evaluer.py`) doit impérativement évaluer le modèle sur des données qu'il n'a jamais rencontrées pendant la phase d'apprentissage. Si l'entraînement effectuait son propre découpage, il n'y aurait aucune garantie formelle que le jeu de test évalué ultérieurement n'a pas chevauché le jeu d'entraînement.
2. **Découplage et performance :**  
   Matérialiser `train.csv` et `test.csv` permet de figer les partitions. On peut ainsi itérer sur plusieurs hyperparamètres ou architectures d'entraînement sans recalculer inutilement le découpage.

### Question 2 : Quel intérêt y a-t-il à structurer les exécutions en parent et enfants plutôt qu'en une seule ?
1. **Traçabilité granulaire par étape :**  
   Chaque exécution enfant (`preparer`, `entrainer`, `evaluer`) trace ses propres paramètres, sa durée d'exécution exacte et ses erreurs éventuelles. Cela permet d'identifier immédiatement quelle phase du pipeline échoue ou constitue un goulot d'étranglement.
2. **Consolidation au niveau parent :**  
   L'exécution parente unifie la vision globale du cycle : elle agrège les paramètres clés, les métriques finales de validation, les artefacts globaux (matrice de confusion) et le statut de déploiement final (`statut=refuse` ou enregistrement au registre).

### Question 3 : Le seuil de validation est fixé à 0,82. Comment le choisiriez-vous dans un vrai projet ?
1. **Comparaison par rapport au modèle en production (*baseline*) :**  
   Le modèle candidat doit systématiquement surpasser le modèle actuellement déployé d'une marge significative ($F_1 \ge F_{1, \text{prod}} + \epsilon$) pour éviter toute régression de performance.
2. **Critère d'impact métier et coût financier :**  
   Le seuil doit refléter la matrice de coûts réels (ex. coût d'une fraude manquée vs coût d'une fausse alerte, comme modélisé dans le Défi 2). On calibre le seuil pour minimiser la perte financière globale de l'organisation.
3. **Validation statistique croisée :**  
   Le seuil doit être validé sur plusieurs jeux temporels glissants (*out-of-time*) pour s'assurer que le score ne dépend pas d'un découpage aléatoire favorable.

### Question 4 : Que se passe-t-il si deux étudiants lancent le pipeline avec des `params.yaml` différents sans le versionner ?
1. **Rupture de la reproductibilité :**  
   Les étudiants produiront des modèles et des scores divergents à partir d'un code source Git en apparence rigoureusement identique.
2. **Perte de traçabilité et impossibilité d'audit :**  
   En l'absence de versionnement de `params.yaml`, il devient impossible de savoir quels hyperparamètres précis ont généré quel artefact dans le registre, compliquant le débogage et la gouvernance.

### Question 5 : Quelle étape du pipeline serait la plus coûteuse sur un vrai jeu de données, et que cela implique-t-il ?
1. **Étape la plus coûteuse :**  
   Sur des volumes industriels (milliards de transactions), l'étape de **préparation / feature engineering** (`preparer.py`) est généralement la plus longue et la plus gourmande en entrées/sorties et mémoire vive, suivie par l'entraînement.
2. **Implications MLOps :**  
   - Nécessité absolue de mettre en place une **politique de cache** (par exemple avec DVC) : ne recalculer la préparation que si les données sources ou les transformations changent.
   - Utilisation de moteurs de calcul distribué (Spark, Polars, DuckDB) et de machines accélérées (GPU).

### Question 6 : Avec `stratify=df['fraude']`, le F1 passe de 0,8636 à 0,7849. Le modèle est-il devenu moins bon ? Que mesure-t-on réellement ?
1. **Le modèle n'est pas devenu moins bon :**  
   L'algorithme et ses capacités d'apprentissage restent inchangés. La variation du score découle d'un changement dans la composition du jeu de test.
2. **Ce que l'on mesure réellement :**  
   Sans stratification, le tirage pseudo-aléatoire (`random_state=42`) a produit fortuitement un ensemble de test comprenant des cas de fraude plus facilement séparables.  
   Avec stratification, la proportion exacte de fraudes est rigoureusement respectée entre train et test, reflétant la vraie complexité de la distribution réelle. L'évaluation est plus réaliste et évite un optimisme trompeur.

---

## 3. Résultats des 4 Défis

### Défi 1 — Le meilleur modèle… sous contraintes
* **Objectif :** Poids $\le 2.0\text{ Mo}$, latence d'inférence réduite d'au moins un facteur 3 par rapport au modèle de base, score $F_1$ maximal.
* **Mesures de référence (modèle de base 300 arbres, profondeur 12) :**  
  `taille : 8.15 Mo | latence : 30.6 ms` $\rightarrow$ Contraintes fixées : `taille_max_mo: 2.0`, `latence_max_ms: 10.2 ms`.
* **Résultat du modèle optimisé (`n_estimators: 60`, `max_depth: 14`) :**  
  `binome-yasukeo : F1 0.8615 | 1.65 Mo | 6.2 ms | contraintes OK`
* **Analyse :**  
  1. La réduction du nombre d'estimateurs de 300 à 60 divise la taille sérialisée par près de 5 (1.65 Mo vs 8.15 Mo), respectant largement le plafond de 2 Mo.
  2. La latence médiane chute à 6.2 ms contre 30.6 ms (accélération d'un facteur 5, surpassant l'objectif de 3x).
  3. La baisse de performance est négligeable ($F_1 = 0.8615$ vs $0.8636$, soit $-0.24\%$), démontrant un excellent compromis pour un déploiement temps réel.

---

### Défi 2 — Le seuil qui coûte le moins cher
* **Script :** [`src/seuil_cout.py`](file:///c:/Users/yasukeo/Desktop/MLFlow/tp-mlops/src/seuil_cout.py)
* **Paramètres de coût :** Fraude manquée (FN) = 1 000 MAD, Fausse alerte (FP) = 50 MAD.
* **Sortie obtenue :**  
  - Seuil par défaut 0.50 : `(20800, 20, 16)` $\rightarrow$ 20 800 MAD (20 FN, 16 FP)
  - **Meilleur seuil 0.06 :** `(7600, 2, 112)` $\rightarrow$ 7 600 MAD (2 FN, 112 FP)
  - **Économie réalisée :** `13 200 MAD` (soit une réduction des coûts de **63.5%**)
* **Analyse opérationnelle :**  
  Le déséquilibre financier (un FN coûte 20 fois plus cher qu'un FP) incite à abaisser agressivement le seuil à 0.06 pour ne manquer que 2 fraudes. Cependant, le prix opérationnel de cette économie est une multiplication par 7 des fausses alertes (112 au lieu de 16), ce qui accroît fortement la charge de travail des analystes fraude et augmente le risque d'irritation pour les clients légitimes soumis à des contrôles de sécurité.

---

### Défi 3 — Le pipeline qui refuse les mauvaises données
* **Script :** [`src/valider.py`](file:///c:/Users/yasukeo/Desktop/MLFlow/tp-mlops/src/valider.py)
* **Sorties obtenues :**
  - Données saines (`data/transactions.csv`) :  
    `validation OK : 5000 lignes, taux de fraude 11.4%` (code retour 0)
  - Données corrompues (`data/transactions_corrompu.csv`) :  
    ```text
    VALIDATION ECHOUEE
     - valeurs manquantes : 25
     - montants <= 0 : 40 lignes
     - nuit doit valoir 0 ou 1
    ```
    (code retour 1)
* **Analyse :**  
  1. L'ajout d'une étape de validation systématique en amont du pipeline prévient le gaspillage de ressources de calcul sur des données non conformes.
  2. Elle évite la dégradation silencieuse du modèle causée par des anomalies structurelles ou des ruptures de contrat d'interface.
  3. En MLOps, la validation des données d'ingestion constitue la première ligne de défense de l'intégrité opérationnelle.

---

### Défi 4 — La reproductibilité croisée
* **Fichier produit :** [`requirements.txt`](file:///c:/Users/yasukeo/Desktop/MLFlow/tp-mlops/requirements.txt)
* **Commande de reproduction :** `mlflow run . --env-manager local --experiment-name tp2-pipeline`
* **Sortie :** Métriques strictement identiques ($F_1 = 0.8636$, précision $0.8769$, rappel $0.8507$).
* **Analyse des obstacles rencontrés lors de la reproduction et correctifs :**  
  1. *Résolution du binaire Python :* `mlflow run` exécute la commande `python` du PATH système. Si le PATH pointe sur une version système sans MLflow, une erreur `ModuleNotFoundError` survient. Solution : préfixer le PATH avec `.venv\Scripts`.
  2. *Encodage Windows CP1252 :* L'affichage des caractères Unicode de suivi MLflow (`🏃`, `🧪`) provoque une exception `UnicodeEncodeError`. Solution : forcer `PYTHONUTF8=1` et `PYTHONIOENCODING=utf-8`.
  3. *Sécurité de désérialisation skops :* Depuis MLflow 3.16, l'enregistrement scikit-learn requiert de déclarer `skops_trusted_types` pour les nœuds d'arbres.

