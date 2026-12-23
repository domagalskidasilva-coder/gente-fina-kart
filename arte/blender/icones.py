"""Icones dos itens da corrida, renderizados de objetos 3D. Uso: blender -b -t 4 -P icones.py -- pasta [nome ...]"""
import bpy, math, sys, os
from mathutils import Vector
A = sys.argv[sys.argv.index('--') + 1:]; SAI = A[0]; SO = A[1:]
def limpa():
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.samples = 96; s.cycles.use_denoising = True; s.cycles.device = 'CPU'
    s.render.film_transparent = True; s.render.resolution_x = s.render.resolution_y = 320; s.render.image_settings.file_format = 'PNG'; s.render.image_settings.color_mode = 'RGBA'; s.view_settings.view_transform = 'Standard'; s.view_settings.exposure = -.62
    w = bpy.data.worlds.new('m'); s.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.55, .62, .75, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .55
    def area(p, t, e, c):
        d = bpy.data.lights.new('l', 'AREA'); d.energy = e; d.size = t; d.color = c; o = bpy.data.objects.new('l', d); s.collection.objects.link(o); o.location = p; o.rotation_euler = (-Vector(p)).to_track_quat('-Z', 'Y').to_euler()
    area((-3, -4, 5), 2.2, 520, (1, .95, .88)); area((4, -2, 1.5), 1.6, 240, (.7, .85, 1)); area((1.5, 4, 3.5), 2, 620, (1, 1, 1)); area((0, -5, -2), 3, 60, (1, .9, .8))
    c = bpy.data.cameras.new('c'); c.lens = 85; k = bpy.data.objects.new('c', c); s.collection.objects.link(k); k.location = (0, -9.2, 2.1); k.rotation_euler = (-Vector(k.location)).to_track_quat('-Z', 'Y').to_euler(); s.camera = k
def mat(n, cor, metal=0., rug=.4, verniz=0., emite=0., vidro=0.):
    m = bpy.data.materials.new(n); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*cor, 1); b.inputs['Metallic'].default_value = metal; b.inputs['Roughness'].default_value = rug; b.inputs['Coat Weight'].default_value = verniz; b.inputs['Coat Roughness'].default_value = .05; b.inputs['Transmission Weight'].default_value = vidro
    if emite: b.inputs['Emission Color'].default_value = (*cor, 1); b.inputs['Emission Strength'].default_value = emite
    return m
def malha(n, v, f, m, liso=True, bisel=0.):
    me = bpy.data.meshes.new(n); me.from_pydata(v, [], f); me.update(); o = bpy.data.objects.new(n, me); bpy.context.scene.collection.objects.link(o); me.materials.append(m)
    for p in me.polygons: p.use_smooth = liso
    if bisel: b = o.modifiers.new('b', 'BEVEL'); b.width = bisel; b.segments = 4; b.limit_method = 'ANGLE'; b.angle_limit = .6
    return o
def torno(n, perfil, m, lados=96):                     # perfil [(raio, altura)], gira em volta do Z
    v = [(r * math.cos(a), r * math.sin(a), z) for r, z in perfil for a in [2 * math.pi * i / lados for i in range(lados)]]; f = [(j * lados + i, j * lados + (i + 1) % lados, (j + 1) * lados + (i + 1) % lados, (j + 1) * lados + i) for j in range(len(perfil) - 1) for i in range(lados)]
    o = malha(n, v, f, m); e = o.modifiers.new('e', 'EDGE_SPLIT'); e.split_angle = .7; return o
def forma(n, pontos, prof, m, bisel=.03):               # contorno plano (x, z) com espessura em y
    c = bpy.data.curves.new(n, 'CURVE'); c.dimensions = '2D'; c.fill_mode = 'BOTH'; c.extrude = prof; c.bevel_depth = bisel; c.bevel_resolution = 4; s = c.splines.new('POLY'); s.points.add(len(pontos) - 1); s.use_cyclic_u = True
    for p, (x, y) in zip(s.points, pontos): p.co = (x, y, 0, 1)
    o = bpy.data.objects.new(n, c); bpy.context.scene.collection.objects.link(o); o.rotation_euler = (math.pi / 2, 0, 0); c.materials.append(m); return o
