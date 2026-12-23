"""Molda a cabeca 3D ate os pontos do rosto baterem com a foto e pinta a pele com a propria foto. Tudo neste computador.
Uso: python ajusta_rosto.py pasta_medidas foto.png id pasta_targets saida_pele.png [conferencia.png]"""
import sys, os, json, numpy as np, cv2
from scipy.optimize import least_squares
from scipy.ndimage import gaussian_filter, binary_fill_holes, map_coordinates
M, FOTO, ID, TG, PELE = sys.argv[1:6]; CONF = sys.argv[6] if len(sys.argv) > 6 else None
B = np.load(M+'/base.npz'); V0, T, U, D, N, OLHO = B['V'].astype(float), B['T'], B['U'], B['D'].astype(float), [str(x) for x in B['nomes']], B['olho']; nj = json.load(open(M+'/neutra.json')); pn = np.load(M+'/neutra.npz')['p'][:468]; pf_ = np.load(M+'/foto.npz')['p']; pf = pf_[:468, :2]; im = cv2.imread(FOTO)[..., ::-1].astype(np.float32)/255; H, W = im.shape[:2]
def borra(a, s_):                                                      # borrado largo em miniatura (rapido)
    if s_ < 20: return cv2.GaussianBlur(a, (0, 0), s_)
    h, w = a.shape[:2]; return cv2.resize(cv2.GaussianBlur(cv2.resize(a, (w//8, h//8), interpolation=cv2.INTER_AREA), (0, 0), s_/8), (w, h), interpolation=cv2.INTER_LINEAR)
# ---- cada ponto do rosto -> lugar na malha (raio na cabeca neutra)
oz = OLHO[:, 2].mean(); tc = V0[T]; cabeca = tc[:, :, 2].min(1) > oz-.17; ti = np.where(cabeca)[0]; A = tc[ti]; e1, e2 = A[:, 1]-A[:, 0], A[:, 2]-A[:, 0]; O = np.array(nj['cam']); f0, n0 = nj['f'], nj['tam']
TI, BC, ok = np.zeros(468, int), np.zeros((468, 3)), np.zeros(468, bool)
for i, (x, y) in enumerate(pn[:, :2]):
    d = np.array([(x-n0/2)/f0, 1, -(y-n0/2)/f0]); h = np.cross(d, e2); a = (e1*h).sum(1); s = O-A[:, 0]; u = (s*h).sum(1)/np.where(abs(a) < 1e-14, 1e-14, a); q = np.cross(s, e1); v = (q*d).sum(1)/np.where(abs(a) < 1e-14, 1e-14, a); t = (e2*q).sum(1)/np.where(abs(a) < 1e-14, 1e-14, a); c = np.where((u >= -1e-6) & (v >= -1e-6) & (u+v <= 1+1e-6) & (t > .2))[0]
    if len(c): k = c[np.argmin(t[c])]; TI[i] = ti[k]; BC[i] = (1-u[k]-v[k], u[k], v[k]); ok[i] = True
pt = lambda X: (X[T[TI]]*BC[..., None]).sum(1); P0 = pt(V0); print('pontos presos na malha', int(ok.sum()))
# ---- mascara de pele visivel na foto (capuz, cabelo e fundo ficam de fora)
oval = [10, 338, 297, 332, 284, 251, 389, 356, 454, 323, 361, 288, 397, 365, 379, 378, 400, 377, 152, 148, 176, 149, 150, 136, 172, 58, 132, 93, 234, 127, 162, 21, 54, 103, 67, 109]
mo = np.zeros((H, W), np.uint8); cv2.fillPoly(mo, [np.round(pf[oval]).astype(np.int32)], 1); lab = cv2.cvtColor(im, cv2.COLOR_RGB2LAB); esc = np.ptp(pf[:, 1])/180
bo = lambda i: lab[tuple(np.clip(np.round(pf[i][::-1]).astype(int), 0, [H-1, W-1]))]; am = np.array([bo(i) for i in (50, 101, 205, 118, 280, 330, 425, 347, 151, 9, 4, 5, 195)]); lum = am[:, 0]; ref = np.median(am[lum > np.percentile(lum, 40)], 0); dist = np.sqrt((((lab-ref)/[26, 11, 13])**2).sum(-1)); pele = ((dist < 2.1) & (lab[..., 0] > ref[0]*.42)).astype(np.uint8)*mo
pele = cv2.morphologyEx(pele, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)); n_, r_, st, _ = cv2.connectedComponentsWithStats(pele); pele = (r_ == 1+np.argmax(st[1:, 4])).astype(np.uint8); kk = max(3, int(11*esc))|1; pele = cv2.morphologyEx(pele, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (kk, kk))); pele = binary_fill_holes(pele).astype(np.uint8)
dentro = cv2.distanceTransform(pele, cv2.DIST_L2, 5); vis = np.array([map_coordinates(dentro, [[y], [x]], order=1, mode='nearest')[0] for x, y in pf]); fora = cv2.distanceTransform(1-pele, cv2.DIST_L2, 5); lon = np.array([map_coordinates(fora, [[y], [x]], order=1, mode='nearest')[0] for x, y in pf]); peso = np.clip(1-lon/(5*esc), 0, 1)*ok; so = np.zeros(468); so[oval] = 1; peso = np.where(so > 0, peso*.35, peso)
for i in [33, 133, 159, 145, 160, 144, 158, 153, 157, 154, 161, 163, 173, 155, 246, 7, 263, 362, 386, 374, 385, 380, 387, 373, 61, 291, 0, 17, 13, 14, 37, 267, 84, 314, 78, 308, 1, 2, 98, 327, 64, 294, 48, 278, 4, 152, 70, 63, 105, 66, 107, 46, 53, 52, 65, 55]: peso[i] *= 1.8
print('pontos visiveis', int((peso > .3).sum()), 'pele', int(pele.sum()))
# ---- ajustes simetricos
fora_ = ('head-trans', 'nose-trans-in', 'nose-trans-out', 'mouth-trans-in', 'mouth-trans-out', 'neck', 'measure', 'head-angle', 'head-age', 'ear', 'eye-push', 'head-back'); G = {}
for i, n in enumerate(N):
    b = n[2:] if n[:2] in ('l-', 'r-') else n
    if any(n.startswith(z) or b.startswith(z) for z in fora_): continue
    G.setdefault(b, []).append(i)
g = list(G); DG = np.array([D[G[k]].sum(0) for k in g]); DP = np.array([pt(x) for x in DG]); usa = abs(DP).max((1, 2)) > 2e-4; g = [k for k, u in zip(g, usa) if u]; DG, DP = DG[usa], DP[usa]; print('ajustes usados', len(g))
C0 = P0[ok].mean(0)
def rot(a): cy, sy, cx, sx, cz, sz = np.cos(a[0]), np.sin(a[0]), np.cos(a[1]), np.sin(a[1]), np.cos(a[2]), np.sin(a[2]); return np.array([[cz, 0, sz], [0, 1, 0], [-sz, 0, cz]]) @ np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]]) @ np.array([[cy, -sy, 0], [sy, cy, 0], [0, 0, 1]])
def proj(X, c): Q = (X-C0) @ rot(c[:3]).T; z = np.exp(c[5])+Q[..., 1]; return np.stack([W/2+c[3]*100+F*Q[..., 0]/z, H/2+c[4]*100-F*Q[..., 2]/z], -1), z
F = 1.35*max(W, H)*1.0; tam = np.ptp(pf[:, 1]); rot0 = np.array([0, 0, 0, (pf[1, 0]-W/2)/100, (pf[:, 1].mean()-H/2)/100, np.log(F*.20/tam)])
r1 = lambda c: ((proj(P0, c)[0]-pf)*peso[:, None]/tam*100).ravel(); cam = least_squares(r1, rot0, loss='soft_l1').x; print('camera graus', np.degrees(cam[:3]).round(1), 'dist', round(float(np.exp(cam[5])), 2), 'erro px', round(float(np.sqrt((((proj(P0, cam)[0]-pf)**2).sum(1)*(peso > .5)).sum()/(peso > .5).sum())), 2))
from scipy.optimize import lsq_linear
w = np.zeros(len(g)); LAM = 2.2
for volta in range(6):                                                # formas (limites 0 a 1) e camera, uma de cada vez
    P = P0+np.tensordot(w, DP, 1); q0 = proj(P, cam)[0]; J = np.stack([(proj(P+np.eye(3)[k]*1e-4, cam)[0]-q0)/1e-4 for k in range(3)], -1); A_ = np.einsum('nij,gnj->nig', J, DP)*peso[:, None, None]; b_ = (pf-q0+np.einsum('nig,g->ni', np.einsum('nij,gnj->nig', J, DP), w))*peso[:, None]; reg = LAM*np.sqrt(peso.sum()/60)*np.eye(len(g)); w = lsq_linear(np.vstack([A_.reshape(-1, len(g)), reg]), np.r_[b_.ravel(), np.zeros(len(g))], (0, 1), max_iter=60).x; P = P0+np.tensordot(w, DP, 1)
    cam = least_squares(lambda c: ((proj(P, c)[0]-pf)*peso[:, None]).ravel(), cam, max_nfev=6).x
