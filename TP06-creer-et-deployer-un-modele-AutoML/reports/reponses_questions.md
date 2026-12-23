# TP 6 — Réponses aux questions du compte rendu

Mesures faites sur le poste de travail (Windows 11, 16 cœurs, Java 17, H2O 3.46.0.12,
MLflow 3.17.2, FLAML 2.7.0). Détail des chiffres : `reports/tp6_comparaison.md`.

## 1. Qu'est-ce qu'un Stacked Ensemble, et qu'est-ce que cela change pour expliquer une décision ?

Un Stacked Ensemble (empilement) combine plusieurs modèles en deux étages. Les modèles de
base (ici les GBM, la forêt DRF, les arbres extrêmes XRT et la régression GLM) font chacun
leur prédiction. Un méta-modèle, une régression logistique entraînée sur les prédictions
de validation croisée des modèles de base, apprend ensuite comment les pondérer.
`StackedEnsemble_AllModels` utilise les 10 modèles de base. `BestOfFamily` ne garde que le
meilleur de chaque famille.

Le gain est faible : AUC 0.98696 contre 0.98561 pour `GBM_1`, le meilleur modèle simple.
Le coût en explicabilité, lui, est élevé. Pour justifier à un client pourquoi sa carte a été
bloquée, il faut remonter dans 10 modèles, puis dans la pondération du méta-modèle. Il n'y a
pas d'importance des variables unique et directement lisible : il faudrait une méthode
post-hoc (valeurs SHAP par exemple), plus lourde à calculer et à présenter. Avec un modèle
unique comme `GBM_1`, on peut dire directement que le montant (variable la plus
importante), puis la fréquence des transactions sur 24 h, ont pesé dans la décision.
Dans un contexte bancaire où la décision doit pouvoir être justifiée et contestée, un
modèle simple est préférable pour un écart de performance aussi faible.

## 2. Pourquoi fixer `max_models`, `seed` et exclure Deep Learning ? Qu'aurait-on perdu avec `max_runtime_secs=60` ?

Ces trois réglages rendent la recherche **reproductible**.

- `max_models=10` : le budget est un nombre de modèles. Il ne dépend donc pas de la
  vitesse du poste ni de sa charge.
- `seed=42` : la graine fixe les tirages aléatoires (plis de validation croisée,
  échantillonnage des arbres, recherche des hyperparamètres).
- Exclusion de Deep Learning : l'implémentation de H2O est parallélisée de façon non
  déterministe (mises à jour concurrentes des poids). Même avec une graine, deux
  entraînements ne donnent pas exactement le même réseau.

Vérification faite : les deux lancements (projets `AutoML_1_20261030_105343` et
`AutoML_1_20261030_105757`) donnent exactement les mêmes AUC, le même modèle retenu et le
même F1 (0.8613).

Avec `max_runtime_secs=60`, le budget devient du temps. Le nombre de modèles entraînés
dépend alors de la machine, de sa charge et des autres processus. Deux exécutions donnent
des classements et des scores différents (« deux exécutions, deux scores »). On perd la
possibilité de rejouer l'expérience, de comparer deux versions de données ou de code à
budget égal, et d'auditer a posteriori pourquoi tel modèle a été retenu.

## 3. D'où vient l'écart de latence entre H2O et FLAML ? Quel modèle pour autoriser un paiement en temps réel ?

Mesures (50 appels, même transaction) : H2O 57 à 59 ms de médiane, FLAML 5 à 8 ms, soit
environ 10 fois plus lent. Le PDF annonce un facteur 50, mais sur un poste plus lent
(260 à 450 ms pour H2O).

L'écart vient de l'architecture, pas du calcul de la prédiction :

- **H2O** : le service MLflow ne calcule rien lui-même. À chaque appel, il convertit la
  ligne pandas en `H2OFrame`, l'envoie par HTTP au serveur Java H2O (port 54321), qui
  l'enregistre en mémoire, exécute 10 modèles de base plus le méta-modèle, puis renvoie le
  résultat, que Python reconvertit en pandas. Cela fait plusieurs allers-retours réseau et
  plusieurs sérialisations par prédiction.
- **FLAML** : le modèle LightGBM est chargé dans le processus Python du service. La
  prédiction est un appel de fonction en mémoire sur un seul modèle.

Pour autoriser un paiement en temps réel, je choisirais **FLAML**. La décision doit tomber
en quelques millisecondes, dans la chaîne d'autorisation de la transaction. Il reste rapide
et stable, n'a pas de dépendance à un serveur Java, et son modèle fait 57 Ko contre 5,2 Mo.
Son F1 est inférieur de 0.025 à celui de H2O, ce qui peut se compenser en ajustant le seuil
de décision.

