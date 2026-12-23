"""Fotos das telas do menu. Uso: python testes/telas_menu.py pasta"""
import sys, time
from playwright.sync_api import sync_playwright
S = sys.argv[1]
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist']); g = b.new_page(viewport={'width': 1366, 'height': 768}); er = []; g.on('pageerror', lambda e: er.append(str(e))); g.on('console', lambda m: er.append(m.text) if m.type in ('error', 'warning') else None); g.add_init_script('window.kartApp={sair(){},cheia(){}}'); g.goto('http://localhost:4391/?teste'); g.wait_for_function('window.__jogo', timeout=40000); time.sleep(1); g.screenshot(path=f'{S}/m0.png')
    g.click('text=Créditos'); time.sleep(.2); g.screenshot(path=f'{S}/m1.png'); g.click('text=Voltar'); g.click('text=Começar a campanha'); time.sleep(.4); g.screenshot(path=f'{S}/m2.png'); g.keyboard.press('Enter'); g.wait_for_selector('.fala >> text=Correr', timeout=30000); time.sleep(.6); g.screenshot(path=f'{S}/m3.png'); print('ERROS', er)
