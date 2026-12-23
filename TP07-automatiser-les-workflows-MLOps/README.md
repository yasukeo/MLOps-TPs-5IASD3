# TP 07 — Automatiser les workflows MLOps

**État :** complet

## Ce qui a été fait

Orchestration du pipeline avec Prefect (tâches, réessais, validation, notifications) et un flux Node-RED ; pipeline DVC (`dvc.yaml`) et alertes. Le contrôle d'explicabilité du TP 8 (étape 14) a ensuite été ajouté au flux.

## Outils

Prefect, Node-RED, DVC, MLflow

## Compte rendu

`Compte_rendu_TP7_Workflows_Etebbai.pdf`

## Remarques

Les environnements virtuels, les artefacts MLflow (`mlartifacts/`, `mlflow.db`), les journaux et les fichiers lourds ne sont pas versionnés. Les secrets (`.env`, certificats) sont exclus : seuls les fichiers `.env.example` sont fournis.
