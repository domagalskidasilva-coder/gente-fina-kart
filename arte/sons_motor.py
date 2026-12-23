"""Transforma a gravacao de bordo de um V12 (Ferrari 250 GTO, Provo rossi, CC BY 4.0) em lacos de rotacao constante para o jogo.
Uso: python sons_motor.py [--analisa figura.png]   Saida: web/public/sons/motor_*.ogg + motor.json"""
import numpy as np, subprocess, sys, os, json
A = os.path.dirname(os.path.abspath(__file__)); F = os.path.join(A, 'assets', 'sons', 'motor', 'cru', '250_GTO.ogg'); SR = 44100
def le(f, sr=SR): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-ac', '1', '-ar', str(sr), '-f', 'f32le', '-'], capture_output=True).stdout, np.float32).astype(float)
def trilha(x, sr, t0, t1, fmin=35.5, fmax=64, passo=.02):
    """frequencia de meia volta do virabrequim (ciclo do 4 tempos): pente de harmonicos + caminho mais liso (programacao dinamica)"""
    n = 8192; w = np.hanning(n); cand = np.exp(np.arange(np.log(fmin), np.log(fmax), .004)); E = []; T = np.arange(t0, t1, passo); H = np.array([3, 4.5, 6, 7.5, 9, 12]) * 2; peso = np.array([.6, .6, 1.6, .6, 1, 1.2])
    for t in T:
        i = int(t*sr)-n//2; q = x[max(0, i):i+n]; q = np.pad(q, (0, n-len(q))); s = np.log1p(200*np.abs(np.fft.rfft(q*w))/n); s = s-np.convolve(s, np.ones(41)/41, 'same'); E.append(sum(p*np.interp(cand*h, np.arange(len(s))*sr/n, s) for h, p in zip(H, peso)))
    E = np.array(E); E = (E-E.mean(1, keepdims=True))/(E.std(1, keepdims=True)+1e-9); C = E.copy(); V = np.zeros(E.shape, int); m = 7
    for k in range(1, len(T)):
        P = np.full((2*m+1, len(cand)), -1e9)
        for d in range(-m, m+1): a, b = max(0, -d), min(len(cand), len(cand)-d); P[d+m, a:b] = C[k-1, a+d:b+d]-.06*abs(d)
        j = P.argmax(0); C[k] += P[j, np.arange(len(cand))]; V[k] = np.clip(np.arange(len(cand))+j-m, 0, len(cand)-1)
    j = C[-1].argmax(); r = []
    for k in range(len(T)-1, -1, -1): r.append(cand[j]); j = V[k, j]
    return T, np.array(r[::-1]), E
