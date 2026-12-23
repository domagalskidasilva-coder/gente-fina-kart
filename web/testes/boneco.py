"""Monta um boneco pelo jogo, guarda, recarrega e corre com ele em todas as cameras. Uso: python testes/boneco.py pasta [porta]"""
import sys, time
sys.stdout.reconfigure(encoding='utf-8', line_buffering=True); T0 = time.time()
from playwright.sync_api import sync_playwright
S = sys.argv[1]; PO = sys.argv[2] if len(sys.argv) > 2 else '4391'; ok = []
def ve(n, c, x=''): ok.append(bool(c)); print(f'{time.time()-T0:5.1f}s', 'certo ' if c else 'ERRADO', n, x)
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist', '--mute-audio']); er = []; cx = b.new_context(viewport={'width': 1280, 'height': 720}); g = cx.new_page(); g.on('pageerror', lambda e: er.append(str(e)[:400])); g.on('console', lambda m: er.append(m.text[:300]) if m.type == 'error' else None); J = lambda s: g.evaluate('__jogo.' + s)
    g.goto(f'http://localhost:{PO}/?teste&novo'); g.wait_for_selector('text=Quem vai correr?', timeout=90000); g.wait_for_function('__jogo.figura?.p', timeout=40000); time.sleep(1); g.screenshot(path=f'{S}/b_novo.png'); ve('primeira vez abre a escolha', True)
    g.fill('#m-nome', 'Zé <b>da</b> Rua'); ve('nome limpo', g.input_value('#m-nome') == 'Zé bdab R', g.input_value('#m-nome')); g.fill('#m-nome', 'Zé da Rua')
    g.click('text=Feminino'); g.click('text=Forte'); g.click('[data-p="cor:pele:#80583f"]'); g.click('[data-a="aba:Rosto"]'); g.locator('[data-s=nariz]').fill('8'); time.sleep(1.8); g.screenshot(path=f'{S}/b_rosto.png')
    g.click('[data-a="aba:Cabelo"]'); g.click('text=Trancinhas'); time.sleep(1.6); g.screenshot(path=f'{S}/b_cabelo.png'); g.click('[data-a="aba:Roupa"]'); g.click('text=Macacão'); g.click('[data-p="cor:calca:#f2b32a"]'); time.sleep(1.8); g.screenshot(path=f'{S}/b_roupa.png'); ve('roupa inteira esconde a parte de baixo', g.locator('text=já vem com a parte de baixo').count() == 1); g.click('[data-a="aba:Acessórios"]'); g.click('text=Armação grossa'); time.sleep(.6)
    a = J('figura.gira'); g.mouse.move(300, 400); g.mouse.down(); g.mouse.move(420, 400, steps=5); g.mouse.up(); ve('arrastar gira', J('figura.gira') > a + .8); g.click('text=Começar'); g.wait_for_selector('.marca'); time.sleep(.8); g.screenshot(path=f'{S}/b_inicio.png'); ve('nome na tela inicial', 'Zé da Rua' in g.inner_text('.ficha-piloto')); ve('foto do boneco', g.locator('.ficha-piloto img').get_attribute('src').startswith('data:image'))
    g.reload(); g.wait_for_selector('.marca', timeout=90000); ve('volta igual depois de fechar', 'Zé da Rua' in g.inner_text('.ficha-piloto') and g.evaluate("JSON.parse(localStorage['gfk-eu']).boneco").startswith('1.f.2.'), g.evaluate("localStorage['gfk-eu']")[:80])
    g.evaluate("__jogo.prepara(0)"); time.sleep(.6); g.screenshot(path=f'{S}/b_fala.png'); J('larga()'); J('auto(true)'); J('corre(9)'); time.sleep(.8)
    J('auto(false)')
    for n in ('normal', 'longe', 'capo', 'dentro', 'perto'):
        J('auto(true)'); time.sleep(.9); g.screenshot(path=f'{S}/c_{n}.png'); J('auto(false)'); g.keyboard.press('KeyV'); time.sleep(.25)
    ve('V deu a volta nas cameras', g.evaluate("JSON.parse(localStorage['gfk-config']).camera") == 'normal'); g.keyboard.down('KeyC'); time.sleep(.5); g.screenshot(path=f'{S}/c_tras.png'); g.keyboard.up('KeyC'); time.sleep(.2); g.screenshot(path=f'{S}/c_volta.png')
    J('menu()'); g.click('.ficha-piloto'); g.wait_for_selector('text=Teu piloto'); g.click('[data-a="quem:leo"]'); time.sleep(.6); g.screenshot(path=f'{S}/b_leo.png'); g.click('text=Pronto'); g.wait_for_selector('.marca'); ve('Leonardo de volta', 'Leonardo' in g.inner_text('.ficha-piloto')); ve('sem erros', not er, er[:4]); print(f'{sum(ok)}/{len(ok)}'); b.close()
