"""Kart do jogo. Frente = -Y, chao em z=0. As rodas e o volante sao objetos separados para girar no jogo.
Uso: blender --background --python kart.py -- [--exporta pasta] [--saida pasta]"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import *
PINT = mat('pintura', '#a3202c', .28); PIN2 = mat('pintura_2', '#f2efe8', .32); PLA = mat('plastico', '#26282e', .7)
PNE = mat('pneu', '#1b1c20', .88); MET = mat('metal', '#b9bdc6', .28, 1); ESC = mat('metal_escuro', '#4a4d55', .4, 1); BAN = mat('banco', '#34363d', .8); LUZF = mat('farol', '#fff6d8', .2); LUZT = mat('lanterna', '#d21f2b', .3)
def sec(y, w, h, zc, e=2.8, n=28):
    r = []
    for k in range(n):
        a = 2*math.pi*k/n; c, s = math.cos(a), math.sin(a); r.append(Vector((math.copysign(abs(c)**(2/e), c)*w, y, zc + math.copysign(abs(s)**(2/e), s)*h)))
    return r
def lofty(nome, secs, m):
    n = len(secs[0]); vs = [p for a in secs for p in a]; fs = []
    for j in range(len(secs)-1):
        for k in range(n): k2 = (k+1) % n; fs.append((j*n+k, (j+1)*n+k, (j+1)*n+k2, j*n+k2))
    fs.append(tuple(range(n))); fs.append(tuple((len(secs)-1)*n+k for k in reversed(range(n))))
    return malha(nome, vs, fs, m)
def bevel(o, w=.02, s=3):
    md = o.modifiers.new('b', 'BEVEL'); md.width = w; md.segments = s; md.limit_method = 'ANGLE'; aplica(o); o.data.shade_smooth(); return o
def caixa(nome, c, t, m, w=.02):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0)); o = bpy.context.object; o.name = nome
    for v in o.data.vertices: v.co = Vector((v.co.x*t[0], v.co.y*t[1], v.co.z*t[2])) + Vector(c)
    o.data.materials.append(m); return bevel(o, w)
P = []
# assoalho e bico
P.append(caixa('assoalho', (0, .02, .155), (.74, 1.62, .06), PLA, .025))
P.append(lofty('bico', [sec(*a) for a in ((-1.06, .10, .035, .20), (-1.03, .24, .075, .21), (-.92, .33, .115, .235), (-.74, .355, .150, .275), (-.54, .345, .175, .320), (-.40, .33, .185, .345), (-.36, .30, .160, .345))], PINT))
P.append(lofty('faixa', [sec(y, w, h, z, 2.6, 20) for y, w, h, z in ((-1.045, .05, .072, .215), (-.92, .095, .121, .240), (-.74, .105, .157, .280), (-.54, .105, .182, .325), (-.395, .10, .190, .350))], PIN2))
# laterais
for s in (-1, 1):
    o = lofty('lateral', [sec(*a) for a in ((-.42, .075, .06, .25), (-.38, .135, .095, .255), (-.10, .165, .115, .265), (.22, .165, .120, .275), (.44, .135, .100, .280), (.48, .08, .06, .28))], PINT)
    for v in o.data.vertices: v.co.x += s*.475
    P.append(o)
    o = lofty('friso', [sec(y, .172, .022, z) for y, z in ((-.36, .262), (-.10, .266), (.22, .276), (.42, .280))], PIN2)
    for v in o.data.vertices: v.co.x += s*.475
    P.append(o)
    P.append(tubo('escape', [(s*.19, .62, .34), (s*.20, .80, .36), (s*.205, .93, .43), (s*.205, 1.02, .50)], [.040, .042, .050, .060], MET, 16, 5))
    P.append(tubo('boca_escape', [(s*.205, 1.005, .486), (s*.205, 1.022, .502)], [.048]*2, PLA, 16, 2))
    P.append(tubo('eixo_f', [(0, -.64, .26), (s*.50, -.64, .26)], [.030]*2, ESC, 10, 2)); P.append(tubo('eixo_t', [(0, .66, .30), (s*.54, .66, .30)], [.036]*2, ESC, 10, 2))
    o = esfera('farol', (s*.215, -.945, .285), (.055, .040, .042), LUZF, 3); P.append(o)
    P.append(caixa('lanterna', (s*.30, .905, .30), (.10, .03, .05), LUZT, .012))
# para-choques
P.append(tubo('pc_frente', [(-.52, -.80, .17), (-.46, -1.02, .16), (-.22, -1.13, .16), (0, -1.15, .16), (.22, -1.13, .16), (.46, -1.02, .16), (.52, -.80, .17)], [.036]*2, PLA, 12, 5))
P.append(tubo('pc_tras', [(-.46, .72, .22), (-.44, .93, .22), (0, .97, .22), (.44, .93, .22), (.46, .72, .22)], [.034]*2, PLA, 12, 6))
# banco e motor
b = lofty('banco', [sec(*a) for a in ((.02, .20, .035, .235), (.06, .235, .05, .235), (.30, .245, .055, .240), (.42, .245, .10, .30))], BAN); P.append(b)
enc = tubo('encosto', [(0, .40, .26), (0, .47, .44), (0, .515, .62), (0, .53, .74)], [.235, .250, .235, .15], BAN, 22, 6, .24, (0, -1, .1)); P.append(enc)
P.append(tubo('encosto_borda', [(-.235, .40, .30), (-.255, .455, .46), (-.225, .50, .66), (-.11, .525, .775), (0, .53, .80), (.11, .525, .775), (.225, .50, .66), (.255, .455, .46), (.235, .40, .30)], [.026]*2, PIN2, 10, 5))
P.append(caixa('motor', (0, .70, .36), (.34, .24, .20), ESC, .03))
for k in range(5): P.append(caixa('aleta', (0, .62+.04*k, .485), (.24, .016, .07), MET, .005))
P.append(tubo('filtro', [(0, .70, .50), (0, .70, .60)], [.075, .065], PIN2, 18, 2))
P.append(tubo('coluna', [(0, -.40, .40), (0, -.215, .585)], [.020]*2, ESC, 10, 2))
for s in (-1, 1): P.append(caixa('pedal', (s*.12, -.47, .30), (.08, .02, .12), MET, .008))
corpo = junta('corpo', P)
# placa do numero (o jogo escreve por cima)
vs, fs = [], []; n = 24
for q in (0, 1):
    for k in range(n): a = 2*math.pi*k/n; vs.append(Vector((math.cos(a)*.125*(1 if q == 0 else .001), -.80 + math.sin(a)*.125*(1 if q == 0 else .001)*.94, 0)))
placa_m = mat('placa', '#fbfaf3', .5)
for v in vs: v.z = .4035 - .155*(-.80+.54 if False else 0) + (v.y+.80)*.27 + .036
placa = malha('placa', vs, [(k, (k+1) % n, n+(k+1) % n, n+k) for k in range(n)], placa_m)
# volante
bpy.ops.mesh.primitive_torus_add(major_radius=.165, minor_radius=.021, major_segments=28, minor_segments=10); v = bpy.context.object; v.data.materials.append(PLA); v.data.shade_smooth()
ra = [v] + [tubo('raio', [(0, 0, 0), (.16*math.cos(a), .16*math.sin(a), 0)], [.013]*2, MET, 8, 2) for a in (math.pi*.5, math.pi*1.17, math.pi*1.83)] + [esfera('miolo', (0, 0, .004), (.036, .036, .018), PIN2, 3)]
vol = junta('volante', ra); vol.location = (0, -.205, .597); vol.rotation_euler = (math.radians(47), 0, 0)
# rodas
def roda(nome, x, y, R, L, s):
    pf = [(R*.62, -L/2), (R*.86, -L/2), (R*.97, -L*.40), (R, -L*.22), (R, L*.22), (R*.97, L*.40), (R*.86, L/2), (R*.62, L/2)]; vs, fs = [], []; n = 32
    for k in range(n):
        a = 2*math.pi*k/n
        for i, (r, l) in enumerate(pf):
            g_ = r - (.012 if i in (3, 4) and k % 2 else 0); vs.append((l, math.cos(a)*g_, math.sin(a)*g_))
    m = len(pf)
    for k in range(n):
        for i in range(m-1): k2 = (k+1) % n; fs.append((k*m+i, k*m+i+1, k2*m+i+1, k2*m+i))
    p = malha('pneu', vs, fs, PNE)
    aro = tubo('aro', [(-L*.40, 0, 0), (L*.40, 0, 0)], [R*.64]*2, MET, 24, 2); disco = tubo('disco', [(s*L*.30, 0, 0), (s*L*.46, 0, 0)], [R*.60, R*.50], PIN2, 24, 2); cubo = tubo('cubo', [(s*L*.40, 0, 0), (s*L*.54, 0, 0)], [R*.20, R*.15], PINT, 14, 2)
    fu = [tubo('furo', [(s*L*.440, math.cos(a)*R*.36, math.sin(a)*R*.36), (s*L*.475, math.cos(a)*R*.36, math.sin(a)*R*.36)], [R*.085]*2, PLA, 10, 2) for a in [2*math.pi*k/5 for k in range(5)]]
    o = junta(nome, [p, aro, disco, cubo] + fu); o.location = (x, y, R); return o
RD = [roda('roda_fe', .565, -.64, .255, .22, 1), roda('roda_fd', -.565, -.64, .255, .22, -1), roda('roda_te', .615, .66, .300, .27, 1), roda('roda_td', -.615, .66, .300, .27, -1)]
raiz = bpy.data.objects.new('kart', None); sc.collection.objects.link(raiz)
for o in [corpo, placa, vol] + RD: o.parent = raiz
print('TRI kart', sum(len(p.vertices)-2 for o in bpy.data.objects if o.type == 'MESH' for p in o.data.polygons))
if '--exporta' in A:
    bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=os.path.join(AQUI, 'kart.blend')); bpy.ops.object.select_all(action='SELECT')
    bpy.ops.export_scene.gltf(filepath=os.path.join(A[A.index('--exporta')+1], 'kart.glb'), use_selection=True, export_yup=True)
if '--piloto' in A:      # confere o encaixe com o personagem
    with bpy.data.libraries.load(os.path.join(AQUI, 'personagens', A[A.index('--piloto')+1]+'.blend')) as (de, para): para.objects = de.objects; para.actions = de.actions
    for o in para.objects:
        if o: sc.collection.objects.link(o)
    ar = next(o for o in para.objects if o and o.type == 'ARMATURE'); ar.location = (0, .24, -.17); ar.animation_data.action = bpy.data.actions[A[A.index('--pose')+1] if '--pose' in A else 'dirigir']; sc.frame_set(0)
