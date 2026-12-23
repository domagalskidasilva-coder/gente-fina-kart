"""Exporta a cabeca neutra da ficha (malha, UV e todos os ajustes de rosto) para medir contra a foto. -- --ficha f.json --saida pasta"""
import bpy, sys, os, json, importlib, gzip, glob, numpy as np
from mathutils import Vector
A = sys.argv[sys.argv.index('--')+1:]; arg = lambda k: A[A.index(k)+1]; F = json.load(open(arg('--ficha'), encoding='utf-8')); E = F.get('real', {}); OUT = os.path.abspath(arg('--saida')); os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True); MOD = 'bl_ext.user_default.mpfb'
if MOD not in bpy.context.preferences.addons: bpy.ops.preferences.addon_enable(module=MOD)
imp = lambda n: importlib.import_module(MOD+'.services.'+n); HS = imp('humanservice').HumanService; TS = imp('targetservice').TargetService; LS = imp('locationservice').LocationService
def info():
    i = HS._create_default_human_info_dict(); i.update(name='base', rig='', eyes='high-poly/high-poly.mhclo', eyebrows='eyebrow001/eyebrow001.mhclo', eyelashes='', teeth='', hair='', skin_mhmat=E.get('pele_base', 'young_caucasian_male')+'/'+next(f for f in os.listdir(os.path.join(LS.get_user_data(), 'skins', E.get('pele_base', 'young_caucasian_male'))) if f.endswith('.mhmat')), skin_material_type='GAMEENGINE', clothes=[], color_adjustments={}, alternative_materials={})
    i['phenotype'] = {'gender': E.get('corpo', 1), 'age': E.get('idade', .5), 'muscle': E.get('musculo', .55), 'weight': E.get('peso', .5), 'proportions': E.get('proporcao', .7), 'height': E.get('altura', .5), 'cupsize': .4, 'firmness': .6, 'race': E.get('raca', {'caucasian': 1, 'african': 0, 'asian': 0})}; return i
S = HS.get_default_deserialization_settings(); S['subdiv_levels'] = 0; c = HS.deserialize_from_dict(info(), S); kb = c.data.shape_keys.key_blocks; n = len(c.data.vertices); buf = np.empty(n*3, np.float32); kb[0].data.foreach_get('co', buf); V0 = buf.copy()
for k in list(kb)[1:]: q = np.empty(n*3, np.float32); k.data.foreach_get('co', q); V0 += (q-buf)*k.value
V0 = V0.reshape(n, 3); buf = buf.reshape(n, 3); vg = c.vertex_groups['body'].index; e_corpo = np.array([any(g.group == vg for g in v.groups) for v in c.data.vertices])
D, N = [], []; raiz = LS.get_mpfb_data('targets')
for d in ('head', 'eyes', 'nose', 'mouth', 'chin', 'cheek', 'ears', 'eyebrows', 'forehead', 'neck'):
    for f in sorted(glob.glob(os.path.join(raiz, d, '*.target.gz'))):
        nome = os.path.basename(f)[:-10]; a = np.zeros((n, 3), np.float32)
        for l in gzip.open(f, 'rt'):
            p = l.split()
            if len(p) == 4 and p[0].isdigit(): x, y, z = map(float, p[1:]); a[int(p[0])] = (x*.1, -z*.1, y*.1)
        N.append(nome); D.append(a)
k = TS.load_target(c, os.path.join(raiz, 'nose', 'nose-width2-incr.target.gz'), weight=0, name='confere'); q = np.empty(n*3, np.float32); k.data.foreach_get('co', q); print('CONFERE escala', float(abs((q.reshape(n, 3)-buf)-D[N.index('nose-width2-incr')]).max()), float(abs(D[N.index('nose-width2-incr')]).max())); c.shape_key_remove(k)
me = c.data; uv = me.uv_layers.active.data; T, U = [], []
for p in me.polygons:
    if not all(e_corpo[v] for v in p.vertices): continue
    li = list(p.loop_indices)
    for i in range(1, len(li)-1): t = (li[0], li[i], li[i+1]); T.append([me.loops[l].vertex_index for l in t]); U.append([uv[l].uv[:] for l in t])
ol = next(o for o in bpy.data.objects if 'high-poly' in o.name); olho = np.array([v.co[:] for v in ol.data.vertices]); im = next(nd.image for m in c.data.materials for nd in m.node_tree.nodes if nd.type == 'TEX_IMAGE' and nd.image)
np.savez_compressed(os.path.join(OUT, 'base.npz'), V=V0, T=np.array(T), U=np.array(U, np.float32), D=np.array(D, np.float32), nomes=np.array(N), corpo=e_corpo, olho=olho, pele=bpy.path.abspath(im.filepath)); print('BASE', n, 'tri', len(T), 'ajustes', len(N), 'olho', olho.mean(0).round(3), 'topo', V0[e_corpo].max(0).round(3), im.filepath[-60:])
sc = bpy.context.scene; w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; next(x for x in w.node_tree.nodes if x.type == 'BACKGROUND').inputs[0].default_value = (.7, .7, .7, 1); z = float(olho[:, 2].mean()); cd = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', cd); sc.collection.objects.link(co); sc.camera = co; cd.sensor_width = 36; cd.lens = 90; L = bpy.data.lights.new('l', 'AREA'); L.energy = 14; L.size = 1; lo = bpy.data.objects.new('l', L); sc.collection.objects.link(lo); lo.location = (.3, -1.3, z+.5); lo.rotation_euler = (Vector((0, 0, z))-lo.location).to_track_quat('-Z', 'Y').to_euler()
co.location = (0, -1.2, z-.02); co.rotation_euler = (1.5707963, 0, 0); sc.render.engine = 'BLENDER_EEVEE'; sc.render.resolution_x = sc.render.resolution_y = 900; sc.render.filepath = os.path.join(OUT, 'neutra.png'); bpy.ops.render.render(write_still=True); json.dump({'cam': list(co.location), 'f': 90/36*900, 'tam': 900}, open(os.path.join(OUT, 'neutra.json'), 'w'))
