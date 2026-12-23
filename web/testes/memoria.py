"""Troca de etapa varias vezes e mede a memoria. Servidor em 4391."""
import time
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist', '--enable-precise-memory-info']); g = b.new_page(viewport={'width': 1280, 'height': 720}); caiu = []; g.on('crash', lambda: caiu.append(1)); g.goto('http://localhost:4391/?teste'); g.wait_for_function('window.__jogo', timeout=30000); cdp = g.context.new_cdp_session(g)
    for v in range(20):
        g.evaluate(f'__jogo.prepara({v % 4});__jogo.larga()'); time.sleep(.45)
        if v % 4 == 3: cdp.send('HeapProfiler.collectGarbage'); print(v + 1, 'trocas', g.evaluate('({geos:__jogo.info.memory.geometries,texturas:__jogo.info.memory.textures,heapMB:Math.round(performance.memory.usedJSHeapSize/1e6)})'), flush=True)
    print('caiu' if caiu else 'nao caiu')
