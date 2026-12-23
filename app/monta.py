"""Monta o aplicativo: Electron oficial + jogo pronto (web/dist).
  python app/monta.py                 atualiza aplicativo/Gente Fina Kart (o jogo precisa estar fechado)
  python app/monta.py pacotes         faz pacotes/ com o zip do Windows e o tar.gz do Linux, sem mexer no instalado"""
import hashlib, io, json, os, shutil, subprocess, sys, tarfile, zipfile
A = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(A); V = open(f'{A}/baixado/versao.txt').read().strip(); JOGO = json.load(open(f'{A}/src/package.json', encoding='utf-8'))['version']; LINGUAS = ('pt-BR.pak', 'en-US.pak')
def base(so):                                                              # pacote oficial, conferido com a lista de somas da versao
    n = f'electron-v{V}-{so}-x64.zip'; f = f'{A}/baixado/{n}'; certa = next(l.split()[0] for l in open(f'{A}/baixado/SHASUMS256.txt') if l.strip().endswith('*' + n))
    if hashlib.sha256(open(f, 'rb').read()).hexdigest() != certa: raise SystemExit(f'{n}: soma diferente da oficial')
    return zipfile.ZipFile(f)
def tamanho(D): return round(sum(os.path.getsize(os.path.join(a, f)) for a, _, fs in os.walk(D) for f in fs) / 1e6)
def poe_jogo(P):                                                           # monta do lado e troca no fim: se algo falhar, o jogo antigo continua inteiro
    N = P + '.novo'
    if os.path.exists(N): shutil.rmtree(N)
    shutil.copytree(f'{A}/src', N); shutil.copytree(f'{R}/web/dist', f'{N}/jogo')
    if os.path.exists(P): shutil.rmtree(P)
    os.rename(N, P)
def windows(D):
    exe = os.path.join(D, 'Gente Fina Kart.exe')
    if not os.path.exists(exe):
        os.makedirs(D, exist_ok=True); base('win32').extractall(D); os.rename(f'{D}/electron.exe', exe)
        for f in os.listdir(f'{D}/locales'):
            if f not in LINGUAS: os.remove(f'{D}/locales/{f}')
        if os.path.exists(f'{D}/resources/default_app.asar'): os.remove(f'{D}/resources/default_app.asar')
        subprocess.run(['node', f'{A}/veste.cjs', exe], check=True, cwd=A)
    poe_jogo(os.path.join(D, 'resources', 'app')); shutil.copy(f'{R}/CREDITOS.txt', D); return exe
def linux(saida):                                                          # vai direto do zip para o tar, para nao perder as permissoes de executar
    raiz = f'gente-fina-kart-{JOGO}'
    with tarfile.open(saida, 'w:gz', compresslevel=6) as t, base('linux') as z:
        def poe(nome, dados, modo=0o644): i = tarfile.TarInfo(f'{raiz}/{nome}'); i.size = len(dados); i.mode = modo; i.mtime = int(os.path.getmtime(f'{A}/src/package.json')); t.addfile(i, io.BytesIO(dados))
        for i in z.infolist():
            if i.is_dir() or i.filename == 'resources/default_app.asar' or (i.filename.startswith('locales/') and os.path.basename(i.filename) not in LINGUAS): continue
            m = i.external_attr >> 16 & 0o777; poe('gente-fina-kart' if i.filename == 'electron' else i.filename, z.read(i), 0o755 if m & 0o100 else 0o644)
        for pasta, para in ((f'{A}/src', 'resources/app'), (f'{R}/web/dist', 'resources/app/jogo')):
            for a, _, fs in os.walk(pasta):
                for f in fs: c = os.path.join(a, f); poe(f'{para}/{os.path.relpath(c, pasta)}'.replace(os.sep, '/'), open(c, 'rb').read())
        poe('jogar.sh', open(f'{A}/linux/jogar.sh', 'rb').read().replace(b'\r\n', b'\n'), 0o755); poe('LEIA-ME.txt', open(f'{A}/linux/LEIA-ME.txt', 'rb').read().replace(b'VERSAO', JOGO.encode())); poe('CREDITOS.txt', open(f'{R}/CREDITOS.txt', 'rb').read())
if len(sys.argv) > 1 and sys.argv[1] == 'pacotes':
    S = f'{R}/pacotes'; D = f'{S}/Gente Fina Kart'; os.makedirs(S, exist_ok=True)
    if os.path.exists(D): shutil.rmtree(D)
    windows(D); w = f'{S}/gente-fina-kart-{JOGO}-windows-x64.zip'; l = f'{S}/gente-fina-kart-{JOGO}-linux-x64.tar.gz'
    with zipfile.ZipFile(w, 'w', zipfile.ZIP_DEFLATED, compresslevel=6) as z:
        for a, _, fs in os.walk(D):
            for f in fs: c = os.path.join(a, f); z.write(c, os.path.relpath(c, S))
    linux(l)
    with open(f'{S}/SOMAS.txt', 'w', newline='\n') as s:
        for f in (w, l): s.write(f'{hashlib.sha256(open(f, "rb").read()).hexdigest()}  {os.path.basename(f)}\n'); print('PRONTO', f, round(os.path.getsize(f) / 1e6), 'MB')
else: D = os.path.join(R, 'aplicativo', 'Gente Fina Kart'); print('PRONTO', windows(D), tamanho(D), 'MB')
