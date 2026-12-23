"""Converte os carros baixados para o formato do jogo: frente em -Y, chao em z = 0, rodas e pincas soltas, materiais com os nomes que o jogo procura.
Uso: blender -b --python prepara_carros.py -- pasta_saida ferrari|porsche|urus|f1 [folha.png]"""
import bpy, bmesh, sys, os, math, json
from mathutils import Matrix, Vector
A = sys.argv[sys.argv.index('--')+1:]; SAI, QUAL = A[0], A[1]; FOLHA = A[2] if len(A) > 2 else ''; AQUI = os.path.dirname(os.path.abspath(__file__)); BX = os.path.join(AQUI, '..', 'baixados', 'carros'); D = bpy.data
# material do jogo: cor, metal, aspereza, verniz
MAT = {'pintura': ((.36, .015, .022), .55, .26, 1), 'pintura_2': ((.02, .022, .026), .5, .3, 1), 'detalhe': ((.85, .86, .88), .1, .35, 1), 'vidro': ((.03, .04, .05), 0, .03, 0), 'vidro_escuro': ((.012, .015, .018), 0, .04, 0), 'espelho': ((.8, .82, .85), 1, .03, 0), 'preto': ((.012, .013, .015), .1, .45, 0), 'carbono': ((.02, .022, .026), .3, .38, .6), 'cromado': ((.75, .77, .8), 1, .16, 0),
       'interior': ((.02, .02, .022), 0, .75, 0), 'couro': ((.25, .03, .03), 0, .55, 0), 'tapete': ((.015, .015, .016), 0, .95, 0), 'painel': ((.05, .052, .058), .2, .5, 0), 'amarelo': ((.9, .62, .02), .1, .35, 1), 'farol': ((.9, .92, .95), 0, .12, 0), 'lanterna': ((.45, .01, .008), 0, .18, 0), 'pisca': ((.7, .25, .02), 0, .25, 0), 'pneu': ((.013, .013, .014), 0, .82, 0), 'faixa_pneu': ((.75, .55, .02), 0, .7, 0), 'aro': ((.62, .64, .67), .95, .24, 0), 'aro_2': ((.05, .052, .058), .85, .34, 0), 'disco': ((.35, .36, .38), 1, .35, 0), 'pinca': ((.55, .02, .02), .2, .35, .6), 'placa_carro': ((.8, .8, .78), 0, .5, 0)}
