"""Tira fotos do painel da corrida com item, escudo e alerta em cada carro. Uso: python testes/hud.py pasta [porta]"""
import sys, time
sys.stdout.reconfigure(encoding='utf-8', line_buffering=True)
from playwright.sync_api import sync_playwright
S = sys.argv[1]; PO = sys.argv[2] if len(sys.argv) > 2 else '4391'
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist', '--mute-audio']); g = b.new_page(viewport={'width': 1280, 'height': 720}); er = []; g.on('pageerror', lambda e: er.append(str(e)[:400])); J = lambda s: g.evaluate('__jogo.' + s)
    g.goto(f'http://localhost:{PO}/?teste'); g.wait_for_selector('.marca', timeout=90000)
    for i, (carro, item) in enumerate([('ferrari', 'turbo'), ('porsche', 'pneu'), ('urus', 'oleo'), ('f1', 'buzina')]):
        g.evaluate(f"(()=>{{const j=__jogo;j.prog.carros['{carro}']||={{}};j.prog.carro='{carro}'}})()"); g.evaluate(f'__jogo.prepara({i % 4})'); J('larga()'); J('auto(true)'); J('corre(12)'); g.evaluate(f"(()=>{{const k=__jogo.c.eu;k.item='{item}';k.roleta=0;if({i}==2)k.escudo=5}})()"); J('auto(false)'); time.sleep(.5); g.screenshot(path=f'{S}/h_{carro}.png'); J('menu()')
    print('erros', er[:4]); b.close()
