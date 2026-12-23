"""Charge workflows/explication-tp8.ows dans le moteur d'Orange (sans fenetre), l'execute,
verifie les resultats et capture les widgets dans reports/orange_*.png.
A lancer avec le Python d'Orange, depuis le dossier tp8."""
import os, sys, time
os.environ['QT_QPA_PLATFORM'] = 'offscreen'
os.environ['QT_QPA_FONTDIR'] = 'C:/Windows/Fonts'          # sinon aucun texte en mode offscreen
from AnyQt.QtWidgets import QApplication
from AnyQt.QtTest import QTest
app = QApplication(sys.argv)
from orangecanvas.scheme import readwrite
from orangecanvas.registry import WidgetRegistry
from orangewidget.workflow.widgetsscheme import WidgetsScheme
from Orange.canvas import config as oconfig

OWS = os.path.abspath('workflows/explication-tp8.ows')
cfg = oconfig.Config(); reg = WidgetRegistry()
cfg.widget_discovery(reg).run(cfg.widgets_entry_points())
s = WidgetsScheme()
s.set_runtime_env('basedir', os.path.dirname(OWS))
with open(OWS, 'rb') as f:
    readwrite.scheme_load(s, f, registry=reg)

W = {n.title: s.widget_for_node(n) for n in s.nodes}
def occupe():
    return any(getattr(w, 'task', None) is not None for w in W.values()) or s.signal_manager.has_pending()
t0 = time.time()
QTest.qWait(1000)
while occupe() and time.time() - t0 < 300:
    QTest.qWait(250)
QTest.qWait(1500)
print(f'execution terminee en {time.time() - t0:.0f} s')

ds = W['Data Sampler']
print('File -> Data Sampler :', ds.data.domain, '| cible =', ds.data.domain.class_var,
      '| nuit :', type(ds.data.domain['nuit']).__name__, '|', len(ds.data), 'lignes')
print('Benali :', W['File (Mme Benali)'].data)
print('Random Forest :', W['Random Forest'].model)
ep = W['Explain Prediction']
r = ep._OWExplainPrediction__results
ti = ep.target_index
print(f'Explain Prediction (classe {ep.target_index}) : prediction {r.predictions[0][ti]:.2f}, base {r.base_value[ti]:.2f}')
for nom, v in sorted(zip([a.name for a in r.transformed_data.domain.attributes], r.values[ti][0]), key=lambda t: -abs(t[1])):
    print(f'  {nom:10s} {v:+.3f}')
print('Explain Model classe :', W['Explain Model'].target_index)
ice = W['ICE']; print('ICE classe :', ice.target_index, '| variable :', ice.feature)
fi = W['Feature Importance']
print('Feature Importance :', fi.n_repeats, 'permutations')
os.makedirs('reports', exist_ok=True)
for titre, fich in [('Explain Prediction', 'orange_explain_prediction'), ('Explain Model', 'orange_explain_model'),
                    ('ICE', 'orange_ice'), ('Feature Importance', 'orange_feature_importance')]:
    w = W[titre]; w.resize(1000, 620); w.show(); QTest.qWait(1500)
    w.grab().save(f'reports/{fich}.png'); print('capture :', f'reports/{fich}.png')
