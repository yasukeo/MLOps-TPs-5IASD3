import os
import sys
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
import time
import pandas as pd
import numpy as np
import mlflow
import mlflow.sklearn
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.linear_model import LogisticRegression
from sklearn.neighbors import KNeighborsClassifier
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.metrics import f1_score, precision_score, recall_score, accuracy_score
import matplotlib.pyplot as plt

from preparation_donnees import transformer_donnees

def executer_comparaison(tracking_uri="http://127.0.0.1:5000", experiment_name="medicaments-exploration"):
    mlflow.set_tracking_uri(tracking_uri)
    mlflow.set_experiment(experiment_name)

    # 1. Chargement des donnees brutes
    data_path = os.path.join("data", "brut", "ref-des-medicaments-cnops-2014.xlsx")
    if not os.path.exists(data_path):
        data_path = os.path.join("..", "data", "brut", "ref-des-medicaments-cnops-2014.xlsx")
    
    print(f"Chargement des donnees depuis : {data_path}")
    df_brut = pd.read_excel(data_path, engine="openpyxl")
    X, y = transformer_donnees(df_brut, inclure_cible=True)

    # 2. Decoupage strict (25% test, random_state=42)
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.25, random_state=42, stratify=y
    )
    print(f"Dimensions Decoupage : Train={X_train.shape[0]} lignes, Test={X_test.shape[0]} lignes")

    # 3. Definition des 4 algorithmes (3 familles differentes, SANS RandomForest ni LightGBM)
    modeles = {
        "Regression Logistique": {
            "famille": "Modele Lineaire",
            "pipeline": Pipeline([
                ("scaler", StandardScaler()),
                ("clf", LogisticRegression(max_iter=1000, random_state=42))
            ]),
            "params": {"solver": "lbfgs", "max_iter": 1000, "avec_scaler": True}
        },
        "k-Plus Proches Voisins": {
            "famille": "Plus Proches Voisins",
            "pipeline": Pipeline([
                ("scaler", StandardScaler()),
                ("clf", KNeighborsClassifier(n_neighbors=5))
            ]),
            "params": {"n_neighbors": 5, "avec_scaler": True}
        },
        "Arbre de Decision": {
            "famille": "Arbre de Decision Seul",
            "pipeline": DecisionTreeClassifier(max_depth=10, min_samples_split=10, random_state=42),
            "params": {"max_depth": 10, "min_samples_split": 10, "avec_scaler": False}
        },
        "Hist Gradient Boosting": {
            "famille": "Boosting de Gradient",
            "pipeline": HistGradientBoostingClassifier(max_iter=150, max_depth=8, random_state=42),
            "params": {"max_iter": 150, "max_depth": 8, "avec_scaler": False}
        }
    }

    resultats = []

    print("\n" + "="*70)
    print("   DEBUT DU BENCHMARK DES ALGORITHMES DANS MLFLOW")
    print("="*70)

    for nom, config in modeles.items():
        with mlflow.start_run(run_name=nom) as run:
            t0 = time.time()
            modele = config["pipeline"]
            modele.fit(X_train, y_train)
            duree_sec = time.time() - t0

            # Predictions
            y_pred = modele.predict(X_test)

            # Metriques sur le test set (classe 1 = Generique)
            f1 = float(f1_score(y_test, y_pred, pos_label=1))
            prec = float(precision_score(y_test, y_pred, pos_label=1))
            rec = float(recall_score(y_test, y_pred, pos_label=1))
            acc = float(accuracy_score(y_test, y_pred))

            # Journalisation des parametres
            mlflow.log_param("algorithme", nom)
            mlflow.log_param("famille", config["famille"])
            mlflow.log_param("nb_variables", X.shape[1])
            mlflow.log_param("test_size", 0.25)
            mlflow.log_param("random_state", 42)
            for k, v in config["params"].items():
                mlflow.log_param(k, v)

            # Journalisation des metriques
            mlflow.log_metric("f1_score", f1)
            mlflow.log_metric("precision", prec)
            mlflow.log_metric("rappel", rec)
            mlflow.log_metric("accuracy", acc)
            mlflow.log_metric("duree_sec", duree_sec)

            # Journalisation des tags imposes
            mlflow.set_tag("dataset", "medicaments-cnops-2014")
            mlflow.set_tag("source", "data.gov.ma")
            mlflow.set_tag("famille_algo", config["famille"])

            # Journalisation du modele avec signature explicite
            signature = mlflow.models.infer_signature(X_train.head(5), modele.predict(X_train.head(5)))
            trusted_types = [
                "sklearn.metrics._dist_metrics.EuclideanDistance64",
                "sklearn.neighbors._kd_tree.KDTree",
                "sklearn.tree._tree.Tree",
                "sklearn.ensemble._hist_gradient_boosting.predictor.TreePredictor",
                "numpy.dtype",
                "numpy.core.multiarray.scalar"
            ]
            mlflow.sklearn.log_model(
                modele,
                name="model",
                signature=signature,
                input_example=X_train.head(5),
                skops_trusted_types=trusted_types
            )

            print(f"[{nom:25s}] F1: {f1:.4f} | Prec: {prec:.4f} | Rec: {rec:.4f} | Duree: {duree_sec*1000:.1f}ms | RunID: {run.info.run_id}")

            resultats.append({
                "Algorithme": nom,
                "Famille": config["famille"],
                "F1-Score": f1,
                "Precision": prec,
                "Rappel": rec,
                "Exactitude": acc,
                "Duree (s)": round(duree_sec, 4),
                "Run ID": run.info.run_id
            })

    df_res = pd.DataFrame(resultats)
    print("\n" + "="*70)
    print("   TABLEAU RECAPITULATIF DE LA COMPARAISON")
    print("="*70)
    print(df_res.to_string(index=False))
    
    return df_res

if __name__ == "__main__":
    executer_comparaison()
