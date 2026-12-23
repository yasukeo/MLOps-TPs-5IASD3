import os
import sys
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
import yaml
import pandas as pd
from sklearn.model_selection import train_test_split
from preparation_donnees import transformer_donnees

def preparer_donnees(params_path="params.yaml"):
    if not os.path.exists(params_path) and os.path.exists(os.path.join("..", params_path)):
        params_path = os.path.join("..", params_path)

    with open(params_path, "r", encoding="utf-8") as f:
        config = yaml.safe_load(f)["preparer"]

    test_size = float(config.get("test_size", 0.25))
    random_state = int(config.get("random_state", 42))

    data_raw_path = os.path.join("data", "brut", "ref-des-medicaments-cnops-2014.xlsx")
    if not os.path.exists(data_raw_path) and os.path.exists(os.path.join("..", data_raw_path)):
        data_raw_path = os.path.join("..", data_raw_path)

    print(f"[PREPARER] Lecture du referentiel brut : {data_raw_path}")
    df_brut = pd.read_excel(data_raw_path, engine="openpyxl")

    X, y = transformer_donnees(df_brut, inclure_cible=True)

    # Concatener variables et cible pour persistance CSV
    df_complet = X.copy()
    df_complet["cible_generique"] = y.values

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=test_size, random_state=random_state, stratify=y
    )

    df_train = df_complet.loc[X_train.index]
    df_test = df_complet.loc[X_test.index]

    out_dir = os.path.join("data", "prepare")
    if not os.path.exists(out_dir) and os.path.exists(os.path.join("..", out_dir)):
        out_dir = os.path.join("..", out_dir)
    os.makedirs(out_dir, exist_ok=True)

    train_path = os.path.join(out_dir, "train.csv")
    test_path = os.path.join(out_dir, "test.csv")

    df_train.to_csv(train_path, index=False)
    df_test.to_csv(test_path, index=False)

    print(f"[PREPARER] Ensemble d'entrainement sauvegarde : {train_path} ({df_train.shape[0]} lignes)")
    print(f"[PREPARER] Ensemble de test sauvegarde         : {test_path} ({df_test.shape[0]} lignes)")

    assert df_train.shape[0] == 4437, f"Attendu 4 437 lignes, obtenu {df_train.shape[0]}"
    assert df_test.shape[0] == 1480, f"Attendu 1 480 lignes, obtenu {df_test.shape[0]}"
    return train_path, test_path

if __name__ == "__main__":
    preparer_donnees()