if __name__ == '__main__' and '--analisa' in sys.argv:
    from PIL import Image, ImageDraw
    sr = 11025; x = le(F, sr); T, f, E = trilha(x, sr, 16.8, 59.6); n = 2048; W = 1500; ts = np.linspace(16.8, 59.6, W); q = np.stack([np.abs(np.fft.rfft(x[int(t*sr)-n//2:int(t*sr)+n//2]*np.hanning(n)))[:186] for t in ts], 1); q = 20*np.log10(q+1e-4); q = np.clip((q-np.percentile(q, 30))/(np.percentile(q, 99.7)-np.percentile(q, 30)), 0, 1)
    im = Image.fromarray((np.kron(q[::-1], np.ones((3, 1)))*255).astype(np.uint8)).convert('RGB'); d = ImageDraw.Draw(im); yy = lambda h: 558-h*n/sr*3
    for h, c in ((6, (255, 60, 60)), (12, (60, 255, 90)), (3, (80, 160, 255))): d.line([((t-16.8)/42.8*W, yy(v*h)) for t, v in zip(T, f)], fill=c)
    for s in range(17, 60): d.text(((s-16.8)/42.8*W, 545), str(s), fill=(255, 255, 0))
    im.save(sys.argv[sys.argv.index('--analisa')+1]); print('rpm', [(round(t, 1), int(v*120)) for t, v in list(zip(T, f))[::40]])

def reamostra(x, t, sr): return np.interp(t*sr, np.arange(len(x)), x) if False else _sinc(x, t*sr)
def _sinc(x, p, m=16):
    i = np.floor(p).astype(int); r = np.zeros(len(p)); f = p-i
    for k in range(-m+1, m+1): d = f-k; r += x[np.clip(i+k, 0, len(x)-1)]*np.sinc(d)*(.5+.5*np.cos(np.pi*np.clip(d/m, -1, 1)))
    return r
def suave(v, n): w = np.hanning(n); w /= w.sum(); return np.convolve(np.pad(v, n//2, 'edge'), w, 'valid')[:len(v)]
def constante(x, T, f, tc, meia, sr=SR):
    """trecho em volta de tc com a rotacao esticada para ficar constante. devolve sinal e tamanho exato de um ciclo em amostras"""
    a = (T >= tc-meia-.1) & (T <= tc+meia+.1); t = np.arange(tc-meia, tc+meia, 1/sr); fi = np.interp(t, T[a], suave(f[a], 9)); f0 = float(np.median(fi)); ph = np.cumsum(fi)/sr
    for h in (6, 6, 12, 12):                                             # acerta a fase pelos harmonicos mais fortes
        y = np.interp(t*sr, np.arange(len(x)), x); z = y*np.exp(-2j*np.pi*h*ph); n = int(sr/f0*3); z = suave(z.real, n)+1j*suave(z.imag, n); ph = ph+suave(np.unwrap(np.angle(z))/(2*np.pi*h), n)
    N = round(sr/f0); ciclos = int(ph[-1]-ph[0])-1; alvo = ph[0]+np.arange(ciclos*N)/N; return reamostra(x, np.interp(alvo, ph, t), sr), N, f0
def tece(y, N, seg, rnd, sr=SR, gr=10, cr=3):
    """laco longo sem repeticao: costura graos de gr ciclos em ordem sorteada, sempre na mesma fase"""
    C = len(y)//N; tot = int(round(seg*sr/N/(gr-cr)))*(gr-cr); r = np.zeros(tot*N); L = gr*N; jan = np.ones(L); u = np.arange(cr*N)/(cr*N); jan[:cr*N] = np.sin(u*np.pi/2)**2; jan[-cr*N:] = np.cos(u*np.pi/2)**2; ult = -99
    for c in range(0, tot, gr-cr):
        op = [k for k in range(0, C-gr) if abs(k-ult) > min(6, (C-gr)//4)]; k = int(rnd.choice(op)); ult = k; idx = (np.arange(L)+c*N) % len(r); r[idx] += y[k*N:k*N+L]*jan
    return r
def filtra(x, lo, hi, sr=SR): X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1/sr); return np.fft.irfft(X/(np.sqrt(1+(lo/np.maximum(f, .1))**6))/np.sqrt(1+(f/hi)**6), len(x))
def grava(nome, x, q=5, sr=SR):
    x = np.atleast_2d(x); x = x.T if x.shape[0] < x.shape[1] else x; d = os.path.join(A, '..', 'web', 'public', 'sons'); os.makedirs(d, exist_ok=True); f = os.path.join(d, nome+'.ogg')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(sr), '-ac', str(x.shape[1]), '-i', '-', '-c:a', 'libvorbis', '-q:a', str(q), f], input=np.clip(x, -1, 1).astype(np.float32).tobytes(), check=True); return os.path.getsize(f)
BORDA = .06                                                              # sobra dos dois lados, para o laco nao estalar
def borda(x, sr=SR): b = int(BORDA*sr); return np.concatenate([x[-b:], x, x[:b]])
CAMADAS = {'on': [(52.1, .42), (53.35, .36), (54.0, .34), (54.65, .34), (55.3, .34), (55.95, .34), (57.1, .45)], 'off': [(28.6, .45), (27.6, .36), (26.7, .40), (25.35, .36)]}
if __name__ == '__main__' and '--analisa' not in sys.argv:
    b = le(F, 11025); T, f, _ = trilha(b, 11025, 16.8, 59.6); x = filtra(le(F), 55, 15000); rnd = np.random.default_rng(4); J = {'borda': BORDA, 'on': [], 'off': []}; tot = 0
    for tipo, l in CAMADAS.items():
        for tc, meia in l:
            y, N, f0 = constante(x, T, f, tc, meia); e, d = [tece(y, N, 3.2, rnd) for _ in 'ed']; m = (e+d)/2; e, d = m+.55*(e-m), m+.55*(d-m); g = .17/np.sqrt(np.mean(m**2)); rpm = SR/N*120; tot += grava(f'motor_{tipo}_{len(J[tipo])}', np.stack([borda(e*g), borda(d*g)], 1), 4)
            h = np.abs(np.fft.rfft(m*np.hanning(len(m)))); fr = np.fft.rfftfreq(len(m), 1/SR); pico = [h[(abs(fr-SR/N*k) < 4)].max() for k in range(1, 40)]; tudo = np.median(h[(fr > 100) & (fr < 1500)]); J[tipo].append({'rpm': round(rpm, 1), 'dur': round(len(m)/SR, 5)}); print(tipo, round(rpm), 'rpm', round(len(m)/SR, 2), 's, tom/chiado', round(20*np.log10(max(pico)/tudo)), 'dB, ciclos fonte', len(y)//N)
    J['on'].sort(key=lambda q: q['rpm']); json.dump(J, open(os.path.join(A, '..', 'web', 'public', 'sons', 'motor.json'), 'w')); print('total', tot//1000, 'kB')
