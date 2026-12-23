"""Confere a tela de configuracoes: abre cada aba, mexe em tudo, ve se vale e se fica guardado. Uso: python testes/ajustes.py pasta"""
import sys, time
from playwright.sync_api import sync_playwright
S = sys.argv[1]; PO = sys.argv[2] if len(sys.argv) > 2 else '4391'; ok = 0; n = 0
def certo(t, c, x=''):
    global ok, n; n += 1; ok += bool(c); print('certo ' if c else 'FALHOU', t, x)
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist', '--autoplay-policy=no-user-gesture-required', '--mute-audio']); cx = b.new_context(viewport={'width': 1280, 'height': 720}); g = cx.new_page(); er = []; g.on('pageerror', lambda e: er.append(str(e))); g.on('console', lambda m: er.append(m.text[:300]) if m.type == 'error' else None); g.goto(f'http://localhost:{PO}/?teste'); g.wait_for_function('window.__jogo', timeout=40000); time.sleep(.6)
    C = lambda: g.evaluate("JSON.parse(localStorage.getItem('gfk-config')||'{}')"); g.screenshot(path=f'{S}/a_menu.png'); g.click('[data-a=ajustes]'); time.sleep(.4); pico = "(async()=>{const m=__jogo.som.medidor();let p=0;for(let i=0;i<24;i++){p=Math.max(p,m());await new Promise(r=>setTimeout(r,50))}return p})()"; a = g.evaluate(pico)
    g.screenshot(path=f'{S}/a_som.png'); g.locator('[data-r=geral]').evaluate("e=>{e.value=100;e.dispatchEvent(new Event('input',{bubbles:true}))}"); time.sleep(.3); alto = g.evaluate(pico); g.locator('[data-r=geral]').evaluate("e=>{e.value=0;e.dispatchEvent(new Event('input',{bubbles:true}))}"); time.sleep(.4); zero = g.evaluate(pico); certo('volume muda na hora', alto > a * 2 and zero < .002, f'padrao {a:.3f}, no talo {alto:.3f}, zero {zero:.4f}'); g.locator('[data-r=geral]').evaluate("e=>{e.value=35;e.dispatchEvent(new Event('input',{bubbles:true}))}")
    for aba in ('Gráficos', 'Exibição', 'Jogabilidade'):
        g.click(f'[role=tab]:has-text("{aba}")'); time.sleep(.3); g.screenshot(path=f'{S}/a_{aba[:3]}.png')
        for k in g.evaluate("[...new Set([...document.querySelectorAll('[data-op]')].map(e=>e.dataset.op))]"):
            for i in range(g.locator(f'[data-op={k}]').count()): q = g.locator(f'[data-op={k}]').nth(i); q.click(); time.sleep(.12); v = q.get_attribute('data-v'); certo(f'{k} = {v}', str(C().get(k)).lower() == v and q.get_attribute('aria-checked') == 'true')
        g.click('[data-a=padrao]'); time.sleep(.2)
    g.click('[data-a=volta]'); g.evaluate('__jogo.prepara(0); __jogo.larga(); __jogo.auto(true)'); time.sleep(5); corr = g.evaluate(pico); print('pico na corrida no volume padrao', round(corr, 3)); g.keyboard.press('Minus'); time.sleep(.2); certo('tecla menos baixa', C()['geral'] == 30); g.screenshot(path=f'{S}/a_corrida.png'); g.keyboard.press('m'); time.sleep(.5); certo('tecla M tira o som', g.evaluate(pico) < .002); g.evaluate('__jogo.auto(false)'); g.keyboard.press('Escape'); time.sleep(.4); g.click('[data-a=ajustes]'); time.sleep(.2); certo('abre na pausa', g.locator('.ajustes').count() == 1); g.click('[data-a=volta]'); time.sleep(.8); certo('volta para a pausa', g.locator('[data-a=segue]').count() == 1)
    g.reload(); g.wait_for_function('window.__jogo', timeout=40000); certo('fica guardado', C()['geral'] == 30); g.set_viewport_size({'width': 390, 'height': 780}); time.sleep(.5); g.click('[data-a=ajustes]'); time.sleep(.3); g.screenshot(path=f'{S}/a_cel.png'); certo('sem erros', not er, str(er[:4])); print(f'{ok}/{n}')
from PIL import Image
s = Image.new('RGB', (1920, 1080)); 
for i, f in enumerate(('a_menu', 'a_som', 'a_Grá', 'a_Exi', 'a_Jog', 'a_corrida')): s.paste(Image.open(f'{S}/{f}.png').convert('RGB').resize((640, 360)), ((i % 3)*640, (i//3)*360))
s.paste(Image.open(f'{S}/a_cel.png').convert('RGB').resize((180, 360)), (0, 720)); s.save(f'{S}/ajustes.png')
