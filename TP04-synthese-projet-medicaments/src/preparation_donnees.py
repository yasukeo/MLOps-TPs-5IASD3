import pandas as pd
import numpy as np

def transformer_donnees(df_brut, inclure_cible=True):
    """
    Fonction unique de transformation du referentiel brut en tableau numerique.
    Utilisee a la fois pour l'exploration, l'entrainement et le pipeline d'inference.
    
    Variables retenues (toutes au format float64 / double) :
    1. ppv : Prix public de vente
    2. ph : Prix hopital
    3. prix_br : Prix servant de base au remboursement
    4. dosage : Dosage numerique extrait de DOSAGE1
    5. taux_remboursement : Taux de remboursement decimal (ex. 0.70 ou 0.0)
    6. dci_count : Nombre de presentations commercialisees pour la meme molecule (DCI1)
    7. diff_ppv_ph : Ecart entre prix public et prix hopital (PPV - PH)
    8. ratio_ppv_br : Ratio entre prix public et base de remboursement (PPV / PRIX_BR)
    9. ratio_ppv_dci : Ratio du prix par rapport au prix median de la molecule (PPV / mediane(PPV_DCI))
    """
    df = df_brut.copy()
    
    # 1. Taux de remboursement (texte -> decimal)
    # Remplacement des textes '70%' par 0.70 et '0%' par 0.0
    if "TAUX_REMBOURSEMENT" in df.columns:
        taux = df["TAUX_REMBOURSEMENT"].astype(str).str.rstrip("%").str.strip()
        taux_num = pd.to_numeric(taux, errors="coerce").fillna(0.0) / 100.0
    else:
        taux_num = pd.Series(0.0, index=df.index)
        
    # 2. Nettoyage et conversion des prix (PPV, PH, PRIX_BR)
    # Les prix dans les fichiers texte/CSV/XLSX peuvent contenir des virgules, tirets ou espaces
    for col_prix in ["PPV", "PH", "PRIX_BR"]:
        if col_prix in df.columns:
            val_clean = (df[col_prix].astype(str)
                         .str.replace(r"\s+", "", regex=True)
                         .str.replace(",", ".")
                         .str.replace("-", ""))
            df[col_prix] = pd.to_numeric(val_clean, errors="coerce").fillna(0.0).astype(float)
        else:
            df[col_prix] = 0.0

    # 3. Dosage : extraction numerique securisee
    if "DOSAGE1" in df.columns:
        dosage_clean = df["DOSAGE1"].astype(str).str.replace(",", ".").str.extract(r"(\d+(?:\.\d+)?)")[0]
        dosage_num = pd.to_numeric(dosage_clean, errors="coerce").fillna(0.0).astype(float)
    else:
        dosage_num = pd.Series(0.0, index=df.index)

    # 4. Feature Engineering
    # Variable 1 : Concurrence sur la molecule (nb de presentations partageant la meme DCI1)
    if "DCI1" in df.columns:
        dci_str = df["DCI1"].fillna("INCONNUE").astype(str).str.upper().str.strip()
        dci_count = dci_str.groupby(dci_str).transform("count").astype(float)
        
        # Variable 2 : Positionnement prix par rapport a la molecule
        ppv_median_dci = df.groupby(dci_str)["PPV"].transform("median")
        ratio_ppv_dci = np.where(ppv_median_dci > 0, df["PPV"] / ppv_median_dci, 1.0).astype(float)
    else:
        dci_count = pd.Series(1.0, index=df.index)
        ratio_ppv_dci = pd.Series(1.0, index=df.index)

    # Variable 3 : Marge commerciale / ecart PPV - PH
    diff_ppv_ph = (df["PPV"] - df["PH"]).astype(float)

    # Variable 4 : Ratio PPV / PRIX_BR (protection contre division par zero)
    ratio_ppv_br = np.where(df["PRIX_BR"] > 0, df["PPV"] / df["PRIX_BR"], 1.0).astype(float)

    # Assemblage de la matrice de variables X (toutes strictement en float64 / double)
    X = pd.DataFrame({
        "ppv": df["PPV"].values,
        "ph": df["PH"].values,
        "prix_br": df["PRIX_BR"].values,
        "dosage": dosage_num.values,
        "taux_remboursement": taux_num.values,
        "dci_count": dci_count.values,
        "diff_ppv_ph": np.asarray(diff_ppv_ph, dtype=np.float64),
        "ratio_ppv_br": np.asarray(ratio_ppv_br, dtype=np.float64),
        "ratio_ppv_dci": np.asarray(ratio_ppv_dci, dtype=np.float64)
    }, index=df.index, dtype=np.float64)

    if inclure_cible and "PRINCEPS_GENERIQUE" in df.columns:
        # Cible binaire : 1 pour Generique ('G'), 0 pour Princeps ('P')
        y = (df["PRINCEPS_GENERIQUE"].astype(str).str.strip().str.upper() == "G").astype(np.int64)
        return X, y
        
    return X
