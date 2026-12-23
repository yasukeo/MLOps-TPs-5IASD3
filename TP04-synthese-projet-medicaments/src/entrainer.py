import os
import sys
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
import yaml
import pickle
import pandas as pd
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import HistGradientBoostingClassifier

def entrainer_modele(params_path="params.yaml", algo_override=None):
    if not os.path.exists(params_path) and os.path.exists(os.path.join("..", params_path)):
        params_path = os.path.join("..", params_path)

    with open(params_path, "r", encoding="utf-8") as f:
        config = yaml.safe_load(f)["entrainer"]

    algo_nom = algo_override if algo_override else config.get("algorithme", "hist_gradient_boosting")
    random_state = int(config.get("random_state", 42))

    train_path = os.path.join("data", "prepare", "train.csv")
    if not os.path.exists(train_path) and os.path.exists(os.path.join("..", train_path)):
        train_path = os.path.join("..", train_path)

    print(f"[ENTRAINER] Chargement des donnees train : {train_path}")
    df_train = pd.read_csv(train_path)

    X_train = df_train.drop(columns=["cible_generique"])
    y_train = df_train["cible_generique"].astype(int)

    print(f"[ENTRAINER] Algorithme selectionne : '{algo_nom}'")

    if algo_nom == "hist_gradient_boosting":
        hgb_cfg = config.get("hist_gradient_boosting", {})
        modele = HistGradientBoostingClassifier(
            max_iter=int(hgb_cfg.get("max_iter", 150)),
            max_depth=int(hgb_cfg.get("max_depth", 8)),
            learning_rate=float(hgb_cfg.get("learning_rate", 0.1)),
            random_state=random_state
        )
    elif algo_nom == "decision_tree":
        dt_cfg = config.get("decision_tree", {})
        modele = DecisionTreeClassifier(
            max_depth=int(dt_cfg.get("max_depth", 10)),
            min_samples_split=int(dt_cfg.get("min_samples_split", 10)),
            random_state=random_state
        )
    elif algo_nom == "logistic_regression":
        lr_cfg = config.get("logistic_regression", {})
        modele = Pipeline([
            ("scaler", StandardScaler()),
            ("clf", LogisticRegression(
                max_iter=int(lr_cfg.get("max_iter", 1000)),
                solver=str(lr_cfg.get("solver", "lbfgs")),
                random_state=random_state
            ))
        ])
    else:
        raise ValueError(f"Algorithme inconnu : {algo_nom}")

    modele.fit(X_train, y_train)

    models_dir = os.path.join("models")
    if not os.path.exists(models_dir) and os.path.exists(os.path.join("..", models_dir)):
        models_dir = os.path.join("..", models_dir)
    os.makedirs(models_dir, exist_ok=True)

    model_out = os.path.join(models_dir, "model.pkl")
    with open(model_out, "wb") as f:
        pickle.dump(modele, f)

    print(f"[ENTRAINER] Modele sauvegarde avec succes dans : {model_out}")
    return model_out, algo_nom

if __name__ == "__main__":
    entrainer_modele()
