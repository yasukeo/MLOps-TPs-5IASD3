"""Captures d'ecran du TP 9 (Python 3.14 global + Playwright).
  python capturer.py terminal <nom> "<titre>"   -> captures/<nom>.png depuis captures/<nom>.txt
  python capturer.py swagger                     -> captures/etape07_swagger_docs.png
"""
import html, pathlib, re, sys
from playwright.sync_api import sync_playwright

ICI = pathlib.Path(__file__).parent
GABARIT = """<!doctype html><meta charset="utf-8"><style>
body{margin:0;padding:18px;background:#e9edf2;font-family:'Segoe UI',sans-serif}
.fen{display:inline-block;min-width:860px;max-width:1500px;border-radius:8px;overflow:hidden;
     box-shadow:0 6px 24px rgba(0,0,0,.25);background:#0c0c0c}
.barre{background:#1f1f1f;color:#ddd;font-size:13px;padding:8px 14px;display:flex;gap:8px;align-items:center}
.barre i{width:11px;height:11px;border-radius:50%;display:inline-block}
pre{margin:0;padding:14px 18px 18px;color:#cccccc;font:13.5px/1.42 'Cascadia Mono',Consolas,monospace;
    white-space:pre-wrap;word-break:break-all}
.cmd{color:#f9f1a5}.ok{color:#16c60c}.err{color:#e74856}
</style><div class="fen"><div class="barre"><i style="background:#e74856"></i><i style="background:#f9f1a5"></i>
<i style="background:#16c60c"></i>&nbsp; Windows PowerShell &mdash; {titre}</div><pre>{corps}</pre></div>"""


def colorer(ligne):
    e = html.escape(ligne)
    if ligne.startswith('PS '):
        return f'<span class="cmd">{e}</span>'
    if any(m in ligne for m in ('0.8899', 'successfully', 'Ready', '1/1', 'erreurs: 0', 'FINISHED')):
        return f'<span class="ok">{e}</span>'
    if any(m in ligne for m in ('Error', 'ERROR', 'CrashLoopBackOff', 'error:', 'Failed', 'Unhealthy')):
        return f'<span class="err">{e}</span>'
    return e


def terminal(nom, titre):
    texte = (ICI / f'{nom}.txt').read_text(encoding='utf-8-sig')
    texte = re.sub(r'\n[ \t]*\n(?:[ \t]*\n)+', '\n\n', texte).strip('\n')   # pas de double ligne vide
    corps = '\n'.join(colorer(l) for l in texte.splitlines())
    page_html = GABARIT.replace('{titre}', html.escape(titre)).replace('{corps}', corps)
    with sync_playwright() as p:
        nav = p.chromium.launch()
        page = nav.new_page(viewport={'width': 1560, 'height': 400}, device_scale_factor=1.5)
        page.set_content(page_html)
        page.locator('.fen').screenshot(path=str(ICI / f'{nom}.png'))
        nav.close()
    print('capture :', ICI / f'{nom}.png')


def swagger():
    corps = '{\n  "montant": %s,\n  "anciennete": 30,\n  "freq_24h": 4,\n  "nuit": 1\n}' % MONTANT
    with sync_playwright() as p:
        nav = p.chromium.launch()
        page = nav.new_page(viewport={'width': 1300, 'height': 900}, device_scale_factor=1.5)
        page.goto(URL_DOCS, wait_until='networkidle')
        bloc = page.locator(OPERATION)
        bloc.locator('.opblock-summary').click()
        bloc.get_by_role('button', name='Try it out').click()
        bloc.locator('textarea.body-param__text').fill(corps)
        bloc.get_by_role('button', name='Execute').click()
        bloc.locator('.live-responses-table .response-col_description pre').first.wait_for()
        page.wait_for_timeout(800)
        print('reponse affichee :', bloc.locator('.live-responses-table .response-col_description pre').first.inner_text())
        page.evaluate("document.querySelector('textarea.body-param__text').style.height='130px'")
        page.wait_for_timeout(300)
        haut = bloc.bounding_box()                           # du titre "POST /predict"...
        bas = bloc.locator('.live-responses-table').bounding_box()   # ...a la reponse du serveur
        y0 = haut['y'] + page.evaluate('window.scrollY')
        y1 = bas['y'] + bas['height'] + page.evaluate('window.scrollY') + 12
        page.screenshot(path=str(ICI / SORTIE), full_page=True,
                        clip={'x': haut['x'], 'y': y0, 'width': haut['width'], 'height': y1 - y0})
        nav.close()
    print('capture :', ICI / SORTIE)


# TP 10 : route /v1/predict ; usage : python capturer.py swagger <montant> <fichier.png>
URL_DOCS = 'http://localhost:8000/docs'
OPERATION = '#operations-default-predict_v1_predict_post'
MONTANT, SORTIE = 1800, 'swagger.png'

if __name__ == '__main__':
    if sys.argv[1] == 'terminal':
        terminal(sys.argv[2], sys.argv[3])
    else:
        MONTANT, SORTIE = sys.argv[2], sys.argv[3]
        swagger()