def curva(n, pontos, raio, m, ciclo=False):
    c = bpy.data.curves.new(n, 'CURVE'); c.dimensions = '3D'; c.bevel_depth = raio; c.bevel_resolution = 6; s = c.splines.new('NURBS'); s.points.add(len(pontos) - 1); s.use_endpoint_u = True; s.order_u = 3; s.use_cyclic_u = ciclo
    for p, q in zip(s.points, pontos): p.co = (*q, 1)
    o = bpy.data.objects.new(n, c); bpy.context.scene.collection.objects.link(o); c.materials.append(m); return o
def junto(l, rot, esc=1., pos=(0, 0, 0)):
    e = bpy.data.objects.new('g', None); bpy.context.scene.collection.objects.link(e)
    for o in l: o.parent = e
    e.rotation_euler = rot; e.scale = (esc,) * 3; e.location = pos; return e
RAIO = [(.16, .62), (-.30, -.06), (-.02, -.06), (-.16, -.62), (.32, .12), (.03, .12)]
def enrola(o, r):                                       # encosta o desenho plano na curva do cilindro
    s = o.modifiers.new('r', 'REMESH'); s.mode = 'SHARP'; s.octree_depth = 6; s.use_remove_disconnected = False; bpy.context.view_layer.update(); d = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(d)); w = o.matrix_world.copy(); n = bpy.data.objects.new('adesivo', me); bpy.context.scene.collection.objects.link(n)
    for v in me.vertices: q = w @ v.co; a = q.x / r; rr = r - q.y; v.co = (rr * math.sin(a), -rr * math.cos(a), q.z)
    bpy.data.objects.remove(o); return n
def turbo():
    azul = mat('azul', (.012, .10, .62), .55, .22, 1.); cromo = mat('cromo', (.86, .88, .9), 1, .12); lat = mat('latao', (.85, .55, .2), 1, .25); am = mat('amarelo', (1, .62, .02), 0, .3, .6); br = mat('branco', (.9, .9, .9), 0, .35, .5); pr = mat('preto', (.02, .02, .022), 0, .45)
    arco = [(.70 * math.cos(a), .92 + .52 * math.sin(a)) for a in [math.pi / 2 * i / 14 for i in range(12)]]
    l = [torno('corpo', [(0, -1.32), (.52, -1.32), (.64, -1.27), (.70, -1.16), (.70, .92)] + arco + [(.20, 1.46)], azul), torno('faixa1', [(.703, -.98), (.712, -.97), (.712, -.90), (.703, -.89)], br), torno('faixa2', [(.703, .72), (.712, .73), (.712, .80), (.703, .81)], br),
         torno('gola', [(.20, 1.40), (.25, 1.42), (.25, 1.55), (.17, 1.57), (.17, 1.72), (0, 1.72)], cromo), torno('volante', [(0, 1.72), (.10, 1.72), (.10, 1.80), (.30, 1.81), (.33, 1.86), (.30, 1.93), (0, 1.94)], mat('verm', (.7, .02, .02), 0, .3, .7))]
    b = torno('bico', [(0, 0), (.085, 0), (.085, .30), (.12, .31), (.12, .44), (.07, .45), (.07, .55), (0, .55)], lat); b.rotation_euler = (0, math.pi / 2, 0); b.location = (.12, 0, 1.63); l.append(b)
    r = forma('raio', [(x * 1.12, z * 1.12 - .08) for x, z in RAIO], .012, am, .006); r.location = (0, -.008, 0); l.append(enrola(r, .70)); junto(l, (.10, .34, 0), .98, (-.08, 0, -.22))
