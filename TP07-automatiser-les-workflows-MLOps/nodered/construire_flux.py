"""Construit les flux Node-RED des etapes 7 et 8 et les deploie (POST /flows).

Usage : python nodered/construire_flux.py <id du deploiement Prefect>
"""
import json, os, sys, urllib.request

DEPLOIEMENT = sys.argv[1]
ICI = os.path.dirname(os.path.abspath(__file__))
ALERTES = os.path.join(os.path.dirname(ICI), 'reports', 'alertes.log')


def debug(id_, z, nom, x, y, statut=False):
    return {"id": id_, "type": "debug", "z": z, "name": nom, "active": True, "tosidebar": True,
            "console": False, "tostatus": statut, "complete": "payload", "targetType": "msg",
            "statusVal": "payload", "statusType": "auto", "x": x, "y": y, "wires": []}


def change(id_, z, nom, valeur, type_valeur, x, y, sorties):
    return {"id": id_, "type": "change", "z": z, "name": nom,
            "rules": [{"t": "set", "p": "payload", "pt": "msg", "to": valeur, "tot": type_valeur}],
            "x": x, "y": y, "wires": [sorties]}


def requete(id_, z, nom, url, x, y, sorties):
    return {"id": id_, "type": "http request", "z": z, "name": nom, "method": "POST", "ret": "obj",
            "paytoqs": "ignore", "url": url, "tls": "", "persist": False, "proxy": "",
            "insecureHTTPParser": False, "authType": "", "senderr": False, "headers": [],
            "x": x, "y": y, "wires": [sorties]}


def inject(id_, z, nom, charge, repeter, x, y, sorties):
    return {"id": id_, "type": "inject", "z": z, "name": nom, "props": [{"p": "payload"}],
            "repeat": repeter, "crontab": "", "once": False, "onceDelay": 0.1, "topic": "",
            "payload": charge, "payloadType": "json", "x": x, "y": y, "wires": [sorties]}


# --- Flux 1 : relancer le reentrainement d'un clic (etape 7) ---
t1 = "f1_onglet"
flux1 = [
    {"id": t1, "type": "tab", "label": "Réentraîner d'un clic", "disabled": False, "info": ""},
    inject("f1_inject", t1, "Lancer le réentraînement", "{}", "", 160, 100, ["f1_http"]),
    requete("f1_http", t1, "Prefect : créer une exécution",
            f"http://127.0.0.1:4200/api/deployments/{DEPLOIEMENT}/create_flow_run", 300, 160, ["f1_resume"]),
    change("f1_resume", t1, "Résumé",
           "'Exécution ' & payload.name & ' créée, état : ' & payload.state.name", "jsonata",
           480, 100, ["f1_debug"]),
    debug("f1_debug", t1, "Réponse de Prefect", 660, 160, statut=True),
]

# --- Flux 2 : surveiller le modele en service (etape 8) ---
t2 = "f2_onglet"
transaction = json.dumps({"dataframe_records": [
    {"montant": 8500.0, "anciennete": 3, "freq_24h": 9, "nuit": 1}]})
flux2 = [
    {"id": t2, "type": "tab", "label": "Surveiller le modèle", "disabled": False, "info": ""},
    inject("f2_inject", t2, "Toutes les 10 s", transaction, "10", 140, 140, ["f2_http"]),
    requete("f2_http", t2, "Modèle : /invocations", "http://127.0.0.1:8101/invocations",
            340, 140, ["f2_switch"]),
    {"id": "f2_switch", "type": "switch", "z": t2, "name": "Fraude prédite ?",
     "property": "payload.predictions[0]", "propertyType": "msg",
     "rules": [{"t": "eq", "v": "1", "vt": "num"}, {"t": "eq", "v": "0", "vt": "num"}],
     "checkall": "true", "repair": False, "outputs": 2, "x": 540, "y": 140,
     "wires": [["f2_alerte_msg"], ["f2_normal"]]},
    change("f2_alerte_msg", t2, "Message d'alerte", "Transaction suspecte : 8500 MAD la nuit", "str",
           740, 100, ["f2_alerte_fraude"]),
    debug("f2_alerte_fraude", t2, "Alerte fraude", 930, 100, statut=True),
    debug("f2_normal", t2, "Transaction normale", 750, 180),
    {"id": "f2_catch", "type": "catch", "z": t2, "name": "Erreur d'appel", "scope": ["f2_http"],
     "uncaught": False, "x": 140, "y": 280, "wires": [["f2_horodater"]]},
    change("f2_horodater", t2, "Horodater l'incident",
           "$now() & ' ALERTE service du modele indisponible : ' & error.message", "jsonata",
           360, 280, ["f2_alerte_service", "f2_fichier"]),
    debug("f2_alerte_service", t2, "Alerte service", 590, 240, statut=True),
    {"id": "f2_fichier", "type": "file", "z": t2, "name": "reports/alertes.log",
     "filename": ALERTES, "filenameType": "str", "appendNewline": True, "createDir": True,
     "overwriteFile": "false", "encoding": "none", "x": 600, "y": 320, "wires": [[]]},
]

flux = flux1 + flux2
json.dump(flux, open(os.path.join(ICI, 'flows.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
req = urllib.request.Request('http://127.0.0.1:1880/flows', data=json.dumps(flux).encode('utf-8'),
                             headers={'Content-Type': 'application/json',
                                      'Node-RED-Deployment-Type': 'full'}, method='POST')
print('deploiement Node-RED :', urllib.request.urlopen(req).status)
