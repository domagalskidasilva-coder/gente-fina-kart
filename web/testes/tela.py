"""Abre o jogo de verdade e tira fotos. Uso: python testes/tela.py pasta cena1,cena2 [larg alt]  (servidor em 4391)"""
import sys, time
from playwright.sync_api import sync_playwright
S, quais = sys.argv[1], sys.argv[2].split(','); W, H = (int(sys.argv[3]), int(sys.argv[4])) if len(sys.argv) > 4 else (1280, 720)
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist', '--autoplay-policy=no-user-gesture-required']); cx = b.new_context(viewport={'width': W, 'height': H}, has_touch=W < 1000, is_mobile=W < 1000); g = cx.new_page(); er = []
    g.on('pageerror', lambda e: er.append(str(e))); g.on('console', lambda m: er.append(m.text) if m.type in ('error', 'warning') else None); g.goto('http://localhost:4391/?teste'); g.wait_for_function('window.__jogo', timeout=30000); time.sleep(1)
    foto = lambda n: g.screenshot(path=f'{S}/j_{n}.png')
    if 'menu' in quais: foto('menu'); g.click('text=campanha'); time.sleep(.4); foto('mapa')
    for i, n in enumerate(('bairro', 'serra', 'praia', 'centro')):
        if n not in quais: continue
        g.evaluate(f'__jogo.prepara({i})'); time.sleep(.9); foto(n + '_voo'); g.evaluate('__jogo.larga(); __jogo.auto(true)'); time.sleep(1.2); foto(n + '_largada'); g.evaluate('__jogo.corre(9)'); time.sleep(1.3); foto(n + '_a'); g.evaluate('__jogo.corre(14)'); time.sleep(1.2); foto(n + '_b')
        print(n, g.evaluate("new Promise(r=>{let n=0,t=performance.now();const f=()=>{n++;performance.now()-t>1500?r(Math.round(n/1.5)):requestAnimationFrame(f)};f()})"), 'fps', g.evaluate('({chamadas:__jogo.info.render.calls,tri:__jogo.info.render.triangles,geos:__jogo.info.memory.geometries})'))
    if 'fim' in quais:
        g.evaluate('__jogo.prepara(0);__jogo.larga();__jogo.auto(true);__jogo.corre(130)'); time.sleep(4.2); foto('fim'); g.evaluate('__jogo.final()'); time.sleep(1); foto('final')
    print('ERROS', er[:8])
