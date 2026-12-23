# Compte-Rendu : TP 3 — Enregistrer modèles et artefacts dans MLflow

**Module :** Déploiement d'Applications Intelligentes · MLOps  
**Auteur :** Yasser Etebbai  
**Date :** 9 octobre 2026  

---

## 1. Synthèse des réalisations

* **Traçabilité complète ([`src/train_complet.py`](file:///c:/Users/yasukeo/Desktop/MLFlow/tp-mlops/src/train_complet.py)) :**  
  Entraînement de trois modèles (`200 8`, `300 12`, `500 16`) avec autologging et journalisation explicite :
  - **Paramètres :** `n_estimators`, `max_depth`
  - **Métriques :** $F_1$, précision, rappel, ROC-AUC
  - **Tags de traçabilité :** `auteur: Yasser Etebbai`, `commit: a6b1275`, `jeu_de_donnees: transactions v1`
  - **Artefacts :** matrice de confusion (`reports/confusion.png`), importance des variables (`reports/importances.json`) et modèle packagé (`model`).
* **Packaging & Signature :**  
  Modèle packagé avec signature stricte des entrées (`montant: double`, `anciennete: long`, `freq_24h: long`, `nuit: long`), environnement de dépendances reproductible et exemple d'inférence (`input_example`).
* **Gestion du registre & cycle de vie par alias :**  
  - Enregistrement des 3 versions dans le registre `fraude` (v1: $F_1=0.8669$, v2: $F_1=0.8636$, v3: $F_1=0.8549$).
  - Attribution des alias mobiles : `@production` sur la version 1, `@staging` sur la version 2.
  - Ajout de la note de version : `validee par le metier le 12/03`.
* **Démonstration du retour arrière instantané :**  
  Transition dynamique de `@production` de v1 vers v2, puis rollback immédiat vers v1, sans aucune modification du code client d'inférence.
* **Service d'inférence HTTP ([`traces_appels_http.txt`](file:///c:/Users/yasukeo/Desktop/MLFlow/tp-mlops/traces_appels_http.txt)) :**  
  - Déploiement du serveur sur le port 8000 via `mlflow models serve -m 'models:/fraude@production' -p 8000 --env-manager local`.
  - Requête nominale validée : `{"predictions": [1]}`.
  - Requête invalide (colonnes manquantes) rejetée en amont par la signature avec message explicite (`Error: Model is missing inputs ['freq_24h', 'nuit']`).

---

## 2. Réponses aux cinq questions du compte-rendu

### Question 1 : Citez trois éléments contenus dans le dossier model en plus du fichier sérialisé, et leur utilité.
1. **`MLmodel` :**  
   Fichier descripteur YAML central. Il spécifie les différentes *flavors* (ex. `python_function`, `sklearn`), la signature formelle des entrées/sorties (noms des variables et types attendus), l'UUID du modèle et les métadonnées de chargement. Il permet à n'importe quel environnement d'inférence générique de charger et exécuter le modèle de manière agnostique.
2. **`requirements.txt` (et `python_env.yaml` / `conda.yaml`) :**  
   Fichiers d'environnement figeant l'ensemble des bibliothèques nécessaires avec leurs versions exactes (`scikit-learn==1.9.1`, `numpy==2.5.3`, etc.). Ils permettent de recréer un environnement d'exécution strictement identique lors du déploiement en conteneur ou sur un cluster distant.
3. **`input_example.json` (et `serving_input_example.json`) :**  
   Échantillon concret de données d'entrée sérialisé au format JSON. Il documente le format attendu pour tester le point d'accès d'inférence et alimente automatiquement les interfaces d'API interactives (Swagger/OpenAPI).

### Question 2 : Quelle est la différence entre une version et un alias ? Pourquoi le service d'inférence utilise-t-il un alias ?
* **Différence :**  
  - Une **version** (`v1`, `v2`, `v3`) est un identifiant numérique séquentiel, **immuable et permanent**. Elle désigne un artefact d'entraînement figé.  
  - Un **alias** (`@production`, `@staging`) est une étiquette textuelle **dynamique et mobile**, qui peut pointer à tout moment vers n'importe quelle version du modèle.
* **Pourquoi le service d'inférence utilise un alias :**  
  Pour garantir un **découplage total** entre l'application cliente et le registre de modèles. Le service interroge invariablement `models:/fraude@production`. Déployer une nouvelle version ou effectuer un retour arrière d'urgence en cas de bug consiste simplement à déplacer l'alias dans MLflow. Aucune ligne de code n'est modifiée, aucun conteneur n'est reconstruit et le déploiement s'effectue sans interruption de service (*zero-downtime*).

### Question 3 : Vous devez expliquer une décision prise il y a six mois. Quelles informations journalisées mobilisez-vous ?
1. **Les métriques de performance :** Les scores globaux ($F_1$, précision, rappel, ROC-AUC) validant la justification technique et économique du modèle face aux alternatives.
2. **Les artefacts d'explicabilité :** La matrice de confusion (`reports/confusion.png`) et le classement de l'importance des variables (`reports/importances.json`), démontrant sur quelles caractéristiques métiers le modèle a fondé ses prédictions.
3. **Le contexte d'entraînement :** Les hyperparamètres retenus (`n_estimators`, `max_depth`) et la version exacte des données sources (`transactions v1`).
4. **La traçabilité et gouvernance :** L'auteur (`auteur`), le commit Git exact du code (`commit`), la date d'enregistrement et la validation métier consignée dans la description (`validee par le metier le 12/03`).

### Question 4 : Pourquoi journaliser le commit Git et la version du jeu de données comme tags de l'exécution ?
* **Reproductibilité du code :** Le hash du commit Git permet de retrouver l'état exact du code source (pipeline, transformations, logique métier) ayant engendré le modèle. Sans lui, toute évolution du code rend impossible la reproduction fidèle de l'expérience.
* **Reproductibilité des données :** Un modèle dépend autant de ses données que de son algorithme. Si le jeu de données évolue (nouvelles transactions, corrections), relancer le même code produirait un modèle différent. Associer la version des données (tag ou hash DVC) garantit le lien indissociable entre code et données.
* **Auditabilité et conformité réglementaire :** Les régulateurs (banque, RGPD, AI Act) imposent de pouvoir reconstituer intégralement l'origine et la chaîne d'apprentissage de tout modèle décisionnel en production.

### Question 5 : Quel est l'intérêt de la signature du modèle pour l'équipe qui développera l'API au TP 10 ?
1. **Contrat d'interface strict :** La signature documente sans ambiguïté les caractéristiques attendues en entrée (`montant`, `anciennete`, `freq_24h`, `nuit`) et leurs types respectifs.
2. **Protection et validation en amont :** MLflow valide automatiquement les requêtes HTTP dès leur réception. Toute entrée corrompue ou incomplète est rejetée immédiatement avec un code HTTP 400 explicite, protégeant l'API d'inférence contre les erreurs d'exécution internes (`KeyError`, crashs mémoires).
3. **Facilité d'intégration :** Les développeurs de l'API backend peuvent construire directement des schémas de validation stricts (Pydantic / FastAPI) alignés sur la signature du modèle.
