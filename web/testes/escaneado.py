"""Confere se a pessoa escaneada larga, corre e aparece no resultado. Servidor em 4391."""
import sys, time
from playwright.sync_api import sync_playwright
S = sys.argv[1]
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist']); g = b.new_page(viewport={'width': 1280, 'height': 720}); er = []; g.on('pageerror', lambda e: er.append(str(e))); g.goto('http://localhost:4391/?teste'); g.wait_for_function('window.__jogo', timeout=30000)
    g.evaluate('__jogo.prepara(0);__jogo.larga();__jogo.auto(true)'); time.sleep(1.2); print('na largada:', g.evaluate('__jogo.c.karts.map(k=>k.id).join(" ")')); g.screenshot(path=f'{S}/j_esc1.png'); g.evaluate('__jogo.corre(170)'); g.wait_for_selector('.resultado', timeout=9000); time.sleep(.4); g.screenshot(path=f'{S}/j_esc2.png'); print(g.inner_text('.ordem').replace('\n', ' ')); print('ERROS', er)
