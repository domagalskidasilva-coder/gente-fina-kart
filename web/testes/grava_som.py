"""Grava o som de uma corrida de verdade e desenha o espectro, para conferir sem precisar ouvir. Uso: python testes/grava_som.py pasta [pista] [seg]"""
import sys, time, base64, subprocess, re
from playwright.sync_api import sync_playwright
S = sys.argv[1]; I = int(sys.argv[2]) if len(sys.argv) > 2 else 0; T = float(sys.argv[3]) if len(sys.argv) > 3 else 22
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist', '--autoplay-policy=no-user-gesture-required']); g = b.new_page(viewport={'width': 640, 'height': 360}); er = []; g.on('pageerror', lambda e: er.append(str(e))); g.goto('http://localhost:4391/?teste'); g.wait_for_function('window.__jogo', timeout=40000)
    g.evaluate('__jogo.som.liga()'); time.sleep(.5); g.evaluate(f'''(()=>{{__jogo.prepara({I});__jogo.larga();__jogo.auto(true);const r=new MediaRecorder(__jogo.som.fita(),{{mimeType:"audio/webm;codecs=opus",audioBitsPerSecond:192000}}),l=[];window.ev=[];r.ondataavailable=e=>l.push(e.data);r.start();window.fim=()=>new Promise(k=>{{r.onstop=async()=>{{const a=new Uint8Array(await new Blob(l).arrayBuffer());let s="";for(let i=0;i<a.length;i+=8192)s+=String.fromCharCode(...a.subarray(i,i+8192));k(btoa(s))}};r.stop()}})}})()''')
    t = time.time(); L = []
    while time.time()-t < T: L.append(g.evaluate('(()=>{const k=__jogo.c.eu;return [__jogo.c.t,k.giro,k.v,k.marcha,k.turbo>0,k.deriva]})()')); time.sleep(.1)
    open(f'{S}/corrida.webm', 'wb').write(base64.b64decode(g.evaluate('fim()'))); print('ERROS', er[:3])
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{S}/corrida.webm', f'{S}/corrida.wav']); r = subprocess.run(['ffmpeg', '-i', f'{S}/corrida.wav', '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr[-900:]; print(re.findall(r'(I:\s+\S+ LUFS|LRA:\s+\S+ LU|Peak:\s+\S+ dBFS)', r))
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{S}/corrida.wav', '-lavfi', 'aformat=channel_layouts=mono,showspectrumpic=s=1500x620:scale=log:fscale=lin:start=0:stop=3000:gain=3:legend=0', f'{S}/corrida.png']); print('marcha/kmh', [(round(a[0], 1), a[3], round(a[2]*6.6), 'N' if a[4] else 'D' if a[5] else '') for a in L[::12]])