Rz = lambda g: Matrix.Rotation(math.radians(g), 4, 'Z'); Esc = lambda x, y, z: Matrix.Diagonal((x, y, z, 1))
def rod(o, c): return None
CARROS = {
  'ferrari': dict(arq='ferrari_threejs.glb', M=Esc(.755, .755, .755) @ Rz(180), roda=lambda n, c: abs(c.x) > .55 and n.split('.')[0] in ('wheel', 'tire', 'rim_rr', 'rim_rl', 'rim_fl', 'rim_fr', 'centre', 'brake', 'nuts'), pinca=lambda n: False, fora=lambda n: n.startswith('steering'),
    mat=lambda n, m: {'trim': 'couro', 'lights_red': 'lanterna', 'plastic_gray': 'preto', 'metal': 'cromado', 'lights': 'farol', 'leds': 'pisca', 'leather': 'interior', 'interior_light': 'interior', 'grills': 'preto', 'glass': 'vidro', 'chrome': 'cromado', 'carpet': 'tapete', 'carbon_fibre_trim': 'carbono', 'carbon fibre': 'carbono', 'brakes': 'lanterna', 'interior_dark': 'preto', 'body': 'pintura', 'blue': 'preto', 'wipers': 'preto', 'yellow_trim': 'amarelo', 'wheel': 'aro', 'tire': 'pneu', 'centre': 'amarelo', 'brake': 'disco', 'nuts': 'preto'}.get(n.split('.')[0], 'aro'), alvo={'pintura': 62000, 'interior': 20000, 'preto': 14000, 'cromado': 9000, 'aro': 4200}, faz_pinca=True),
  'porsche': dict(arq='p911_a.glb', M=Esc(.80, .80, .80) @ Matrix.Translation((.02, 0, .63)), roda=lambda n, c: n.startswith('Cylinder'), pinca=lambda n: n.split('.')[-1].startswith(('000_3', '001_3')), fora=lambda n: n.startswith(('boot.011', 'Plane.00' + '2_', 'Plane.003', 'Plane.004')),
    mat=lambda n, m: ({'silver': 'aro', 'plastic': 'aro_2', 'rubber': 'pneu', 'Material.001': 'pinca'}[m] if n.startswith('Cylinder') else 'preto' if n == 'window_rear.001_0' else 'lanterna' if n in ('Plane.001_0', 'boot.003_0') else 'pisca' if n == 'bumper_front.009_0' else {'full_black': 'preto', 'paint': 'pintura', 'tex_shiny': 'preto', 'window': 'vidro_escuro', 'logo': 'amarelo', 'silver': 'cromado', 'plastic': 'preto', 'lights': 'farol', 'glass': 'vidro', 'license': 'placa_carro'}.get(m, 'preto')), alvo={'pintura': 66000, 'preto': 24000, 'cromado': 9000, 'aro': 5500, 'aro_2': 3500, 'pneu': 2600}),
  'urus': dict(arq='lambo.glb', M=Esc(.0070, .0070, .0070) @ Matrix.Translation((0, 0, 77.03)), roda=lambda n, c: n.startswith(('RR_', 'RL_', 'FR_', 'FL_', 'Whl_', 'Universal_Cal', 'wheel003')), pinca=lambda n: n.startswith('Universal_Cal'), fora=lambda n: False,
    mat=lambda n, m: ({'TiresGum': 'pneu', 'Universal_Wheel': 'pinca' if 'Caliper' in n else 'disco', 'Chrome': 'aro_2', 'RimsChrome': 'aro', 'BreakDiscs': 'cromado'}[m] if n.startswith(('RR_', 'RL_', 'FR_', 'FL_', 'Whl_', 'Universal_Cal', 'wheel003')) else {'WhiteCar': 'pintura', 'Logo': 'amarelo', 'BreaksRedPaint': 'lanterna', 'ChromeBLurred': 'cromado', 'BreakDiscs': 'cromado', 'GreyElements': 'preto', 'FrameBlack': 'interior', 'BlackPaint': 'preto', 'RimsChrome': 'preto', 'BreakDiscs_1': 'cromado', 'Default_Material': 'pisca', 'emitbrake': 'lanterna', 'material': 'farol', 'LightsFrontLed': 'farol', 'Chrome': 'cromado', 'Mirror': 'espelho', 'LightsGlassBack': 'lanterna', 'LightsGlassFront': 'vidro', 'Glass': 'vidro_escuro'}.get(m, 'preto')), alvo={'aro': 6000, 'pneu': 3000}),
  'f1': dict(arq='cand/twin.glb', M=Esc(.80, .665, .80) @ Rz(-90), roda=lambda n, c: n.startswith(('ty_', 'br_disc', 'br_drum')), pinca=lambda n: n.startswith('br_caliper'), fora=lambda n: n.startswith(('Sphere', 'ch_ballast', 'ch_pitot')),
    mat=lambda n, m: 'cromado' if n.startswith('ty_nut') else 'faixa_pneu' if m == 'tyre_band' else 'pintura_2' if n in ('rw_flap', 'fw_flap2', 'pu_airbox') else 'pinca' if n.startswith('br_cal') else {'metal': 'cromado', 'carbon': 'carbono', 'dark': 'preto', 'carbon_matte': 'preto', 'paint': 'pintura', 'accent': 'detalhe', 'paint_white': 'pintura', 'rear_light': 'lanterna', 'titanium': 'cromado', 'disc': 'disco', 'wheel_cover': 'aro_2', 'rim': 'aro', 'rubber': 'pneu'}.get(m, 'preto'), alvo={'pneu': 3000, 'pintura': 60000}),
}
C = CARROS[QUAL]; bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=os.path.join(BX, C['arq'])); sc = bpy.context.scene; bpy.context.view_layer.update()
def mat(n):
    m = D.materials.get('g_'+n)
    if m: return m
    cor, me, ru, ve = MAT[n]; m = D.materials.new('g_'+n); m.use_nodes = True; b = next(x for x in m.node_tree.nodes if x.type == 'BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value = (*cor, 1); b.inputs['Metallic'].default_value = me; b.inputs['Roughness'].default_value = ru; b.inputs['Coat Weight'].default_value = ve; b.inputs['Coat Roughness'].default_value = .04; m.diffuse_color = (*cor, 1); return m
G = {}                                                                          # (grupo, material) -> lista de malhas soltas
for o in [o for o in sc.objects if o.type == 'MESH']:
    n0 = o.name; mt = o.data.materials[0].name.split('.0')[0] if o.data.materials and o.data.materials[0] else '-'; mt = 'Material.001' if o.data.materials and o.data.materials[0] and o.data.materials[0].name.startswith('Material.001') else mt
    if C['fora'](n0): continue
    b = bmesh.new(); b.from_mesh(o.data); b.transform(C['M'] @ o.matrix_world); bmesh.ops.remove_doubles(b, verts=b.verts, dist=2e-5)
    if (C['M'] @ o.matrix_world).determinant() < 0: bmesh.ops.reverse_faces(b, faces=b.faces)
    c = sum((v.co for v in b.verts), Vector())/max(1, len(b.verts)); eh = C['roda'](n0, o.matrix_world @ Vector(o.bound_box[0])) or C['pinca'](n0); mm = C['mat'](n0, mt)
    lados = [None]
    if eh: lados = [1, -1] if max(v.co.x for v in b.verts) > .3 and min(v.co.x for v in b.verts) < -.3 else [1 if c.x > 0 else -1]
    for s in lados:
        q = b.copy()
        if len(lados) > 1: bmesh.ops.delete(q, geom=[f for f in q.faces if f.calc_center_median().x*s < 0], context='FACES')
        if not q.faces: q.free(); continue
        cy = sum(v.co.y for v in q.verts)/len(q.verts); g = 'corpo' if not eh else ('pinca_' if C['pinca'](n0) else 'roda_')+('f' if cy < 0 else 't')+('e' if s > 0 else 'd'); G.setdefault((g, mm), []).append(q)
    b.free()
for o in list(D.objects): D.objects.remove(o)
GIRO = {}
def torto(w):                                                                   # roda que veio esterçada: angulo do eixo dela em relacao ao do carro
    import numpy as np; q = np.array([v[:] for v in w]); e = np.linalg.svd(q-q.mean(0), full_matrices=False)[2][2]; e = e if e[0] > 0 else -e; return math.atan2(e[1], e[0])
def monta(cheio):
    P = {}
    for (g, m), l in G.items():
        me = D.meshes.new(g+m); u = bmesh.new()
        for q in l: t = D.meshes.new('t'); q.to_mesh(t); u.from_mesh(t); D.meshes.remove(t)
        for uv in list(u.loops.layers.uv): u.loops.layers.uv.remove(uv)
        for cl in list(u.loops.layers.float_color)+list(u.loops.layers.color): (u.loops.layers.float_color if cl in list(u.loops.layers.float_color) else u.loops.layers.color).remove(cl)
        for f in u.faces: f.smooth = True; f.material_index = 0
        u.to_mesh(me); u.free(); me.materials.append(mat(m)); o = D.objects.new(g+'|'+m, me); sc.collection.objects.link(o); n = sum(len(p.vertices)-2 for p in me.polygons); roda = g != 'corpo'
        alvo = C['alvo'].get(m, 1e9) if cheio else {'pintura': 9000, 'preto': 1900, 'interior': 1100, 'cromado': 900, 'carbono': 2600, 'vidro': 500, 'vidro_escuro': 700, 'lanterna': 500, 'pneu': 420, 'aro': 800, 'aro_2': 260}.get(m, 260)
        bpy.context.view_layer.objects.active = o
        for x in bpy.context.selected_objects: x.select_set(False)
        o.select_set(True)
        if n > alvo: md = o.modifiers.new('d', 'DECIMATE'); md.ratio = alvo/n; md.use_collapse_triangulate = True; bpy.ops.object.modifier_apply(modifier='d')
        if me.has_custom_normals: bpy.ops.mesh.customdata_custom_splitnormals_clear()
        bpy.ops.object.shade_smooth_by_angle(angle=math.radians(38 if cheio else 46)); [bpy.ops.object.modifier_apply(modifier=x.name) for x in list(o.modifiers)]; P.setdefault(g, []).append(o)
    R = {}; eixo = {}
    for g in ['corpo']+[a+b for a in ('roda_', 'pinca_') for b in ('fe', 'fd', 'te', 'td')]:
        l = P.get(g); 
        if g.startswith('roda_'): w = [v.co for o in l if o.name.endswith('|pneu') for v in o.data.vertices]; eixo[g[5:]] = Vector([(min(v[i] for v in w)+max(v[i] for v in w))/2 for i in range(3)]); GIRO[g[5:]] = torto(w); eixo['r'] = (max(v.z for v in w)-min(v.z for v in w))/2
        if not l:
            e = D.objects.new(g, None); sc.collection.objects.link(e); e.location = eixo[g[-2:]]; R[g] = e
            if C.get('faz_pinca'):
                k = eixo[g[-2:]]; s = 1 if k.x > 0 else -1; b = bmesh.new(); N = 10; an = []
                for i in range(N+1):
                    a = math.radians(-32+64*i/N)+(0 if g[-2] == 't' else math.pi); an.append([b.verts.new((s*x, math.cos(a)*r, math.sin(a)*r)) for x, r in ((-.030, .118), (.034, .118), (.040, .128), (.040, .160), (.034, .170), (-.030, .170))])
                for p, q in zip(an, an[1:]):
                    for j in range(6): b.faces.new((p[j], p[(j+1) % 6], q[(j+1) % 6], q[j]))
                b.faces.new(an[0]); b.faces.new(an[-1]); bmesh.ops.recalc_face_normals(b, faces=b.faces); me = D.meshes.new(g); b.to_mesh(me); b.free(); me.materials.append(mat('pinca')); D.objects.remove(e); e = D.objects.new(g, me); sc.collection.objects.link(e); e.location = k; R[g] = e
            continue
        for x in bpy.context.selected_objects: x.select_set(False)
        for o in l: o.select_set(True)
        bpy.context.view_layer.objects.active = l[0]; bpy.ops.object.join(); o = bpy.context.object; o.name = g; o.data.name = g; R[g] = o
        if g != 'corpo':
            c = eixo[g[-2:]]; o.data.transform(Matrix.Translation(-c)); o.location = c
            if QUAL == 'porsche' and g[-2] == 'f': o.data.transform(Matrix.Rotation(-GIRO[g[-2:]], 4, 'Z')); o.location.y = -1.02
    return R, eixo
def placa(R):                                                                   # placa atras, encostada na lataria
    o = R['corpo']; dg = bpy.context.evaluated_depsgraph_get(); z = {'ferrari': .40}.get(QUAL); 
    if not z: return
    h = [o.ray_cast(Vector((x, 5, z+d)), Vector((0, -1, 0))) for x in (-.15, 0, .15) for d in (-.03, .03)]; y = max(p[1].y for p in h if p[0])+.012; b = bmesh.new(); bmesh.ops.create_cube(b, size=1); b.transform(Matrix.Translation((0, y, z)) @ Esc(.34, .010, .096)); me = D.meshes.new('placa_carro'); b.to_mesh(me); b.free(); me.materials.append(mat('placa_carro')); p = D.objects.new('placa_carro', me); sc.collection.objects.link(p); R['placa_carro'] = p; print('PLACA y', round(y, 3))
def nomes():
    for m in list(D.materials):
        if m.users == 0 or not m.name.startswith('g_'): continue
        m.name = m.name[2:]
for nome, cheio in (('c_'+QUAL, True), ('c_'+QUAL+'_leve', False)):
    R, eixo = monta(cheio); placa(R); [setattr(o.location, 'y', -1.02) for g, o in R.items() if QUAL == 'porsche' and g.endswith(('_fe', '_fd'))]; bpy.context.view_layer.update(); tri = {k: sum(len(p.vertices)-2 for p in o.data.polygons) if o.type == 'MESH' else 0 for k, o in R.items()}; P = [o.matrix_world @ Vector(v) for o in R.values() if o.type == 'MESH' for v in o.bound_box]
    print('FICHA', nome, json.dumps(dict(tri=sum(tri.values()), rodas=tri['roda_fe'], raio=round(eixo['r'], 3), eixos={k: [round(x, 3) for x in v] for k, v in eixo.items() if k != 'r'}, min=[round(min(p[i] for p in P), 2) for i in range(3)], max=[round(max(p[i] for p in P), 2) for i in range(3)])))
    for m in [m for m in D.materials if m.name.startswith('g_')]: m.name = m.name[2:]
    for x in bpy.context.selected_objects: x.select_set(False)
    for o in R.values(): o.select_set(True)
    f = os.path.join(SAI, nome+'.glb'); bpy.ops.export_scene.gltf(filepath=f, use_selection=True, export_yup=True, export_animations=False); print('ARQ', nome, os.path.getsize(f)//1024, 'KB')
    if FOLHA:
        sc.render.engine = 'BLENDER_WORKBENCH'; s = sc.display.shading; s.light = 'STUDIO'; s.color_type = 'MATERIAL'; s.show_cavity = True; sc.render.resolution_x = 640; sc.render.resolution_y = 400; sc.view_settings.view_transform = 'Standard'; sc.world = sc.world or D.worlds.new('w'); cam = D.objects.new('c', D.cameras.new('c')); cam.data.type = 'ORTHO'; cam.data.ortho_scale = 4.4; sc.collection.objects.link(cam); sc.camera = cam
        for i, d in enumerate([(1, -1.1, .55), (-1, 1.1, .55)]): d = Vector(d).normalized(); cam.location = Vector((0, 0, .45))+d*12; cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = FOLHA.replace('.png', f"_{'c' if cheio else 'l'}{i}.png"); bpy.ops.render.render(write_still=True)
        D.objects.remove(cam)
    for o in list(R.values()): D.objects.remove(o)
    for m in list(D.materials):
        if m.name in MAT: m.name = 'g_'+m.name
