# TP 03 — Enregistrer modèles et artefacts dans MLflow

**État :** complet

## Ce qui a été fait

Signature et exemple d'entrée du modèle, registre de modèles, versions et alias, tags (commit Git, version des données), et service HTTP du modèle (`mlflow models serve`) avec traces d'appels.

## Outils

MLflow (registre, signature, serving), scikit-learn

## Compte rendu

`COMPTE_RENDU_TP3.md`

## Remarques

Les environnements virtuels, les artefacts MLflow (`mlartifacts/`, `mlflow.db`), les journaux et les fichiers lourds ne sont pas versionnés. Les secrets (`.env`, certificats) sont exclus : seuls les fichiers `.env.example` sont fournis.