err = lambda P: np.sqrt((((proj(P, cam)[0]-pf)**2).sum(1)*(peso > .5)).sum()/(peso > .5).sum()); P1 = P0+np.tensordot(w, DP, 1); V1 = V0+np.tensordot(w, DG, 1); print('camera graus', np.degrees(cam[:3]).round(1), 'erro px com ajustes', round(float(err(P1)), 2)); print('MAIORES', sorted([(round(float(a), 2), k) for a, k in zip(w, g) if a > .15], reverse=True)[:26])
# ---- sobra: empurra a malha de leve, sempre simetrica
q, z = proj(P1, cam); R = rot(cam[:3]); dq = (pf-q); dcam = np.stack([dq[:, 0]*z/F, np.zeros(468), -dq[:, 1]*z/F], -1); d3 = dcam @ R; usar = peso > .35; X = P1[usar]; Y = d3[usar]; E = np.array([-1, 1, 1]); Xs = np.concatenate([X, X*E]); Ys = np.concatenate([Y, Y*E]); ps = np.concatenate([peso[usar]]*2); sig = .017
def campo(Z, sg):                                                      # media ponderada suave (nao inventa longe dos pontos)
    o = np.zeros_like(Z)
    for i in range(0, len(Z), 800): d2 = ((Z[i:i+800, None]-Xs[None])**2).sum(-1); k = np.exp(-d2/(2*sg*sg))*ps; o[i:i+800] = (k @ Ys_)/(k.sum(1, keepdims=True)+.35)
    return o
