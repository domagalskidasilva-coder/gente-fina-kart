"""Joga a campanha pela interface: teclado, pausa, derrota, 4 etapas, oficina, taca e progresso guardado. Servidor em 4391."""
import sys, time
sys.stdout.reconfigure(encoding='utf-8', line_buffering=True); sys.stderr.reconfigure(encoding='utf-8'); T0 = time.time()
from playwright.sync_api import sync_playwright
S = sys.argv[1]; PO = sys.argv[2] if len(sys.argv) > 2 else '4391'; ok = []
def ve(n, c, x=''): ok.append(bool(c)); print(f'{time.time()-T0:5.1f}s', 'certo ' if c else 'ERRADO', n, x)
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist', '--autoplay-policy=no-user-gesture-required']); g = b.new_context(viewport={'width': 1280, 'height': 720}).new_page(); er = []; J = lambda s: g.evaluate('__jogo.' + s)
    g.on('pageerror', lambda e: er.append(str(e))); g.on('console', lambda m: er.append(m.text) if m.type in ('error', 'warning') else None); U = f'http://localhost:{PO}/?teste'; g.goto(U); g.wait_for_function('window.__jogo', timeout=30000)
    g.click('text=Como jogar'); g.keyboard.press('Escape'); g.click('text=Começar a campanha'); ve('so a primeira etapa aberta', g.locator('.etapas button:not([disabled])').count() == 1)
    g.keyboard.press('Enter'); g.wait_for_selector('.fala >> text=Correr', timeout=30000); time.sleep(.2); ve('Enter abre a etapa', J('modo') == 'voo'); g.keyboard.press('Enter'); time.sleep(.2); ve('Enter larga', J('modo') == 'corrida')
    g.wait_for_function('__jogo.c.t > -0.6', timeout=9000); g.keyboard.down('ArrowUp'); time.sleep(2.2); a = J('c.eu.ang'); v = J('c.eu.v'); ve('acelera no teclado', v > 12, round(v, 1)); g.keyboard.down('ArrowRight'); time.sleep(.25); ve('vira para a direita', J('c.eu.ang') < a - .03); g.keyboard.down('Space'); time.sleep(.3); ve('derrapa', J('c.eu.deriva') == 1); g.keyboard.up('Space'); g.keyboard.up('ArrowRight')
    J("c.eu.item='turbo'"); g.keyboard.press('e'); time.sleep(.1); ve('usa o item', J('c.eu.item') is None or J('c.eu.item') == '', J('c.eu.turbo')); g.keyboard.press('Escape'); time.sleep(.1); t0 = J('c.t'); time.sleep(.4); ve('pausa para o tempo', J('modo') == 'pausa' and J('c.t') == t0); g.keyboard.press('Escape'); time.sleep(.3); ve('volta da pausa', J('modo') == 'corrida' and J('c.t') > t0); g.keyboard.up('ArrowUp')
    J('auto(false)'); g.evaluate('__jogo.corre(420)'); 
    g.evaluate('for(let i=0;i<8&&!__jogo.c.eu.chegou;i++){__jogo.auto(true);__jogo.corre(60)}'); g.wait_for_selector('.resultado', timeout=9000); ve('parado perde', 'Pra passar' in g.inner_text('.resultado'), J('c.eu.pos')); g.screenshot(path=f'{S}/j_perdeu.png'); ve('derrota nao libera', J('prog.liberada') == 0 and J('prog.derrotas.bairro') == 1)
    g.click('text=Correr de novo')
    for i in range(4):
        for tent in range(9):
            J('auto(true)'); g.evaluate('__jogo.corre(170)'); g.wait_for_selector('.resultado', timeout=9000)
            if J('prog.liberada') > i: break
            g.click('text=Correr de novo'); g.wait_for_selector('.resultado', state='detached')
        ve(f'etapa {i+1} vencida', J('prog.liberada') == i + 1, f"tentativas {tent+1}, {J('prog.moedas')} moedas")
        if i == 1: g.click('.resultado >> text=Mapa'); g.click('text=Galpão'); n = J('prog.moedas'); g.click('text=Peças'); g.click('.peca button:not([disabled]) >> nth=0'); ve('oficina cobra e melhora', J('prog.moedas') < n and sum(J('prog.carros.ferrari.pecas').values()) == 1); g.screenshot(path=f'{S}/j_oficina.png'); g.click('text=Voltar'); g.screenshot(path=f'{S}/j_mapa2.png'); g.click('.etapas button.forte'); g.click('.fala >> text=Correr')
        elif i == 2:
            g.click('.resultado >> text=Galpão'); g.click('text=Peças')
            while g.locator('.peca button:not([disabled])').count(): g.click('.peca button:not([disabled]) >> nth=0')
            print('      pecas para a final', J('prog.carros.ferrari.pecas')); g.click('text=Voltar'); g.click('.etapas button.forte'); g.click('.fala >> text=Correr')
        elif i < 2: g.click('text=Próxima etapa'); g.click('.fala >> text=Correr')
    g.click('text=Receber a taça', timeout=4000); time.sleep(1); ve('tela da taca', J('modo') == 'final'); g.screenshot(path=f'{S}/j_final.png'); antes = J('prog'); g.goto(U); g.wait_for_function('window.__jogo', timeout=30000); ve('progresso guardado ao reabrir', J('prog') == antes and J('prog.taca')); ve('sem erros no navegador', not er, er[:4]); print(f'{sum(ok)}/{len(ok)}')
