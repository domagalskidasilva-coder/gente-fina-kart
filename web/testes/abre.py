"""Abre o jogo e mostra qualquer erro. Uso: python testes/abre.py [endereco]"""
import sys, time
from playwright.sync_api import sync_playwright
U = sys.argv[1] if len(sys.argv) > 1 else 'http://localhost:4391/?teste'
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist']); g = b.new_page(viewport={'width': 960, 'height': 540}); er = []; g.on('pageerror', lambda e: er.append(str(e)+(e.stack or '')[:500])); g.on('console', lambda m: er.append(m.text[:400]) if m.type in ('error', 'warning') else None); g.on('requestfailed', lambda r: er.append('FALHOU '+r.url)); g.goto(U)
    try: g.wait_for_function('window.__jogo', timeout=25000); print('abriu')
    except Exception: print('NAO ABRIU', g.inner_text('body')[:300])
    print(er[:6])
