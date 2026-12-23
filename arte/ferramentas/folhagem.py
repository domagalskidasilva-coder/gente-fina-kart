"""Texturas de folhagem com transparencia, montadas com fotos CC0 do Poly Haven. Uso: python folhagem.py pasta_assets saida"""
import sys, numpy as np, cv2
A, O = sys.argv[1:3]; rng = np.random.default_rng(11)
def rgba(f, corte=26):                                                  # fundo preto vira transparente
    i = cv2.imread(f).astype(np.float32); m = i.max(-1); a = np.clip((m-corte)/22, 0, 1); return np.dstack([i, a*255])
def solto(im):                                                          # separa cada folha do atlas
    n, r, st, _ = cv2.connectedComponentsWithStats((cv2.dilate(im[..., 3], np.ones((9, 9))) > 90).astype(np.uint8)); L = []
    for k in range(1, n):
        x, y, w, h, ar = st[k]
        if ar > 2500: q = im[y:y+h, x:x+w].copy(); q[..., 3] *= (r[y:y+h, x:x+w] == k); L.append(q)
    return L
def cola(D, im, x, y, ang, esc, tom=(1, 1, 1), ancora=(.5, .5)):          # poe a peca girada por cima
    h, w = im.shape[:2]; M = cv2.getRotationMatrix2D((w*ancora[0], h*ancora[1]), ang, esc); M[0, 2] += x-w*ancora[0]; M[1, 2] += y-h*ancora[1]; q = im.copy(); q[..., :3] = np.clip(q[..., :3]*tom, 0, 255); pm = q.copy(); pm[..., :3] *= pm[..., 3:]/255; g = cv2.warpAffine(pm, M, (D.shape[1], D.shape[0]), flags=cv2.INTER_AREA if esc < .7 else cv2.INTER_LINEAR); a = g[..., 3:]/255; D[..., :3] = D[..., :3]*(1-a)+g[..., :3]; D[..., 3:] = np.maximum(D[..., 3:], g[..., 3:])
def fecha(D, nome):                                                     # cor das bordas vaza para o transparente, para nao aparecer contorno
    a = D[..., 3:]/255; c = D[..., :3].copy(); w = (a[..., 0] > .35).astype(np.float32); ch = c*w[..., None]
    for s in (3, 9, 27): b = cv2.GaussianBlur(ch, (0, 0), s); q = cv2.GaussianBlur(w, (0, 0), s)[..., None]; c = np.where(w[..., None] > 0, c, np.where(q > 1e-3, b/np.maximum(q, 1e-3), c)); 
    cv2.imwrite(f'{O}/{nome}.png', np.dstack([np.clip(c, 0, 255), D[..., 3]]).astype(np.uint8))
fo = solto(rgba(A+'/modelos/jacaranda_tree/textures/jacaranda_tree_leaves_diff_1k.jpg')); print('folhas', [f.shape[:2] for f in fo])
dirf = [f if f[:, :f.shape[1]//6, 3].sum() < f[:, -f.shape[1]//6:, 3].sum() else f[:, ::-1] for f in fo]   # talo para a esquerda
S = 1024; D = np.zeros((S, S, 4), np.float32); q = S//2
for b in range(4):                                                       # 4 buques diferentes
    T = np.zeros((q, q, 4), np.float32)
    for k in range(46):
        r = (1-k/46)**.8; an = rng.uniform(0, 360); d = r*q*.24*rng.uniform(.3, 1); f = dirf[rng.integers(len(dirf))]; e = rng.uniform(.20, .30)*q/512; t = (.52+.75*(k/46))*rng.uniform(.85, 1.12); cola(T, f, q/2+np.cos(np.radians(an))*d, q/2-np.sin(np.radians(an))*d, an+rng.normal(0, 28), e, (t*.78, t*1.0, t*.92), (.04, .5))
    y, x = divmod(b, 2); D[y*q:y*q+q, x*q:x*q+q] = T
m = np.ones((q, q), np.float32); fade = np.minimum(np.minimum(*np.mgrid[0:q, 0:q]), np.minimum(*(q-1-np.mgrid[0:q, 0:q]))); m = np.clip(fade/10, 0, 1); D[..., 3] *= np.tile(m, (2, 2)); fecha(D, 'folhas')
# folha de palmeira: nervura na horizontal, foliolos compridos
D = np.zeros((512, S, 4), np.float32); yc = 256
for k in range(150):
    t = k/150; x = 20+t*(S-60); L = 235*np.sin(np.pi*(.12+.84*t))**.7*rng.uniform(.82, 1.05)
    for s in (-1, 1):
        an = np.radians(62-26*t+rng.normal(0, 4)); x2, y2 = x+np.cos(an)*L, yc+s*np.sin(an)*L*1.0; g = rng.uniform(.65, 1.1); c = (38*g, 96*g, 78*g, 255) if rng.random() > .08 else (50, 110, 130, 255); mx, my = (x+x2)/2+8, (yc+y2)/2+s*9; cv2.fillPoly(D, [np.array([[x-3, yc], [mx-5, my], [x2, y2], [mx+5, my+3], [x+4, yc]], np.int32)], c, cv2.LINE_AA); cv2.line(D, (int(x), yc), (int(x2), int(y2)), tuple(np.array(c[:3])*1.35)+(255,), 1, cv2.LINE_AA)
cv2.line(D, (0, yc), (S-40, yc), (70, 130, 128, 255), 7, cv2.LINE_AA); fecha(D, 'palma')
# grimpa de araucaria: tufos cheios de agulhas
D = np.zeros((512, 512, 4), np.float32)
for r in range(26):
    a0 = rng.uniform(0, 6.283); L = rng.uniform(120, 238); p0 = np.array([256, 256.]); w = rng.normal(0, .25)
    for k in range(46):
        t = k/46; a = a0+w*t; p = p0+np.array([np.cos(a), np.sin(a)])*L*t; g = (.45+.65*t)*rng.uniform(.8, 1.15)
        for s in (-1, 1): b = a+s*rng.uniform(.5, .95); e = p+np.array([np.cos(b), np.sin(b)])*rng.uniform(15, 25); cv2.line(D, tuple(p.astype(int).tolist()), tuple(e.astype(int).tolist()), (34*g, 74*g, 50*g, 255), 2, cv2.LINE_AA)
fecha(D, 'grimpa')
# capim: touceiras de verdade enfileiradas
gr = [g for g in solto(rgba(A+'/modelos/grass_bermuda_01/textures/grass_bermuda_01_diff_1k.jpg', 14)) if g.shape[0] > 60 and g.shape[1] < 400]; print('capim', [g.shape[:2] for g in gr]); D = np.zeros((256, S, 4), np.float32)
for b in range(4):
    T = np.zeros((256, 256, 4), np.float32)
    for k in range(34): g = gr[rng.integers(len(gr))]; e = min(1.5, rng.uniform(150, 235)/g.shape[0]); t = rng.uniform(.95, 1.55); cola(T, g, rng.uniform(36, 220), 252, rng.normal(0, 13), e, (t*.9, t, t*.98), (.5, .985))
    T[:, :6, 3] = T[:, -6:, 3] = 0; D[:, b*256:b*256+256] = T
fecha(D, 'capim')
