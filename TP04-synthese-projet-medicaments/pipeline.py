import os
import sys
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
import json
import yaml
import pickle
import pandas as pd
import mlflow
import mlflow.sklearn

from src.preparer import preparer_donnees
from src.entrainer import entrainer_modele
from src.evaluer import evaluer_modele

import argparse

def executer_pipeline(params_path="params.yaml", tracking_uri="http://127.0.0.1:5000", experiment_name="medicaments-pipeline", algo_override=None):
    if "MLFLOW_RUN_ID" not in os.environ:
        mlflow.set_tracking_uri(tracking_uri)
        mlflow.set_experiment(experiment_name)

    with open(params_path, "r", encoding="utf-8") as f:
        params_complets = yaml.safe_load(f)

    if algo_override:
        params_complets["entrainer"]["algorithme"] = algo_override

    algo_nom = params_complets["entrainer"].get("algorithme", "hist_gradient_boosting")
    seuil_f1 = float(params_complets["evaluer"].get("seuil_f1", 0.75))
    modele_nom_registre = params_complets["evaluer"].get("modele_nom", "medicament-generique")

    print("\n" + "="*70)
    print(f"   DEMARRAGE PIPELINE MLFLOW : {experiment_name.upper()}")
    print(f"   Algorithme : {algo_nom} | Seuil validation F1 : {seuil_f1}")
    print("="*70)

    # 1. Verification d'un run actif existant (cas de `mlflow run`)
    current_run = mlflow.active_run()
    run_context = current_run if current_run else mlflow.start_run(run_name=f"pipeline-{algo_nom}")

    with run_context as parent_run:
        parent_id = parent_run.info.run_id
        print(f"[PARENT RUN] ID : {parent_id}")

        # Etape 1 : Preparer (Run enfant 1)
        with mlflow.start_run(run_name="1-preparer", nested=True) as run_prep:
            print("\n--- Etape 1 : Preparation des donnees ---")
            train_path, test_path = preparer_donnees(params_path=params_path)
            mlflow.log_params(params_complets["preparer"])
            mlflow.log_param("train_path", train_path)
            mlflow.log_param("test_path", test_path)
            print(f"[ENFANT 1] Run ID : {run_prep.info.run_id}")

        # Etape 2 : Entrainer (Run enfant 2)
        with mlflow.start_run(run_name="2-entrainer", nested=True) as run_train:
            print("\n--- Etape 2 : Entrainement du modele ---")
            model_path, algo_used = entrainer_modele(params_path=params_path, algo_override=algo_nom)
            mlflow.log_params(params_complets["entrainer"])
            mlflow.log_param("model_saved_path", model_path)
            print(f"[ENFANT 2] Run ID : {run_train.info.run_id}")

        # Etape 3 : Evaluer (Run enfant 3)
        with mlflow.start_run(run_name="3-evaluer", nested=True) as run_eval:
            print("\n--- Etape 3 : Evaluation et garde-fou ---")
            metrics, metrics_path, confusion_path = evaluer_modele(params_path=params_path)
            for k, v in metrics.items():
                if isinstance(v, (int, float)):
                    mlflow.log_metric(k, v)
            mlflow.log_artifact(confusion_path)
            mlflow.log_artifact(metrics_path)
            print(f"[ENFANT 3] Run ID : {run_eval.info.run_id}")

        # Remontee sur le Run Parent
        print("\n--- Agregation sur le Run Parent ---")
        mlflow.log_params(params_complets["preparer"])
        mlflow.log_params(params_complets["entrainer"])
        mlflow.log_param("seuil_f1_requis", seuil_f1)
        for k, v in metrics.items():
            if isinstance(v, (int, float)):
                mlflow.log_metric(k, v)

        mlflow.log_artifact(confusion_path)
        mlflow.log_artifact(metrics_path)
        mlflow.set_tag("pipeline", "medicaments-cnops")
        mlflow.set_tag("source", "data.gov.ma")
        mlflow.set_tag("algorithme_selectionne", algo_nom)

        f1_obtenu = metrics["f1_score"]

        # REGLE DE VALIDATION
        if f1_obtenu >= seuil_f1:
            print("\n" + "="*70)
            print(f" -> VALIDATION REUSSIE : F1 = {f1_obtenu:.4f} >= {seuil_f1} (Seuil franchi)")
            print("="*70)
            mlflow.set_tag("statut", "accepte")
            mlflow.set_tag("validation", "reussie")

            # Chargement du modele pour enregistrement au registre
            with open(model_path, "rb") as f:
                modele = pickle.load(f)

            df_test = pd.read_csv(test_path)
            X_sample = df_test.drop(columns=["cible_generique"]).head(5)
            y_sample = modele.predict(X_sample)
            signature = mlflow.models.infer_signature(X_sample, y_sample)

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
                input_example=X_sample,
                registered_model_name=modele_nom_registre,
                skops_trusted_types=trusted_types
            )
            print(f"-> Modele enregistre avec succes au registre sous le nom : '{modele_nom_registre}'")
            return 0
        else:
            print("\n" + "!"*70)
            print(f" -> GARDE-FOU DECLENCHE : F1 = {f1_obtenu:.4f} < {seuil_f1} (Seuil non atteint)")
            print(f" -> Modele REFUSE : AUCUN enregistrement au registre.")
            print("!"*70)
            mlflow.set_tag("statut", "refuse")
            mlflow.set_tag("validation", "echec")
            mlflow.set_tag("motif_refus", f"F1_score_{f1_obtenu:.4f}_inferieur_au_seuil_{seuil_f1}")
            sys.exit(1)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Pipeline MLOps Medicaments CNOPS")
    parser.add_argument("--algorithme", type=str, default=None, help="Algorithme a utiliser (optionnel)")
    parser.add_argument("--params", type=str, default="params.yaml", help="Fichier de configuration params.yaml")
    args, unknown = parser.parse_known_args()

    code = executer_pipeline(params_path=args.params, algo_override=args.algorithme)
    sys.exit(code if code is not None else 0)
