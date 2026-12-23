"""Monta os sons de batida, pneu, nitro, vento, moedas e avisos a partir de gravacoes livres (CC0, e o pneu CC BY 3.0 de audible-edge)."""
import numpy as np, os, sys
from sons_motor import le, filtra, grava, borda, SR, A
D = os.path.join(A, 'assets', 'sons', 'efeitos'); C = os.path.join(D, '100-CC0-SFX_0'); B = os.path.join(D, '25-CC0-bang-sfx'); rnd = np.random.default_rng(9)
def corta(x):                                                             # tira o silencio do comeco e do fim
    e = np.convolve(np.abs(x), np.ones(200)/200, 'same'); k = np.where(e > e.max()*.03)[0]; x = x[max(0, k[0]-60):k[-1]+400].copy(); x[-400:] *= np.linspace(1, 0, 400); return x/np.abs(x).max()
def L(n, d=C, tom=1.0): x = corta(le(os.path.join(d, n))); return x if tom == 1 else np.interp(np.arange(0, len(x)-1, tom), np.arange(len(x)), x)
def mix(*l):                                                              # (som, volume, atraso em s)
    n = max(len(x)+int(a*SR) for x, v, a in l); r = np.zeros(n)
    for x, v, a in l: i = int(a*SR); r[i:i+len(x)] += x*v
    return r
def env(n, a, d): t = np.arange(int(n*SR))/SR; return np.minimum(1, t/a)*np.exp(-np.maximum(0, t-a)/d)
def soco(f, d, q=.35): e = env(d*4, .002, d); t = np.arange(len(e))/SR; return np.sin(2*np.pi*(f*t+f*q*d*(1-np.exp(-t/(d*.5)))))*e
def chiado(n, lo, hi): return (lambda x: x/np.abs(x).max())(filtra(rnd.standard_normal(int(n*SR)), lo, hi))
def sino(f, d, part=((1, 1, 1), (2.01, .45, .6), (3.02, .25, .42), (4.17, .14, .3), (5.43, .08, .2))): t = np.arange(int(d*3.2*SR))/SR; return sum(v*np.sin(2*np.pi*f*k*t)*np.exp(-t/(d*q)) for k, v, q in part)*np.minimum(1, t/.002)
def teto(x, p=.9, duro=1.0): x = np.tanh(x/np.abs(x).max()*duro)/np.tanh(duro); x = x*p; x[-300:] *= np.linspace(1, 0, 300); return x
def laco(x, seg, cr=.35):                                                 # emenda o fim no comeco com cruzamento
    n = int(seg*SR); c = int(cr*SR); x = x[:n+c]; u = np.linspace(0, 1, c); r = x[:n].copy(); r[:c] = x[:c]*np.sin(u*np.pi/2)+x[n:n+c]*np.cos(u*np.pi/2); return borda(r)
