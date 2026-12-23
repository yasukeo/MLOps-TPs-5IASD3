# Fiche modele - detection-fraude (foret du TP 3)
## Usage prevu
Signaler une transaction pour verification humaine. Le client recoit une raison et un contrefactuel.
## Usages exclus
Blocage definitif sans revue humaine (loi 09-08, art. 11). Octroi de credit.
## Donnees
transactions.csv, 5 000 lignes, 11,4 % de fraudes, version DVC du TP 4.
## Performances (test, 1 250 transactions)
F1 0.8636 - precision 0.8769 - rappel 0.8507.
## Explicabilite
SHAP (TreeExplainer) par decision ; graphiques globaux journalises dans MLflow.
Variables les plus influentes : montant, puis anciennete, nuit, freq_24h.
## Equite (groupe A/B fictif du TP)
Fausses alertes : A 1,08 % ; B 2,13 %. Variable proxy identifiee : anciennete.
## Alternatives interpretables mesurees
Logistique + log(montant) : F1 0.8593. EBM : F1 0.8538.
## Limites connues
- Donnees : 4 variables seulement, 5 000 transactions, decoupage aleatoire (pas temporel) :
  la derive dans le temps n'est pas mesuree. Montants > 5 000 MAD rares, predictions peu fiables.
- Equite : les clients recents (< 24 mois) sont penalises via l'anciennete ; un client honnete
  du groupe B a 2 fois plus de risque de fausse alerte (2,13 % contre 1,08 %). Seuil non corrige.
- Explications : LIME est instable sur anciennete et freq_24h (le signe change selon la graine).
  Ne communiquer au client que les causes stables : montant et nuit. SHAP explique le modele,
  pas une cause reelle de fraude.
- Comportement : effet du montant en paliers (~800, 1 500, 2 100 MAD), contournable par
  fractionnement des paiements ; effet de l'anciennete pas strictement decroissant.
- Fuite : toute colonne connue apres la decision (ex. statut_enquete) est interdite ;
  controle automatique par le garde-fou Prefect (TP 8, etape 14).
- Substitut lisible (arbre prof. 3) : seulement 57 % d'accord sur les fraudes de la foret,
  il ne doit pas servir d'explication officielle.
## Revue
Auteurs : Etebbai - revue prevue dans 6 mois (mai 2027).
