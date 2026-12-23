"""Mostra o que tem dentro de um GLB sem abrir: licenca, pecas, materiais, extensoes e tamanho. Uso: python -I ficha_glb.py arquivo.glb"""
import sys, json, struct
sys.stdout.reconfigure(encoding='utf-8')
for a in sys.argv[1:]:
    b = open(a, 'rb').read(); m, v, n = struct.unpack('<4sII', b[:12])
    if m != b'glTF': print(a, 'NAO E GLB', b[:60]); continue
    t, = struct.unpack('<I', b[12:16]); j = json.loads(b[20:20+t]); A = j.get('accessors', []); tri = sum((A[p['indices']]['count'] if 'indices' in p else A[p['attributes']['POSITION']]['count'])//3 for x in j.get('meshes', []) for p in x['primitives'])
    print('==', a, len(b)//1024, 'KB', tri, 'tri |', json.dumps(j.get('asset'), ensure_ascii=False)[:700]); print('  ext', j.get('extensionsUsed')); print('  nos', len(j.get('nodes', [])), [x.get('name') for x in j.get('nodes', [])][:70]); print('  mat', [x.get('name') for x in j.get('materials', [])]); print('  img', [(i.get('name'), i.get('mimeType'), i.get('uri', '')[:40]) for i in j.get('images', [])][:20])
