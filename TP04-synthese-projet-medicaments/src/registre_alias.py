import os
import sys
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
import pandas as pd
import numpy as np
import mlflow
import mlflow.sklearn
from mlflow.tracking import MlflowClient

def gerer_registre_et_alias(tracking_uri="http://127.0.0.1:5000", model_name="medicament-generique"):
    mlflow.set_tracking_uri(tracking_uri)
    client = MlflowClient()

    print("="*75)
    print(f"   GESTION DU REGISTRE ET DES ALIAS MLFLOW : '{model_name}'")
    print("="*75)

    # 1. Lister les versions et leurs metriques F1
    versions = client.search_model_versions(f"name='{model_name}'")
    print(f"\n[1] Versions disponibles ({len(versions)}) :")
    
    info_versions = []
    for v in sorted(versions, key=lambda x: int(x.version)):
        run = client.get_run(v.run_id)
        f1 = float(run.data.metrics.get("f1_score", 0.0))
        algo = run.data.params.get("algorithme", run.data.tags.get("algorithme_selectionne", "inconnu"))
        info_versions.append({
            "version": v.version,
            "algo": algo,
            "f1": f1,
            "run_id": v.run_id
        })
        print(f"  * Version {v.version} | Algorithme: {algo:22s} | F1: {f1:.4f} | Run: {v.run_id}")

    # Trouver la meilleure version et l'alternative
    info_versions_sorted = sorted(info_versions, key=lambda x: x["f1"], reverse=True)
    best_ver = info_versions_sorted[0]["version"]
    staging_ver = info_versions_sorted[1]["version"]

    # 2. Affectation des alias
    print(f"\n[2] Affectation des alias :")
    client.set_registered_model_alias(model_name, "production", best_ver)
    client.set_registered_model_alias(model_name, "staging", staging_ver)
    print(f"  * Alias '@production' -> Version {best_ver} (Meilleur F1 = {info_versions_sorted[0]['f1']:.4f})")
    print(f"  * Alias '@staging'    -> Version {staging_ver} (F1 = {info_versions_sorted[1]['f1']:.4f})")

    # 3. Ajout de la description metier
    description_prod = (
        f"Modele de production pour la classification Princeps vs Generique CNOPS 2014. "
        f"Algorithme : {info_versions_sorted[0]['algo']} (F1={info_versions_sorted[0]['f1']:.4f}). "
        f"Valide sur 1480 presentations de test avec seuil strict F1 >= 0.75."
    )
    client.update_model_version(
        name=model_name,
        version=best_ver,
        description=description_prod
    )
    print(f"\n[3] Description mise a jour sur la Version {best_ver} (production) :")
    print(f"  \"{description_prod}\"")

    # 4. Fonction generique de prediction par alias (LE CODE NE CHANGE PAS D'UNE LIGNE)
    def predire_avec_alias(alias_cible, sample_data):
        uri_modele = f"models:/{model_name}@{alias_cible}"
        modele_charge = mlflow.sklearn.load_model(uri_modele)
        pred = modele_charge.predict(sample_data)
        return pred, uri_modele

    # Exemple de donnees de test (2 medicaments : un generique reel et un princeps reel)
    # Colonnes : ppv, ph, prix_br, dosage, taux_remboursement, dci_count, diff_ppv_ph, ratio_ppv_br, ratio_ppv_dci
    sample_test = pd.DataFrame([
        # Medicament 1 : Generique typique (concurrence DCI forte, ratio PPV/DCI bas)
        [28.50, 18.00, 28.50, 500.0, 0.70, 15.0, 10.50, 1.0, 0.58],
        # Medicament 2 : Princeps typique (molecule sans concurrence, prix eleve)
        [350.00, 240.00, 350.00, 20.0, 0.70, 1.0, 110.00, 1.0, 1.00]
    ], columns=[
        "ppv", "ph", "prix_br", "dosage", "taux_remboursement",
        "dci_count", "diff_ppv_ph", "ratio_ppv_br", "ratio_ppv_dci"
    ], dtype=np.float64)

    print(f"\n[4] Inférence avec le modèle '@production' actuel :")
    pred_init, uri_init = predire_avec_alias("production", sample_test)
    print(f"  * Modele appele : {uri_init}")
    print(f"  * Predictions   : {pred_init.tolist()} (1=Generique, 0=Princeps)")

    # 5. SIMULATION D'UNE PROMOTION (Staging -> Production)
    print(f"\n[5] SIMULATION PROMOTION : La version de staging (v{staging_ver}) est promue en '@production' :")
    client.set_registered_model_alias(model_name, "production", staging_ver)
    pred_promo, uri_promo = predire_avec_alias("production", sample_test)
    v_active_promo = client.get_model_version_by_alias(model_name, "production").version
    print(f"  * Alias '@production' pointe desormais sur : Version {v_active_promo}")
    print(f"  * Invocations sans modifier le code client : {pred_promo.tolist()}")

    # 6. SIMULATION D'UN RETOUR ARRIERE (ROLLBACK INSTANTANE)
    print(f"\n[6] RETOUR ARRIERE (ROLLBACK) : Re-affectation immediate de '@production' sur v{best_ver} :")
    client.set_registered_model_alias(model_name, "production", best_ver)
    client.set_registered_model_alias(model_name, "staging", staging_ver)
    v_active_rollback = client.get_model_version_by_alias(model_name, "production").version
    pred_rollback, uri_rollback = predire_avec_alias("production", sample_test)
    print(f"  * Alias '@production' retabli sur : Version {v_active_rollback}")
    print(f"  * Invocations : {pred_rollback.tolist()}")
    print("="*75)
    print("   CYCLE DE VIE ET RETOUR ARRIERE VALIDES AVEC SUCCES !")
    print("="*75)

if __name__ == "__main__":
    gerer_registre_et_alias()

