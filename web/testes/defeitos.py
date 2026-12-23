"""Cacador de defeitos do carro: fotos de varios lados em situacoes dificeis. Uso: python testes/defeitos.py pasta"""
import sys, time
from playwright.sync_api import sync_playwright
S = sys.argv[1]
V = {'frente_baixo': [0.2, 0.35, 3.6, 34], 'tras': [0.0, 1.0, -4.0, 34], 'cima': [0.01, 6.5, 0.2, 40], 'lado': [-4.2, 0.5, 0.0, 32], 'quina': [2.6, 1.0, 2.8, 34]}
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist']); g = b.new_page(viewport={'width': 800, 'height': 450}); er = []; g.on('pageerror', lambda e: er.append(str(e))); g.goto('http://localhost:4391/?teste'); g.wait_for_function('window.__jogo', timeout=40000); time.sleep(.5)
    def foto(n, v): g.evaluate('v=>{__jogo.vista=v}', v); time.sleep(.28); g.screenshot(path=f'{S}/{n}.png')
    g.evaluate('__jogo.prepara(0); __jogo.larga(); __jogo.auto(true)'); time.sleep(.5)
    for n, v in V.items(): foto('parado_' + n, v)
    g.evaluate('__jogo.corre(7)'); g.evaluate('__jogo.c.eu.turbo=5'); time.sleep(.3); foto('nitro_jogo', None); g.evaluate('__jogo.c.eu.turbo=5'); foto('nitro_tras', V['tras']); g.evaluate('__jogo.c.eu.turbo=5'); foto('nitro_quina', [2.4, 1.2, -4.2, 34])
    g.evaluate('__jogo.prepara(1); __jogo.larga(); __jogo.auto(true); __jogo.corre(14)'); foto('subida_lado', V['lado']); g.evaluate('__jogo.corre(5)'); foto('serra_tras', V['tras'])
    g.evaluate('__jogo.auto(false)'); g.evaluate('(()=>{const k=__jogo.c.eu,p=__jogo.c.pista,q=p.ponto(k.s,p.limite-1.1);k.x=q.x;k.z=q.z;k.ang=k.corpo=q.ang-.12;k.v=k.vx=k.vz=0})()'); time.sleep(.3); foto('mureta_cima', V['cima']); foto('mureta_quina', [-2.6, 1.2, 3.2, 40])
    print('ERROS', er[:5])
