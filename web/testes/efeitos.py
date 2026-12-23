"""Fotos dos efeitos: nitro, derrapagem, mureta, terra, objetos voando. Uso: python testes/efeitos.py pasta"""
import sys, time
from playwright.sync_api import sync_playwright
S = sys.argv[1]; N = []
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist', '--autoplay-policy=no-user-gesture-required']); g = b.new_page(viewport={'width': 960, 'height': 540}); er = []; g.on('pageerror', lambda e: er.append(str(e))); g.on('console', lambda m: er.append(m.text[:300]) if m.type == 'error' else None); g.goto('http://localhost:4391/?teste'); g.wait_for_function('window.__jogo', timeout=40000); time.sleep(.4)
    def foto(n): g.screenshot(path=f'{S}/{n}.png'); N.append(n)
    def pista(i, seg): g.evaluate(f'__jogo.prepara({i}); __jogo.larga(); __jogo.auto(true); __jogo.corre({seg})')
    pista(0, 9.5); time.sleep(.5); g.evaluate('__jogo.c.eu.turbo=1.6; __jogo.c.eventos.push({tipo:"turbo",k:__jogo.c.eu,nivel:2})'); time.sleep(.12); foto('nitro_0'); time.sleep(.35); foto('nitro_1'); g.evaluate('__jogo.c.eu.turbo=3; __jogo.vista=[2.2,1.0,-4.2,38]'); time.sleep(.4); foto('nitro_lado'); g.evaluate('__jogo.vista=null')
    pista(3, 8); time.sleep(.5); g.evaluate('__jogo.c.eu.turbo=2.5; __jogo.c.eventos.push({tipo:"turbo",k:__jogo.c.eu,nivel:2})'); time.sleep(.5); foto('nitro_noite')
    pista(1, 6); t = time.time(); k = 0
    while time.time()-t < 14 and k < 3:
        if g.evaluate('__jogo.c.eu.deriva&&__jogo.c.eu.carga>'+['.45', '1.0', '1.7'][k]): foto(f'deriva_{k}'); k += 1
        time.sleep(.03)
    g.evaluate('__jogo.auto(false)'); poe = lambda s, lat, da, v: g.evaluate(f'(()=>{{const k=__jogo.c.eu,p=__jogo.c.pista,q=p.ponto({s},{lat}),a=q.ang+({da});Object.assign(k,{{x:q.x,z:q.z,y:q.y,ar:false,ang:a,corpo:a,vx:Math.sin(a)*{v},vz:Math.cos(a)*{v},v:{v},deriva:0,guin:0,i:p.idx({s}),s:{s},lat:{lat}}});__jogo.auto(false)}})()')
    poe(110, 5.5, -.35, 24); time.sleep(.22); foto('mureta'); time.sleep(.3); foto('mureta_raspa'); poe(120, 6.6, 0, 22); time.sleep(.35); foto('terra')
    g.evaluate('__jogo.prepara(0); __jogo.larga(); __jogo.auto(true); __jogo.corre(5)'); time.sleep(.2); L = g.evaluate('__jogo.c.soltos.map(o=>{const r=__jogo.c.pista.projeta(o.x,o.z);return [o.tipo,r.s,r.lat]})'); vis = set()
    for tp, s, lat in L:
        if tp in vis: continue
        vis.add(tp); poe(s-7, lat, 0, 22); time.sleep(.10); foto('antes_'+tp); time.sleep(.42); foto('voa_'+tp)
    print(N); print('soltos', len(L), {t: sum(x[0] == t for x in L) for t in vis}, 'ERROS', er[:6])
from PIL import Image
W = 640; s = Image.new('RGB', (W*3, 360*((len(N)+2)//3)))
for k, f in enumerate(N): s.paste(Image.open(f'{S}/{f}.png').convert('RGB').resize((W, 360)), ((k % 3)*W, (k//3)*360))
s.save(f'{S}/folha.png')