perto = V1[:, 2] > oz-.16; DV = np.zeros_like(V1); Ys_ = Ys.copy()
for sg in (.030, .016, .009): c = campo(Xs, sg); a = campo(V1[perto], sg); DV[perto] += a; Ys_ = Ys_-c
V2 = V1+DV; print('erro px final', round(float(err(pt(V2))), 2), 'empurrao max mm', round(float(np.linalg.norm(DV, axis=1).max()*1000), 1))
tot = V2-V0; os.makedirs(TG, exist_ok=True)
with open(f'{TG}/rosto-{ID}.target', 'w') as fo:
    for i, d in enumerate(tot):
        if abs(d).max() > 2e-6: fo.write(f'{i} {d[0]*10:.5f} {d[2]*10:.5f} {-d[1]*10:.5f}\n')
# ---- pele pintada com a foto
S = 2048; base = cv2.resize(cv2.imread(str(B['pele']))[..., ::-1], (S, S), interpolation=cv2.INTER_AREA).astype(np.float32)/255; pos = np.zeros((S, S, 3), np.float32); nor = np.zeros((S, S, 3), np.float32); tem = np.zeros((S, S), bool); vn = np.zeros_like(V2); tn = np.cross(V2[T[:, 1]]-V2[T[:, 0]], V2[T[:, 2]]-V2[T[:, 0]])
for k in range(3): np.add.at(vn, T[:, k], tn)
vn /= np.linalg.norm(vn, axis=1, keepdims=True)+1e-12
for t in ti:
    uv = U[t]*[S, S]; uv[:, 1] = S-uv[:, 1]; x0, y0 = np.floor(uv.min(0)).astype(int)-1; x1, y1 = np.ceil(uv.max(0)).astype(int)+2; x0, y0 = max(x0, 0), max(y0, 0); x1, y1 = min(x1, S), min(y1, S); xx, yy = np.meshgrid(np.arange(x0, x1)+.5, np.arange(y0, y1)+.5); a, b, c = uv; de = (b[1]-c[1])*(a[0]-c[0])+(c[0]-b[0])*(a[1]-c[1])
    if abs(de) < 1e-9: continue
    l1 = ((b[1]-c[1])*(xx-c[0])+(c[0]-b[0])*(yy-c[1]))/de; l2 = ((c[1]-a[1])*(xx-c[0])+(a[0]-c[0])*(yy-c[1]))/de; l3 = 1-l1-l2; m = (l1 > -.12) & (l2 > -.12) & (l3 > -.12) & ~tem[y0:y1, x0:x1] | (l1 >= 0) & (l2 >= 0) & (l3 >= 0); L = np.stack([l1, l2, l3], -1)[m]; pos[y0:y1, x0:x1][m] = L @ V2[T[t]]; nor[y0:y1, x0:x1][m] = L @ vn[T[t]]; tem[y0:y1, x0:x1][m] = True
