"""Fotografa de perto o rosto nas peles escuras. Uso: python testes/rosto_escuro.py pasta porta"""
import sys, base64
from playwright.sync_api import sync_playwright
S, PO = sys.argv[1:3]
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist', '--mute-audio']); g = b.new_page(viewport={'width': 1280, 'height': 1000}); g.on('pageerror', lambda e: print('ERRO', str(e)[:300])); g.goto(f'http://localhost:{PO}/?teste'); g.wait_for_function('window.__jogo', timeout=90000); g.wait_for_selector('.marca', timeout=60000)
    r = g.evaluate("""async()=>{const {vesteBoneco,PADRAO_B,PELES}=await import('/src/boneco.js');const o=[];for(const corpo of ['m','f'])for(const i of [3,4,5,6,7]){const b=structuredClone(PADRAO_B);b.corpo=corpo;b.cor.pele=PELES[i];const v=await vesteBoneco(b);o.push(__jogo.retrato(v));v.solta()}return o}"""); g.set_content('<body style="margin:0;background:#445;display:grid;grid-template-columns:repeat(5,256px);grid-auto-rows:256px">'+''.join(f'<img src="{x}" width=256>' for x in r)); g.screenshot(path=f'{S}/escuro.png', clip={'x': 0, 'y': 0, 'width': 1280, 'height': 512}); b.close()