def oleo():
    am = mat('galao', (.95, .42, .01), 0, .32, .5); pr = mat('tampa', (.015, .015, .018), 0, .35, .4); ol = mat('oleo', (.004, .003, .003), 0, .03, 1.); br = mat('rotulo', (.03, .03, .035), 0, .3, .5); gt = mat('gota', (.95, .55, .05), 0, .2, .8)
    corpo = malha('galao', [(x, y, z) for y in (-.34, .34) for x, z in [(-.78, -1.05), (.78, -1.05), (.78, .62), (.42, 1.02), (-.30, 1.02), (-.78, .74)]], [(5, 4, 3, 2, 1, 0), (6, 7, 8, 9, 10, 11)] + [(i, (i + 1) % 6, (i + 1) % 6 + 6, i + 6) for i in range(6)], am, True, .13)
    e = corpo.modifiers.new('n', 'WEIGHTED_NORMAL'); g = torno('gargalo', [(.20, 0), (.20, .16), (.27, .16), (.27, .42), (.24, .45), (0, .45)], pr, 24); g.location = (.10, 0, 1.0)
    alca = curva('alca', [(-.50, 0, .98), (-.66, 0, 1.28), (-.34, 0, 1.42), (-.06, 0, 1.24)], .075, am); rot = forma('rotulo', [(-.56, -.80), (.56, -.80), (.56, .36), (-.56, .36)], .008, br, .012); rot.location = (0, -.345, 0)
    gota = [(.0, .24)] + [(.27 * math.sin(a), -.32 - .27 * math.cos(a)) for a in [math.pi * 2 * i / 40 + math.pi for i in range(5, 36)]]; gt0 = forma('gota', [(x * 1.25, z * 1.25 + .06) for x, z in gota], .014, gt, .012); gt0.location = (0, -.37, 0)
    junto([corpo, g, alca, rot, gt0], (0, .12, .42), .92, (-.10, 0, .10))
    m = bpy.data.metaballs.new('poca'); m.resolution = m.render_resolution = .035; m.materials.append(ol); o = bpy.data.objects.new('poca', m); bpy.context.scene.collection.objects.link(o)
    for x, y, r in [(-.5, -.2, .62), (.15, -.45, .70), (.75, -.25, .58), (1.15, -.55, .34), (-1.12, -.5, .30), (.35, .1, .7), (-.35, -.75, .38)]: b = m.elements.new(); b.co = (x, y, 0); b.radius = r
    o.scale = (1, 1, .16); o.location = (0, -.25, -1.0)
def pneu():
    bo = mat('borracha', (.018, .018, .02), 0, .62); al = mat('roda', (.72, .74, .78), 1, .2, .4); esc = mat('fundo', (.03, .03, .035), .6, .4); vm = mat('cubo', (.75, .02, .02), .2, .25, .8); br = mat('letra', (.9, .9, .9), 0, .5)
    R = 1.32; w = .46; l = [torno('pneu', [(.80, -.36), (.84, -.43), (1.02, -w - .03), (1.20, -w), (R - .03, -.38), (R, -.27), (R, .27), (R - .03, .38), (1.20, w), (1.02, w + .03), (.84, .43), (.80, .36)], bo, 128)]
    for fila, (z, larg) in enumerate([(-.27, .20), (0, .18), (.27, .20)]):
        n = 44; vs, fs = [], []
        for i in range(n):
            a0 = 2 * math.pi * (i + .5 * (fila % 2)) / n; da = 2 * math.pi / n * .36; k = len(vs)
            for r in (R - .02, R + .055):
                for sa, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1)): a = a0 + sa * da + sz * .025 * (1 if fila else -1); vs.append((r * math.cos(a), r * math.sin(a), z + sz * larg / 2))
            fs += [(k + 4, k + 5, k + 6, k + 7), (k, k + 1, k + 5, k + 4), (k + 1, k + 2, k + 6, k + 5), (k + 2, k + 3, k + 7, k + 6), (k + 3, k, k + 4, k + 7)]
        l.append(malha('sulco', vs, fs, bo, False, .008))
    l += [torno('aro', [(.70, .30), (.80, .33), (.83, .40), (.80, .43), (.74, .38), (.68, .10), (.68, -.3), (.80, -.36)], al), torno('disco', [(0, .02), (.66, .02)], esc), torno('cubo', [(0, .33), (.10, .33), (.13, .30), (.13, .2)], vm, 48), torno('friso', [(1.00, w + .031), (1.03, w + .036), (1.06, w + .024)], br, 128)]
    for i in range(5):
        a = math.pi * 2 * i / 5
        for d in (-.13, .13):
            p, q = a + d * 1.2, a + d * .62; c = curva('raio', [(.10 * math.cos(p), .10 * math.sin(p), .24), (.42 * math.cos(q), .42 * math.sin(q), .27), (.75 * math.cos(q + d * .5), .75 * math.sin(q + d * .5), .30)], .05, al); l.append(c)
    junto(l, (math.radians(72), 0, math.radians(38)), 1.12)
