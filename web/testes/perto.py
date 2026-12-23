"""Fotos de perto do carro e do piloto durante a corrida. Uso: python testes/perto.py pasta pista(0-3) [segundos]"""
import sys, time
from playwright.sync_api import sync_playwright
S, i, seg = sys.argv[1], int(sys.argv[2]), float(sys.argv[3]) if len(sys.argv) > 3 else 9
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist']); g = b.new_page(viewport={'width': 960, 'height': 540}); er = []; g.on('pageerror', lambda e: er.append(str(e))); g.on('console', lambda m: er.append(m.text) if m.type in ('error', 'warning') else None); g.goto('http://localhost:4391/?teste'); g.wait_for_function('window.__jogo', timeout=40000); time.sleep(1); g.screenshot(path=f'{S}/p_menu.png')
    g.evaluate(f'__jogo.prepara({i}); __jogo.larga(); __jogo.auto(true)'); time.sleep(.6); g.screenshot(path=f'{S}/p_larga.png'); g.evaluate(f'__jogo.corre({seg})')
    for n, v in (('tras', None), ('frente', [0.5, 1.5, 3.4, 30]), ('lado', [-3.6, 1.1, 0.4, 32])): g.evaluate('v => { __jogo.vista = v; }', v); time.sleep(.5); g.screenshot(path=f'{S}/p_{n}.png')
    print(g.evaluate('({chamadas:__jogo.info.render.calls,tri:__jogo.info.render.triangles})'), 'ERROS', er[:6])
