"""Prepara o "Car Concept" (Eric Chadwick / DGG, CC BY 4.0) para o jogo: aberto, sem logotipos, por material, em duas versoes.
Uso: blender --background --python carro_real.py -- --exporta pasta [--vistas pasta]   Frente = -Y, chao em z = 0."""
import bpy, sys, os, math, numpy as np
from mathutils import Vector, Matrix
A = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []; AQUI = os.path.dirname(os.path.abspath(__file__)); ESC = .75
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=os.path.join(AQUI, '..', 'assets', 'carro', 'CarConcept.glb')); sc = bpy.context.scene; D = bpy.data
for n in ('BodyRoofPanel', 'BodyRearwindow', 'InteriorCage', 'InteriorPillar', 'BodyWindshieldWipers', 'BodyWindshieldWipersBase', 'InteriorSteeringEmblem', 'Axles', 'Engine', 'InteriorPedalAccelArm', 'InteriorPedalBrakeArm'):
    if n in D.objects:
        o = D.objects[n]
        for f in list(o.children): m = f.matrix_world.copy(); f.parent = None; f.matrix_world = m
        D.objects.remove(o)
def tampa_lisa(nome, vizinho):
    """As duas tomadas de ar do para-choque viram chapa lisa: a borda fica onde esta e o miolo estica entre ela, na cor do carro."""
    import bmesh as bm_; from mathutils.kdtree import KDTree
    o = D.objects[nome]; o.data = o.data.copy(); M = o.matrix_world; b = bm_.new(); b.from_mesh(o.data); b.transform(M); bm_.ops.remove_doubles(b, verts=b.verts[:], dist=1e-4); b.verts.ensure_lookup_table(); b.verts.index_update()
    v = D.objects[vizinho]; V = v.matrix_world; N3 = V.to_3x3().inverted().transposed(); som = {}
    for l in v.data.loops: som.setdefault(l.vertex_index, Vector()).__iadd__(v.data.corner_normals[l.index].vector)
    som = {k: (N3 @ n).normalized() for k, n in som.items()}; frente = [k for k, n in som.items() if n.y < -.55]; kd = KDTree(len(frente)); [kd.insert(V @ v.data.vertices[k].co, k) for k in frente]; kd.balance()      # so a parte virada para a frente serve de guia
    borda = {q.index for q in b.verts if any(e.is_boundary for e in q.link_edges)}; nor = {}; longe = 0
    for q in b.verts:
        c, k, d = kd.find(q.co); nor[q.index] = som[k].copy()
        if q.index in borda: longe = max(longe, d)
    viz = {q.index: [e.other_vert(q).index for e in q.link_edges] for q in b.verts}; livre = [k for k in viz if k not in borda]; pos = {q.index: q.co.copy() for q in b.verts}
    for _ in range(900):
        for k in livre: L = viz[k]; pos[k] = sum((pos[a] for a in L), Vector())/len(L); nor[k] = sum((nor[a] for a in L), Vector())/len(L)
    for q in b.verts: q.co = pos[q.index]
    virada = sum(f.normal.dot(nor[f.verts[0].index]) for f in b.faces if not f.normal_update())
    if virada < 0: bm_.ops.reverse_faces(b, faces=b.faces[:])
    for f in b.faces: f.smooth = True
    b.transform(M.inverted()); b.to_mesh(o.data); b.free(); o.data.materials[0] = D.materials['Paint 1 Carmine']; R = M.to_3x3().transposed(); o.data.normals_split_custom_set_from_vertices([(R @ nor[k]).normalized()[:] for k in range(len(o.data.vertices))]); print('TAMPA', nome, len(borda), 'borda', len(livre), 'miolo, distancia', round(longe, 4), 'lado', round(virada, 1))
    cx = [[f(p.x for p in L), f(p.y for p in L), f(p.z for p in L)] for lado in (-1, 1) for L in [[p for p in pos.values() if p.x*lado > 0]] for f in (min, max)]; return [(cx[0], cx[1]), (cx[2], cx[3])]