K = 3; zb = np.full((H*K, W*K), 9., np.float32); q, z = proj(V2, cam)                            # o que o nariz tapa na foto
for t in ti:
    p = q[T[t]]*K; zt = z[T[t]].mean(); x0, y0 = np.maximum(np.floor(p.min(0)).astype(int), 0); x1, y1 = np.minimum(np.ceil(p.max(0)).astype(int)+1, [W*K, H*K])
    if x1 <= x0 or y1 <= y0: continue
    xx, yy = np.meshgrid(np.arange(x0, x1), np.arange(y0, y1)); a, b, c = p; de = (b[1]-c[1])*(a[0]-c[0])+(c[0]-b[0])*(a[1]-c[1])
    if abs(de) < 1e-9: continue
    l1 = ((b[1]-c[1])*(xx-c[0])+(c[0]-b[0])*(yy-c[1]))/de; l2 = ((c[1]-a[1])*(xx-c[0])+(a[0]-c[0])*(yy-c[1]))/de; m = (l1 >= -.02) & (l2 >= -.02) & (l1+l2 <= 1.02); s = zb[y0:y1, x0:x1]; s[m] = np.minimum(s[m], zt)
iy, ix = np.where(tem); XP, XN = pos[iy, ix].astype(float), nor[iy, ix].astype(float); olhos = np.zeros((H, W), np.uint8)
for c in ([33, 246, 161, 160, 159, 158, 157, 173, 133, 155, 154, 153, 145, 144, 163, 7], [263, 466, 388, 387, 386, 385, 384, 398, 362, 382, 381, 380, 374, 373, 390, 249]): cv2.fillPoly(olhos, [np.round(pf[c]*1).astype(np.int32)], 1)
borda = np.clip(cv2.GaussianBlur(np.clip((dentro-2.5*esc)/(7*esc), 0, 1), (0, 0), 1.2*esc), 0, 1); imb = cv2.bilateralFilter(im.astype(np.float32), 5, .04, 2)*.5+im*.5
def amostra(X, Nn):
    p, z = proj(X, cam); c = [p[:, 1], p[:, 0]]; cor = np.stack([map_coordinates(imb[..., k], c, order=3, mode='nearest') for k in range(3)], -1); camp = -R[1]*np.exp(cam[5])+C0; v = camp-X; v /= np.linalg.norm(v, axis=1, keepdims=True); fr = (Nn*v).sum(1); pz = map_coordinates(zb, [p[:, 1]*K, p[:, 0]*K], order=0, mode='nearest'); w_ = np.clip((fr-.22)/.35, 0, 1)*map_coordinates(borda, c, order=1, mode='nearest')*(z < pz+.010); return cor, w_
