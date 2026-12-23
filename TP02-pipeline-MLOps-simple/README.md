# TP 02 — Mettre en œuvre un pipeline MLOps simple

**État :** complet

## Ce qui a été fait

Pipeline en trois étapes (préparer, entraîner, évaluer) avec paramètres externes (`params.yaml`), exécutions MLflow parent / enfants, règle de validation (seuil de F1), `MLproject`, et quatre défis (contraintes, seuil de coût, données corrompues refusées, reproductibilité croisée).

## Outils

MLflow, MLproject, DVC, scikit-learn

## Compte rendu

`COMPTE_RENDU_TP2.md`

## Remarques

Les environnements virtuels, les artefacts MLflow (`mlartifacts/`, `mlflow.db`), les journaux et les fichiers lourds ne sont pas versionnés. Les secrets (`.env`, certificats) sont exclus : seuls les fichiers `.env.example` sont fournis.
