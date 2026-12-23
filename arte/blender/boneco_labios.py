"""Escurece os labios da textura de pele escura, que vem acinzentada. Roda depois do boneco.py.  Uso: python boneco_labios.py entrada.glb saida.glb [folha.png]"""
import io, json, struct, sys
import numpy as np
from PIL import Image, ImageFilter
b = open(sys.argv[1], 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; J = json.loads(b[20:20+n]); B = b[28+n:]
def acc(i):
    a = J['accessors'][i]; v = J['bufferViews'][a['bufferView']]; t = {5126: 'f4', 5123: 'u2', 5125: 'u4', 5121: 'u1', 5122: 'i2', 5120: 'i1'}[a['componentType']]; c = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}[a['type']]; o = v.get('byteOffset', 0)+a.get('byteOffset', 0); s = v.get('byteStride') or np.dtype(t).itemsize*c
    x = np.ndarray((a['count'], c), '<'+t, B, o, (s, np.dtype(t).itemsize)).astype(np.float64); return x/{5123: 65535, 5121: 255, 5122: 32767, 5120: 127}.get(a['componentType'], 1) if a.get('normalized') else x
no = next(x for x in J['nodes'] if x.get('name') == 'pele'); P = J['meshes'][no['mesh']]['primitives'][0]; pos = acc(P['attributes']['POSITION']); uv = acc(P['attributes']['TEXCOORD_0']); ix = acc(P['indices']).astype(int).reshape(-1, 3)
D = json.loads(next(x['extras']['dados'] for x in J['nodes'] if 'dados' in (x.get('extras') or {}))); oz, oy, U = D['oz'], D['oy'], D['u']; print('olho', oz, oy, 'u', U)
Z = (pos[:, 1]-oz)/U; X = np.abs(pos[:, 0])/U; mt = next(m for m in J['materials'] if m['name'] == 'pele_escura'); ti = J['textures'][mt['pbrMetallicRoughness']['baseColorTexture']['index']]; ii = ti.get('source', (ti.get('extensions') or {}).get('EXT_texture_webp', {}).get('source')); vi = J['images'][ii]['bufferView']; v = J['bufferViews'][vi]; o = v.get('byteOffset', 0)
im = Image.open(io.BytesIO(B[o:o+v['byteLength']])); fmt = im.format; a = np.asarray(im.convert('RGB')).astype(np.float64)/255; h, w = a.shape[:2]; m = np.zeros((h, w)); f = np.exp(-(np.abs(Z+.0795)/.0165)**4)*np.exp(-(X/.0345)**4)*(pos[:, 2] > -oy-.055*U)
for t in ix:
    if f[t].max() < .02: continue
    q = uv[t]*[w, h]; x0, y0 = np.floor(q.min(0)).astype(int)-1; x1, y1 = np.ceil(q.max(0)).astype(int)+2; yy, xx = np.mgrid[max(y0, 0):min(y1, h), max(x0, 0):min(x1, w)]; d = (q[1, 1]-q[2, 1])*(q[0, 0]-q[2, 0])+(q[2, 0]-q[1, 0])*(q[0, 1]-q[2, 1])
    if abs(d) < 1e-9: continue
    l0 = ((q[1, 1]-q[2, 1])*(xx-q[2, 0])+(q[2, 0]-q[1, 0])*(yy-q[2, 1]))/d; l1 = ((q[2, 1]-q[0, 1])*(xx-q[2, 0])+(q[0, 0]-q[2, 0])*(yy-q[2, 1]))/d; l2 = 1-l0-l1; ok = (l0 > -.1) & (l1 > -.1) & (l2 > -.1); m[yy, xx] = np.where(ok, np.maximum(m[yy, xx], l0*f[t[0]]+l1*f[t[1]]+l2*f[t[2]]), m[yy, xx])
med = np.array(D['media']['pele_escura']); reg = m > .5; ys, xs = np.nonzero(reg); print('area', reg.sum(), 'media', med, 'labios', a[reg].mean(0)); sat = (a.max(2)-a.min(2))/np.maximum(a.max(2), .01); lum = a@[.3, .59, .11]
cz = np.clip((np.median(sat[(m < .02) & (m > 0)]) - sat)/.10, 0, 1) if ((m < .02) & (m > 0)).any() else np.clip((.42-sat)/.12, 0, 1); alvo = med*[.93, .74, .74]*np.clip(lum/max(1e-3, np.median(lum[reg])), .55, 1.25)[..., None]; p = np.clip(m*1.3, 0, 1)*np.clip(cz*1.6, 0, 1); p = np.asarray(Image.fromarray((p*255).astype(np.uint8)).filter(ImageFilter.MedianFilter(5)).filter(ImageFilter.GaussianBlur(3))).astype(np.float64)[..., None]/255*.85; r = a*(1-p)+alvo*p
s = io.BytesIO(); g = Image.fromarray((np.clip(r, 0, 1)*255).round().astype(np.uint8)); g.save(s, fmt, **({'quality': 90} if fmt in ('JPEG', 'WEBP') else {})); s = s.getvalue()
if len(sys.argv) > 3 and sys.argv[3].endswith('.png'): c = (xs.min()-60, ys.min()-60, xs.max()+60, ys.max()+60); A = im.convert('RGB').crop(c); C = g.crop(c); F = Image.new('RGB', (A.width*2, A.height)); F.paste(A, (0, 0)); F.paste(C, (A.width, 0)); F.resize((F.width*2, F.height*2)).save(sys.argv[3])
novo = bytearray(); base = {}
for k, w_ in enumerate(J['bufferViews']):
    q = s if k == vi else B[w_.get('byteOffset', 0):w_.get('byteOffset', 0)+w_['byteLength']]; novo += b'\0'*(-len(novo) % 4); w_['byteOffset'] = len(novo); w_['byteLength'] = len(q); novo += q
novo += b'\0'*(-len(novo) % 4); J['buffers'][0]['byteLength'] = len(novo); j = json.dumps(J, separators=(',', ':'), ensure_ascii=False).encode(); j += b' '*(-len(j) % 4)
open(sys.argv[2], 'wb').write(struct.pack('<III', 0x46546C67, 2, 28+len(j)+len(novo))+struct.pack('<II', len(j), 0x4E4F534A)+j+struct.pack('<II', len(novo), 0x004E4942)+bytes(novo)); print('ARQ', sys.argv[2], fmt)
