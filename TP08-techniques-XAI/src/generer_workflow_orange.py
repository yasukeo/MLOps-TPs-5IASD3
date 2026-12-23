"""Genere workflows/explication-tp8.ows (etape 12) avec l'API de schema d'Orange.
A lancer avec le Python d'Orange, depuis le dossier tp8 :
  & "$env:LOCALAPPDATA\Programs\Orange\python.exe" src\generer_workflow_orange.py
"""
import os, io
from orangecanvas.scheme import Scheme, SchemeNode, SchemeLink
from orangecanvas.scheme import readwrite
from orangecanvas.registry import WidgetRegistry
from orangewidget.settings import Context
from orangewidget.utils.filedialogs import RecentPath
from Orange.canvas import config as oconfig
from Orange.data import ContinuousVariable as C, DiscreteVariable as D

TP8 = os.path.abspath('.')
SORTIE = os.path.join(TP8, 'workflows', 'explication-tp8.ows')

# --- registre des widgets installes (Orange + add-on Explain)
cfg = oconfig.Config()
reg = WidgetRegistry()
cfg.widget_discovery(reg).run(cfg.widgets_entry_points())
def desc(q): return reg.widget(q)

def chemin(nom):                       # absolu + relatif au workflow (../data/...)
    return RecentPath(abspath=os.path.join(TP8, 'data', nom).replace('\\', '/'),
                      prefix='basedir', relpath='../data/' + nom, title='')

# --- reglages des widgets
VARS = (('montant', 2), ('anciennete', 2), ('freq_24h', 2), ('nuit', ['0', '1']), ('fraude', ['0', '1']))
ctx_file = Context(attributes=VARS, class_vars=(), metas=(), modified_variables=[],
                   values={'__version__': 1, 'variables': [], 'domain_editor': {'variables': [
                       ['montant', C, 0, '', True], ['anciennete', C, 0, '', True],
                       ['freq_24h', C, 0, '', True], ['nuit', D, 0, '0, 1', True],
                       ['fraude', D, 1, '0, 1', True]]}})          # fraude : role 1 = target
file_tx = {'__version__': 1, 'source': 0, 'recent_paths': [chemin('transactions.csv')],
           'recent_urls': [], 'url': '', 'sheet_names': {}, 'domain_editor': {},
           'controlAreaVisible': True, 'context_settings': [ctx_file]}
file_benali = {'__version__': 1, 'source': 0, 'recent_paths': [chemin('benali.csv')],
               'recent_urls': [], 'url': '', 'sheet_names': {}, 'domain_editor': {},
               'controlAreaVisible': True, 'context_settings': []}
sampler = {'__version__': 2, 'sampling_type': 0, 'sampleSizePercentage': 75, 'stratify': True,
           'use_seed': True, 'replacement': False, 'compatibility_mode': False,
           'number_of_folds': 10, 'selectedFold': 1, 'sampleSizeNumber': 1,
           'sampleSizeSqlPercentage': 0.1, 'sampleSizeSqlTime': 1, 'sql_dl': False,
           'controlAreaVisible': True}
foret = {'__version__': 1, 'n_estimators': 100, 'use_random_state': True, 'auto_apply': True,
         'class_weight': False, 'index_output': 0, 'learner_name': '', 'max_depth': 3,
         'max_features': 5, 'min_samples_split': 5, 'use_max_depth': False,
         'use_max_features': False, 'use_min_samples_split': True, 'controlAreaVisible': True}
cible1 = lambda: Context(classes=('0', '1'), values={'target_index': 1, '__version__': 1})
explain_model = {'__version__': 1, 'show_legend': True, 'context_settings': [cible1()]}
explain_pred = {'__version__': 1, 'stripe_len': 10, 'context_settings': [cible1()]}
ice = {'__version__': 1, 'centered': True, 'show_mean': True, 'order_by_importance': False,
       'auto_send': True, 'context_settings': [Context(
           attributes=(('montant', 2), ('anciennete', 2), ('freq_24h', 2), ('nuit', 1)),
           class_vars=(('fraude', 1),), metas=(),
           values={'feature': ('montant', 102), 'target_index': (1, -2),
                   'color_var': (None, -2), '__version__': 1})]}
importance = {'__version__': 1, 'n_repeats': 5}

# --- noeuds (positions proches de la capture du sujet)
s = Scheme(title='TP 8 - Explication sans code (Mme Benali)',
           description='Etape 12 : Random Forest + widgets Explain (SHAP, ICE, permutation).')
def noeud(q, titre, pos, props):
    n = SchemeNode(desc(q), title=titre, position=pos, properties=props)
    s.add_node(n); return n
n_file = noeud('Orange.widgets.data.owfile.OWFile', 'File', (100, 220), file_tx)
n_ds = noeud('Orange.widgets.data.owdatasampler.OWDataSampler', 'Data Sampler', (260, 220), sampler)
n_rf = noeud('Orange.widgets.model.owrandomforest.OWRandomForest', 'Random Forest', (440, 90), foret)
n_fi = noeud('orangecontrib.explain.widgets.owpermutationimportance.OWPermutationImportance',
             'Feature Importance', (720, 60), importance)
n_em = noeud('orangecontrib.explain.widgets.owexplainmodel.OWExplainModel', 'Explain Model',
             (720, 180), explain_model)
n_ice = noeud('orangecontrib.explain.widgets.owice.OWICE', 'ICE', (720, 300), ice)
n_ben = noeud('Orange.widgets.data.owfile.OWFile', 'File (Mme Benali)', (480, 420), file_benali)
n_ep = noeud('orangecontrib.explain.widgets.owexplainprediction.OWExplainPrediction',
             'Explain Prediction', (720, 420), explain_pred)

def lien(a, sortie, b, entree):
    o = next(c for c in a.output_channels() if c.name == sortie)
    i = next(c for c in b.input_channels() if c.name == entree)
    s.add_link(SchemeLink(a, o, b, i))
lien(n_file, 'Data', n_ds, 'Data')
lien(n_ds, 'Data Sample', n_rf, 'Data')
for n in (n_fi, n_em, n_ice, n_ep):
    lien(n_rf, 'Model', n, 'Model')
for n in (n_fi, n_em, n_ice):
    lien(n_ds, 'Remaining Data', n, 'Data')
lien(n_ds, 'Data Sample', n_ep, 'Background Data')
lien(n_ben, 'Data', n_ep, 'Data')

os.makedirs(os.path.dirname(SORTIE), exist_ok=True)
with open(SORTIE, 'wb') as f:
    readwrite.scheme_to_ows_stream(s, f, pretty=True, pickle_fallback=True)
print('workflow ecrit :', SORTIE)
