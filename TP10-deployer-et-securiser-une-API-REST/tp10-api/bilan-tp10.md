# TP 10 - Bilan

## Mesures (etapes 6 et 7)
| Mesure                          | req/s | mediane  | p95       |
|---------------------------------|-------|----------|-----------|
| Modele charge une seule fois    | 20    | 44,5 ms  | 80,1 ms   |
| Modele recharge a chaque appel  | 7     | 148,8 ms | 201,3 ms  |
| 1 processus, 20 clients         | 20    | 978,2 ms | 1243,8 ms |
| 2 processus, 20 clients         | 35    | 561,5 ms | 814,7 ms  |

## Securite (etapes 9 a 16)
| Pratique             | Attaque            | Brouillon                                  | Version securisee                          |
|----------------------|--------------------|--------------------------------------------|--------------------------------------------|
| 1 HTTPS              | espion             | cle et dossier lus en clair                | octets chiffres illisibles                 |
| 2 Cle d'API          | dictionnaire       | cle trouvee en 11 essais (admin)           | 14 essais, 14 refus (401)                  |
| 3 Secrets            | docker history     | cle visible (history et printenv)          | aucune cle dans l'image                    |
| 4 Validation         | entrees piegees    | 3 acceptees (200), 3 plantages (500)       | 6 refus (422)                              |
| 5 Limite de debit    | 100 requetes       | 100 acceptees                              | 58 acceptees, 42 refusees (429)            |
| 6 Erreurs discretes  | montant = abc      | 5 559 caracteres de trace ; corrige : 21   | 422, 151 caracteres, aucun chemin          |
| 7 Sans privileges    | touch dans models/ | root : faux modele depose                  | app : Permission denied                    |
| 8 Journal            | lecture des logs   | cle et dossier du client ecrits            | id, version, probabilite, duree seulement  |

58 et non 60 : deux appels faits dans la minute precedente comptaient encore dans la fenetre.
