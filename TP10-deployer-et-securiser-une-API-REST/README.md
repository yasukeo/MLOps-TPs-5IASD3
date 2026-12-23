# TP 10 — Déployer et sécuriser une API REST

**État :** complet

## Ce qui a été fait

Comparaison Flask / FastAPI, API de prédiction en six étapes, tests automatiques, version volontairement lente et test de charge, puis huit attaques jouées contre un brouillon vulnérable et une version sécurisée : HTTPS, clé d'API, secrets, validation, limite de débit, erreurs discrètes, conteneur sans privilèges, journal. `api/brouillon.py` et `Dockerfile.mauvais` sont vulnérables exprès : ne jamais les déployer.

## Outils

FastAPI, Flask, pytest, Docker, uvicorn

## Compte rendu

`Compte_rendu_TP10_API_REST_Etebbai.pdf`

## Remarques

Les environnements virtuels, les artefacts MLflow (`mlartifacts/`, `mlflow.db`), les journaux et les fichiers lourds ne sont pas versionnés. Les secrets (`.env`, certificats) sont exclus : seuls les fichiers `.env.example` sont fournis.
