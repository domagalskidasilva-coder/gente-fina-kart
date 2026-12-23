"""Tela de celular: deitado e em pe. Servidor em 4391."""
import sys, time
from playwright.sync_api import sync_playwright
S = sys.argv[1]; PO = sys.argv[2] if len(sys.argv) > 2 else '4391'
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist']); er = []
    for n, W, H in (('d', 844, 390), ('p', 390, 844)):
        g = b.new_context(viewport={'width': W, 'height': H}, has_touch=True, is_mobile=True).new_page(); g.on('pageerror', lambda e: er.append(str(e))); g.goto(f'http://localhost:{PO}/?teste'); g.wait_for_function('window.__jogo', timeout=30000); time.sleep(.6); g.screenshot(path=f'{S}/j_{n}1.png'); g.tap('text=Começar a campanha'); time.sleep(.3); g.screenshot(path=f'{S}/j_{n}2.png'); g.tap('.etapas button.forte'); g.wait_for_selector('.fala >> text=Correr', timeout=30000); time.sleep(.3); g.screenshot(path=f'{S}/j_{n}3.png'); g.tap('text=Correr'); g.evaluate('__jogo.auto(false)'); time.sleep(6.2); g.screenshot(path=f'{S}/j_{n}4.png'); print(n, 'velocidade no toque', round(g.evaluate('__jogo.c.eu.v'), 1), 'sobra lateral', g.evaluate('document.documentElement.scrollWidth-innerWidth')); g.evaluate('__jogo.auto(true);__jogo.corre(150)'); g.wait_for_selector('.resultado', timeout=9000); time.sleep(.2); g.screenshot(path=f'{S}/j_{n}5.png'); g.context.close()
    print('ERROS', er)
