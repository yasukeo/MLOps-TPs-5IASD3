# TP 01 — Découvrir la boîte à outils MLOps

**État :** complet

## Ce qui a été fait

Premier entraînement d'un modèle de détection de fraude, suivi des exécutions dans MLflow (paramètres, métriques, artefacts), premier enregistrement au registre avec l'alias `@production`, et versionnement du jeu de données avec DVC.

## Outils

MLflow, scikit-learn, DVC, Git

## Compte rendu

`COMPTE_RENDU.md`

## Remarques

Les environnements virtuels, les artefacts MLflow (`mlartifacts/`, `mlflow.db`), les journaux et les fichiers lourds ne sont pas versionnés. Les secrets (`.env`, certificats) sont exclus : seuls les fichiers `.env.example` sont fournis.
