"""Ferramentas de modelagem usadas por pessoa.py, kart.py e cenario.py. Frente = -Y."""
import bpy, bmesh, sys, os, math, random, json
from mathutils import Vector, Matrix, Quaternion
A = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
AQUI = os.path.dirname(os.path.abspath(__file__))
OUT = A[A.index('--saida')+1] if '--saida' in A else AQUI
random.seed(7)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene

# ---------- utilidades ----------
def lin(h):
    h = h.lstrip('#'); c = [int(h[i:i+2], 16)/255 for i in (0, 2, 4)]
    return tuple(v/12.92 if v <= .04045 else ((v+.055)/1.055)**2.4 for v in c) + (1,)
MATS = {}
def mat(nome, cor, rug=.6, metal=0, vcor=False, brilho=0):
    if nome in MATS: return MATS[nome]
    m = bpy.data.materials.new(nome); m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value = lin(cor); b.inputs['Roughness'].default_value = rug
    b.inputs['Metallic'].default_value = metal
    if vcor:
        n = m.node_tree.nodes.new('ShaderNodeVertexColor'); n.layer_name = 'Cor'
        m.node_tree.links.new(n.outputs['Color'], b.inputs['Base Color'])
    MATS[nome] = m; return m
def malha(nome, vs, fs, m, liso=True):
    me = bpy.data.meshes.new(nome); me.from_pydata([tuple(v) for v in vs], [], fs); me.update()
    o = bpy.data.objects.new(nome, me); sc.collection.objects.link(o); me.materials.append(m)
    if liso: me.shade_smooth()
    return o
def curva(ps, n):
    ps = [Vector(p) for p in ps]; q = [ps[0]*2-ps[1]] + ps + [ps[-1]*2-ps[-2]]; r = []
    for i in range(1, len(q)-2):
        for k in range(n):
            t = k/n; a, b, c, d = q[i-1], q[i], q[i+1], q[i+2]
            r.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    r.append(ps[-1]); return r
def interp(v, t):
    t = max(0, min(1, t))*(len(v)-1); i = min(int(t), len(v)-2); f = t-i; f = f*f*(3-2*f)
    return v[i]*(1-f)+v[i+1]*f
def tubo(nome, ps, raios, m, seg=12, n=5, achata=1, cima=(0, 0, 1), fecha=True):
    """tubo ao longo dos pontos; raios interpolados; achata < 1 deixa a secao oval"""
    c = curva(ps, n); vs, fs = [], []; L = len(c)
    u = Vector(cima)
    for i, p in enumerate(c):
        t = (c[min(i+1, L-1)]-c[max(i-1, 0)]).normalized()
        a = t.cross(u)
        if a.length < 1e-3: a = t.cross(Vector((1, 0, .2)))
        a.normalize(); b = a.cross(t).normalized(); r = interp(raios, i/(L-1))
        for k in range(seg):
            w = 2*math.pi*k/seg; vs.append(p + a*math.cos(w)*r + b*math.sin(w)*r*achata)
    for i in range(L-1):
        for k in range(seg):
            k2 = (k+1) % seg; fs.append((i*seg+k, i*seg+k2, (i+1)*seg+k2, (i+1)*seg+k))
    if fecha:
        fs.append(tuple(reversed(range(seg)))); fs.append(tuple((L-1)*seg+k for k in range(seg)))
    o = malha(nome, vs, fs, m)
    bpy.context.view_layer.objects.active = o
    return o
def esfera(nome, c, r, m, sub=4):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub, radius=1, location=(0, 0, 0)); o = bpy.context.object
    o.name = nome; r = r if hasattr(r, '__len__') else (r,)*3
    for v in o.data.vertices: v.co = Vector((v.co.x*r[0], v.co.y*r[1], v.co.z*r[2])) + Vector(c)
    o.data.materials.append(m); o.data.shade_smooth(); return o
def aplica(o):
    bpy.context.view_layer.objects.active = o
    for x in bpy.context.selected_objects: x.select_set(False)
    o.select_set(True)
    for md in list(o.modifiers): bpy.ops.object.modifier_apply(modifier=md.name)
def junta(nome, os_):
    for x in bpy.context.selected_objects: x.select_set(False)
    for o in os_: o.select_set(True)
    bpy.context.view_layer.objects.active = os_[0]; bpy.ops.object.join(); o = bpy.context.object; o.name = nome; return o
def funde(o, voxel, suave=8, alvo=None):
    md = o.modifiers.new('r', 'REMESH'); md.mode = 'VOXEL'; md.voxel_size = voxel; md.use_smooth_shade = True
    md = o.modifiers.new('s', 'SMOOTH'); md.factor = .5; md.iterations = suave
    aplica(o)
    if alvo and len(o.data.polygons)*2 > alvo:
        md = o.modifiers.new('d', 'DECIMATE'); md.ratio = alvo/(len(o.data.polygons)*2); aplica(o)
    o.data.shade_smooth(); return o
def g(p, c, s):  # gaussiana
    return math.exp(-((p[0]-c[0])**2+(p[1]-c[1])**2+(p[2]-c[2])**2)/(2*s*s))
def mix(a, b, t): return tuple(a[i]*(1-t)+b[i]*t for i in range(3)) + (1,)

