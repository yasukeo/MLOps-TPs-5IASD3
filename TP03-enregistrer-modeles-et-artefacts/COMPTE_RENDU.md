# Compte-Rendu : TP 1 — Découvrir la boîte à outils MLOps

**Module :** Déploiement d'Applications Intelligentes · MLOps  
**Auteur :** Yasser Etebbai  
**Date :** 9 octobre 2026  

---

## 1. Différence entre paramètre et métrique dans MLflow

* **Paramètre (`mlflow.log_param`) :**  
  Il s'agit d'une variable d'entrée, statique et fixée **avant** le lancement de l'entraînement. Il définit la configuration, les hyperparamètres ou les choix algorithmiques du modèle. Sa valeur est déterministe et ne change pas au cours de l'exécution.  
  * **Exemple :** `n_estimators = 500` ou `max_depth = 16`.

* **Métrique (`mlflow.log_metric`) :**  
  Il s'agit d'une valeur scalaire calculée **pendant ou à l'issue** de l'exécution. Elle mesure la performance, la qualité prédictive ou la consommation de ressources du modèle sur un jeu de données donné. Les métriques peuvent évoluer dans le temps (ex. évolution de la perte par époque).  
  * **Exemple :** `f1_test = 0.8669` ou `accuracy = 0.87`.

---

## 2. Choix de promotion entre deux exécutions aux F1 proches et durées distinctes

Entre deux modèles présentant un score $F_1$ quasi identique (par exemple $F_1 \approx 0.8669$ en ~10 s vs $F_1 \approx 0.8636$ en ~8 s, ou un ratio de complexité bien plus élevé), **nous promouvons l'exécution la plus rapide / la plus sobre** (principe de parcimonie / rasoir d'Ockham) pour les raisons suivantes :

1. **Latence d'inférence et coût opérationnel :**  
   Un modèle plus rapide à l'entraînement est généralement composé de moins d'arbres ou de structures moins profondes, ce qui réduit significativement le temps de réponse (latence SLA en production critique temps réel) et l'empreinte mémoire/CPU requise.
2. **Risque de surapprentissage (overfitting) :**  
   Une complexité accrue sans gain statistique franc reflète souvent un sur-ajustement au jeu d'évaluation plutôt qu'une réelle capacité de généralisation.
3. **Fréquence et coût du réentraînement :**  
   Dans un cycle de vie MLOps, le modèle sera réentraîné régulièrement suite à la dérive des données (*data drift*). Un modèle léger garantit des coûts de calcul et des temps d'indisponibilité bien plus faibles.

---

## 3. Rôle de l'alias `@production` par rapport au numéro de version

L'utilisation d'un alias tel que `@production` apporte une couche d'abstraction essentielle :

* **Découplage applicatif :** Le service d'inférence interroge de façon agnostique le point d'accès `models:/fraude-tp1@production` sans avoir à connaître l'identifiant interne (`v1`, `v2`, etc.).
* **Déploiement sans interruption ni modification de code :** Pour déployer une nouvelle version validée, il suffit de réassigner l'alias `@production` via le registre MLflow (ou la CI/CD). L'API d'inférence charge automatiquement la nouvelle version sans redéploiement d'image Docker ni mise à jour de configuration.
* **Rollback immédiat :** En cas d'incident en production, le retour arrière s'effectue instantanément en réaffectant l'alias sur la version précédente stable.

---

## 4. Contenu du fichier `.dvc` et exclusion du CSV dans Git

* **Contenu exact du fichier `.dvc` (`data/transactions.csv.dvc`) :**  
  C'est un fichier texte au format YAML d'une centaine d'octets qui sert de pointeur. Il consigne :
  * `md5` : le hash cryptographique unique du contenu du fichier (`cf9f6f86c141e7df32c61715c493483f`),
  * `size` : la taille exacte en octets du fichier source (`85902`),
  * `hash: md5` : l'algorithme de hachage utilisé,
  * `path` : le chemin relatif vers le fichier (`transactions.csv`).

* **Pourquoi Git ne doit pas suivre le CSV lui-même :**  
  1. Git compresse et historise l'intégralité de chaque version de fichier binaire ou volumineux dans son dossier `.git/objects`. Si des fichiers de données de dizaines de mégaoctets ou gigaoctets étaient versionnés dans Git, le dépôt deviendrait rapidement saturé, rendant les opérations `git clone`, `git pull` et `git checkout` extrêmement lentes.
  2. DVC résout ce problème en externalisant le stockage des données lourdes dans un cache dédié (local ou stockage objet distant type S3, MinIO, Azure Blob), tandis que Git ne conserve que le pointeur textuel léger `.dvc`.

---

## 5. Deux informations indispensables à journaliser pour une reproductibilité complète

Pour qu'une exécution ML soit strictement et rigoureusement reproductible, il convient de journaliser en plus :

1. **L'empreinte exacte des données d'entraînement et le commit de code :**  
   Le hash Git du commit exact ayant produit l'exécution (`git_commit_hash`) ainsi que le hash DVC / MD5 des données sources (`data_version` / `dataset_hash`) pour garantir qu'on réexécute le même code sur le même jeu de données.
2. **L'environnement d'exécution complet (dépendances et hardware) :**  
   L'instantané des dépendances logicielles avec versions figées (`requirements.txt` / environnement Conda avec versions exactes de `Python`, `scikit-learn`, `numpy`), ainsi que la graine aléatoire globale (`random_state` / seeds) et les spécifications d'environnement (OS, architecture matérielle).