def corta_atras(nome, caixas, folga=.05):
    """Tira o fundo preto do duto, que atravessava a chapa."""
    import bmesh as bm_; o = D.objects[nome]; o.data = o.data.copy(); M = o.matrix_world; b = bm_.new(); b.from_mesh(o.data)
    F = [f for f in b.faces if any(all(lo[i]-folga < (M @ f.calc_center_median())[i] < hi[i]+folga for i in range(3)) for lo, hi in caixas)]; print('CORTA', nome, len(F), 'de', len(b.faces)); bm_.ops.delete(b, geom=F, context='FACES'); b.to_mesh(o.data); b.free()
corta_atras('BodyHoodInterior01', tampa_lisa('BodyHoodUnder', 'BodyHood'))
# saidas de escape de verdade, de onde sai a chama do nitro (antes o carro nao tinha escape)
def escape(x):
    import bmesh as bm_; b = bm_.new(); n = 28; an = []; R = 1/ESC
    for y, r in ((1.36, .050), (1.468, .050), (1.474, .047), (1.474, .040), (1.466, .037), (1.38, .036)): an.append([b.verts.new((R*(x+math.cos(6.28318*k/n)*r*1.12), R*(y), R*(.150+math.sin(6.28318*k/n)*r))) for k in range(n)])
    for i, (p, q) in enumerate(zip(an, an[1:])):
        for k in range(n): f = b.faces.new((p[k], q[k], q[(k+1) % n], p[(k+1) % n])); f.smooth = True; f.material_index = 1 if i == 4 else 0
    f = b.faces.new(an[-1]); f.material_index = 1; bm_.ops.recalc_face_normals(b, faces=b.faces); me = D.meshes.new('escape'); b.to_mesh(me); b.free(); me.materials.append(D.materials['Hardware']); me.materials.append(D.materials['Mechanical']); o = D.objects.new('Escape', me); sc.collection.objects.link(o)
for x in (-.36, -.245, .245, .36): escape(x)
for n in ('InteriorSeatsColor1', 'InteriorSeatsColor2', 'InteriorSeatsFrame1', 'InteriorSeatsFrame2'):      # encosto central mais baixo, para o piloto aparecer
    o = D.objects[n]; M = o.matrix_world; I = M.inverted()
    for v in o.data.vertices:
        q = M @ v.co
        if abs(q.x) < .36 and q.y < .12 and q.z > .66: q.z = .66+(q.z-.66)*.22; v.co = I @ q
import bmesh; YC = -1.12; topo_ = []                                            # para-brisa termina na frente do rosto (o original passa por cima da cabeca)
for n in ('BodyWindshield', 'BodyWindshieldGasket'):
    o = D.objects[n]; o.data = o.data.copy(); M = o.matrix_world; bm = bmesh.new(); bm.from_mesh(o.data); bm.transform(M); r = bmesh.ops.bisect_plane(bm, geom=bm.verts[:]+bm.edges[:]+bm.faces[:], plane_co=(0, YC, 0), plane_no=(0, 1, 0), clear_outer=True)
    if n == 'BodyWindshield': topo_ = [v.co.copy() for v in r['geom_cut'] if isinstance(v, bmesh.types.BMVert)]
    bm.transform(M.inverted()); bm.to_mesh(o.data); bm.free()
xs = np.linspace(min(v.x for v in topo_), max(v.x for v in topo_), 33); TP = np.array([v[:] for v in topo_]); cam = [Vector((x, YC, float(np.mean([v[2] for v in TP if abs(v[0]-x) < .04])))) for x in xs]; bm = bmesh.new(); an = []
for i, p in enumerate(cam):
    d = (cam[min(i+1, 32)]-cam[max(i-1, 0)]).normalized(); u_ = Vector((0, 1, 0)); w_ = d.cross(u_); an.append([bm.verts.new(p+(u_*math.cos(q)*.015+w_*math.sin(q)*.009)) for q in [math.pi/6*k for k in range(12)]])
for a_, b_ in zip(an, an[1:]): [bm.faces.new((a_[k], a_[(k+1) % 12], b_[(k+1) % 12], b_[k])).__setattr__('smooth', True) for k in range(12)]
bmesh.ops.recalc_face_normals(bm, faces=bm.faces); me = D.meshes.new('travessa'); bm.to_mesh(me); bm.free(); me.materials.append(D.objects['BodyWindshieldGasket'].data.materials[0]); me.uv_layers.new(name=D.objects['BodyWindshieldGasket'].data.uv_layers[0].name if D.objects['BodyWindshieldGasket'].data.uv_layers else 'UVMap'); sc.collection.objects.link(D.objects.new('Travessa', me)); print('PARABRISA corte', len(topo_), [round(v, 2) for v in cam[16]])
# rodas da frente vem esterçadas: endireita
for s in 'LR':
    e = D.objects['WheelFront'+s]; t = e.matrix_world.translation.copy(); e.rotation_mode = 'XYZ'; print('esterco', s, [round(math.degrees(a), 1) for a in e.rotation_euler], [round(v, 2) for v in t]); e.rotation_euler = D.objects['WheelRear'+s].matrix_world.to_euler() if False else (e.rotation_euler.x, e.rotation_euler.y, e.rotation_euler.z)
