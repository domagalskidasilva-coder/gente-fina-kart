"""Pecas do cenario, todas leves para repetir centenas de vezes. Uso: blender --background --python cenario.py -- [--exporta pasta] [--folha arquivo.png]"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import *
PECAS = {}
M = {k: mat(k, c, r, *x) for k, (c, r, *x) in {
 'tronco': ('#6b4a33', .9), 'folha': ('#4f8f3a', .85), 'folha_esc': ('#2f6b3b', .85), 'pinhao': ('#24523a', .85), 'palha': ('#c9a45c', .9), 'pedra': ('#8d8f94', .9), 'laranja': ('#ee6a1f', .6),
 'branco': ('#fbfaf3', .6), 'preto': ('#23252b', .85), 'vermelho': ('#d4262e', .5), 'amarelo': ('#ffc928', .45), 'azul': ('#1f3f9c', .5), 'metal': ('#aab0ba', .4, .8), 'telha': ('#b5532e', .85), 'parede': ('#ffffff', .85),
 'porta': ('#5b3a28', .7), 'vidro': ('#8fc3dd', .15), 'concreto': ('#b9b7b0', .9), 'madeira': ('#a9743f', .8), 'pele_a': ('#c98e6c', .8), 'pele_b': ('#8a5638', .8), 'janela_luz': ('#ffd98a', .4), 'fachada': ('#3b4460', .8), 'ouro': ('#ffc021', .25, .6), 'caixa': ('#2fb4d6', .2)}.items()}
def cx(c, t, m, w=0):
    x, y, z = [v/2 for v in t]; vs = [Vector((a*x, b*y, d*z))+Vector(c) for a in (-1, 1) for b in (-1, 1) for d in (-1, 1)]
    o = malha('cx', vs, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], M[m], False)
    if w: md = o.modifiers.new('b', 'BEVEL'); md.width = w; md.segments = 2; aplica(o); o.data.shade_smooth()
    return o
def tb(ps, rs, m, seg=8, n=2, ach=1): return tubo('t', ps, rs, M[m], seg, n, ach)
def bola(c, r, m, sub=2, rug=0):
    o = esfera('b', c, r, M[m], sub)
    if rug:
        for v in o.data.vertices: d = v.co-Vector(c); v.co = Vector(c)+d*(1+rug*math.sin(d.x*5.1+c[0])*math.sin(d.y*4.7+c[1]*3)*math.cos(d.z*5.3))
    return o
def poli(vs, fs, m): return malha('p', [Vector(v) for v in vs], fs, M[m], False)
def peca(nome, os_): o = junta(nome, os_); PECAS[nome] = o; return o
def telhado(w, d, z, h, b=.35): return poli([(-w/2-b, -d/2-b, z), (w/2+b, -d/2-b, z), (w/2+b, d/2+b, z), (-w/2-b, d/2+b, z), (-w/2-b, 0, z+h), (w/2+b, 0, z+h), (-w/2-b, -d/2-b, z-.14), (w/2+b, -d/2-b, z-.14), (w/2+b, d/2+b, z-.14), (-w/2-b, d/2+b, z-.14)], [(0, 1, 5, 4), (2, 3, 4, 5), (0, 4, 3), (1, 2, 5), (6, 7, 1, 0), (7, 8, 2, 1), (8, 9, 3, 2), (9, 6, 0, 3), (9, 8, 7, 6)], 'telha')

peca('arvore', [tb([(0, 0, -.3), (.05, 0, 1.2), (0, .05, 2.4)], [.24, .17, .12], 'tronco')] + [bola(c, r, m, 2, .10) for c, r, m in (((0, 0, 3.3), 1.35, 'folha'), ((.95, .2, 2.75), .90, 'folha_esc'), ((-.85, .35, 2.85), .95, 'folha'), ((.1, -.80, 2.75), .90, 'folha_esc'), ((.15, .75, 3.9), .85, 'folha'))])
ps = [tb([(0, 0, -.3), (.03, 0, 4), (0, 0, 8.3)], [.30, .22, .11], 'tronco', 9)]                 # araucaria: taca de galhos no alto
for camada, (z, r, n) in enumerate(((6.2, 1.9, 9), (7.1, 2.35, 10), (7.95, 1.75, 8))):
    for k in range(n):
        a = 2*math.pi*(k+.5*camada)/n; d = Vector((math.cos(a), math.sin(a), 0)); ps.append(tb([Vector((0, 0, z-.15)), Vector((0, 0, z+.02))+d*r*.6, Vector((0, 0, z+.42))+d*r], [.05, .045, .03], 'tronco', 5)); ps.append(bola(tuple(Vector((0, 0, z+.50))+d*r), (.52, .52, .30), 'pinhao', 1, .1))
        if camada == 1 and k % 2: ps.append(bola(tuple(Vector((0, 0, z+.18))+d*r*.62), (.36, .36, .20), 'pinhao', 1, .1))
ps.append(bola((0, 0, 8.5), (.62, .62, .36), 'pinhao', 1, .1)); peca('araucaria', ps)
ps = [tb([(0, 0, -.3), (.25, 0, 2.2), (.75, 0, 4.6)], [.22, .15, .12], 'tronco', 8, 4), bola((.68, .12, 4.5), .15, 'porta', 1), bola((.84, -.10, 4.48), .15, 'porta', 1)]
for k in range(9):
    a = 2*math.pi*k/9; d = Vector((math.cos(a), math.sin(a), 0)); l = d.cross(Vector((0, 0, 1))); c = Vector((.75, 0, 4.65)); vs, fs = [], []
    for j in range(6): q = j/5; p = c + d*2.1*q + Vector((0, 0, .75*math.sin(q*2.5)-.95*q*q)); w = .30*math.sin(min(1, q*1.25+.12)*math.pi)**.7+.01; vs += [p-l*w-Vector((0, 0, w*.55)), p, p+l*w-Vector((0, 0, w*.55))]
    for j in range(5):
        for i in (0, 1): b = j*3+i; fs += [(b, b+1, b+4, b+3)]
    o = poli(vs, fs, 'folha' if k % 2 else 'folha_esc'); md = o.modifiers.new('e', 'SOLIDIFY'); md.thickness = .03; aplica(o); ps.append(o)
peca('palmeira', ps)
peca('arbusto', [bola((0, 0, .32), (.62, .55, .48), 'folha', 2, .12), bola((.48, .12, .24), (.40, .38, .34), 'folha_esc', 1, .12), bola((-.45, -.10, .22), (.38, .40, .32), 'folha_esc', 1, .12)])
peca('pedra', [bola((0, 0, .25), (.75, .60, .52), 'pedra', 2, .28), bola((.62, .25, .12), (.34, .30, .26), 'pedra', 1, .25)])
peca('cone', [cx((0, 0, .03), (.46, .46, .06), 'laranja', .015), tb([(0, 0, .05), (0, 0, .72)], [.17, .035], 'laranja', 16), tb([(0, 0, .30), (0, 0, .46)], [.120, .092], 'branco', 16)])
ps = []
for i, (x, z, m) in enumerate(((-.36, .13, 'preto'), (.36, .13, 'preto'), (-.36, .39, 'vermelho'), (.36, .39, 'branco'), (-.36, .65, 'preto'), (.36, .65, 'preto'))):
    bpy.ops.mesh.primitive_torus_add(major_radius=.235, minor_radius=.125, major_segments=16, minor_segments=8, location=(x, 0, z)); o = bpy.context.object; bpy.ops.object.transform_apply(location=True); o.data.materials.append(M[m]); o.data.shade_smooth(); ps.append(o)
peca('pneus', ps)
peca('poste', [tb([(0, 0, -.2), (0, 0, 4.6)], [.09, .06], 'metal'), tb([(0, 0, 4.55), (0, -.55, 4.95), (0, -1.35, 4.95)], [.055, .05, .04], 'metal', 8, 4), cx((0, -1.55, 4.92), (.30, .60, .12), 'preto', .03), cx((0, -1.55, 4.85), (.22, .48, .03), 'janela_luz')])
def janela(x, y, z, w=.8, h=.8): return [cx((x, y, z), (w+.16, .10, h+.16), 'branco'), cx((x, y-.03, z), (w, .10, h), 'vidro'), cx((x, y-.06, z), (.05, .09, h), 'branco')]
peca('casa_a', [cx((0, 0, 1.35), (5, 4, 2.9), 'parede'), telhado(5, 4, 2.8, 1.35), cx((-1.2, -2.03, .95), (.95, .10, 1.9), 'porta'), cx((0, 0, .12), (5.2, 4.2, .35), 'concreto')] + janela(.4, -2.02, 1.55) + janela(1.75, -2.02, 1.55))
peca('casa_b', [cx((0, 0, 2.55), (4.2, 4, 5.2), 'parede'), telhado(4.2, 4, 5.15, 1.1), cx((0, -2.35, 2.72), (4.2, .75, .16), 'concreto'), cx((-1.05, -2.03, 1.05), (1.0, .10, 2.05), 'porta'), cx((1.0, -2.04, 1.25), (1.7, .10, 1.7), 'azul'), cx((0, -2.70, 3.05), (4.2, .05, .06), 'metal')] + [cx((x, -2.70, 2.9), (.05, .05, .45), 'metal') for x in (-2, -1.2, -.4, .4, 1.2, 2)] + janela(-1.0, -2.02, 3.95) + janela(1.0, -2.02, 3.95))
ps = [cx((0, 0, 7), (7, 7, 14.4), 'fachada'), cx((0, 0, 14.3), (7.4, 7.4, .4), 'concreto'), cx((1.5, 1, 15.2), (1.8, 1.8, 1.6), 'concreto')]
for an in range(6):
    for c in range(4):
        for f, (dx, dy) in enumerate(((0, -3.52), (0, 3.52), (-3.52, 0), (3.52, 0))):
            q = -2.4+1.6*c; z = 1.9+2.15*an; m = 'janela_luz' if random.random() < .55 else 'vidro'; ps.append(cx((q if dx == 0 else dx, dy if dx == 0 else q, z), (1.0, .08, 1.25) if dx == 0 else (.08, 1.0, 1.25), m))
peca('predio', ps)
ps = [tb([(0, 0, 2.05), (0, 0, 3.25)], [2.15, .08], 'palha', 14, 2), tb([(0, 0, 1.90), (0, 0, 2.08)], [2.05, 2.18], 'palha', 14, 2), cx((0, -.95, .95), (2.7, .45, .10), 'madeira', .02), cx((0, -.85, .45), (2.5, .10, .9), 'azul'), cx((0, 1.0, .95), (2.6, .12, 1.9), 'madeira')]
peca('quiosque', ps + [tb([(x, y, 0), (x, y, 2.2)], [.07]*2, 'madeira', 7) for x in (-1.3, 1.3) for y in (-1, 1)])
vs = [(0, 0, 2.45)]; n = 16
ps = [tb([(0, 0, -.1), (0, 0, 2.4)], [.035]*2, 'branco', 7)]
for k in range(n):
    a, b = 2*math.pi*k/n, 2*math.pi*(k+1)/n; ps.append(poli([(0, 0, 2.5), (math.cos(a)*1.35, math.sin(a)*1.35, 2.02), (math.cos(b)*1.35, math.sin(b)*1.35, 2.02), (math.cos(b)*1.35, math.sin(b)*1.35, 1.90), (math.cos(a)*1.35, math.sin(a)*1.35, 1.90), (0, 0, 2.4)], [(0, 1, 2), (1, 4, 3, 2), (5, 3, 4)], 'vermelho' if k//2 % 2 else 'branco'))
peca('guarda_sol', ps + [cx((.8, .3, .22), (.65, 1.7, .08), 'azul', .02)])
ps = [cx((0, .8*i+.1, .28+.45*i), (9, .8, .12), 'madeira') for i in range(4)] + [cx((x, 1.4, .8), (.12, 3.0, 1.6), 'metal') for x in (-4.3, 0, 4.3)] + [cx((0, 3.0, 2.35), (9, .08, .9), 'azul')]
for i in range(4):                                                                         # torcida
    for k in range(11):
        if random.random() < .16: continue
        x = -4.1+.82*k+random.uniform(-.12, .12); y = .8*i+.12; z = .34+.45*i; ps.append(tb([(x, y, z), (x, y+.02, z+.34), (x, y, z+.60)], [.20, .21, .10], random.choice(('vermelho', 'amarelo', 'branco', 'azul', 'laranja', 'folha')), 7)); ps.append(bola((x, y, z+.80), .185, random.choice(('pele_a', 'pele_b')), 1)); ps.append(bola((x, y+.03, z+.86), (.195, .19, .16), random.choice(('preto', 'porta', 'palha')), 1))
peca('arquibancada', ps)
L = 8.6; ps = [cx((s*L, 0, 3), (.55, .55, 6.2), 'vermelho', .04) for s in (-1, 1)] + [cx((s*L, 0, .25), (1.2, 1.2, .5), 'concreto', .04) for s in (-1, 1)] + [cx((0, 0, 6.6), (2*L+.55, .5, .35), 'vermelho', .03), cx((0, 0, 4.65), (2*L+.55, .3, .25), 'vermelho', .03)]
peca('largada', ps)
peca('seta', [cx((0, 0, .45), (.10, .10, 1.1), 'metal'), cx((0, -.07, 1.15), (1.5, .07, .8), 'amarelo', .02)] + [poli([(x, -.115, .85), (x+.25, -.115, .85), (x+.52, -.115, 1.15), (x+.25, -.115, 1.45), (x, -.115, 1.45), (x+.27, -.115, 1.15)], [(0, 1, 2, 5), (5, 2, 3, 4)], 'preto') for x in (-.58, 0)])
peca('mureta', [cx((0, 0, .32), (2.0, .34, .64), 'branco', .05), cx((0, 0, .32), (1.0, .36, .66), 'vermelho', .05)])
o = cx((0, 0, 0), (1.05, 1.05, 1.05), 'caixa', .13); ps = [o]
for ei in range(3):
    for s in (-1, 1): c = [0, 0, 0]; c[ei] = s*.535; ps.append(bola(tuple(c), tuple(.30 if i != ei else .04 for i in range(3)), 'amarelo', 2))
peca('caixa_item', ps)
bpy.ops.mesh.primitive_cylinder_add(radius=.42, depth=.12, vertices=28, rotation=(math.pi/2, 0, 0)); o = bpy.context.object; bpy.ops.object.transform_apply(rotation=True); o.data.materials.append(M['ouro']); md = o.modifiers.new('b', 'BEVEL'); md.width = .03; md.segments = 2; aplica(o); o.data.shade_smooth_by_angle(angle=.7) if hasattr(o.data, 'shade_smooth_by_angle') else None
peca('moeda', [o, tb([(0, -.085, 0), (0, .085, 0)], [.27]*2, 'amarelo', 24)])
peca('cata_vento', [tb([(s*.75, t*.75, 0), (s*.12, t*.12, 5.6)], [.05, .04], 'metal', 6) for s in (-1, 1) for t in (-1, 1)] + [cx((0, 0, z), (1.6-z*.24, 1.6-z*.24, .06), 'metal') for z in (1.4, 2.9, 4.3)] + [poli([(0, -.3, 5.8), (.28*math.cos(a)-.0, -.3, 5.8+.28*math.sin(a)), (1.15*math.cos(a), -.38, 5.8+1.15*math.sin(a)), (1.15*math.cos(a+.3), -.26, 5.8+1.15*math.sin(a+.3))], [(0, 1, 2, 3), (3, 2, 1, 0)], 'branco') for a in [2*math.pi*k/12 for k in range(12)]] + [cx((0, .55, 5.8), (.05, .9, .5), 'vermelho'), tb([(0, -.35, 5.8), (0, .5, 5.8)], [.08, .05], 'metal', 8)])
ps = [tb([(0, 0, 0), (0, 0, .10)], [.30, .28], 'preto', 24), tb([(0, 0, .10), (0, 0, .30)], [.24, .21], 'preto', 24), tb([(0, 0, .30), (0, 0, .36), (0, 0, .52), (0, 0, .60)], [.17, .10, .05, .09], 'ouro', 24, 5), tb([(0, 0, .60), (0, 0, .74), (0, 0, .98), (0, 0, 1.18)], [.12, .24, .29, .33], 'ouro', 28, 5), tb([(0, 0, 1.17), (0, 0, 1.21)], [.345, .345], 'ouro', 28), tb([(0, 0, 1.205), (0, 0, 1.215)], [.29, .29], 'laranja', 28), cx((0, -.235, .20), (.24, .03, .11), 'ouro', .01)]
for s in (-1, 1): ps.append(tb([(s*.28, 0, 1.08), (s*.47, 0, 1.10), (s*.50, 0, .92), (s*.36, 0, .78), (s*.23, 0, .74)], [.032]*2, 'ouro', 10, 5))
peca('taca', ps)
tot = {n: sum(len(p.vertices)-2 for p in o.data.polygons) for n, o in PECAS.items()}; print('TRI cenario', tot)
if '--exporta' in A:
    bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=os.path.join(AQUI, 'cenario.blend')); bpy.ops.object.select_all(action='SELECT')
    bpy.ops.export_scene.gltf(filepath=os.path.join(A[A.index('--exporta')+1], 'cenario.glb'), use_selection=True, export_yup=True)
if '--folha' in A:
    x = 0
    cor = M['parede'].node_tree.nodes
    for i, (n, o) in enumerate(PECAS.items()):
        b = [v.co for v in o.data.vertices]; w = max(v.x for v in b)-min(v.x for v in b); h = max(v.z for v in b); k = 3.0/max(w, h); o.scale = (k,)*3; o.location = ((i % 7)*3.7, -(i//7)*0, -(i//7)*3.9 + (.6*0)); 
    bpy.ops.object.camera_add(location=(11.1+7, -30, -2.4+5)); c = bpy.context.object; c.rotation_euler = (Vector((11.1, 0, -2.4))-c.location).to_track_quat('-Z', 'Y').to_euler(); c.data.type = 'ORTHO'; c.data.ortho_scale = 27; sc.camera = c
    l = bpy.data.lights.new('s', 'SUN'); l.energy = 3.5; lo = bpy.data.objects.new('s', l); sc.collection.objects.link(lo); lo.rotation_euler = (.8, .3, .4)
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND').inputs[0].default_value = (.55, .65, .8, 1)
    sc.render.engine = 'BLENDER_EEVEE'; sc.render.resolution_x = 1500; sc.render.resolution_y = 680; sc.view_settings.view_transform = 'Standard'; sc.render.filepath = A[A.index('--folha')+1]; bpy.ops.render.render(write_still=True)
