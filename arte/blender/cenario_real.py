"""Pecas realistas do cenario (arvores, casas, predios, rochas, mobiliario) com fotos e modelos CC0 do Poly Haven.
Uso: blender --background --python cenario_real.py -- --exporta arquivo.glb [--vistas pasta] [--so arvore,casa_a]   Frente das casas = -Y, chao em z = 0."""
import bpy, bmesh, sys, os, math, random, numpy as np
from mathutils import Vector, Matrix, Quaternion, noise
A = sys.argv[sys.argv.index('--')+1:]; AQUI = os.path.dirname(os.path.abspath(__file__)); AS = os.path.join(AQUI, '..', 'assets'); arg = lambda k, d=None: A[A.index(k)+1] if k in A else d
SO = arg('--so').split(',') if '--so' in A else None; bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; D = bpy.data; quer = lambda n: SO is None or n in SO
lin = lambda h: [((int(h[i:i+2], 16)/255+.055)/1.055)**2.4 if int(h[i:i+2], 16) > 10 else int(h[i:i+2], 16)/255/12.92 for i in (1, 3, 5)]
MATS, IMS = {}, {}
def imagem(f, t=None, nc=False):
    k = (f, t)
    if k not in IMS:
        i = D.images.load(f); i.colorspace_settings.name = 'Non-Color' if nc else 'sRGB'
        if t and max(i.size) > t: i.scale(i.size[0]*t//max(i.size), i.size[1]*t//max(i.size)); i.pack()
        IMS[k] = i
    return IMS[k]
def mat(nome, tex=None, cor=None, rug=None, metal=0, t=1024, luz=None, alfa=False, cor_f=None, normal=True):
    """tex = nome em texturas/ ou caminho sem _cor.jpg; cor multiplica"""
    if nome in MATS: return MATS[nome]
    m = MATS[nome] = D.materials.new(nome); m.use_nodes = True; nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); L = nt.links; b.inputs['Metallic'].default_value = metal; b.inputs['Roughness'].default_value = rug if rug is not None else .8
    if cor: b.inputs['Base Color'].default_value = (*lin(cor), 1)
    if tex:
        base = tex if os.path.sep in tex or '/' in tex else os.path.join(AS, 'texturas', tex); i = nt.nodes.new('ShaderNodeTexImage'); i.image = imagem(cor_f or base+'_cor.jpg', t)
        if cor: x = nt.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = 1; x.inputs[7].default_value = (*lin(cor), 1); L.new(i.outputs[0], x.inputs[6]); L.new(x.outputs[2], b.inputs['Base Color'])
        else: L.new(i.outputs[0], b.inputs['Base Color'])
        if alfa: q = nt.nodes.new('ShaderNodeMath'); q.operation = 'GREATER_THAN'; q.inputs[1].default_value = .4; L.new(i.outputs[1], q.inputs[0]); L.new(q.outputs[0], b.inputs['Alpha'])
        if normal and os.path.exists(base+'_normal.jpg'): n = nt.nodes.new('ShaderNodeTexImage'); n.image = imagem(base+'_normal.jpg', t, True); nm = nt.nodes.new('ShaderNodeNormalMap'); L.new(n.outputs[0], nm.inputs['Color']); L.new(nm.outputs[0], b.inputs['Normal'])
        if os.path.exists(base+'_arm.jpg') and rug is None: r = nt.nodes.new('ShaderNodeTexImage'); r.image = imagem(base+'_arm.jpg', t, True); s = nt.nodes.new('ShaderNodeSeparateColor'); L.new(r.outputs[0], s.inputs[0]); L.new(s.outputs[1], b.inputs['Roughness']); L.new(s.outputs[2], b.inputs['Metallic'])
        if luz: e = nt.nodes.new('ShaderNodeTexImage'); e.image = imagem(luz, t); L.new(e.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 1
    elif luz: b.inputs['Emission Color'].default_value = (*lin(luz), 1); b.inputs['Emission Strength'].default_value = 1
    m.use_backface_culling = not alfa; return m
class Malha:                                                            # junta caixas, tubos e cartoes por material
    def __init__(s): s.v, s.f, s.uv, s.m, s.n = [], [], [], [], {}
    def face(s, P, U, m, normais=None):
        b = len(s.v); s.v += [Vector(p) for p in P]; s.f.append(tuple(range(b, b+len(P)))); s.uv.append(U); s.m.append(m)
        if normais: s.n.update({b+i: n for i, n in enumerate(normais)})
    def quadro(s, P, m, esc=1, rot=None):                               # uv em metros pela projecao da face
        P = [Vector(p) for p in P]; n = (P[1]-P[0]).cross(P[-1]-P[0]).normalized(); u = Vector((0, 0, 1)).cross(n); u = u.normalized() if u.length > .2 else Vector((1, 0, 0)); v = n.cross(u); s.face(P, [(p.dot(u)/esc, p.dot(v)/esc) for p in P], m)
    def caixa(s, a, b, m, esc=1, tira=''):
        x0, y0, z0 = a; x1, y1, z1 = b; F = {'-y': [(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)], '+y': [(x1, y1, z0), (x0, y1, z0), (x0, y1, z1), (x1, y1, z1)], '-x': [(x0, y1, z0), (x0, y0, z0), (x0, y0, z1), (x0, y1, z1)], '+x': [(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)], '+z': [(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], '-z': [(x0, y1, z0), (x1, y1, z0), (x1, y0, z0), (x0, y0, z0)]}
        for k, P in F.items():
            if k not in tira: s.quadro(P, m, esc)
    def tubo(s, pts, raios, m, n=8, esc=(1, 1), tampa=True):
        an = []; u0 = None; comp = 0
        for i, p in enumerate(pts):
            p = Vector(p); d = (Vector(pts[min(i+1, len(pts)-1)])-Vector(pts[max(i-1, 0)])).normalized(); u = (u0 - d*u0.dot(d)).normalized() if u0 else (d.orthogonal().normalized()); u0 = u; w = d.cross(u); r = raios[i] if isinstance(raios, (list, tuple)) else raios; comp += (p-Vector(pts[i-1])).length if i else 0; an.append(([p+(u*math.cos(6.28318*k/n)+w*math.sin(6.28318*k/n))*r for k in range(n)], [(u*math.cos(6.28318*k/n)+w*math.sin(6.28318*k/n)) for k in range(n)], comp))
        for (a, na, ca), (b, nb, cb) in zip(an, an[1:]):
            for k in range(n): j = (k+1) % n; s.face([a[k], a[j], b[j], b[k]], [(k/n*esc[0], ca/esc[1]), ((k+1)/n*esc[0], ca/esc[1]), ((k+1)/n*esc[0], cb/esc[1]), (k/n*esc[0], cb/esc[1])], m, [na[k], na[j], nb[j], nb[k]])
        if tampa: s.face(an[-1][0], [(q.x, q.y) for q in an[-1][0]], m)
    def obj(s, nome):
        me = D.meshes.new(nome); me.from_pydata([tuple(v) for v in s.v], [], s.f); ms = []; [ms.append(m) for m in s.m if m not in ms]; [me.materials.append(m) for m in ms]; ul = me.uv_layers.new(name='uv')
        for p, U, m in zip(me.polygons, s.uv, s.m): p.material_index = ms.index(m); [setattr(ul.data[l], 'uv', u) for l, u in zip(p.loop_indices, U)]
        me.update()
        if s.n: me.shade_smooth(); no = [tuple(v.normal) for v in me.vertices]; [no.__setitem__(i, tuple(n)) for i, n in s.n.items()]; me.normals_split_custom_set_from_vertices(no)
        o = D.objects.new(nome, me); sc.collection.objects.link(o); PRONTOS.append(o); return o
PRONTOS = []
# ---------- modelos escaneados, simplificados
def escaneado(nome, idm, partes=None, tri=1500, t=512, esc=1, gira=0, sufixo=None):
    antes = set(D.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(AS, 'modelos', idm, idm+'.gltf')); novos = [o for o in D.objects if o not in antes]; ms = [o for o in novos if o.type == 'MESH' and (partes is None or any(p == o.name or o.name.startswith(p+'.') for p in partes))]
    for o in ms: o.data = o.data.copy() if o.data.users > 1 else o.data; M = o.matrix_world.copy(); o.parent = None; o.data.transform(M); o.matrix_world = Matrix()
    if not ms: print('SEM PARTES', idm, [o.name for o in novos][:30]); return
    resto = [x for x in novos if x not in ms]
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in ms]; bpy.context.view_layer.objects.active = ms[0]
    if len(ms) > 1: bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active
    for x in resto: D.objects.remove(x)
    n = sum(len(p.vertices)-2 for p in o.data.polygons)
    if n > tri: md = o.modifiers.new('d', 'DECIMATE'); md.ratio = tri/n; bpy.ops.object.modifier_apply(modifier='d')
    c = [f(v.co[k] for v in o.data.vertices) for k in range(3) for f in (min, max)]; o.data.transform(Matrix.Rotation(gira, 4, 'Z') @ Matrix.Scale(esc, 4) @ Matrix.Translation((-(c[0]+c[1])/2, -(c[2]+c[3])/2, -c[4]))); o.name = o.data.name = nome; o.data.shade_smooth()
    for m in o.data.materials:
        for nd in m.node_tree.nodes:
            if nd.type == 'TEX_IMAGE' and nd.image and max(nd.image.size) > t: nd.image.scale(t, t*nd.image.size[1]//nd.image.size[0]); nd.image.pack()
        m.name = sufixo or 'foto_'+nome
    PRONTOS.append(o); print('ESC', nome, n, '->', sum(len(p.vertices)-2 for p in o.data.polygons), 'tam', [round((c[2*k+1]-c[2*k])*esc, 2) for k in range(3)])
# ---------- arvores
FO = lambda: mat('folha_arvore', os.path.join(AS, 'feitas', 'folhas'), rug=.75, alfa=True, cor_f=os.path.join(AS, 'feitas', 'folhas.png'))
def cartao(M, c, tam, eixo, giro, m, centro, celula=None, dobra=.12):       # quadro de folhas levemente dobrado, com luz macia
    d = Vector(eixo).normalized(); u = d.orthogonal().normalized(); u = Quaternion(d, giro) @ u; v = d.cross(u); x, y = celula if celula else (0, 0); k = .5 if celula else 1; c = Vector(c); P = [c-u*tam-v*tam, c+u*tam-v*tam, c+u*tam+v*tam, c-u*tam+v*tam]; U = [(x*k, y*k), (x*k+k, y*k), (x*k+k, y*k+k), (x*k, y*k+k)]; M.face(P, U, m, [((p-centro).normalized()*.75+d*.25+Vector((0, 0, .25))).normalized() for p in P])
def arvore(nome, sem, alt=5.4, copa=2.1, nb=78, casca='bark_brown_02'):
    R = random.Random(sem); M = Malha(); tr = mat('casca', casca, t=512); fl = FO(); cc = Vector((0, 0, alt-copa*.75)); tr_h = alt*.52; pts = [Vector((R.gauss(0, .05)*i, R.gauss(0, .05)*i, -.3+(tr_h+.3)*i/6)) for i in range(7)]; M.tubo(pts, [.24*(1-.45*i/6)*alt/5.4 for i in range(7)], tr, 9, (2, 1.4), False); topo = pts[-1]
    pontas = []
    for k in range(9):
        a = 6.283*k/9+R.uniform(-.3, .3); q = R.uniform(.35, 1.0); fim = cc+Vector((math.cos(a)*copa*.72*q, math.sin(a)*copa*.72*q, copa*(.75-.75*q+R.uniform(-.15, .2)))); ini = pts[4 if k % 3 == 0 else 5 if k % 3 == 1 else 6]; md = (ini+fim)/2+Vector((0, 0, -.12))+Vector((R.gauss(0, .1), R.gauss(0, .1), 0)); M.tubo([ini, md, fim], [.10*alt/5.4, .065*alt/5.4, .02], tr, 5, (1, 1.2), False); pontas.append(fim); pontas.append((md+fim)/2)
    for k in range(nb):
        y = 1-2*(k+.5)/nb; r = math.sqrt(1-y*y); a = k*2.39996; dirc = Vector((math.cos(a)*r, math.sin(a)*r, y*.80-.02)); c = cc+dirc*copa*R.uniform(.60, 1.0); lum = R.randrange(4); eixo = (dirc+Vector((R.gauss(0, .35), R.gauss(0, .35), R.gauss(0, .3)))); cartao(M, c, copa*R.uniform(.29, .42), eixo, R.uniform(0, 6.28), fl, cc, divmod(lum, 2))
    for p in pontas[:14]: cartao(M, p, copa*.40, Vector((R.gauss(0, 1), R.gauss(0, 1), .8)), R.uniform(0, 6.28), fl, cc, divmod(R.randrange(4), 2))
    M.obj(nome)
def araucaria(nome, sem, alt=9.5):
    R = random.Random(sem); M = Malha(); tr = mat('casca_escura', 'bark_brown_02', '#b8a898', t=512); fl = mat('folha_araucaria', os.path.join(AS, 'feitas', 'grimpa'), rug=.8, alfa=True, cor_f=os.path.join(AS, 'feitas', 'grimpa.png'), t=512); pts = [Vector((R.gauss(0, .03)*i, R.gauss(0, .03)*i, -.4+(alt+.2)*i/8)) for i in range(9)]; M.tubo(pts, [.26-.018*i for i in range(9)], tr, 8, (2, 1.4))
    for nivel, (z, L, n) in enumerate(((alt*.70, 1.5, 6), (alt*.80, 2.35, 9), (alt*.88, 2.5, 10), (alt*.95, 1.9, 9), (alt*.99, 1.0, 6))):      # candelabro: galhos retos que sobem na ponta
        for k in range(n):
            a = 6.283*(k+.5*(nivel % 2))/n+R.uniform(-.12, .12); L2 = L*R.uniform(.85, 1.1); d = Vector((math.cos(a), math.sin(a), 0)); i0 = Vector((0, 0, z)); P = [i0, i0+d*L2*.45+Vector((0, 0, -.10*L2)), i0+d*L2*.82+Vector((0, 0, .02)), i0+d*L2+Vector((0, 0, .30*L2*.6))]; M.tubo(P, [.06, .045, .03, .015], tr, 4, (1, 1), False); c0 = Vector((0, 0, z))
            for q, t in ((.62, .36), (.84, .46), (1.02, .50)): c = i0+d*L2*q+Vector((0, 0, .05+.30*L2*.6*max(0, q-.7)/.3)); [cartao(M, c+Vector((0, 0, .04*j)), t*R.uniform(.9, 1.15), Vector((R.gauss(0, .25)+d.x*.3*(j-.5), R.gauss(0, .25)+d.y*.3*(j-.5), 1 if j < 2 else .25)), R.uniform(0, 6.28), fl, c0-Vector((0, 0, .8))) for j in range(2)]
    M.obj(nome)
def palmeira(nome, sem, alt=6.2):
    R = random.Random(sem); M = Malha(); tr = mat('casca_palma', 'palm_tree_bark', t=512); fl = mat('folha_palma', os.path.join(AS, 'feitas', 'palma'), rug=.6, alfa=True, cor_f=os.path.join(AS, 'feitas', 'palma.png')); inc = R.uniform(.5, 1.3); pts = [Vector((inc*(i/10)**2, 0, -.3+(alt+.3)*i/10)) for i in range(11)]; M.tubo(pts, [.20-.009*i+(.06 if i == 0 else 0) for i in range(11)], tr, 9, (2, 1.1)); t0 = pts[-1]
    for k in range(17):
        a = 2.39996*k; ele = 1.15-1.45*(k/17); L = R.uniform(2.3, 2.9); d = Vector((math.cos(a), math.sin(a), 0)); la = Vector((-d.y, d.x, 0)); p = t0.copy(); an = ele; ns = 6; larg = .62; col = []
        for i in range(ns+1): col.append((p.copy(), an)); p = p+(d*math.cos(an)+Vector((0, 0, math.sin(an))))*L/ns; an -= .30+.05*i*.6
        for (p1, a1), (p2, a2), i in zip(col, col[1:], range(ns)):
            for s in (-1, 1):
                n1, n2 = [Vector((0, 0, math.cos(q)))-d*math.sin(q) for q in (a1, a2)]; q1, q2 = p1+la*s*larg-n1*.26, p2+la*s*larg-n2*.26; P = [p1, p2, q2, q1] if s > 0 else [p1, q1, q2, p2]; v0, v1 = (.5, .98) if s > 0 else (.5, .02); U = [(i/ns, v0), ((i+1)/ns, v0), ((i+1)/ns, v1), (i/ns, v1)]; U = U if s > 0 else [U[0], U[3], U[2], U[1]]; M.face(P, U, fl, [(n1+Vector((0, 0, .5))).normalized()]*4)
    co = mat('coco', cor='#5a4526', rug=.7)
    for k in range(5): a = k*1.3; c = t0+Vector((math.cos(a)*.20, math.sin(a)*.20, -.16)); M.tubo([c+Vector((0, 0, -.12)), c+Vector((0, 0, -.07)), c, c+Vector((0, 0, .08))], [.02, .09, .11, .05], co, 7)
    M.obj(nome)
def moita(nome, sem, r=.75, n=26):
    R = random.Random(sem); M = Malha(); fl = FO(); c0 = Vector((0, 0, r*.15))
    for k in range(n): a = 2.39996*k; q = math.sqrt((k+.5)/n); c = Vector((math.cos(a)*r*q*.75, math.sin(a)*r*q*.75, r*(.72-.50*q*q))); cartao(M, c, r*R.uniform(.32, .46), (c-c0)+Vector((R.gauss(0, .2), R.gauss(0, .2), R.gauss(0, .2))), R.uniform(0, 6.28), fl, c0-Vector((0, 0, .3)), divmod(R.randrange(4), 2))
    M.obj(nome)
def capim(nome, sem, h=.42):
    R = random.Random(sem); M = Malha(); m = mat('folha_capim', os.path.join(AS, 'feitas', 'capim'), rug=.85, alfa=True, cor_f=os.path.join(AS, 'feitas', 'capim.png'), t=1024)
    for k in range(3): a = 3.1416*k/3+R.uniform(-.2, .2); d = Vector((math.cos(a), math.sin(a), 0))*h*.62; o = Vector((R.uniform(-.06, .06), R.uniform(-.06, .06), -.03)); c = R.randrange(4)/4; M.face([o-d, o+d, o+d+Vector((0, 0, h)), o-d+Vector((0, 0, h))], [(c+.012, .01), (c+.238, .01), (c+.238, .97), (c+.012, .97)], m, [Vector((0, 0, 1))]*4)
    M.obj(nome)
# ---------- casas e predios
PA = lambda: mat('parede', 'painted_plaster_wall', t=1024); TE = lambda: mat('telha', 'clay_roof_tiles_02', t=1024); CO = lambda: mat('concreto', 'concrete_wall_008', t=1024); MD = lambda: mat('madeira', 'brown_planks_03', t=512); BR = lambda: mat('branco', cor='#ecebe6', rug=.45); VI = lambda: mat('vidro_casa', cor='#1d262b', rug=.06, metal=.35); ME = lambda: mat('metal', cor='#6b7076', rug=.38, metal=.9)
def janela(M, x, z, w, h, y, fr=-1):
    M.caixa((x-w/2-.07, y-.05, z-.07), (x+w/2+.07, y+.02, z+h+.07), BR(), tira='+y'); M.caixa((x-w/2, y-.065, z), (x-.015, y, z+h), VI(), tira='+y'); M.caixa((x+.015, y-.065, z), (x+w/2, y, z+h), VI(), tira='+y'); M.caixa((x-w/2-.13, y-.13, z-.13), (x+w/2+.13, y, z-.06), CO()); M.caixa((x-w/2-.12, y-.09, z+h+.07), (x+w/2+.12, y, z+h+.13), BR())
def porta(M, x, z, y, w=.92, h=1.95): M.caixa((x-w/2-.08, y-.05, z), (x+w/2+.08, y+.02, z+h+.08), BR()); M.caixa((x-w/2, y-.075, z), (x+w/2, y, z+h), MD(), .8); M.caixa((x+w/2-.13, y-.12, z+.92), (x+w/2-.09, y-.07, z+1.05), ME())
def telhado(M, x0, y0, x1, y1, z, h, beiral=.38, quatro=True):
    a, b, c, d = x0-beiral, y0-beiral, x1+beiral, y1+beiral; zb = z-.06; rec = (d-b)/2*(.95 if quatro else 0); ym = (b+d)/2; p1, p2 = Vector((a+rec, ym, z+h)), Vector((c-rec, ym, z+h)); A_, B_, C_, D_ = Vector((a, b, zb)), Vector((c, b, zb)), Vector((c, d, zb)), Vector((a, d, zb)); t = TE(); M.quadro([A_, B_, p2, p1], t, 1.6); M.quadro([C_, D_, p1, p2], t, 1.6)
    if quatro: M.quadro([B_, C_, p2], t, 1.6); M.quadro([D_, A_, p1], t, 1.6)
    else: M.quadro([(x1, y0, z), (x1, y1, z), (x1, ym, z+h*.92)], PA(), 2); M.quadro([(x0, y1, z), (x0, y0, z), (x0, ym, z+h*.92)], PA(), 2)
    M.caixa((a, b, zb-.10), (c, d, zb), BR(), tira='+z'); cr = mat('cumeeira', 'clay_roof_tiles_02', '#c9a090', t=512); M.tubo([p1, p2], .075, cr, 7)
    if quatro: [M.tubo([q, w], .06, cr, 6) for q, w in ((A_, p1), (D_, p1), (B_, p2), (C_, p2))]
def caixa_dagua(M, x, y, z): az = mat('azul_dagua', cor='#2f6ea8', rug=.5); M.tubo([(x, y, z), (x, y, z+.55), (x, y, z+.60)], [.42, .50, .52], az, 14); M.tubo([(x, y, z+.60), (x, y, z+.72)], [.54, .30], az, 14); M.caixa((x-.5, y-.5, z-.12), (x+.5, y+.5, z), CO())
def casa_a():
    M = Malha(); x0, y0, x1, y1 = -3.1, -2.4, 3.1, 2.4; M.caixa((x0, y0, -.4), (x1, y1, 2.75), PA(), 2.2, '+z-z'); M.caixa((x0-.05, y0-.05, -.4), (x1+.05, y1+.05, .26), CO(), 2, '-z'); telhado(M, x0, y0, x1, y1, 2.78, 1.35); porta(M, -1.0, .26, y0); janela(M, 1.45, 1.05, 1.5, 1.1, y0); janela(M, -2.35, 1.35, .7, .8, y0)
    M.caixa((-2.0, y0-1.35, -.4), (.1, y0, .20), CO(), 2); [M.caixa((x-.09, y0-1.27, .20), (x+.09, y0-1.09, 2.25), BR()) for x in (-1.85, -.05)]; M.quadro([(-2.2, y0-1.55, 2.16), (.3, y0-1.55, 2.16), (.3, y0+.02, 2.62), (-2.2, y0+.02, 2.62)], TE(), 1.6); M.caixa((-2.2, y0-1.55, 2.06), (.3, y0, 2.15), BR()); M.caixa((x1+.0, -1.2, 1.1), (x1+.35, -.5, 1.55), BR()); M.obj('casa_a')
def casa_b():
    M = Malha(); x0, y0, x1, y1 = -2.7, -2.3, 2.7, 2.3; M.caixa((x0, y0, -.4), (x1, y1, 5.25), PA(), 2.2, '+z-z'); M.caixa((x0-.05, y0-.05, -.4), (x1+.05, y1+.05, .26), CO(), 2, '-z'); telhado(M, x0, y0, x1, y1, 5.28, 1.2, quatro=False); porta(M, 1.75, .26, y0)
    pg = mat('portao', cor='#8f969c', rug=.45, metal=.6); [M.caixa((-2.2, y0-.06, .06+.20*k), (.75, y0-.02, .24+.20*k), pg) for k in range(11)]; M.caixa((-2.32, y0-.09, 2.24), (.87, y0, 2.36), CO()); M.caixa((x0, y0-1.05, 2.72), (x1, y0, 2.88), CO(), 2); janela(M, -1.35, 3.0, 1.5, 1.85, y0); janela(M, 1.2, 3.45, 1.35, 1.1, y0)
    [M.caixa((x0+.03+.19*k, y0-1.0, 2.88), (x0+.055+.19*k, y0-.975, 3.68), ME()) for k in range(29)]; M.caixa((x0, y0-1.03, 3.68), (x1, y0-.95, 3.74), ME()); [M.caixa((x, y0-1.02, 2.88), (x+.05, y0, 2.93), ME()) for x in (x0, x1-.05)]; M.obj('casa_b')
def casa_c():                                                           # sobradinho com venda embaixo
    M = Malha(); x0, y0, x1, y1 = -3.6, -2.6, 3.6, 2.6; M.caixa((x0, y0, -.4), (x1, y1, 3.35), PA(), 2.2, '+z-z'); M.caixa((x0-.04, y0-.04, 3.35), (x1+.04, y1+.04, 3.95), PA(), 2.2); M.caixa((x0-.09, y0-.09, 3.90), (x1+.09, y1+.09, 4.02), CO(), 2); M.caixa((x0-.05, y0-.05, -.4), (x1+.05, y1+.05, .2), CO(), 2, '-z'); vt = VI(); M.caixa((-3.1, y0-.05, .55), (-.2, y0, 2.3), vt); [M.caixa((x-.03, y0-.08, .5), (x+.03, y0, 2.35), BR()) for x in (-3.1, -2.13, -1.17, -.2)]; M.caixa((-3.15, y0-.09, 2.30), (-.15, y0, 2.40), BR()); M.caixa((-3.15, y0-.12, .42), (-.15, y0, .55), CO()); porta(M, .75, .2, y0, 1.15, 2.1); janela(M, 2.55, 1.1, 1.1, 1.05, y0)
    to_a, to_b = mat('toldo_a', 'denim_fabric_04', '#e8564a', rug=.9, t=512, normal=False), mat('toldo_b', 'denim_fabric_04', '#ffffff', rug=.9, t=512, normal=False)
    for k in range(14): x = -3.3+k*.35; m = to_a if k % 2 else to_b; M.quadro([(x, y0-1.25, 2.35), (x+.35, y0-1.25, 2.35), (x+.35, y0-.02, 2.85), (x, y0-.02, 2.85)], m, .6); M.quadro([(x, y0-1.25, 2.13), (x+.35, y0-1.25, 2.13), (x+.35, y0-1.25, 2.35), (x, y0-1.25, 2.35)], m, .6); M.quadro([(x+.35, y0-1.25, 2.34), (x, y0-1.25, 2.34), (x, y0-.02, 2.84), (x+.35, y0-.02, 2.84)], m, .6)
    caixa_dagua(M, 2.2, 1.0, 4.14); M.caixa((-2.6, .4, 4.02), (-1.7, 1.2, 4.6), BR()); M.obj('casa_c')
def predio(nome, fac, larg, prof, andares, tom):
    M = Malha(); h = 2.55; base = 3.3; f = mat(nome+'_fachada', os.path.join(AS, 'feitas', fac), luz=os.path.join(AS, 'feitas', fac+'_luz.jpg'), t=1024); W = larg*h; P = prof*h; H = base+andares*h; x0, y0, x1, y1 = -W/2, -P/2, W/2, P/2; u = h*4
    for (a, b), n in (((Vector((x0, y0, 0)), Vector((x1, y0, 0))), larg), ((Vector((x1, y0, 0)), Vector((x1, y1, 0))), prof), ((Vector((x1, y1, 0)), Vector((x0, y1, 0))), larg), ((Vector((x0, y1, 0)), Vector((x0, y0, 0))), prof)):
        s = random.Random(nome+str(n)+str(a)).randrange(4)/4; M.face([a+Vector((0, 0, base)), b+Vector((0, 0, base)), b+Vector((0, 0, H)), a+Vector((0, 0, H))], [(s, 0), (s+n/4, 0), (s+n/4, andares/4), (s, andares/4)], f)
        d = (b-a).normalized(); no = Vector((d.y, -d.x, 0)); L = (b-a).length; M.quadro([a+Vector((0, 0, -.4)), b+Vector((0, 0, -.4)), b+Vector((0, 0, base)), a+Vector((0, 0, base))], CO(), 2.4); nv = max(1, int(L/2.6)); lj = mat('vitrine', cor='#20282c', rug=.08, metal=.3, luz='#6a5a40')
        for k in range(nv): p = a+d*(L*(k+.5)/nv); q = d*(L/nv*.40); M.quadro([p-q+no*.03+Vector((0, 0, .35)), p+q+no*.03+Vector((0, 0, .35)), p+q+no*.03+Vector((0, 0, 2.35)), p-q+no*.03+Vector((0, 0, 2.35))], lj); [M.quadro([p+w+no*.05+Vector((0, 0, .3)), p+w+d*.07+no*.05+Vector((0, 0, .3)), p+w+d*.07+no*.05+Vector((0, 0, 2.42)), p+w+no*.05+Vector((0, 0, 2.42))], ME()) for w in (-q, -d*.03, q)]
    M.caixa((x0-.55, y0-.55, base-.32), (x1+.55, y1+.55, base-.08), CO(), 2.4); M.caixa((x0-.14, y0-.14, H-.10), (x1+.14, y1+.14, H+.75), CO(), 2.4); M.caixa((-1.4, -1.2, H+.75), (1.0, 1.1, H+2.4), CO(), 2.4); caixa_dagua(M, x1-1.2, y1-1.2, H+.88); M.tubo([(x0+.8, y0+.8, H+.7), (x0+.8, y0+.8, H+4.4)], [.05, .02], ME(), 5); lz = mat('letreiro', cor='#ffffff', rug=.4, luz=tom)
    M.quadro([(-W*.30, y0-.60, base-.02), (W*.30, y0-.60, base-.02), (W*.30, y0-.60, base+.62), (-W*.30, y0-.60, base+.62)], mat('letreiro_'+nome, cor=tom, rug=.4, luz=tom)); M.caixa((-W*.30-.05, y0-.59, base-.07), (W*.30+.05, y0-.50, base+.67), ME())
    if larg > 3:                                                        # sacadas
        for k in range(andares):
            for x in (-W/4, W/4): z = base+k*h; M.caixa((x-1.1, y0-.85, z-.02), (x+1.1, y0, z+.10), CO(), 2); M.caixa((x-1.1, y0-.85, z+.10), (x+1.1, y0-.82, z+.92), VI()); M.caixa((x-1.12, y0-.87, z+.92), (x+1.12, y0-.80, z+.97), ME())
    M.obj(nome)
def poste_rua():                                                        # poste de concreto com cruzeta, isoladores e luminaria; os fios sao do jogo
    M = Malha(); c = CO(); M.tubo([(0, 0, -.4), (0, 0, 3), (0, 0, 7.4)], [.16, .13, .09], c, 9, (1, 1.5)); M.caixa((-.95, -.06, 6.75), (.95, .06, 6.87), MD(), .8); iso = mat('isolador', cor='#7a4a34', rug=.25); [M.tubo([(x, 0, 6.87), (x, 0, 6.95), (x, 0, 7.05)], [.03, .055, .03], iso, 7) for x in (-.85, -.42, .42, .85)]; M.tubo([(.30, .22, 5.35), (.30, .22, 5.42), (.30, .22, 6.08), (.30, .22, 6.14)], [.17, .19, .19, .10], ME(), 12); M.caixa((.1, .0, 5.6), (.3, .2, 5.7), ME()); M.tubo([(0, 0, 5.15), (0, -.7, 5.55), (0, -1.5, 5.62)], .032, ME(), 6); M.caixa((-.10, -1.95, 5.57), (.10, -1.42, 5.67), ME()); M.caixa((-.08, -1.90, 5.555), (.08, -1.50, 5.575), mat('janela_luz', cor='#fff2d8', rug=.4, luz='#ffd9a0')); M.obj('poste')
def quiosque():
    M = Malha(); pl = mat('palha', 'thatch_roof_angled', t=1024); w = MD(); n = 12; ap = Vector((0, 0, 3.75))
    for k in range(n):
        a, b = 6.28318*k/n, 6.28318*(k+1)/n
        for r1, z1, r2, z2 in ((2.75, 2.0, 1.55, 2.95), (1.65, 2.82, 0.02, 3.75)): P = [Vector((math.cos(a)*r1, math.sin(a)*r1, z1)), Vector((math.cos(b)*r1, math.sin(b)*r1, z1)), Vector((math.cos(b)*r2, math.sin(b)*r2, z2)), Vector((math.cos(a)*r2, math.sin(a)*r2, z2))]; M.quadro(P, pl, 1.4); M.quadro(P[::-1], pl, 1.4)
    [M.tubo([(math.cos(a)*1.75, math.sin(a)*1.75, -.3), (math.cos(a)*1.75, math.sin(a)*1.75, 2.6)], .075, mat('casca_palma', 'palm_tree_bark', t=512), 7) for a in [6.28318*(k+.5)/6 for k in range(6)]]; M.caixa((-1.45, -1.35, 0), (1.45, -1.05, 1.02), w, .9); M.caixa((-1.6, -1.55, 1.02), (1.6, -.95, 1.10), w, .9); M.caixa((-1.45, 1.0, 0), (1.45, 1.2, 1.9), w, .9); [M.caixa((-1.35, .78, z), (1.35, 1.0, z+.04), w, .9) for z in (.8, 1.3, 1.75)]; R = random.Random(2)
    [M.tubo([(x, .89, z+.04), (x, .89, z+.24), (x, .89, z+.34)], [.04, .04, .015], mat('garrafa_'+str(k % 3), cor=('#2f7a45', '#8a4a22', '#c9b45a')[k % 3], rug=.12), 7) for z in (.8, 1.3) for k, x in enumerate([-1.2+.2*q for q in range(13)])]
    for x in (-1.0, 0, 1.0): M.tubo([(x, -2.0, 0), (x, -2.0, .62)], .04, ME(), 6); M.tubo([(x, -2.0, .62), (x, -2.0, .70)], .19, w, 12)
    M.obj('quiosque')
def guarda_sol():
    M = Malha(); a, b = [mat('lona_'+n, 'denim_fabric_04', c, rug=.9, t=512, normal=False) for n, c in (('a', '#f06a4a'), ('b', '#fffaf0'))]; n = 12; M.tubo([(0, 0, -.2), (0, 0, 2.35)], .025, BR(), 7)
    for k in range(n): p, q = 6.28318*k/n, 6.28318*(k+1)/n; m = a if k % 2 else b; P = [Vector((math.cos(p)*1.45, math.sin(p)*1.45, 1.86)), Vector((math.cos(q)*1.45, math.sin(q)*1.45, 1.86)), Vector((0, 0, 2.42))]; M.quadro(P, m, .6); M.quadro(P[::-1], m, .6); M.quadro([P[0]-Vector((0, 0, .14)), P[1]-Vector((0, 0, .14)), P[1], P[0]], m, .6)
    for x, y, g in ((.75, .1, .3), (-.8, -.2, -.35)):                    # espreguicadeiras
        Q = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(g, 4, 'Z'); f = lambda *p: Q @ Vector(p); M.quadro([f(-.28, -.85, .30), f(.28, -.85, .30), f(.28, .25, .30), f(-.28, .25, .30)], b, .6); M.quadro([f(-.28, .25, .30), f(.28, .25, .30), f(.28, .85, .72), f(-.28, .85, .72)], b, .6); M.quadro([f(.28, .25, .29), f(-.28, .25, .29), f(-.28, .85, .71), f(.28, .85, .71)], b, .6); [M.tubo([f(u, v, 0), f(u, v, .30)], .02, MD(), 5) for u in (-.26, .26) for v in (-.8, .2)]; [M.tubo([f(u, -.86, .30), f(u, .25, .30), f(u, .86, .73)], .022, MD(), 5) for u in (-.29, .29)]
    M.obj('guarda_sol')
def arquibancada():
    M = Malha(); me, w, c = ME(), MD(), CO()
    for k in range(5): y, z = .2+k*.78, .55+k*.46; M.caixa((-6, y, z), (6, y+.36, z+.06), w, .9); M.caixa((-6, y+.36, z-.40), (6, y+.78, z-.35), me); M.caixa((-6, y+.36, z-.35), (6, y+.39, z+.0), me)
    for x in (-6, -3, 0, 3, 6): M.tubo([(x, .1, 0), (x, .1, .5), (x, 4.2, 2.9), (x, 4.2, -.2)], .045, me, 6); M.tubo([(x, 4.25, 2.8), (x, 4.25, 4.75)], .05, me, 6); M.tubo([(x, 4.25, 4.75), (x, .3, 5.15)], .045, me, 6)
    for z in (3.2, 3.6): M.tubo([(-6, 4.25, z), (6, 4.25, z)], .03, me, 5)
    az = mat('cobertura', cor='#c9ccd0', rug=.35, metal=.7); n = 48
    for k in range(n): x, xx = -6.3+12.6*k/n, -6.3+12.6*(k+1)/n; za, zb = .03*(k % 2), .03*((k+1) % 2); P = [Vector((x, 0, 5.22+za)), Vector((xx, 0, 5.22+zb)), Vector((xx, 4.6, 4.80+zb)), Vector((x, 4.6, 4.80+za))]; M.quadro(P, az); M.quadro(P[::-1], az)
    M.obj('arquibancada')
def largada():                                                          # portico de trelica como em autodromo; vao de 17,2 m
    M = Malha(); me = mat('trelica', cor='#9aa0a6', rug=.32, metal=.95); w = 8.9; t = .032
    def treli(p0, p1, u, v, passo=.62, s=.30):
        p0, p1, u, v = map(Vector, (p0, p1, u, v)); L = (p1-p0).length; d = (p1-p0)/L; n = max(1, round(L/passo)); K = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
        for a, b in K: M.tubo([p0+u*s*a+v*s*b, p1+u*s*a+v*s*b], t, me, 6)
        for i in range(n):
            for j in range(4): (a, b), (a2, b2) = K[j], K[(j+1) % 4]; q0, q1 = p0+d*L*i/n, p0+d*L*(i+1)/n; x1, x2 = q0+u*s*a+v*s*b, q1+u*s*a2+v*s*b2; M.tubo([x1, x2] if (i+j) % 2 else [q0+u*s*a2+v*s*b2, q1+u*s*a+v*s*b], t*.55, me, 4, tampa=False)
    for x in (-w, w): treli((x, 0, .5), (x, 0, 7.2), (1, 0, 0), (0, 1, 0)); M.caixa((x-.75, -.75, -.3), (x+.75, .75, .5), CO(), 2)
    treli((-w, 0, 6.9), (w, 0, 6.9), (0, 0, 1), (0, 1, 0), .70); treli((-w, 0, 4.9), (w, 0, 4.9), (0, 0, 1), (0, 1, 0), .70, .2); lz = mat('janela_luz', cor='#fff2d8', rug=.4, luz='#ffd9a0')
    for k in range(6): x = -6.5+k*2.6; M.caixa((x-.16, -.62, 4.40), (x+.16, -.34, 4.62), mat('preto_c', cor='#17181a', rug=.5)); M.caixa((x-.13, -.60, 4.385), (x+.13, -.36, 4.405), lz)
    M.obj('largada')
def pneus():
    ant = len(PRONTOS); escaneado('pneu_b', 'old_tyre', tri=230, t=512, esc=.62); o = PRONTOS.pop(); m0 = o.data.materials[0]; m0.name = 'foto_pneu'; pin = [m0.copy(), m0.copy()]
    for q, h in zip(pin, ('#d3302c', '#f2f0ea')): q.name = 'pneu_'+h[1:4]; b = next(n for n in q.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); [q.node_tree.links.remove(l) for l in list(b.inputs['Base Color'].links)]; b.inputs['Base Color'].default_value = (*lin(h), 1)
    v = np.array([p.co[:] for p in o.data.vertices]); ex = np.ptp(v, axis=0); k = int(np.argmin(ex)); R = {0: Matrix.Rotation(math.pi/2, 4, 'Y'), 1: Matrix.Rotation(math.pi/2, 4, 'X'), 2: Matrix()}[k]; o.data.transform(R); zs = [p.co.z for p in o.data.vertices]; xs = [p.co.x for p in o.data.vertices]; h, d = max(zs)-min(zs), max(xs)-min(xs); o.data.transform(Matrix.Translation((0, 0, -min(zs)))); L = []
    for i in range(3):
        for j in range(4): n = o.copy(); n.data = o.data.copy(); n.data.materials.clear(); n.data.materials.append(pin[(i+j//2) % 2] if j in (1, 2) else m0); n.data.transform(Matrix.Translation(((i-1)*d*1.0, (.02 if j % 2 else -.02), j*h*.93)) @ Matrix.Rotation(i*1.3+j*.8, 4, 'Z')); sc.collection.objects.link(n); L.append(n)
    D.objects.remove(o); bpy.ops.object.select_all(action='DESELECT'); [x.select_set(True) for x in L]; bpy.context.view_layer.objects.active = L[0]; bpy.ops.object.join(); o = bpy.context.object; o.name = o.data.name = 'pneus'; PRONTOS.append(o); print('ESC pneus', d, h)
def placa_curva():
    M = Malha(); a, p = mat('amarelo_placa', cor='#f2b90f', rug=.35), mat('preto_c', cor='#17181a', rug=.5); M.caixa((-.04, 0, -.3), (.04, .06, 1.5), ME()); M.caixa((-.62, -.03, .85), (.62, 0, 1.75), a)
    for x in (-.30, .18): M.quadro([(x-.12, -.034, .93), (x+.06, -.034, .93), (x+.30, -.034, 1.30), (x+.12, -.034, 1.30)], p); M.quadro([(x+.12, -.034, 1.30), (x+.30, -.034, 1.30), (x+.06, -.034, 1.67), (x-.12, -.034, 1.67)], p)
    M.obj('seta')
def cata_vento():
    M = Malha(); b = BR(); M.tubo([(0, 0, -.5), (0, 0, 13)], [.42, .20], b, 14, (1, 3)); M.caixa((-.32, -.9, 12.8), (.32, .9, 13.45), b)
    for k in range(3):
        a = 6.28318*k/3+.5; d = Vector((math.sin(a), 0, math.cos(a))); l = Vector((math.cos(a), 0, -math.sin(a))); c = Vector((0, -1.0, 13.1)); P = [c+d*.2-l*.12, c+d*.2+l*.12, c+d*1.4+l*.34, c+d*5.8+l*.06, c+d*5.8-l*.05, c+d*1.4-l*.12]; M.quadro([p+Vector((0, -.03, 0)) for p in P][::-1], b); M.quadro([p+Vector((0, .03, 0)) for p in P], b)
    M.tubo([(0, -1.22, 13.1), (0, -1.1, 13.1), (0, -.85, 13.1)], [.05, .24, .26], b, 10); M.obj('cata_vento')
def cone():
    M = Malha(); l, b = mat('laranja', cor='#f2541b', rug=.55), BR(); M.caixa((-.19, -.19, 0), (.19, .19, .035), l); M.tubo([(0, 0, .03), (0, 0, .26)], [.135, .098], l, 14, tampa=False); M.tubo([(0, 0, .26), (0, 0, .42)], [.098, .073], b, 14, tampa=False); M.tubo([(0, 0, .42), (0, 0, .62)], [.073, .032], l, 14); M.obj('cone')
FEITO = {'arvore': lambda: arvore('arvore', 1), 'arvore_b': lambda: arvore('arvore_b', 5, 6.8, 2.5, 96), 'arvore_c': lambda: arvore('arvore_c', 9, 4.4, 1.9, 66), 'araucaria': lambda: araucaria('araucaria', 2), 'araucaria_b': lambda: araucaria('araucaria_b', 6, 12), 'palmeira': lambda: palmeira('palmeira', 3), 'palmeira_b': lambda: palmeira('palmeira_b', 8, 4.8), 'arbusto': lambda: moita('arbusto', 4), 'capim': lambda: capim('capim', 5),
    'casa_a': casa_a, 'casa_b': casa_b, 'casa_c': casa_c, 'predio': lambda: predio('predio', 'fachada_a', 4, 3, 6, '#ff5a3c'), 'predio_b': lambda: predio('predio_b', 'fachada_b', 3, 3, 9, '#3cc8ff'), 'predio_c': lambda: predio('predio_c', 'fachada_c', 4, 4, 13, '#ffd23c'), 'poste': poste_rua, 'quiosque': quiosque, 'guarda_sol': guarda_sol, 'arquibancada': arquibancada, 'largada': largada, 'pneus': pneus, 'seta': placa_curva, 'cata_vento': cata_vento, 'cone': cone,
    'pedra': lambda: escaneado('pedra', 'namaqualand_boulder_05', tri=700, esc=.8), 'pedra_b': lambda: escaneado('pedra_b', 'rock_moss_set_01', ['rock_moss_set_01_rock01'], 700, esc=1.2), 'samambaia': lambda: escaneado('samambaia', 'fern_02', ['fern_02_c'], 900, 512, 1.5, sufixo='folha_samambaia'), 'flor': lambda: escaneado('flor', 'flower_gazania', ['flower_gazania_c_LOD0', 'flower_gazania_d_LOD0'], 1000, 512, 1.6, sufixo='folha_flor'), 'arbusto_b': lambda: escaneado('arbusto_b', 'shrub_03', ['shrub_03_a'], 1500, 512, 1.3, sufixo='folha_arbusto'),
    'luminaria': lambda: escaneado('luminaria', 'street_lamp_01', tri=2200, sufixo=None), 'banco': lambda: escaneado('banco', 'painted_wooden_bench', tri=630, esc=.85), 'lixeira': lambda: escaneado('lixeira', 'metal_trash_can', ['metal_trash_can', 'metal_trash_can_lid'], 700, esc=.85), 'hidrante': lambda: escaneado('hidrante', 'fire_hydrant', ['fire_hydrant'], 800, esc=.85), 'carro_coberto': lambda: escaneado('carro_coberto', 'covered_car', tri=3000, esc=.80), 'vaso': lambda: escaneado('vaso', 'planter_box_01', tri=700, esc=.85), 'mesa': lambda: escaneado('mesa', 'outdoor_table_chair_set_01', tri=1500, esc=.85)}
import time
for n, f in FEITO.items():
    if quer(n): t0 = time.time(); f(); o = PRONTOS[-1]; print('PECA', n, sum(len(p.vertices)-2 for p in o.data.polygons), [m.name for m in o.data.materials], round(time.time()-t0, 1), 's')
if '--vistas' in A:
    w = D.worlds.new('w'); sc.world = w; w.use_nodes = True; nt = w.node_tree; e = nt.nodes.new('ShaderNodeTexEnvironment'); e.image = D.images.load(os.path.join(AS, 'ceus', 'kloofendal_48d_partly_cloudy_puresky.hdr')); nt.links.new(e.outputs[0], next(n for n in nt.nodes if n.type == 'BACKGROUND').inputs[0]); s = D.lights.new('s', 'SUN'); s.energy = 3.5; s.angle = .01; so = D.objects.new('s', s); so.rotation_euler = (.7, .25, -.6); sc.collection.objects.link(so); bpy.ops.mesh.primitive_plane_add(size=400); bpy.context.object.data.materials.append(mat('chao_v', 'leafy_grass', cor='#cccccc'))
    x = 0; lado = 1; fila = [o for o in PRONTOS]; tot = 0
    for o in fila: b = np.array([v.co[:] for v in o.data.vertices]); lx = max(1.2, np.ptp(b[:, 0])); x += lx/2+.5; o.location.x = x; x += lx/2+.5; o['tam'] = lx
    c = D.cameras.new('c'); co = D.objects.new('c', c); sc.collection.objects.link(co); sc.camera = co; sc.render.engine = 'BLENDER_EEVEE'; sc.eevee.taa_render_samples = 16; sc.render.resolution_x = 1500; sc.render.resolution_y = 620; sc.view_settings.view_transform = 'AgX'; k = 0; i = 0
    while i < len(fila):
        ini = i; x0 = fila[i].location.x-fila[i]['tam']/2; alt = 1
        while i < len(fila) and (fila[i].location.x+fila[i]['tam']/2-x0 < 26 or i == ini): alt = max(alt, max(v.co.z for v in fila[i].data.vertices)); i += 1
        x1 = fila[i-1].location.x+fila[i-1]['tam']/2; larg = max(x1-x0, alt*2.2)+1; c.lens = 40; d = larg*40/36; co.location = ((x0+x1)/2, -d-3, alt*.45+1.2); co.rotation_euler = (Vector(((x0+x1)/2, 0, alt*.42))-co.location).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = os.path.join(arg('--vistas'), f'cen_{arg("--prefixo", "")}{k}.png'); bpy.ops.render.render(write_still=True); k += 1
    for o in fila: o.location.x = 0
if '--exporta' in A:
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in PRONTOS]; f = arg('--exporta'); bpy.ops.export_scene.gltf(filepath=f, use_selection=True, export_yup=True, export_image_format='WEBP', export_image_quality=86, export_animations=False); print('ARQ', round(os.path.getsize(f)/1e6, 2), 'MB', len(PRONTOS), 'pecas')
