"""Confere se todo arquivo 3D do jogo tem as imagens no lugar. Uso: python confere_glb.py pasta"""
import json, struct, glob, sys
mau = 0
for f in sorted(glob.glob(sys.argv[1]+'/*.glb')):
    d = open(f, 'rb').read(); j = json.loads(d[20:20+struct.unpack('<I', d[12:16])[0]]); n = len(j.get('images', [])); r = [i for i, t in enumerate(j.get('textures', [])) if not (0 <= t.get('source', t.get('extensions', {}).get('EXT_texture_webp', {}).get('source', -1)) < n)]; mau += len(r); print(f.replace('\\', '/').split('/')[-1], round(len(d)/1e6, 2), 'MB imagens', n, 'quebradas', len(r))
sys.exit(1 if mau else 0)
