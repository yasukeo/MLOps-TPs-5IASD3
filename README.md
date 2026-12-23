# MLOps — Travaux pratiques 1 à 11

Module **Déploiement d'applications intelligentes** · EMSI · groupe **5IASD3** · année universitaire 2026–2027
Encadrant : **Pr. Elmehdi El Graoui**
Réalisé par **Yasser Etebbai** (TP de synthèse en binôme avec **Hatim Liq**).

Chaque dossier contient le code du TP, ses fichiers de configuration, ses captures et son compte rendu, ainsi qu'un
`README.md` qui résume ce qui a été fait.

| TP | Sujet | Outils principaux | État |
|---|---|---|---|
| [1](TP01-boite-a-outils-MLOps/) | Découvrir la boîte à outils MLOps | MLflow, scikit-learn, DVC | complet |
| [2](TP02-pipeline-MLOps-simple/) | Mettre en œuvre un pipeline MLOps simple | MLflow, MLproject, DVC | complet |
| [3](TP03-enregistrer-modeles-et-artefacts/) | Enregistrer modèles et artefacts dans MLflow | MLflow (registre, signature, serving), scikit-learn | complet |
| [4](TP04-synthese-projet-medicaments/) | TP de synthèse : projet « Médicaments » | MLflow, scikit-learn, pandas | complet |
| [5](TP05-AutoML-et-low-code/) | Explorer l'AutoML et le low-code | FLAML, Orange, KNIME | complet |
| [6](TP06-creer-et-deployer-un-modele-AutoML/) | Créer et déployer un modèle AutoML | FLAML, H2O AutoML, MLflow | complet |
| [7](TP07-automatiser-les-workflows-MLOps/) | Automatiser les workflows MLOps | Prefect, Node-RED, DVC | complet |
| [8](TP08-techniques-XAI/) | Techniques d'explicabilité (XAI) | SHAP, LIME, InterpretML (EBM) | complet |
| [9](TP09-conteneurs-sur-Kubernetes/) | Conteneurs sur Kubernetes | Docker, Kubernetes (kind), kubectl | complet |
| [10](TP10-deployer-et-securiser-une-API-REST/) | Déployer et sécuriser une API REST | FastAPI, Flask, pytest | complet |
| [11](TP11-applications-web-et-mobile/) | Applications web et mobile | Flask, Django, React Native (Expo) | complet |

## Organisation

- Les TP 1 à 3 forment un même projet (détection de fraude) qui évolue d'un TP à l'autre : chaque dossier est l'état
  du projet à la fin du TP correspondant, extrait de l'historique Git.
- Le TP 4 est le TP de synthèse des TP 1 à 3, sans code fourni (référentiel des médicaments de la CNOPS).
- Les TP 5 à 11 couvrent l'AutoML, l'orchestration, l'explicabilité, Kubernetes, les API REST et les applications.

## Ce qui n'est pas versionné

Environnements virtuels, `node_modules`, artefacts MLflow (`mlartifacts/`, `mlflow.db`), journaux, archives et fichiers
de plus de 15 Mo. **Aucun secret** : les fichiers `.env` et les certificats sont exclus ; un `.env.example` indique les
variables à renseigner.

Dans les TP 1 à 3, `data/transactions.csv` est suivi par DVC et non par Git : `python donnees.py` le régénère. Dans le
TP 7, `data/prepare` et `models/model.pkl` sont produits par le pipeline (`dvc repro`).

La clé d'API visible dans le TP 11 est la clé de démonstration de l'énoncé, utilisée seulement en local.

## Lancer un TP

```powershell
cd TP02-pipeline-MLOps-simple
python -m venv .venv ; .venv\Scripts\Activate.ps1
pip install -r requirements.txt
mlflow server --host 127.0.0.1 --port 5000      # dans un autre terminal
python pipeline.py
```
