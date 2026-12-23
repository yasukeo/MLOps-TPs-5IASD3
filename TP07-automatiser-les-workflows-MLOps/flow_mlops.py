import json, subprocess, yaml
import joblib, pandas as pd
from prefect import flow, task, get_run_logger
@task(retries=2, retry_delay_seconds=10)           # 2 reessais en cas d'echec
def rejouer_pipeline():
    r = subprocess.run(['dvc', 'repro'], capture_output=True, text=True)
    get_run_logger().info(r.stdout[-800:])
    if r.returncode != 0:
        raise RuntimeError(r.stderr[-500:])
    return 'pipeline rejoue'
@task
def lire_metriques():
    return json.load(open('reports/metrics.json'))
@task
def valider(mets):
    seuil = yaml.safe_load(open('params.yaml'))['validation']['seuil_f1']
    if mets['f1'] < seuil:                               # regle de qualite
        raise ValueError(f"F1 {mets['f1']} < seuil {seuil} : modele refuse")
    get_run_logger().info(f"F1 {mets['f1']} >= {seuil} : modele accepte")
    return True
AUTORISEES = {'montant', 'anciennete', 'freq_24h', 'nuit'}   # connues au moment de la decision
@task
def controler_explicabilite(modele='models/model.pkl', donnees='data/transactions.csv'):   # ajout du TP 8, etape 14
    from sklearn.inspection import permutation_importance
    from sklearn.model_selection import train_test_split
    m, df = joblib.load(modele), pd.read_csv(donnees)
    X, y = df.drop(columns='fraude'), df['fraude']
    _, Xte, _, yte = train_test_split(X, y, test_size=0.25, random_state=42)
    r = permutation_importance(m, Xte, yte, scoring='f1', n_repeats=5, random_state=0)
    imp = pd.Series(r.importances_mean, index=X.columns).sort_values(ascending=False)
    interdites = set(imp.index) - AUTORISEES
    if interdites:                                       # garde-fou 1 : variable inconnue a la decision
        raise ValueError(f'variables non autorisees : {sorted(interdites)}')
    part = imp.iloc[0] / imp.clip(lower=0).sum()
    if part > 0.6:                                       # garde-fou 2 : une variable ecrase les autres
        raise ValueError(f'{imp.index[0]} represente {part:.0%} de l importance')
    get_run_logger().info(f'explications plausibles : {imp.index[0]} en tete ({part:.0%})')
@task
def notifier(mets):
    get_run_logger().info(f"NOTIFICATION equipe : nouveau modele F1={mets['f1']}")
@flow(name='reentrainement-fraude', log_prints=True)
def reentrainement():
    rejouer_pipeline()
    mets = lire_metriques()
    valider(mets)
    controler_explicabilite()                            # garde-fou du TP 8
    notifier(mets)
if __name__ == '__main__':
    reentrainement()
