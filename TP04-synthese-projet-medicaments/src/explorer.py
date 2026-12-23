import pandas as pd

def explorer_donnees(fichier="data/brut/ref-des-medicaments-cnops-2014.xlsx"):
    print("=" * 60)
    print("      EXPLORATION DU REFERENTIEL MEDICAMENTS CNOPS")
    print("=" * 60)
    
    # Chargement
    df = pd.read_excel(fichier)
    
    # 1. Dimensions
    print(f"\n1. Dimensions du jeu de donnees :")
    print(f"   {df.shape[0]} lignes et {df.shape[1]} colonnes.")
    
    # 2. Liste des colonnes
    print(f"\n2. Liste des colonnes ({len(df.columns)}) :")
    for col in df.columns:
        print(f"   - {col} ({df[col].dtype})")
        
    # 3. Valeurs manquantes par colonne
    print(f"\n3. Valeurs manquantes par colonne :")
    manquantes = df.isnull().sum()
    for col, nb in manquantes.items():
        if nb > 0:
            print(f"   - {col} : {nb} valeurs manquantes ({nb / len(df):.2%})")
    if (manquantes == 0).all():
        print("   Aucune valeur manquante.")
        
    # 4. Repartition de la cible
    print(f"\n4. Repartition de la variable cible (PRINCEPS_GENERIQUE) :")
    repart_cible = df["PRINCEPS_GENERIQUE"].value_counts()
    for cat, nb in repart_cible.items():
        nom_cat = "Princeps (original)" if cat == "P" else "Generique (copie)"
        print(f"   - {cat} ({nom_cat}) : {nb} ({nb / len(df):.1%})")
        
    # 5. Repartition des taux de remboursement
    print(f"\n5. Repartition des taux de remboursement (TAUX_REMBOURSEMENT) :")
    repart_taux = df["TAUX_REMBOURSEMENT"].value_counts()
    for taux, nb in repart_taux.items():
        print(f"   - {taux} : {nb} ({nb / len(df):.1%})")
        
    # 6. Statistiques du prix public de vente (PPV)
    print(f"\n6. Statistiques du Prix Public de Vente (PPV) en DH :")
    print(f"   - Minimum : {df['PPV'].min():.2f} DH")
    print(f"   - Mediane : {df['PPV'].median():.2f} DH")
    print(f"   - Moyenne : {df['PPV'].mean():.2f} DH")
    print(f"   - Maximum : {df['PPV'].max():.2f} DH")
    print(f"   - Ecart-type : {df['PPV'].std():.2f} DH")
    
    # 7. Nombre de molecules differentes (DCI1)
    nb_dci = df["DCI1"].nunique()
    print(f"\n7. Nombre de molecules distinctes (DCI1) :")
    print(f"   {nb_dci} molecules uniques recensees.")
    print("=" * 60)

if __name__ == "__main__":
    explorer_donnees()