def lento(n, f): k = int(n*f)+3; return np.interp(np.linspace(0, k-1, int(n*SR)), np.arange(k), rnd.random(k))
R = {}
for i, (a, b, t) in enumerate((('hit_03', 'slam_04', 1), ('hit_04', 'slam_06', .92), ('hit_03', 'slam_05', 1.15))): R[f'leve_{i}'] = teto(mix((filtra(L(a+'.ogg', tom=t), 60, 5000), .8, 0), (filtra(L(b+'.ogg', tom=t), 80, 4200), .5, .004), (soco(82, .05), .8, 0)), .85, 1.4)
for i, (a, b, t) in enumerate((('metal_07', 'glass_04', .9), ('metal_08', 'glass_05', .82), ('metal_10', 'glass_01', .95))): R[f'forte_{i}'] = teto(mix((soco(58, .11), 1.1, 0), (filtra(L('slam_02.ogg', tom=.85), 40, 7000), 1, 0), (L('qubodup-crash.ogg', D, .8), .75, .006), (L(a+'.ogg', tom=t), .6, .015), (L(b+'.ogg'), .16, .06), (L('metal_12.ogg', tom=.9), .22, .10)), .95, 1.9)
m = 2.4+.35; x = chiado(m, 300, 9000)*.35; 
for f, q in ((760, 60), (1370, 90), (2230, 120), (3480, 150), (5120, 220)): x += filtra(filtra(rnd.standard_normal(int(m*SR)), f-q, f+q), f-q, f+q)*lento(m, 14)*2.2*(900/f)**.3
R['raspa'] = laco(x*(.55+.45*lento(m, 22)), 2.4); R['raspa'] *= .5/np.percentile(np.abs(R['raspa']), 99)
x = le(os.path.join(A, 'assets', 'sons', 'pneu', 'canta.wav')); R['canta'] = borda(x*(.8/np.abs(x).max()))
r = le(os.path.join(D, 'rocket_engine.001.wav')); m = 3.0+.35; r = r[int(.5*SR):int((.5+m)*SR)]; r = filtra(r, 45, 900); r /= np.percentile(np.abs(r), 99.5); j = chiado(m, 350, 5200)*(.6+.4*lento(m, 26)); R['nitro'] = teto(laco(r*.75+j*1.15+chiado(m, 90, 420)*.55*(.5+.5*lento(m, 18)), 3.0), .8, 1.5); n0 = len(R['nitro']); b0 = int(.06*SR); y = R['nitro']; y[-b0:] = y[b0:2*b0]; y[:b0] = y[-2*b0:-b0]
t = np.arange(int(.9*SR))/SR; sobe = np.zeros(len(t)); ru = rnd.standard_normal(len(t)); lp = bp = 0.0
for i in range(len(t)): fc = 2*np.sin(np.pi*min(.24, (380+4200*min(1, t[i]/.16)*np.exp(-t[i]/.5))/SR)); hp = ru[i]-lp-.55*bp; bp += fc*hp; lp += fc*bp; sobe[i] = bp
sobe *= np.minimum(1, t/.03)*np.exp(-t/.28); R['nitro_liga'] = teto(mix((filtra(L('cannon_02.ogg', B, .8), 35, 2600), .9, 0), (sobe/np.abs(sobe).max(), .9, .01), (soco(48, .16), .9, 0)), .95, 1.6)
t = np.arange(int(.5*SR))/SR; x = chiado(.5, 900, 7000)*np.exp(-t/.11)*np.minimum(1, t/.004); R['nitro_fim'] = teto(x*(.7+.3*np.sin(2*np.pi*31*t)), .6)
for i, (a, t) in enumerate((('bang_01', 1.1), ('bang_04', 1.0), ('bang_07', 1.2), ('bang_09', .95))): x = L(a+'.ogg', B, t)[:int(.30*SR)]; R[f'estouro_{i}'] = teto(filtra(x*np.exp(-np.arange(len(x))/SR/.07), 70, 3600), .85, 1.5)
R['marcha'] = teto(mix((filtra(L('lightclunk1.wav', D, 1.2), 200, 6000), .6, 0), (soco(105, .028), .7, 0)), .6)
R['cone'] = teto(mix((L('plop_02.ogg', tom=.9), .8, 0), (filtra(L('hit_02.ogg'), 100, 3500), .6, .004)), .8); R['tambor'] = teto(mix((L('metal_05.ogg', tom=.72), 1, 0), (L('metal_08.ogg', tom=.8), .6, .012), (soco(74, .07), .6, 0)), .9, 1.3); R['pneu'] = teto(mix((filtra(L('slam_02.ogg', tom=1.1), 50, 900), 1, 0), (soco(66, .06), .7, 0)), .85); R['madeira'] = teto(mix((L('wooden_01.ogg', tom=.9), 1, 0), (L('wooden_02.ogg'), .7, .03), (L('wooden_03.ogg', tom=1.2), .5, .09), (L('wooden_02.ogg', tom=1.3), .4, .16)), .9, 1.3)
R['pouso'] = teto(mix((filtra(L('slam_03.ogg', tom=.8), 40, 900), 1, 0), (soco(52, .07), .9, 0), (filtra(L('rattle1.wav', D), 400, 5000), .12, .02)), .85)
R['moeda'] = teto(mix((sino(1318.5, .10), .7, 0), (sino(1975.5, .22), .9, .065), (L('bell_02.ogg', tom=1.1), .18, .065)), .55)
R['caixa'] = teto(mix((L('glass_03.ogg'), .5, 0), *[(sino(f, .16), .5, .05*i+.02) for i, f in enumerate((784, 988, 1175, 1568, 1976))]), .6); R['item'] = teto(mix((sino(1046.5, .12), .7, 0), (sino(1568, .25), .8, .08), (L('switch_01.ogg'), .3, 0)), .55)
R['buzina'] = teto(np.tile(L('Car_Horn.ogg', os.path.join(D, 'car_sound_effects_pack'))[int(.03*SR):int(.30*SR)], 2)*np.minimum(1, np.minimum(np.arange(2*int(.27*SR)), np.arange(2*int(.27*SR))[::-1])/900), .8, 1.2) if True else None
R['acertou'] = teto(mix((filtra(L('slam_01.ogg', tom=.8), 60, 7000), 1, 0), (soco(64, .10), .9, 0), (L('glass_02.ogg'), .2, .03), (x if False else R['canta'][3000:3000+int(.55*SR)]*np.exp(-np.arange(int(.55*SR))/SR/.22), .55, .04)), .9, 1.5)
R['escudo'] = teto(mix((sino(392, .5, ((1, 1, 1), (1.5, .6, .8), (2.76, .4, .5), (5.4, .2, .25))), .8, 0), (L('bell_03.ogg', tom=.6), .2, 0)), .6); R['usou'] = teto(mix((filtra(L('fw_02.ogg', B, 1.3)[:int(.4*SR)]*np.exp(-np.arange(int(.4*SR))/SR/.12), 200, 6000), .8, 0), (soco(150, .04), .4, 0)), .6)
def bipe(f, d): t = np.arange(int(d*SR))/SR; return (np.sin(2*np.pi*f*t)+.35*np.sin(4*np.pi*f*t)+.12*np.sin(6*np.pi*f*t))*np.minimum(1, np.minimum(t, d-t)/.012)
R['conta'] = teto(mix((bipe(523.25, .20), 1, 0), (bipe(523.25, .20), .22, .11), (bipe(523.25, .20), .08, .23)), .55); R['largou'] = teto(mix((bipe(1046.5, .62), 1, 0), (bipe(1046.5, .62), .22, .13), (filtra(L('cannon_01.ogg', B), 60, 3000), .5, 0)), .7)
R['volta'] = teto(mix((sino(880, .25), .8, 0), (sino(1318.5, .45), 1, .12)), .55)
def metal(f, d): t = np.arange(int(d*SR))/SR; a = np.minimum(1, t/.03)*np.minimum(1, (d-t)/.08); return sum(np.sin(2*np.pi*f*k*t+.01*k*np.sin(2*np.pi*5.2*t))*(1/k**1.15)*np.minimum(1, t/(.012*k)) for k in range(1, 12))*a
def acorde(l, d): return sum(metal(f, d)/len(l) for f in l)
R['ganhou'] = teto(mix(*[(acorde(l, d), 1, a) for l, d, a in (((523.25, 659.25, 783.99), .16, 0), ((523.25, 659.25, 783.99), .16, .18), ((523.25, 659.25, 783.99), .16, .36), ((622.25, 783.99, 932.33), .34, .54), ((587.33, 739.99, 880), .30, .92), ((659.25, 783.99, 1046.5, 1318.5), 1.3, 1.26))], (filtra(L('fw_03.ogg', B), 60, 7000), .35, 1.3), (filtra(L('fw_05.ogg', B), 60, 7000), .3, 1.75)), .7, 1.2)
R['perdeu'] = teto(mix(*[(acorde(l, d)*.8, 1, a) for l, d, a in (((392, 466.16), .30, 0), ((369.99, 440), .30, .34), ((349.23, 415.3), .30, .68), ((311.13, 392), .95, 1.02))]), .5); R['clique'] = teto(L('switch_01.ogg', tom=1.1), .5)
x = le(os.path.join(D, 'wind_woosh_loop.ogg')); R['vento'] = laco(filtra(x, 60, 3500)/np.percentile(np.abs(x), 99.5)*.6+chiado(len(x)/SR, 300, 2600)*.25, 5.0)
m = 2.8+.35; g = np.zeros(int(m*SR)); 
for _ in range(520): i = int(rnd.random()*(len(g)-2000)); k = int(200+rnd.random()*900); g[i:i+k] += rnd.standard_normal(k)*np.exp(-np.arange(k)/(k*.25))*rnd.random()**2
R['terra'] = laco(filtra(g, 250, 3800)*1.0/np.percentile(np.abs(g), 99.5)*.6+chiado(m, 60, 380)*.55, 2.8); R['rola'] = laco(chiado(m, 70, 620)*.8*(.8+.2*lento(m, 9))+chiado(m, 600, 2400)*.10, 2.8)
s = 0
for n, x in R.items(): s += grava(n, x, 4)
print(len(R), 'sons', s//1000, 'kB', {n: round(len(x)/SR, 2) for n, x in R.items()})
