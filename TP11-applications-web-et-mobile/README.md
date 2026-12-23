# TP 11 — Applications web et mobile

**État :** complet

## Ce qui a été fait

Une API (CORS lu dans `.env`, conteneur Docker) et quatre applications qui l'entourent : site Flask (modèle embarqué), site Django (appel de l'API, historique), application React Native et application Flutter. Prédiction suivie de bout en bout et plan de tests de huit situations. Tests mobiles faits dans le navigateur, pas sur un téléphone.

## Outils

Flask, Django, React Native (Expo), Flutter, FastAPI, Docker

## Compte rendu

`Compte_rendu_TP11_Applications_Etebbai.pdf`

## Remarques

Les environnements virtuels, les artefacts MLflow (`mlartifacts/`, `mlflow.db`), les journaux et les fichiers lourds ne sont pas versionnés. Les secrets (`.env`, certificats) sont exclus : seuls les fichiers `.env.example` sont fournis.

---

# TP 11 - Projet fraude : modele + API REST + applications web et mobile

L'API ecoute ici sur le port **8010** (et non 8000 comme dans le sujet) : sur le poste de
developpement, 8000 est deja pris par un autre cluster Docker. Pour revenir a 8000, changer
l'adresse dans `app_mobile/src/config.js`, `app_fraude/lib/config.dart`, `web_django/banque/settings.py`
(API_URL), `api/verifier_cors.py` et les deux scripts d'essai.

## Installation
    python -m venv .venv ; .venv\Scripts\Activate.ps1
    pip install -r api/requirements.txt python-dotenv requests flask django
    Copy-Item api\.env.example api\.env

## API (dossier api/, port 8010)
    cd api
    uvicorn api.main:app --host 0.0.0.0 --port 8010 --env-file .env
ou dans un conteneur :
    docker build -t fraude-api:tp11 api
    docker run -d --name fraude-tp11 -p 8010:8000 --env-file api/.env fraude-api:tp11
Le fichier api/.env (non commite) contient API_KEY et ORIGINES_WEB : les pages web
autorisees a appeler l'API, separees par des virgules (8081 Expo, 8082 Flutter web).
Apres toute modification de .env : redemarrer l'API. Verification : python verifier_cors.py

## Applications web (depuis ce dossier)
    Flask  (modele dans le site) : flask --app web_flask/app run --port 5000
                                   (web_flask/app_v1.py : version 1, sans les bornes)
    Django (appelle l'API)       : cd web_django ; python manage.py migrate
                                   python manage.py runserver 8080
    Historique Django            : http://localhost:8080/admin/ (python manage.py createsuperuser)

## Application mobile
Parcours choisi : React Native (app_mobile/). La version Flutter (app_fraude/) est fournie en plus.
Adresse et cle de l'API : app_mobile/src/config.js ou app_fraude/lib/config.dart
    React Native : cd app_mobile ; npm install ; npm run web   (port 8081, ou npx expo start + Expo Go)
    Flutter      : cd app_fraude ; flutter pub get ; flutter run -d chrome --web-port 8082

## Essais
    python muet.py                               (serveur qui ne repond jamais, port 8998)
    cd app_mobile ; node --no-warnings essai.mjs
    cd app_fraude ; dart run bin/essai.dart ; flutter test

## Contrat
POST /v1/predict, en-tete X-API-Key
envoi   : {montant, anciennete, freq_24h, nuit}
reponse : {fraude, probabilite, version_modele, id_requete}
Test : Mme Benali (1800, 30, 4, 1) -> probabilite 0.8899

## Ports
8010 API   5000 Flask   8080 Django   8081 Expo web   8082 Flutter web   8998 serveur muet
