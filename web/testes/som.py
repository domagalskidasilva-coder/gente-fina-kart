"""Mede se sai som em cada momento e se ele nao estoura. Servidor em 4391."""
import time
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist', '--autoplay-policy=no-user-gesture-required']); g = b.new_page(); er = []; g.on('pageerror', lambda e: er.append(str(e))); g.goto('http://localhost:4391/?teste'); g.wait_for_function('window.__jogo', timeout=30000); g.click('text=Como jogar'); g.click('text=Voltar'); g.evaluate('window.M=__jogo.som.medidor()')
    def pico(n, s=2.0): print(n, g.evaluate(f'new Promise(r=>{{let m=0,f=performance.now()+{s*1000};const k=setInterval(()=>{{m=Math.max(m,M());if(performance.now()>f){{clearInterval(k);r(+m.toFixed(2))}}}},30)}})'))
    pico('menu')
    for i in range(4): g.evaluate(f'__jogo.prepara({i});__jogo.larga();__jogo.auto(true);__jogo.corre(12)'); pico(f'corrida {i+1}', 3)
    g.evaluate('__jogo.som.alterna()'); time.sleep(.4); pico('mudo', 1); print('ERROS', er)
