import joblib, numpy as np, pandas as pd
from sklearn.metrics import confusion_matrix

COUT_FN, COUT_FP = 1000, 50 # fraude manquee / fausse alerte, en MAD
te = pd.read_csv('data/prepare/test.csv')
m = joblib.load('models/model.pkl')
proba = m.predict_proba(te.drop(columns='fraude'))[:, 1] # probabilite de fraude

def cout(seuil):
    tn, fp, fn, tp = confusion_matrix(te['fraude'], (proba >= seuil).astype(int)).ravel()
    return COUT_FN * fn + COUT_FP * fp, fn, fp

cout_05, fn_05, fp_05 = cout(0.50)
print(f'seuil 0.50 : ({cout_05}, {fn_05}, {fp_05})')

meilleur_seuil = 0.50
meilleur_cout = cout_05
meilleur_fn = fn_05
meilleur_fp = fp_05

for s in np.arange(0.05, 0.96, 0.01):
    c, fn, fp = cout(round(s, 2))
    if c < meilleur_cout:
        meilleur_cout = c
        meilleur_seuil = round(s, 2)
        meilleur_fn = fn
        meilleur_fp = fp

economie = cout_05 - meilleur_cout
print(f'meilleur seuil {meilleur_seuil:.2f} : ({meilleur_cout}, {meilleur_fn}, {meilleur_fp})')
print(f'economie realisee : {economie} MAD ({economie / cout_05:.1%})')

