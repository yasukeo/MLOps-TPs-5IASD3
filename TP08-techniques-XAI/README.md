# TP 08 — Techniques d'explicabilité (XAI)

**État :** complet

## Ce qui a été fait

PDP et ICE, SHAP local et global, LIME et sa stabilité, contrefactuels, détection de fuite par importance de permutation, modèles lisibles (régression logistique, arbres), EBM et contrainte de monotonie, équité avec Fairlearn, fiche modèle (`MODEL_CARD.md`), workflow Orange, explication du modèle H2O AutoML et garde-fou Prefect qui refuse un modèle aux explications suspectes. Synthèse : le même dossier expliqué par cinq outils.

## Outils

SHAP, LIME, InterpretML (EBM), Fairlearn, Orange, H2O, Prefect, MLflow

## Compte rendu

`Compte_rendu_TP8_XAI_Etebbai.pdf`

## Remarques

Les environnements virtuels, les artefacts MLflow (`mlartifacts/`, `mlflow.db`), les journaux et les fichiers lourds ne sont pas versionnés. Les secrets (`.env`, certificats) sont exclus : seuls les fichiers `.env.example` sont fournis.
