# TP 11 - Bilan
Parcours mobile : React Native (Flutter realise en plus)     Appareil : navigateur (format telephone)

## Contrat (etape 3)
| Champ envoye | Type   | Bornes                | Champ renvoye  | Type    |
|--------------|--------|-----------------------|----------------|---------|
| montant      | float  | > 0 et <= 1 000 000   | fraude         | bool    |
| anciennete   | int    | 0 a 600 (mois)        | probabilite    | float   |
| freq_24h     | int    | 0 a 500               | version_modele | str     |
| nuit         | int    | 0 ou 1                | id_requete     | str     |

Codes : 200 prediction, 401 cle absente ou fausse, 422 donnees invalides, 429 plus de 60 appels par minute.

## Flask et Django (etapes 4 a 9)
| Test         | Flask v1                             | Flask v2                       | Django                                             |
|--------------|--------------------------------------|--------------------------------|----------------------------------------------------|
| Mme Benali   | Fraude probable, 0.8899              | Fraude probable, 0.8899        | Fraude probable, 0,8899 + version et reference     |
| montant = -5 | Transaction normale, 0.0011 (absurde)| Valeur hors bornes : montant   | valeur superieure ou egale a 0.01 exigee           |
| API arretee  | (sans objet)                         | (sans objet)                   | Service de prediction indisponible, reessayez...   |

## Plan de tests (etape 17)
| # | Test               | Obtenu                                                                    | Capture (captures/)       |
|---|--------------------|---------------------------------------------------------------------------|---------------------------|
| 1 | Mme Benali         | Fraude probable, 0.8899, modele 1.0.0, reference                          | rn_etat3_resultat         |
| 2 | montant = -5       | Donnees saisies invalides.                                                | rn_etat4_erreur           |
| 3 | mauvaise cle       | Application non autorisee.                                                | test3_mauvaise_cle        |
| 4 | conteneur arrete   | Pas de connexion au service. / Service de prediction indisponible...      | test4_arrete_*            |
| 5 | API muette         | bouton grise 8,2 s puis Le service ne repond pas, reessayez.              | test5_muette              |
| 6 | sans CORS (web)    | Pas de connexion au service. ; console : blocked by CORS policy           | test6_sans_cors           |
| 7 | Django, montant -5 | refuse par le formulaire, 0 ligne ajoutee au journal                      | test7_django              |
| 8 | mode avion         | Pas de connexion au service. (simule : navigateur hors ligne)             | test8_hors_ligne          |

Test 8 : simule dans le navigateur, pas joue sur un vrai telephone.

## Trace (etape 16)
Reference application : 5262467b  Reference Django : e3f7808b
Lignes du journal : prediction id=5262467b ... proba=0.8899 / prediction id=e3f7808b ... proba=0.8899