## 4. Que révèle « Object ... not found » à l'étape 7 ? Comment détecter automatiquement cette panne ?

Erreur obtenue sur le port 8100 après le redémarrage de H2O (code 400) :
`H2OKeyNotFoundArgumentException: Object 'StackedEnsemble_AllModels_1_AutoML_1_20261030_105343' not found in function: predict`.

Elle révèle que le service H2O n'est **pas autonome**. Le point de terminaison MLflow n'est
qu'un client : le modèle vit dans la mémoire du serveur Java H2O, qui est un état externe.
Au redémarrage de H2O, la mémoire est vidée et le modèle disparaît, alors que le point de
terminaison continue de tourner. Le processus est vivant mais le service est cassé. Il a
fallu relancer `mlflow models serve` pour recharger le modèle dans le nouveau serveur H2O.
Le service FLAML (port 8101), lui, a continué de répondre (200) pendant ce temps.

Pour détecter cette panne automatiquement (TP 7) :

- une **sonde de santé applicative** : un test planifié (toutes les minutes, ou en CI) qui
  envoie une transaction connue et vérifie le code 200 **et** la prédiction attendue.
  La simple route `/ping` ne suffit pas, puisqu'elle répondait 200 alors que les
  prédictions échouaient ;
- une alerte quand le taux de réponses 4xx ou 5xx dépasse un seuil ;
- une sonde sur le serveur H2O lui-même (`/3/Cloud`), et un redémarrage automatique du
  point de terminaison après tout redémarrage de H2O (dépendance de démarrage dans
  l'orchestrateur).

## 5. Le réglage manuel du TP 3 a le meilleur F1. Quel modèle déployer, et sur quels critères ?

| Critère | Manuel (TP 3) | H2O AutoML | FLAML |
|---|---|---|---|
| F1 test | 0.8669 | 0.8613 | 0.8359 |
| Latence médiane | 31 ms | 57-59 ms | 5-8 ms |
| Taille | 7,8 Mo | 5,2 Mo | 57 Ko |
| Dépendances | Python | Python + Java + serveur H2O | Python |
| Explicabilité | moyenne | faible | bonne |
| Reprise après panne | autonome | perd le modèle | autonome |

Je déploierais le **modèle manuel du TP 3** si le F1 est le critère principal. Il est le
meilleur, il est autonome, sa latence de 31 ms est acceptable, et il est déjà versionné avec
son pipeline (DVC, MLflow). Si la contrainte de temps réel est forte, je choisirais
**FLAML** : 4 à 6 fois plus rapide, 140 fois plus petit, pour 0.03 de F1 en moins.
**H2O n'est pas un bon choix pour la production ici** : le meilleur F1 automatique, mais
la latence la plus élevée, la dépendance la plus lourde et la fragilité constatée à l'étape 7.

Les critères autres que le F1 : latence (médiane et p95), taille et mémoire, dépendances
d'exécution (Java, serveur externe), robustesse aux redémarrages, explicabilité (exigence
réglementaire en banque), reproductibilité du réentraînement, et coût de maintenance.

## 6. Que faut-il conserver pour reconstruire le modèle H2O à l'identique dans deux ans ?

- **Le code** : `src/h2o_automl.py`, versionné dans Git, avec les paramètres
  (`max_models=10`, `seed=42`, `exclude_algos=['DeepLearning']`, `sort_metric='AUC'`) et le
  découpage (`test_size=0.25`, `random_state=42`).
- **Les données exactes** : `data/transactions.csv` versionné avec DVC (empreinte md5),
  pour réentraîner sur les mêmes lignes.
- **Les versions exactes des logiciels** : H2O 3.46.0.12 (le format binaire du modèle
  n'est lisible que par la même version), Java 17 (H2O 3.46 refuse Java 21), Python 3.13,
  scikit-learn, pandas et MLflow, par exemple dans un `requirements.txt` figé
  (`pip freeze`) ou une image Docker.
- **Le paquet h2o lui-même** (`h2o-3.46.0.12.tar.gz`, 266 Mo, avec son empreinte
  sha256), car une version ancienne peut disparaître des dépôts ou devenir difficile à
  télécharger.
- **Le modèle et ses métadonnées dans MLflow** : version enregistrée, run, paramètres,
  métrique F1 et exemple d'entrée.
- **Le système d'exploitation** : sous Windows, H2O n'entraîne pas de XGBoost. Le même
  script sous Linux produit un classement différent (le PDF montre des XGBoost). La
  plateforme fait donc partie de l'environnement à documenter.

L'export autonome MOJO, qui supprimerait la dépendance au serveur H2O, est réservé à
l'édition commerciale « H2O-3 Secure ». Avec l'édition open source, seule la reconstruction
à partir de ces éléments garantit qu'on retrouve le même modèle.
