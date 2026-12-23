# TP 09 — Conteneurs sur Kubernetes

**État :** complet

## Ce qui a été fait

API de détection de fraude conteneurisée avec Docker (cache des couches, save / load), déployée sur un cluster kind : Deployment, Service, sondes, mise à l'échelle, auto-réparation, mise à jour progressive et retour arrière.

## Outils

Docker, Kubernetes (kind), kubectl, FastAPI

## Compte rendu

`Compte_rendu_TP9_Kubernetes_Etebbai.pdf`

## Remarques

Les environnements virtuels, les artefacts MLflow (`mlartifacts/`, `mlflow.db`), les journaux et les fichiers lourds ne sont pas versionnés. Les secrets (`.env`, certificats) sont exclus : seuls les fichiers `.env.example` sont fournis.
