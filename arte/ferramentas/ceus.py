"""Gira os ceus para o sol ficar sempre no mesmo rumo, limita o sol (a luz dele e do jogo) e mede a cor do horizonte. Uso: python ceus.py pasta_ceus saida"""
import sys, re, numpy as np
from PIL import Image
A, O = sys.argv[1:3]; Image.MAX_IMAGE_PIXELS = None; U0 = .5+np.degrees(np.arctan2(-.6, -.7))/360
def le(f):
    b = open(f, 'rb').read(); i = b.index(b'\n\n')+2; j = b.index(b'\n', i); w, h = [int(x) for x in re.findall(rb'\d+', b[i:j])[::-1]]; p = j+1; o = np.zeros((h, w, 4), np.uint8)
    for y in range(h):
        p += 4
        for c in range(4):
            x = 0
            while x < w:
                n = b[p]; p += 1
                if n > 128: n -= 128; o[y, x:x+n, c] = b[p]; p += 1
                else: o[y, x:x+n, c] = np.frombuffer(b[p:p+n], np.uint8); p += n
                x += n
    return o[..., :3].astype(float)*np.exp2(o[..., 3:].astype(float)-136)
def grava(f, a):
    m = np.maximum(a.max(-1), 1e-9); e = np.ceil(np.log2(m)); e = np.where(np.exp2(e) <= m, e+1, e); r = np.clip(a/np.exp2(e)[..., None]*256, 0, 255).astype(np.uint8); d = np.dstack([r, np.clip(e+128, 0, 255).astype(np.uint8)]); open(f, 'wb').write(b'#?RADIANCE\nFORMAT=32-bit_rle_rgbe\n\n-Y %d +X %d\n' % a.shape[:2]+d.tobytes())
for i, n, teto in (('limpo', 'kloofendal_43d_clear_puresky', 9), ('dia', 'kloofendal_48d_partly_cloudy_puresky', 9), ('serra', 'table_mountain_2_puresky', 9), ('tarde', 'belfast_sunset_puresky', 14), ('noite', 'qwantani_moonrise_puresky', 9)):
    a = le(f'{A}/{n}.hdr'); h, w = a.shape[:2]; x = np.unravel_index(a.sum(-1).argmax(), (h, w))[1]; s = U0-(x+.5)/w; a = np.roll(a, round(s*w), 1); a = np.minimum(a, teto); a = a.reshape(h//2, 2, w//2, 2, 3).mean((1, 3)); grava(f'{O}/{i}.hdr', a)
    im = np.asarray(Image.open(f'{A}/{n}.jpg').resize((4096, 2048), Image.LANCZOS)); im = np.roll(im, round(s*4096), 1); Image.fromarray(im).save(f'{O}/{i}.webp', quality=86); q = im[985:1015].astype(float).mean(0); sol = int(U0*4096); lado = np.r_[q[(sol+1500) % 4096:(sol+1500) % 4096+300], q[(sol+2300) % 4096:(sol+2300) % 4096+300]].mean(0); perto = np.roll(q, 2048-sol, 0)[1900:2200].mean(0); print(i, 'luz media', a.mean((0, 1)).round(3), 'horizonte longe do sol #%02x%02x%02x' % tuple(int(v) for v in lado), 'perto #%02x%02x%02x' % tuple(int(v) for v in perto), 'abaixo', im[1100].mean(0).round())
