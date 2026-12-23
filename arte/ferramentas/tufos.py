"""Textura de tufos de cabelo (cinza + transparencia), 4 variantes lado a lado. Uso: python tufos.py saida.png"""
import sys, numpy as np, cv2
rng = np.random.default_rng(5); S = 1024; W = S//4; lum = np.zeros((S, S), np.float32); alf = np.zeros((S, S), np.float32)
for v in range(4):
    grupos = [(rng.uniform(.18, .82), rng.uniform(.72, 1.0)) for _ in range(rng.integers(4, 8))]
    for k in range(230):
        g, comp = grupos[rng.integers(len(grupos))]; x0 = rng.uniform(.06, .94); xt = g+rng.normal(0, .045); L = comp*rng.uniform(.62, 1.0); t = np.linspace(0, 1, 26); x = x0+(xt-x0)*t**1.35+np.sin(t*rng.uniform(2, 5)+rng.uniform(0, 6))*.012; y = t*L
        p = np.stack([(v+np.clip(x, .02, .98))*W, S-1-y*(S-14)], -1); c = rng.uniform(.42, 1.0)
        for i in range(25): e = max(1, int(round(2.3*(1-t[i])**.6+.7))); a, b = tuple(np.round(p[i]*8).astype(int).tolist()), tuple(np.round(p[i+1]*8).astype(int).tolist()); cv2.line(lum, a, b, float(c*(.62+.45*t[i])), e, cv2.LINE_AA, 3); cv2.line(alf, a, b, 1., e, cv2.LINE_AA, 3)
m = alf > .05; cheio = cv2.inpaint((np.clip(lum, 0, 1)*255).astype(np.uint8), (~m).astype(np.uint8), 3, cv2.INPAINT_TELEA) if False else (cv2.GaussianBlur(lum, (0, 0), 9)/(cv2.GaussianBlur(alf, (0, 0), 9)+1e-3)*255).clip(0, 255).astype(np.uint8); l = np.where(m, (lum*255).clip(0, 255), cheio).astype(np.uint8); cv2.imwrite(sys.argv[1], np.dstack([l, l, l, (alf*255).astype(np.uint8)]))
