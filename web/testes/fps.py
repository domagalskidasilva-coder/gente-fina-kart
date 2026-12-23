"""Mede quadros por segundo em 1920x1080 em cada pista. Uso: python testes/fps.py pistas(0123) [w h]"""
import sys, time
from playwright.sync_api import sync_playwright
P = sys.argv[1]; W, H = (int(sys.argv[2]), int(sys.argv[3])) if len(sys.argv) > 3 else (1920, 1080)
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist', '--disable-gpu-vsync', '--disable-frame-rate-limit']); g = b.new_page(viewport={'width': W, 'height': H}); g.goto('http://localhost:4391/?teste'); g.wait_for_function('window.__jogo', timeout=40000)
    for i in P: g.evaluate(f'__jogo.prepara({i}); __jogo.larga(); __jogo.auto(true)'); time.sleep(1.2); g.evaluate('__jogo.corre(8)'); time.sleep(.6); print(i, g.evaluate("new Promise(r=>{let n=0,t=performance.now(),a=t,p=0;const f=()=>{n++;const q=performance.now();p=Math.max(p,q-a);a=q;q-t>3000?r([Math.round(n/3),Math.round(p)]):requestAnimationFrame(f)};f()})"), '(fps, pior quadro ms)', g.evaluate('({chamadas:__jogo.info.render.calls,tri:__jogo.info.render.triangles,tex:__jogo.info.memory.textures})'))