bpy.context.view_layer.update()
# ---- texturas: tira letreiros do pneu e do material com logotipo
def px(im): a = np.empty(im.size[0]*im.size[1]*4, np.float32); im.pixels.foreach_get(a); return a.reshape(im.size[1], im.size[0], 4)
def grava(im, a): im.pixels.foreach_set(a.astype(np.float32).ravel()); im.update(); im.pack()
def texs(m): return [n.image for n in m.node_tree.nodes if n.type == 'TEX_IMAGE' and n.image]
ts = next(m for m in D.materials if m.name.startswith('Tireside'))
for im in set(texs(ts)):
    if im.size[0] != 1024: continue
    a = px(im); h, w = a.shape[:2]; med = a.reshape(-1, 4).mean(0); yy, xx = np.mgrid[0:h, 0:w]; dx, dy = (xx-w/2+.5), (yy-h/2+.5); r = np.hypot(dx, dy)
    if med[2] > .8 and med[2] > med[0]+.2:                                # normal: repete o perfil de um raio limpo (de cima) em volta toda
        col = a[:, w//2-3:w//2+3].mean(1); ri = np.clip((h/2+r).astype(int), 0, h-1); q = col[ri]*2-1; rad = q[..., 1]; r1 = np.maximum(r, 1); a[..., 0] = (rad*dx/r1+1)/2; a[..., 1] = (rad*dy/r1+1)/2; a[..., 2] = (q[..., 2]+1)/2
    else: a[..., :3] = np.median(a[..., :3].reshape(-1, 3), 0)
    grava(im, a); print('limpa', im.name, med.round(2))
logo = [im for im in D.images if tuple(im.size) == (512, 128) and px(im)[..., :3].mean() < .3]; print('logo', [i.name for i in logo])
for im in logo: a = px(im); a[..., :3] = 0; grava(im, a)
for im in D.images:
    if im.size[0] == 2048: im.scale(1024, 1024); im.pack()
for im in [i for i in D.images if i.size[0] and i.name.startswith('Image')]:              # regrava tudo como imagem nova: algumas do arquivo original nao salvam
    a = px(im); n = D.images.new('c_'+im.name, im.size[0], im.size[1], alpha=bool(a[..., 3].min() < .99)); n.colorspace_settings.name = im.colorspace_settings.name; n.pixels.foreach_set(np.clip(a, 0, 1).ravel()); n.update(); n.pack(); im.user_remap(n)
for me in D.meshes:                                                                       # sem as cores alternativas do original
    if hasattr(me, 'gltf2_variant_mesh_data'): me.gltf2_variant_mesh_data.clear()
if hasattr(D.scenes[0], 'gltf2_KHR_materials_variants_variants'): D.scenes[0].gltf2_KHR_materials_variants_variants.clear()
print('MATERIAIS', {m.name: (round(b.inputs['Metallic'].default_value, 2), round(b.inputs['Roughness'].default_value, 2), [round(c, 3) for c in b.inputs['Base Color'].default_value[:3]], len(texs(m)), m.users) for m in D.materials if m.node_tree for b in m.node_tree.nodes if b.type == 'BSDF_PRINCIPLED'})
# ---- nomes que o jogo procura
def grupo(o): return o.name.split('.')[0]
NOMES = {'Paint 1 Carmine': 'pintura', 'Paint 2 Carmine': 'pintura_2', 'Glass': 'vidro', 'Headlight': 'farol', 'Brakelight': 'lanterna', 'Signallight': 'pisca', 'License': 'placa_carro', 'Interior 3 Carmine': 'couro', 'Interior 1': 'interior', 'Interior 2': 'interior_2', 'Mirror': 'espelho', 'Tireside': 'pneu', 'Tiretread': 'banda', 'Rim1': 'aro', 'Rim2': 'aro_2', 'Disc': 'disco', 'Brake': 'pinca', 'Mechanical': 'mecanica', 'Dashboard': 'painel', 'Hardware': 'ferragem', 'Floormat': 'tapete', 'Panel Sides': 'forro'}
for m in D.materials:
    for a, b in NOMES.items():
        if m.name == a: m.name = b
    if m.name.startswith('Material'): m.name = 'preto'
E = Matrix.Scale(ESC, 4)
def junta(nome, os_, centro=None, mat3=None):
    ms = [o for o in os_ if o.type == 'MESH']
    for o in ms:
        if o.data.users > 1: o.data = o.data.copy()
    for o in ms: M = E @ o.matrix_world; o.parent = None; o.data.transform(M); o.matrix_world = Matrix(); (o.data.flip_normals() if M.determinant() < 0 else None)
    for x in bpy.context.selected_objects: x.select_set(False)
    for o in ms: o.select_set(True)
    bpy.context.view_layer.objects.active = ms[0]; bpy.ops.object.join(); o = bpy.context.object; o.name = nome; o.data.name = nome
    if centro is not None:
        T = Matrix.Translation(centro) @ (mat3.to_4x4() if mat3 else Matrix()); o.data.transform(T.inverted()); o.matrix_world = T
    return o
bpy.context.view_layer.update(); P = {}
for cod, n in (('fe', 'WheelFrontL'), ('fd', 'WheelFrontR'), ('te', 'WheelRearL'), ('td', 'WheelRearR')):
    f = list(D.objects[n].children); c = E @ D.objects[n].matrix_world.translation; e = D.objects[n]
    R = e.matrix_world.to_3x3().normalized(); yaw = math.atan2(R.col[0].y, R.col[0].x); yaw = yaw if abs(yaw) < 1 else yaw-math.copysign(math.pi, yaw); print(n, 'giro', round(math.degrees(yaw), 1))
    G = Matrix.Translation(e.matrix_world.translation) @ Matrix.Rotation(-yaw, 4, 'Z') @ Matrix.Translation(-e.matrix_world.translation)
    for o in f: o.matrix_world = G @ o.matrix_world
    bpy.context.view_layer.update(); pad = [o for o in f if 'BrakePad' in o.name]; P['pinca_'+cod] = junta('pinca_'+cod, pad, c); P['roda_'+cod] = junta('roda_'+cod, [o for o in f if o not in pad], c)
vs = [o for o in D.objects if o.name.startswith(('InteriorSteeringCylinder', 'InteriorSteeringWheel'))]; w = D.objects['InteriorSteeringWheel01']; q = np.array([(E @ w.matrix_world) @ v.co for v in w.data.vertices]); c = q.mean(0); nrm = Vector(np.linalg.svd(q-c, full_matrices=False)[2][2]); nrm = nrm if nrm.y > 0 else -nrm
al = [E @ (o.matrix_world @ Vector(b)) for o in vs if 'Wheel0' in o.name for b in o.bound_box]; c = sum(al, Vector())/len(al); x = Vector((1, 0, 0)); y = nrm.cross(x).normalized(); P['volante'] = junta('volante', vs, c, Matrix((x, y, nrm)).transposed()); print('VOLANTE centro', [round(v, 3) for v in c], 'normal', [round(v, 3) for v in nrm])
pl = [o for o in D.objects if o.type == 'MESH' and o.data.materials and o.data.materials[0] and o.data.materials[0].name == 'placa_carro']; P['placa_carro'] = junta('placa_carro', pl)
P['corpo'] = junta('corpo', [o for o in D.objects if o.type == 'MESH' and o not in P.values()])
for o in list(D.objects):
    if o not in P.values(): D.objects.remove(o)
dv = nrm*(.065*ESC)+Vector((0, 0, .008*ESC)); P['volante'].location += dv; c = c+dv; bpy.context.view_layer.update(); rv = [(v.co-Vector((0, 0, v.co.z))).length for v in P['volante'].data.vertices]; print('VOLANTE raio', round(max(rv)/ESC, 4), 'prof', round(min(v.co.z for v in P['volante'].data.vertices)/ESC, 3), round(max(v.co.z for v in P['volante'].data.vertices)/ESC, 3))
z0 = min((P['roda_fe'].matrix_world @ v.co).z for v in P['roda_fe'].data.vertices); import json; json.dump({'c': [v/ESC for v in c], 'n': list(nrm), 'z0': z0/ESC}, open(os.path.join(AQUI, 'volante.json'), 'w')); print('chao', round(z0, 4), 'raio', round(P['roda_fe'].matrix_world.translation.z-z0, 4))
raiz = D.objects.new('kart', None); sc.collection.objects.link(raiz)
for o in P.values(): o.location.z -= z0; o.parent = raiz
P['corpo'].location.z = 0; P['corpo'].data.transform(Matrix.Translation((0, 0, -z0))); P['placa_carro'].location.z = 0; P['placa_carro'].data.transform(Matrix.Translation((0, 0, -z0)))
def limpa_slots(o):
    us = sorted({p.material_index for p in o.data.polygons}); ms = [o.data.materials[i] for i in us]; nm = []; [nm.append(m) for m in ms if m not in nm]; ix = {i: nm.index(o.data.materials[i]) for i in us}; idx = [ix[p.material_index] for p in o.data.polygons]; o.data.materials.clear()
    for m in nm: o.data.materials.append(m)
    o.data.polygons.foreach_set('material_index', idx)
for o in P.values(): limpa_slots(o)
def tri(): return {n: sum(len(p.vertices)-2 for p in o.data.polygons) for n, o in P.items()}
def reduz(o, r):
    bpy.context.view_layer.objects.active = o; md = o.modifiers.new('d', 'DECIMATE'); md.ratio = r; md.use_collapse_triangulate = True; bpy.ops.object.modifier_apply(modifier=md.name)
print('TRI', tri(), 'slots', {n: [m.name for m in o.data.materials] for n, o in P.items() if n in ('corpo', 'roda_fe', 'volante')})
def exporta(nome):
    bpy.ops.object.select_all(action='SELECT'); f = os.path.join(A[A.index('--exporta')+1], nome); bpy.ops.export_scene.gltf(filepath=f, use_selection=True, export_yup=True, export_image_format='WEBP', export_image_quality=88, export_animations=False); print('ARQ', nome, round(os.path.getsize(f)/1e6, 2), 'MB', sum(tri().values()))
if '--exporta' in A:
    for c in ('fe', 'fd', 'te', 'td'): reduz(P['roda_'+c], .62); reduz(P['pinca_'+c], .35)
    exporta('carro.glb')
    for n, o in P.items(): reduz(o, .30 if n == 'corpo' else .22 if n.startswith('roda') else .35 if n != 'placa_carro' else 1)
    exporta('carro_leve.glb')
if '--vistas' in A:
    S = A[A.index('--vistas')+1]; w = D.worlds.new('w'); sc.world = w; w.use_nodes = True; nt = w.node_tree; e = nt.nodes.new('ShaderNodeTexEnvironment'); e.image = D.images.load(os.path.join(AQUI, '..', 'assets', 'ceus', 'kloofendal_48d_partly_cloudy_puresky.hdr')); nt.links.new(e.outputs[0], next(n for n in nt.nodes if n.type == 'BACKGROUND').inputs[0])
    bpy.ops.mesh.primitive_plane_add(size=60); m = D.materials.new('c'); m.use_nodes = True; next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Base Color'].default_value = (.1, .1, .105, 1); bpy.context.object.data.materials.append(m)
    sc.render.engine = 'BLENDER_EEVEE'; sc.eevee.taa_render_samples = 12; sc.render.resolution_x, sc.render.resolution_y = 640, 400; sc.view_settings.view_transform = 'AgX'; c = D.cameras.new('c'); co = D.objects.new('c', c); sc.collection.objects.link(co); sc.camera = co
    for k, (p, a, l) in {'frente': ((3, -4.2, 1.6), (0, -.2, .4), 50), 'jogo': ((0, 5.2, 2.6), (0, -2, .5), 38), 'roda': ((2.6, -1.9, .6), (.75, -1.1, .3), 60), 'dentro': ((-.3, 1.7, 1.7), (.25, -.4, .5), 34)}.items():
        co.location = p; co.rotation_euler = (Vector(a)-Vector(p)).to_track_quat('-Z', 'Y').to_euler(); c.lens = l; sc.render.filepath = f'{S}/cr_{k}.png'; bpy.ops.render.render(write_still=True)
