"""Recortes com transparencia sem borda clara: espalha a cor para dentro da parte transparente e guarda em WebP exato. Uso: python recortes.py pasta_feitas saida"""
import sys, glob, numpy as np, cv2
from PIL import Image
A, O = sys.argv[1:3]
def espalha(a):
    c, m = a[..., :3].astype(np.float32), (a[..., 3] > 200).astype(np.float32); o = np.where(m[..., None] > 0, c, 0); f = m.copy()
    for s in (1.5, 4, 12, 40, 160): k = cv2.GaussianBlur(f, (0, 0), s); q = cv2.GaussianBlur(o*f[..., None], (0, 0), s)/np.maximum(k, 1e-6)[..., None]; n = (f < .5) & (k > 1e-3); o[n] = q[n]; f[n] = 1
    return np.dstack([np.clip(o, 0, 255), a[..., 3]]).astype(np.uint8)
for n in ('folhas', 'grimpa', 'palma', 'capim'): i = Image.fromarray(espalha(np.asarray(Image.open(f'{A}/{n}.png').convert('RGBA')))); i.save(f'{O}/{n}.webp', quality=88, exact=True); print(n, i.size)
s = Image.new('RGBA', (2048, 1536))
for i in range(8):
    for j, v in enumerate('abc'): s.paste(Image.open(f'{A}/publico/pub{i}_pub_{v}.png'), (i*256, j*512))
Image.fromarray(espalha(np.asarray(s))).save(f'{O}/publico.webp', quality=88, exact=True); print('publico')
