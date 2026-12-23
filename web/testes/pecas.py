"""Folhas com todas as pecas do boneco, para conferir a olho. Uso: python testes/pecas.py pasta [m f] [cabelo roupa ...]   (precisa de `npx vite --port 4392`)"""
import sys, time
sys.stdout.reconfigure(encoding='utf-8', line_buffering=True)
from playwright.sync_api import sync_playwright
S = sys.argv[1]; corpos = [c for c in sys.argv[2:] if c in 'mf'] or ['m']; quais = [c for c in sys.argv[2:] if c not in 'mf']
FOLHAS = {
 'cabelo': ("B.PECAS_B.cabelo.map((_,i)=>({corpo:C,peca:{cabelo:i},cor:{cabelo:B.CABELOS[i%7]}}))", "{cols:9,w:210,h:270}"),
 'costas': ("B.PECAS_B.cabelo.map((_,i)=>({corpo:C,peca:{cabelo:i},cor:{cabelo:B.CABELOS[i%7]}}))", "{cols:9,w:210,h:270,giro:2.6}"),
 'cara': ("[...B.PECAS_B.barba.map((_,i)=>({corpo:C,peca:{barba:i}})),...B.PECAS_B.oculos.map((_,i)=>({corpo:C,peca:{oculos:i}})),...B.PECAS_B.chapeu.map((_,i)=>({corpo:C,peca:{chapeu:i,cabelo:C=='m'?3:18}})),...B.PECAS_B.sobr.map((_,i)=>({corpo:C,peca:{sobr:i}})),...B.PELES.map((p,i)=>({corpo:C,cor:{pele:p},olho:i%6}))]", "{cols:9,w:210,h:270}"),
 'roupa': ("[...B.PECAS_B.blusa.map((_,i)=>({corpo:C,peca:{blusa:i,calca:i%4,tenis:i%5}})),...B.PECAS_B.calca.map((_,i)=>({corpo:C,peca:{calca:i,tenis:(i+1)%5}})),...[1,2,3].map(p=>({corpo:C,porte:p}))]", "{cols:10,w:190,h:420,foco:'corpo'}"),
 'dirige': ("[...B.PECAS_B.blusa.map((_,i)=>({corpo:C,peca:{blusa:i,calca:i%4,tenis:i%5}})),...B.PECAS_B.calca.map((_,i)=>({corpo:C,peca:{calca:i,tenis:(i+1)%5}})),...[1,2,3].map(p=>({corpo:C,porte:p}))]", "{cols:10,w:190,h:420,foco:'corpo',anim:'virar',giro:.8,t:.5}"),
 'rosto': ("B.ROSTO.flatMap(([k])=>[-1,1].map(v=>({corpo:C,rosto:{[k]:v}})))", "{cols:8,w:230,h:280}"),
 'sorte': ("Array.from({length:24},()=>B.sorteado())", "{cols:12,w:160,h:380,foco:'corpo'}"),
}
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist', '--mute-audio']); g = b.new_page(viewport={'width': 1920, 'height': 1300}); er = []; g.on('pageerror', lambda e: er.append(str(e)[:400])); g.on('console', lambda m: er.append(m.text[:300]) if m.type == 'error' else None)
    g.goto('http://localhost:4392/testes/pecas.html'); g.wait_for_function('window.pronto', timeout=60000)
    for c in corpos:
        for q in quais or FOLHAS:
            l, o = FOLHAS[q]; t = time.time()
            try: n = g.evaluate(f"(async()=>{{const C='{c}';return await folha({l},{o})}})()"); g.locator('#c').screenshot(path=f'{S}/p_{c}_{q}.png'); print(c, q, len(n), 'triangulos', min(n), max(n), f'{time.time()-t:.1f}s')
            except Exception as e: print('ERRO', c, q, str(e)[:600])
    print('erros', er[:6]); b.close()