c1, w1 = amostra(XP, XN); c2, w2 = amostra(XP*E, XN*E); lado = float(np.sign((XP[:, 0]*w1).sum())) or -1.; meio = 1/(1+np.exp(-lado*XP[:, 0]/.0035)); a1, a2 = w1*(meio+.02), w2*(1-meio+.02); cor = (c1*a1[:, None]+c2*a2[:, None])/(a1+a2+1e-6)[:, None]; wt = np.maximum(w1*(meio > .05)*1, 0)*meio+w2*(1-meio)
tex = np.zeros((S, S, 3), np.float32); wm = np.zeros((S, S), np.float32); tex[iy, ix] = np.clip(cor, 0, 1); wm[iy, ix] = np.clip(wt, 0, 1); wm = np.minimum(wm, borra(wm, 6)*1.15).clip(0, 1); wm = wm*wm*(3-2*wm)
bl = lambda a, m, s: np.stack([borra(a[..., k]*m, s) for k in range(3)], -1)/(borra(m, s)[..., None]+1e-4)
lu = tex @ np.array([.3, .59, .11], np.float32); med = np.median(tex[wm > .9], 0); lu_m = float(np.median(lu[wm > .9])); lb = borra(lu*wm, 70)/(borra(wm, 70)+1e-3); tex *= np.clip((lu_m/np.maximum(lb, .05))**.65, .7, 1.5)[..., None]                       # tira a sombra larga da foto
fino = base/np.maximum(bl(base, np.ones((S, S), np.float32), 5), .03); tex *= np.clip(fino, .8, 1.25)**.55       # poros da pele original
bz = wm > .9; mb = np.median(base[bz], 0); alvo = med; G_ = np.clip(alvo/np.maximum(mb, .05), .4, 1.9); bc = np.clip(base*G_, 0, 1); lr = bl(tex, (wm > .55).astype(np.float32), 60)/np.maximum(bl(bc, (wm > .55).astype(np.float32), 60), .03); pr = np.clip(borra((wm > .55).astype(np.float32), 60)*2.5, 0, 1)[..., None]; bc = np.clip(bc*(1+(np.clip(lr, .7, 1.35)-1)*pr), 0, 1); fim = bc*(1-wm[..., None])+tex*wm[..., None]
cv2.imwrite(PELE, (np.clip(fim, 0, 1)*255).astype(np.uint8)[..., ::-1]); json.dump({'media': med.tolist(), 'ganho': G_.tolist(), 'cam': cam.tolist(), 'F': F, 'C0': C0.tolist(), 'usados': {k: round(float(a), 3) for a, k in zip(w, g) if a > .02}}, open(M+'/ajuste.json', 'w'), indent=1); print('PELE cor media', med.round(3), 'coberto', round(float((wm > .5).sum()/tem.sum()), 3))
if CONF:
    k = 3; d = cv2.resize((im[..., ::-1]*255).astype(np.uint8), None, fx=k, fy=k, interpolation=cv2.INTER_CUBIC); d2 = d.copy(); q, z = proj(V2, cam)
    for t in ti:
        if (vn[T[t]].mean(0)*(R.T @ [0, -1, 0])).sum() > .05: cv2.polylines(d, [np.round(q[T[t]]*k).astype(np.int32)], True, (90, 255, 90), 1, cv2.LINE_AA)
    d2[cv2.resize(pele, None, fx=k, fy=k, interpolation=cv2.INTER_NEAREST) == 0] //= 4; pp = pt(V2); qq = proj(pp, cam)[0]
    for i in range(468):
        if peso[i] > .3: cv2.circle(d2, tuple(np.round(pf[i]*k).astype(int).tolist()), 3, (0, 220, 255), -1); cv2.circle(d2, tuple(np.round(qq[i]*k).astype(int).tolist()), 2, (0, 0, 255), -1)
    lo, hi = pf.min(0)*k-60, pf.max(0)*k+60; x0, y0 = np.maximum(lo.astype(int), 0); x1, y1 = hi.astype(int); r = [d2[y0:y1, x0:x1], d[y0:y1, x0:x1]]; tx = cv2.resize((np.clip(fim, 0, 1)*255).astype(np.uint8)[..., ::-1], (r[0].shape[0],)*2); cv2.imwrite(CONF, np.hstack(r+[tx]))
