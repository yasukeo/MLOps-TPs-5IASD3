import os
import sys
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
import yaml
import json
import pickle
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.metrics import f1_score, precision_score, recall_score, accuracy_score, ConfusionMatrixDisplay

def evaluer_modele(params_path="params.yaml"):
    if not os.path.exists(params_path) and os.path.exists(os.path.join("..", params_path)):
        params_path = os.path.join("..", params_path)

    with open(params_path, "r", encoding="utf-8") as f:
        config = yaml.safe_load(f)["evaluer"]

    seuil_f1 = float(config.get("seuil_f1", 0.75))

    # Chemins
    test_path = os.path.join("data", "prepare", "test.csv")
    if not os.path.exists(test_path) and os.path.exists(os.path.join("..", test_path)):
        test_path = os.path.join("..", test_path)

    model_path = os.path.join("models", "model.pkl")
    if not os.path.exists(model_path) and os.path.exists(os.path.join("..", model_path)):
        model_path = os.path.join("..", model_path)

    print(f"[EVALUER] Chargement du jeu de test : {test_path}")
    df_test = pd.read_csv(test_path)
    X_test = df_test.drop(columns=["cible_generique"])
    y_test = df_test["cible_generique"].astype(int)

    print(f"[EVALUER] Chargement du modele : {model_path}")
    with open(model_path, "rb") as f:
        modele = pickle.load(f)

    y_pred = modele.predict(X_test)

    f1 = float(f1_score(y_test, y_pred, pos_label=1))
    prec = float(precision_score(y_test, y_pred, pos_label=1))
    rec = float(recall_score(y_test, y_pred, pos_label=1))
    acc = float(accuracy_score(y_test, y_pred))

    statut = "accepte" if f1 >= seuil_f1 else "refuse"

    metrics = {
        "f1_score": round(f1, 4),
        "precision": round(prec, 4),
        "rappel": round(rec, 4),
        "accuracy": round(acc, 4),
        "seuil_f1": seuil_f1,
        "statut": statut
    }

    reports_dir = os.path.join("reports")
    if not os.path.exists(reports_dir) and os.path.exists(os.path.join("..", reports_dir)):
        reports_dir = os.path.join("..", reports_dir)
    os.makedirs(reports_dir, exist_ok=True)

    metrics_path = os.path.join(reports_dir, "metrics.json")
    with open(metrics_path, "w", encoding="utf-8") as f:
        json.dump(metrics, f, indent=4)

    # Matrice de confusion
    fig, ax = plt.subplots(figsize=(6, 5))
    disp = ConfusionMatrixDisplay.from_predictions(
        y_test, y_pred,
        display_labels=["Princeps (0)", "Générique (1)"],
        cmap="Blues",
        ax=ax
    )
    ax.set_title(f"Matrice de Confusion (F1={f1:.4f} | {statut.upper()})", fontsize=11, fontweight="bold")
    plt.tight_layout()
    confusion_path = os.path.join(reports_dir, "confusion.png")
    fig.savefig(confusion_path, dpi=120)
    plt.close(fig)

    print(f"[EVALUER] F1={f1:.4f} | Prec={prec:.4f} | Rec={rec:.4f} | Seuil={seuil_f1} -> Statut={statut.upper()}")
    print(f"[EVALUER] Metriques sauvegardees : {metrics_path}")
    print(f"[EVALUER] Matrice de confusion   : {confusion_path}")

    return metrics, metrics_path, confusion_path

if __name__ == "__main__":
    evaluer_modele()

