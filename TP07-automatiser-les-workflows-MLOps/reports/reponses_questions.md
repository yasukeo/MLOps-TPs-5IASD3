# TP 7 — Réponses aux questions du compte rendu

Environnement : Windows 11, Prefect 3.9.0, Node-RED 5.0.9, DVC 3.67.1, MLflow 3.17.2.
Le pipeline DVC du TP 4 (`dvc.yaml` : preparer, entrainer, evaluer) a été reconstruit à
partir des scripts du TP 3 ; il redonne F1 = 0.8636 avec `n_estimators: 300` et
`max_depth: 12`.

## 1. Quelle différence de rôle entre un orchestrateur, un outil low-code et une chaîne CI ?

- **Prefect, l'orchestrateur**, exécute et surveille des **traitements** écrits en Python :
  il découpe le réentraînement en tâches observables (rejouer le pipeline, lire les
  métriques, valider, notifier), les planifie (`0 6 * * 1`), réessaie en cas d'échec
  (2 réessais sur le pipeline), garde l'historique et les journaux de chaque exécution, et
  arrête la chaîne si une règle échoue.
- **Node-RED, l'outil low-code**, branche ces traitements sur des **événements**, sans code :
  un bouton (flux 1, qui appelle l'API de Prefect), une minuterie (flux 2, toutes les 10 s),
  une erreur (nœud `catch`). Il convient à l'intégration et à la surveillance, pas au calcul
  lourd.
- **La chaîne CI** (GitHub Actions, GitLab CI) valide le **code** à chaque modification :
  elle lance les tests, vérifie la qualité et bloque la fusion si quelque chose casse. Elle
  se déclenche sur un événement Git, pas sur une date ou sur l'état du modèle.

Les trois sont complémentaires : la CI garantit que `flow_mlops.py` est correct avant d'être
déployé, Prefect l'exécute à l'heure prévue, Node-RED le met à disposition des équipes métier
et surveille le modèle en service.

## 2. Le workflow échoue à 6 h un lundi. Comment l'équipe l'apprend-elle, que doit-elle trouver, et comment Node-RED peut-il aider ?

En l'état, l'équipe l'apprend seulement si quelqu'un ouvre l'interface Prefect : l'exécution
y apparaît en rouge (`Failed`), comme `benign-pigeon` à l'étape 3. La tâche `notifier` n'est
appelée qu'en cas de succès, donc un échec n'envoie aucun message. Il faut ajouter une
notification d'échec : une automatisation Prefect sur l'événement « flow run Failed », ou un
bloc `try/except` dans le flux, qui envoie un message (e-mail, Teams, Slack).

Dans l'interface, l'équipe doit trouver :

- **quelle tâche** a échoué : `valider`, `rejouer_pipeline`, etc. ;
- **le message d'erreur** dans les journaux de la tâche : par exemple
  `F1 0.2013 < seuil 0.82 : modele refuse`, ou la sortie d'erreur de `dvc repro` ;
- **ce qui a changé** depuis la dernière exécution réussie : `params.yaml` (c'était
  `max_depth: 2` à l'étape 3), les données (empreinte DVC dans `dvc.lock`) ou le code
  (historique Git) ;
- **la conséquence** : aucun modèle n'a été promu, celui en production est toujours
  l'ancien.

Node-RED peut aider de deux façons. Un flux peut interroger toutes les minutes l'API de
Prefect (`POST /api/flow_runs/filter` sur l'état `FAILED`) et, comme le flux 2, écrire une
alerte horodatée dans un journal ou envoyer un message. Il peut aussi exposer le bouton
« relancer » du flux 1 une fois la cause corrigée.

## 3. Pourquoi deux réessais sur la tâche de pipeline, mais aucun sur la validation ?

Les échecs de `rejouer_pipeline` peuvent être **transitoires** : fichier verrouillé par un
autre processus, disque ou réseau momentanément indisponible, cache DVC occupé. Réessayer
10 secondes plus tard a une chance réelle de réussir, sans changer le résultat.

L'échec de `valider` est **déterministe** : un F1 de 0.2013 restera 0.2013 au deuxième et au
troisième essai, puisque le modèle et les données n'ont pas changé. Réessayer ne ferait que
retarder l'alerte, et cela masquerait un vrai problème de qualité derrière un bruit
technique. Une règle de qualité doit échouer immédiatement et visiblement.

## 4. Le bouton du flux 1 permet à n'importe qui de relancer le réentraînement. Quels risques, quelles protections ?

Risques :

- n'importe qui ayant accès à Node-RED (ou au port 1880) peut lancer des réentraînements à
  répétition, ce qui consomme des ressources et crée une file d'exécutions ;
- l'éditeur Node-RED n'a pas d'authentification par défaut : la même personne peut aussi
  **modifier le flux**, changer l'URL appelée ou le seuil, puis redéployer ;
- l'API de Prefect est appelée sans authentification ; quiconque connaît l'adresse peut la
  contacter directement ;
- aucune trace de **qui** a déclenché l'exécution.

Protections :

- activer l'authentification de Node-RED (`adminAuth` pour l'éditeur, `httpNodeAuth`) et
  n'écouter que sur `127.0.0.1` ou derrière un proxy authentifié ;
- protéger l'API de Prefect par une clé ou un jeton, et ne pas l'exposer sur le réseau ;
- tracer l'auteur : passer un paramètre ou un tag « déclenché par » dans la requête
  `create_flow_run` ;
- limiter la fréquence (pas plus d'une exécution à la fois : limite de concurrence sur le
  déploiement ou sur la file `pool-tp`) ;
- garder la règle de qualité dans le workflow : même lancé par erreur, un mauvais modèle
  n'est pas promu.

## 5. L'incident de la règle « otherwise » : quelle leçon pour toute surveillance automatique ?

Avec une règle « otherwise », tout ce qui n'était pas une fraude partait en « Transaction
normale ». Quand le service est tombé, le nœud `http request` a transmis un message
contenant le texte de l'erreur. `predictions[0]` n'existait pas, ce n'était donc pas 1, et le
message a été classé « Transaction normale ». La panne était affichée comme un cas sain.

La règle 2 explicite (`== 0`) corrige cela : un message qui n'est ni 0 ni 1 ne sort par
aucune sortie, et la panne est traitée à part par le nœud `catch` (« Erreur d'appel »), qui
écrit dans `reports/alertes.log`.

La leçon : une surveillance doit distinguer trois états, et pas deux : **OK**, **anomalie
métier** (fraude) et **la surveillance elle-même ne fonctionne pas** (service injoignable,
réponse illisible). Une valeur inattendue ne doit jamais tomber par défaut dans le cas
« normal ». Et il faut toujours tester le cas de panne, comme à l'étape 8.9. Une
surveillance qui classe une panne en cas normal est pire qu'une absence de surveillance,
car elle rassure à tort.

## 6. Avantages et risques d'un flux configuré dans une interface plutôt que dans un fichier versionné ? L'export JSON règle-t-il tout ?

Avantages :

- rapide à construire et à modifier, sans programmer ;
- visuel : le chemin des messages se lit directement, ce qui facilite les explications à
  une équipe métier ;
- test immédiat : bouton inject, barre Debug, statut sous les nœuds.

Risques :

- la vérité est dans l'outil, pas dans le dépôt : tant qu'on n'exporte pas, aucune trace
  des modifications, pas d'historique ni de retour arrière possible ;
- n'importe quel utilisateur de l'éditeur peut modifier la production en un clic sur
  Deploy, sans revue ;
- les réglages sont cachés dans des fenêtres : un seuil ou une URL changé ne se voit pas
  sans ouvrir chaque nœud ;
- pas de tests automatiques possibles sur un clic.

L'export JSON (`nodered/flows.json`) ne règle pas tout :

- il faut penser à exporter et commiter **après chaque modification** ; rien ne garantit que
  le fichier du dépôt corresponde à ce qui tourne réellement ;
- le JSON est lisible mais peu relisible : identifiants générés, positions `x`/`y`, liens
  `wires`. Une revue de code y est difficile ;
- il ne contient pas l'environnement : version de Node-RED, modules installés, fichier
  `settings.js`, identifiants (stockés à part et chiffrés), ni les services appelés (Prefect,
  modèle sur le port 8101) ;
- il contient des valeurs propres au poste : l'URL avec l'identifiant du déploiement Prefect
  et le chemin absolu de `reports/alertes.log`.

Il faut donc compléter l'export par un dépôt qui sert de référence (déploiement du flux
depuis le dépôt, par exemple avec la fonction « Projects » de Node-RED ou l'API `POST /flows`,
comme dans `nodered/construire_flux.py`), et par une revue avant tout déploiement.

## 7. Quel événement, autre qu'une date ou un clic, pourrait déclencher le réentraînement ? Comment le détecter ?

- **L'arrivée de nouvelles données** : un nouveau fichier de transactions déposé, ou un
  changement de l'empreinte DVC de `data/transactions.csv`. Détection : un nœud Node-RED
  « watch » sur le dossier, ou une comparaison de `dvc status` ; une fois les nouvelles
  données détectées, on appelle `create_flow_run` comme dans le flux 1.
- **Une dérive des données (data drift)** : la distribution des transactions reçues
  s'éloigne de celle de l'entraînement (montants plus élevés, plus de transactions de nuit).
  Détection : un traitement planifié qui compare chaque jour les statistiques des requêtes
  reçues à celles du jeu d'entraînement (test de Kolmogorov-Smirnov, indice PSI) et déclenche
  le workflow au-delà d'un seuil.
- **Une baisse de performance mesurée** : quand les vraies étiquettes arrivent (fraudes
  confirmées par la banque), on calcule le F1 réel du modèle en production. S'il passe sous
  0.82, la même règle que la tâche `valider`, on lance le réentraînement.
- **Une modification du code ou des paramètres** : un commit sur `src/` ou `params.yaml`.
  Détection : un webhook Git, ou une chaîne CI qui appelle l'API de Prefect après que les
  tests sont passés.