def escudo():
    def cont(e): return [(x * e, z * e) for x, z in [(0, 1.25)] + [(.35, 1.17), (.70, 1.02), (1.05, .95)] + [(1.05 * math.cos(a) ** .8, .95 - 2.25 * math.sin(a) ** 1.35) for a in [math.pi / 2 * i / 22 for i in range(1, 22)]] + [(0, -1.32)] + [(-1.05 * math.cos(a) ** .8, .95 - 2.25 * math.sin(a) ** 1.35) for a in [math.pi / 2 * i / 22 for i in range(21, 0, -1)]] + [(-1.05, .95), (-.70, 1.02), (-.35, 1.17)]]
    cr = mat('cromo', (.82, .86, .92), 1, .14); az = mat('azul', (.01, .22, .75), .6, .2, 1.); cl = mat('claro', (.05, .50, 1), .3, .18, 1.); br = mat('estrela', (.95, .97, 1), .2, .2, .8)
    a = forma('borda', cont(1.12), .10, cr, .06); b = forma('campo', cont(.96), .06, az, .03); b.location = (0, -.12, 0); m = [(x, z) for x, z in cont(.96) if x >= 0]; c = forma('metade', m, .05, cl, .03); c.location = (0, -.145, 0)
    e = forma('estrela', [((.52 if i % 2 == 0 else .215) * math.sin(math.pi * i / 5), (.52 if i % 2 == 0 else .215) * math.cos(math.pi * i / 5) + .05) for i in range(10)], .03, br, .02); e.location = (0, -.26, 0); junto([a, b, c, e], (0, 0, math.radians(-24)), 1.06)
def buzina():
    cr = mat('cromo', (.88, .89, .9), 1, .1); vm = mat('verm', (.72, .012, .012), .25, .2, 1.); pr = mat('preto', (.02, .02, .022), 0, .4); am = mat('onda', (1, .66, .03), 0, .3, .4, .5); l = []
    def corneta(r, comp, y, z, m):
        p = [(.0, 0), (.13, 0), (.13, .16), (.09, .20)] + [(.09 + (r - .09) * (t ** 3.2), .2 + comp * t) for t in [i / 26 for i in range(27)]]; q = [(x - .035, h) for x, h in p[:3:-1] if x > .05]; o = torno('corneta', p + [(r + .03, .2 + comp), (r + .03, .235 + comp), (r - .01, .24 + comp)] + q, m); o.rotation_euler = (0, math.pi / 2, 0); o.location = (-1.25, y, z); return o
    l += [corneta(.66, 2.15, -.10, .42, vm), corneta(.50, 1.65, -.12, -.52, cr)]; b = torno('compressor', [(0, -.62), (.26, -.62), (.31, -.56), (.31, .80), (.26, .86), (0, .86)], pr, 48); b.location = (-1.34, .06, -.12); l.append(b); l.append(torno('cinta', [(.312, -.05), (.335, -.04), (.335, .06), (.312, .07)], cr)); l[-1].location = (-1.34, .06, .18)
    for i, r in enumerate((.42, .74)): l.append(curva('onda', [(1.30 + r * math.cos(a) * .8, -.10, .30 + r * math.sin(a)) for a in [math.radians(-52 + 104 * k / 10) for k in range(11)]], .062, am))
    junto(l, (0, math.radians(-14), math.radians(-20)), 1.0, (.04, 0, .06))
for f in (turbo, oleo, pneu, escudo, buzina):
    if SO and f.__name__ not in SO: continue
    limpa(); f(); bpy.context.scene.render.filepath = os.path.join(SAI, f.__name__ + '.png'); bpy.ops.render.render(write_still=True); print('FEITO', f.__name__)
