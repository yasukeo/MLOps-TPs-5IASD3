"""Capture de la page Runs de Prefect (etape 14)."""
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    n = p.chromium.launch(); g = n.new_page(viewport={'width': 1360, 'height': 1080}, device_scale_factor=1.5)
    g.goto('http://127.0.0.1:4200/runs', wait_until='load'); g.wait_for_timeout(4000)
    if g.get_by_role('button', name='Skip').count(): g.get_by_role('button', name='Skip').click(); g.wait_for_timeout(800)
    g.screenshot(path='captures/etape14_prefect_runs.png'); n.close()
print('ok')
