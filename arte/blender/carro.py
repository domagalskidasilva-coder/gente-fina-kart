"""Carro esportivo aberto, de um lugar (desenho proprio). Frente = -Y, chao em z=0. Mesmos nomes de pecas do kart antigo.
Uso: blender --background --python carro.py -- [--exporta pasta] [--saida pasta --vistas frente,tras,lado,cima,dentro] [--piloto leo]"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import *
PINT = mat('pintura', '#a3202c', .32, .25); PIN2 = mat('pintura_2', '#f2efe8', .34, .1); CAR = mat('carbono', '#17181b', .42, .2); PLA = mat('plastico', '#141518', .62); POC = mat('poco', '#08080a', .95)
PNE = mat('pneu', '#141517', .86); ALU = mat('liga', '#8d929b', .30, 1); CRO = mat('cromo', '#e8eaee', .08, 1); FRE = mat('freio', '#6f747c', .38, 1); COU = mat('couro', '#2a1d18', .62); COS = mat('costura', '#d8c7a4', .7)
LED = mat('farol', '#fdfbf2', .2); LAN = mat('lanterna', '#e0141f', .28); VID = mat('vidro', '#9fb4bd', .04); INS = mat('mostrador', '#0c0f14', .3); NUM = mat('placa', '#fbfaf3', .45); FRI = mat('friso', '#0a0a0c', .9)
b = next(n for n in VID.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); b.inputs['Alpha'].default_value = .24; VID.surface_render_method = 'BLENDED'
def liso1(t): return t*t*(3-2*t)
def perfil(pts):                                                       # curva suave por pontos (x, valor), sem ultrapassar
    X = [p[0] for p in pts]; Y = [p[1] for p in pts]; n = len(X); d = [(Y[i+1]-Y[i])/(X[i+1]-X[i]) for i in range(n-1)]; m = [d[0]] + [0 if d[i-1]*d[i] <= 0 else 2*d[i-1]*d[i]/(d[i-1]+d[i]) for i in range(1, n-1)] + [d[-1]]
    def f(x):
        x = max(X[0], min(X[-1], x)); i = max(k for k in range(n-1) if X[k] <= x or k == 0); h = X[i+1]-X[i]; t = (x-X[i])/h
        return (2*t**3-3*t*t+1)*Y[i] + (t**3-2*t*t+t)*h*m[i] + (-2*t**3+3*t*t)*Y[i+1] + (t**3-t*t)*h*m[i+1]
    return f
Y0, Y1 = -1.52, 1.40; YF, YT = -.95, .90; RF, RT = .285, .305; XF, XT = .650, .660
larg = perfil([(-1.52, .56), (-1.36, .665), (-1.10, .765), (-.95, .780), (-.62, .725), (-.20, .672), (.20, .682), (.55, .760), (.90, .815), (1.15, .780), (1.40, .665)])
topo = perfil([(-1.52, .385), (-1.30, .455), (-.95, .525), (-.60, .580), (-.30, .612), (.55, .615), (.90, .630), (1.18, .620), (1.40, .600)])
omb = perfil([(-1.52, .37), (-1.30, .465), (-.95, .585), (-.55, .520), (-.10, .520), (.40, .570), (.90, .640), (1.20, .605), (1.40, .565)])
baixo = perfil([(-1.52, .165), (-1.2, .135), (0, .125), (1.0, .140), (1.40, .235)])
def crista(x, y):                                                      # para-lamas saltados, carenagem atras da cabeca e rabicho
    a = abs(x); z = .078*math.exp(-((y-YF)/.30)**2)*math.exp(-((a-.620)/.150)**2) + .070*math.exp(-((y-YT)/.34)**2)*math.exp(-((a-.640)/.165)**2)
    z += .175*math.exp(-(a/.165)**4)*liso1(max(0, min(1, (y-.585)/.075)))*(1-liso1(max(0, min(1, (y-.70)/.62)))); z += .055*liso1(max(0, min(1, (y-1.16)/.22)))*(1-.25*(a/.6)**2)
    z -= .020*math.exp(-((a-.30)/.05)**2)*liso1(max(0, min(1, (-y-.42)/.2)))*(1-liso1(max(0, min(1, (-y-1.20)/.2))))    # vincos do capo
    return z
NV = 40
def secao(y):
    w, t, s, bx = larg(y), topo(y), omb(y), baixo(y); d = min(y-Y0, Y1-y); e = math.sqrt(max(0, 1-(1-min(1, d/.13))**2)); mz = .33
    cint = .030*math.exp(-((y-.05)/.42)**2)
    P = [(0, bx), (w*.55, bx), (w*.90, bx+.004), (w*.985, bx+.045), (w*(.985-cint), .30), (w*.999, s-.115), (w*.985, s-.035), (w*.925, s+.012), (w*.80, s+.035), (w*.55, t*.72+s*.28+.012), (w*.28, t-.004), (0, t)]
    c = curva([(p[0], 0, p[1]) for p in P], 6); L = [0]
    for i in range(1, len(c)): L.append(L[-1]+(c[i]-c[i-1]).length)
    r = []; i = 0
    for k in range(NV+1):
        q = L[-1]*k/NV
        while i < len(L)-2 and L[i+1] < q: i += 1
        f = (q-L[i])/max(1e-9, L[i+1]-L[i]); p = c[i].lerp(c[i+1], f); x = p.x*(.86+.14*e); z = p.z + (crista(p.x, y) if k > NV*.55 else 0); z = mz + (z-mz)*(.62+.38*e); r.append((x, z))
    return r
def altura(x, y):                                                      # z da pele em cima, para colar decalque, faixa e friso
    r = secao(y); a = abs(x); m = [p for p in r[NV//2:]]
    for i in range(len(m)-1, 0, -1):
        if m[i][0] <= a <= m[i-1][0]: f = (a-m[i][0])/max(1e-9, m[i-1][0]-m[i][0]); return m[i][1]+(m[i-1][1]-m[i][1])*f
    return m[0][1]
def lado(y, z):                                                        # x da pele na altura z (lateral)
    r = secao(y); return max(p[0] for p in r if abs(p[1]-z) < .03) if any(abs(p[1]-z) < .03 for p in r) else larg(y)
ys = []; y = Y0
while y < Y1: ys.append(y); d = min(y-Y0, Y1-y); y += .010 if d < .05 else .018 if d < .14 else .030
ys.append(Y1); vs, fs = [], []; M = 2*NV
for y in ys:
    r = secao(y); an = [(p[0], y, p[1]) for p in r] + [(-p[0], y, p[1]) for p in reversed(r[1:-1])]; vs += [Vector(p) for p in an]
for j in range(len(ys)-1):
    for k in range(M): k2 = (k+1) % M; fs.append((j*M+k, j*M+k2, (j+1)*M+k2, (j+1)*M+k))
fs.append(tuple(reversed(range(M)))); fs.append(tuple((len(ys)-1)*M+k for k in range(M)))
casco = malha('casco', vs, fs, PINT)
def cubo(nome, c, t, m, r=.03, s=4, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0)); o = bpy.context.object; o.name = nome
    for v in o.data.vertices: v.co = Vector((v.co.x*t[0], v.co.y*t[1], v.co.z*t[2]))
    o.data.materials.append(m); md = o.modifiers.new('b', 'BEVEL'); md.width = r; md.segments = s; aplica(o); o.data.transform(Matrix.Translation(Vector(c)) @ (Matrix.Rotation(rot[2], 4, 'Z') @ Matrix.Rotation(rot[1], 4, 'Y') @ Matrix.Rotation(rot[0], 4, 'X'))); o.data.shade_smooth(); return o
def cil(nome, x0, x1, y, z, r, m, n=48): return tubo(nome, [(x0, y, z), (x1, y, z)], [r]*2, m, n, 1)
def fora(o):
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free()
def corta(o, c):
    fora(c)
    md = o.modifiers.new('c', 'BOOLEAN'); md.operation = 'DIFFERENCE'; md.object = c; md.solver = 'EXACT'; md.material_mode = 'TRANSFER'; aplica(o); bpy.data.objects.remove(c)
def oval(nome, cx, cy, rx, ry, z0, z1, m, n=56, p=2.6):                # prisma de base arredondada
    b = [(cx+math.copysign(abs(math.cos(a))**(2/p), math.cos(a))*rx, cy+math.copysign(abs(math.sin(a))**(2/p), math.sin(a))*ry) for a in [2*math.pi*k/n for k in range(n)]]
    return malha(nome, [Vector((x, y, z0)) for x, y in b]+[Vector((x, y, z1)) for x, y in b], [tuple(reversed(range(n))), tuple(range(n, 2*n))]+[(k, (k+1) % n, n+(k+1) % n, n+k) for k in range(n)], m)
fora(casco)
for s in (-1, 1):
    corta(casco, cil('poco', s*.44, s*.95, YF, RF+.008, RF+.034, POC)); corta(casco, cil('poco', s*.43, s*.95, YT, RT+.008, RT+.036, POC))
corta(casco, oval('cabine', 0, .115, .415, .455, .205, 1.2, COU))
corta(casco, cubo('boca', (0, -1.50, .245), (.74, .22, .125), POC, .045)); corta(casco, cubo('saida', (0, 1.42, .29), (.86, .16, .15), POC, .03))
for s in (-1, 1): corta(casco, cubo('entrada', (s*.545, -1.45, .265), (.17, .20, .12), POC, .035)); corta(casco, cubo('guelra', (s*.735, -.485, .36), (.10, .16, .11), POC, .02, 3, (0, 0, s*.10)))
for x in bpy.context.selected_objects: x.select_set(False)
casco.select_set(True); bpy.context.view_layer.objects.active = casco; bpy.ops.object.shade_smooth_by_angle(angle=math.radians(38))
P = [casco]
def cola(nome, pts, m, r=.0045, n=2):                                  # risco fino sobre a pele
    P.append(tubo(nome, pts, [r]*2, m, 6, n))
def pele(x, y, dz=.0): return (x, y, altura(x, y)+dz)
# recortes: capo, portas e tampa traseira
cola('risco', [pele(x, y, .0005) for x, y in [(-.50, -.52), (-.485, -.80), (-.44, -1.10), (-.36, -1.27), (-.18, -1.335), (0, -1.35), (.18, -1.335), (.36, -1.27), (.44, -1.10), (.485, -.80), (.50, -.52)]], FRI, .0045, 5)
cola('risco', [pele(x, y, .0005) for x, y in [(-.44, .62), (-.47, .90), (-.44, 1.14), (-.20, 1.20), (0, 1.205), (.20, 1.20), (.44, 1.14), (.47, .90), (.44, .62)]], FRI, .0045, 5)
for s in (-1, 1):
    cola('risco', [(s*(lado(y, z)+.0005), y, z) for y, z in [(-.30, .50), (-.315, .40), (-.30, .26), (-.26, .185), (0, .175), (.30, .180), (.40, .24), (.43, .36), (.44, .50)]], FRI, .0045, 4)
    P.append(cubo('macaneta', (s*(lado(.27, .455)+.006), .27, .455), (.014, .12, .022), CRO, .006, 3)); P.append(tubo('tampa_tanque', [pele(s*.0+.60*(s > 0)+0, .52, -.004), pele(.60*(s > 0), .52, .004)], [.045]*2, CRO, 24, 1) if s > 0 else cubo('reboque', (.30, -1.515, .33), (.03, .02, .03), CRO, .005))
# faixas de corrida e numero, coladas na pele
def cinta(nome, x0, x1, ya, yb, m, dz=.0028, nx=5, passo=.03):
    ny = max(2, int((yb-ya)/passo)); v = [Vector(pele(x0+(x1-x0)*i/nx, ya+(yb-ya)*j/ny, dz)) for j in range(ny+1) for i in range(nx+1)]; q = nx+1
    P.append(malha(nome, v, [(j*q+i, j*q+i+1, (j+1)*q+i+1, (j+1)*q+i) for j in range(ny) for i in range(nx)], m))
for s in (-1, 1): a, b_ = sorted((s*.045, s*.150)); cinta('faixa', a, b_, -1.44, -.365, PIN2); cinta('faixa', a, b_, .60, 1.375, PIN2, .0032, 6)
v, f = [Vector(pele(0, -.86, .0060))], []; uv = [(.5, .5)]; n = 40
for q in range(1, 6):
    for k in range(n): a = 2*math.pi*k/n; r = .185*q/5; v.append(Vector(pele(math.cos(a)*r, -.86+math.sin(a)*r, .0060))); uv.append((.5+.5*math.cos(a)*q/5, .5+.5*math.sin(a)*q/5))
for k in range(n): f.append((0, 1+k, 1+(k+1) % n))
for q in range(4):
    for k in range(n): k2 = (k+1) % n; f.append((1+q*n+k, 1+(q+1)*n+k, 1+(q+1)*n+k2, 1+q*n+k2))
placa = malha('placa', v, f, NUM); l = placa.data.uv_layers.new(name='uv')
for lp in placa.data.loops: l.data[lp.index].uv = uv[lp.vertex_index]
# frente: grade, divisor, farois
for i in range(-9, 10): P.append(tubo('grade', [(i*.036-.05, -1.40, .185), (i*.036+.05, -1.40, .305)], [.0035]*2, ALU, 5, 1)); P.append(tubo('grade', [(i*.036+.05, -1.402, .185), (i*.036-.05, -1.402, .305)], [.0035]*2, ALU, 5, 1))
def lamina(nome, pts, z0, z1, m, rec=.10):                             # placa fina que acompanha o contorno
    n = len(pts); a = [Vector((x, y, z)) for z in (z0, z1) for x, y in pts] + [Vector((x*.86, y+rec, z)) for z in (z0, z1) for x, y in pts]; f = []
    for i in range(n-1): f += [(i, i+1, n+i+1, n+i), (2*n+i, 3*n+i, 3*n+i+1, 2*n+i+1), (n+i, n+i+1, 3*n+i+1, 3*n+i), (i, 2*n+i, 2*n+i+1, i+1)]
    o = malha(nome, a, f, m, False); P.append(o)
fr = [(x, -1.60+.30*(abs(x)/.72)**3.2) for x in [(-.72+.06*i) for i in range(25)]]; lamina('divisor', fr, .098, .116, CAR, .34)
for s in (-1, 1):
    P.append(cubo('canard', (s*.690, -1.27, .235), (.10, .16, .008), CAR, .003, 2, (.18, s*-.12, s*.32)))
    c = Vector((s*.520, -1.375, .415)); incl = Matrix.Rotation(s*.42, 4, 'Z') @ Matrix.Rotation(-.55, 4, 'X')
    def fz(o, p=(0, 0, 0)): o.data.transform(Matrix.Translation(c) @ incl @ Matrix.Translation(Vector(p))); P.append(o); return o
    fz(esfera('caixa_farol', (0, 0, 0), (.128, .050, .052), PLA, 4)); fz(esfera('vidro_farol', (0, -.010, .002), (.124, .052, .050), VID, 4))
    for dx in (-.046, .040): fz(esfera('refletor', (dx, -.030, .004), (.030, .020, .030), CRO, 3)); fz(esfera('projetor', (dx, -.044, .004), (.017, .010, .017), LED, 3))
    fz(tubo('led', [(-.105, -.026, -.012), (-.06, -.046, -.029), (0, -.052, -.034), (.06, -.046, -.029), (.105, -.026, -.012)], [.0058]*2, LED, 8, 4))
    # atras: lanterna em anel, escape
    c2 = Vector((s*.505, 1.352, .470))
    P.append(tubo('caixa_lanterna', [(c2.x, 1.300, c2.z), (c2.x+s*.004, 1.392, c2.z)], [.076]*2, PLA, 32, 1)); an = [(c2.x+math.cos(a)*.058, 1.397-.010*s*math.cos(a)*s, c2.z+math.sin(a)*.058) for a in [2*math.pi*k/28 for k in range(29)]]; P.append(tubo('anel_lanterna', an, [.0105]*2, LAN, 8, 1)); P.append(esfera('miolo_lanterna', (c2.x, 1.388, c2.z), (.026, .012, .026), LAN, 3))
    P.append(tubo('escape', [(s*.235, 1.18, .255), (s*.235, 1.43, .262)], [.052]*2, CRO, 28, 1)); P.append(tubo('escape_dentro', [(s*.235, 1.425, .262), (s*.235, 1.434, .262)], [.043]*2, POC, 28, 1))
    P.append(cubo('saia', (s*.688, -.02, .128), (.050, 1.12, .022), CAR, .008, 2)); P.append(tubo('haste_espelho', [(s*.60, -.33, .585), (s*.70, -.345, .665)], [.010, .008], CAR, 8, 3))
    e = esfera('espelho', (s*.735, -.345, .690), (.072, .040, .040), PINT, 4); P.append(e); P.append(cubo('vidro_espelho', (s*.735, -.308, .690), (.112, .006, .056), CRO, .002, 2))
lamina('terceira_luz', [(x, 1.4035-.05*(x/.3)**2) for x in [-.20+.04*i for i in range(11)]], .598, .612, LAN, -.02)
P.append(cubo('difusor', (0, 1.30, .175), (.92, .26, .020), CAR, .006, 2, (.16, 0, 0)))
for i in range(-4, 5): P.append(cubo('aleta', (i*.095, 1.33, .195), (.010, .22, .085), CAR, .003, 2, (.10, 0, 0)))
P.append(cubo('placa_carro', (0, 1.402, .395), (.27, .010, .088), NUM, .006, 2, (-.05, 0, 0)))
# para-brisa baixo
N = 26; base_, cima_ = [], []
for i in range(N+1):
    a = (i/N*2-1)*1.18; x, y = math.sin(a)*.500, -.075-math.cos(a)*.365; base_.append(Vector((x, y, altura(x, max(y, -.44)) if y < -.12 else .575+.02*(1-abs(x)/.5))));
for p, i in zip(base_, range(N+1)): u = abs(i/N*2-1); p.z = altura(p.x, min(p.y, -.30))-.004; cima_.append(p + Vector((-p.x*.10, .085, .150*(1-u**3*.80))))
vid = malha('para_brisa', base_+cima_, [(i, i+1, N+2+i, N+1+i) for i in range(N)], VID); P.append(vid); P.append(tubo('moldura', cima_, [.0085]*2, CAR, 8, 1)); P.append(tubo('moldura', base_, [.011]*2, FRI, 8, 1))
# cabine: borda, painel, banco, console
bo = [(math.copysign(abs(math.cos(a))**(2/2.6), math.cos(a))*.418, .115+math.copysign(abs(math.sin(a))**(2/2.6), math.sin(a))*.458) for a in [2*math.pi*k/64 for k in range(65)]]
P.append(tubo('borda_cabine', [pele(x, y, .004) for x, y in bo], [.019]*2, COU, 10, 1, .8)); P.append(tubo('costura', [pele(x*.985, .115+(y-.115)*.985, .0205) for x, y in bo], [.0022]*2, COS, 5, 1))
P.append(tubo('painel', [(-.40, -.235, .545), (-.20, -.285, .575), (0, -.300, .585), (.20, -.285, .575), (.40, -.235, .545)], [.060]*2, COU, 14, 5, .85)); P.append(tubo('friso_painel', [(-.37, -.180, .540), (-.19, -.226, .566), (.19, -.226, .566), (.37, -.180, .540)], [.006]*2, ALU, 8, 5))
for x, r in ((-.095, .044), (.095, .044), (0, .034)):
    P.append(tubo('relogio', [(x, -.262, .632), (x, -.226, .640)], [r]*2, PLA, 28, 1)); P.append(tubo('aro_relogio', [(x, -.2265, .640), (x, -.2235, .6405)], [r*.98]*2, ALU, 28, 1)); P.append(tubo('fundo_relogio', [(x, -.2240, .6403), (x, -.2220, .6408)], [r*.86]*2, INS, 28, 1)); P.append(tubo('ponteiro', [(x, -.2205, .641), (x+r*.5, -.2205, .641+r*.55)], [.0022]*2, LAN, 5, 1))
def sec(y, w, h, zc, e=2.8, n=28): return [Vector((math.copysign(abs(math.cos(a))**(2/e), math.cos(a))*w, y, zc+math.copysign(abs(math.sin(a))**(2/e), math.sin(a))*h)) for a in [2*math.pi*k/n for k in range(n)]]
def lofty(nome, secs, m):
    n = len(secs[0]); f = [(j*n+k, (j+1)*n+k, (j+1)*n+(k+1) % n, j*n+(k+1) % n) for j in range(len(secs)-1) for k in range(n)] + [tuple(range(n)), tuple((len(secs)-1)*n+k for k in reversed(range(n)))]; return malha(nome, [p for a in secs for p in a], f, m)
P.append(lofty('banco', [sec(*a) for a in ((.02, .20, .035, .235), (.06, .235, .05, .235), (.30, .245, .055, .240), (.42, .245, .10, .30))], COU)); P.append(tubo('encosto', [(0, .40, .26), (0, .455, .44), (0, .492, .60), (0, .505, .70)], [.235, .250, .225, .15], COU, 24, 6, .24, (0, -1, .1)))
for s in (-1, 1):
    P.append(tubo('aba_banco', [(s*.215, .05, .270), (s*.232, .30, .285), (s*.238, .415, .40), (s*.222, .455, .56), (s*.15, .485, .68)], [.030, .042, .044, .036, .02], COU, 10, 5)); P.append(tubo('cinto', [(s*.075, .478, .67), (s*.085, .425, .50), (s*.10, .375, .33)], [.026]*2, PIN2, 8, 5, .14, (0, -1, .1))); P.append(cubo('pedal', (s*.10, -.30, .30), (.07, .012, .10), ALU, .005, 2, (.3, 0, 0)))
for k in range(-3, 4): P.append(tubo('gomo', [(k*.052, .428, .40), (k*.050, .462, .52), (k*.044, .484, .62)], [.0035]*2, COS, 5, 3))
P.append(lofty('apoio_cabeca', [sec(*a) for a in ((.545, .105, .055, .735), (.560, .125, .070, .735), (.600, .130, .075, .735), (.640, .120, .065, .735))], COU)); P.append(tubo('coluna', [(0, -.32, .50), (0, -.215, .585)], [.026, .020], PLA, 12, 2)); P.append(cubo('console', (.335, .06, .33), (.10, .46, .12), COU, .03)); P.append(tubo('cambio', [(.335, .02, .38), (.330, .00, .465)], [.008]*2, CRO, 8, 1)); P.append(esfera('bola_cambio', (.329, -.002, .475), .021, ALU, 3)); P.append(tubo('freio_mao', [(.335, .20, .39), (.33, .07, .425)], [.013]*2, PLA, 8, 1))
for s in (-1, 1):                                                      # pincas de freio, presas ao carro
    for y, R, X in ((YF, RF, XF), (YT, RT, XT)): P.append(cubo('pinca', (s*(X-.030), y+R*.40, R+R*.20), (.050, .070, .125), PIN2, .014, 3, (.45, 0, 0)))
for o in P[1:]:
    if o.name.split('.')[0] not in ('faixa', 'para_brisa'): fora(o)
corpo = junta('corpo', P)
# volante
bpy.ops.mesh.primitive_torus_add(major_radius=.163, minor_radius=.0165, major_segments=40, minor_segments=12); v = bpy.context.object; v.data.materials.append(COU); v.data.shade_smooth()
ra = [v] + [cubo('raio', (math.cos(a)*.083, math.sin(a)*.083, -.004), (.145, .034, .007), ALU, .003, 2, (0, 0, a)) for a in (0, math.pi, math.pi*1.5)] + [tubo('miolo', [(0, 0, -.018), (0, 0, .010)], [.042, .036], PLA, 24, 1), tubo('emblema', [(0, 0, .010), (0, 0, .0125)], [.021]*2, PIN2, 20, 1), tubo('marca', [(.022*math.cos(a), .163+.0, .017*math.sin(a)*0) for a in (0, .1)] and [(-.014, .163, 0), (.014, .163, 0)], [.0178]*2, PIN2, 12, 1)]
vol = junta('volante', ra); vol.location = (0, -.205, .597); vol.rotation_euler = (math.radians(47), 0, 0)
# rodas de liga, 5 raios duplos
def roda(nome, x, y, R, L, s):
    ra_, A_ = R*.70, []; pf = [(ra_, -L*.46), (R*.80, -L*.50), (R*.93, -L*.49), (R*.985, -L*.42), (R, -L*.33), (R, -L*.20), (R-.008, -L*.19), (R-.008, -L*.15), (R, -L*.14), (R, -L*.02), (R-.008, -L*.01), (R-.008, L*.03), (R, L*.04), (R, L*.16), (R-.008, L*.17), (R-.008, L*.21), (R, L*.22), (R, L*.33), (R*.985, L*.42), (R*.93, L*.49), (R*.80, L*.50), (ra_, L*.46)]; n = 56; m = len(pf); vs, fs = [], []
    for k in range(n):
        for i, (r, l) in enumerate(pf): a = 2*math.pi*(k + (.35*abs(l)/L if abs(l) > L*.22 else 0))/n; g_ = r - (.007 if k % 2 and i in (3, 4, 17, 18) else 0); vs.append((l, math.cos(a)*g_, math.sin(a)*g_))
    for k in range(n):
        for i in range(m-1): k2 = (k+1) % n; fs.append((k*m+i, k*m+i+1, k2*m+i+1, k2*m+i))
    A_.append(malha('pneu', vs, fs, PNE)); prof = [(ra_, -L*.46), (ra_*1.035, -L*.47), (ra_*1.03, -L*.44), (ra_*.94, -L*.36), (ra_*.90, 0), (ra_*.94, L*.36), (ra_*1.03, L*.44), (ra_*1.035, L*.47), (ra_, L*.46)]; n = 44; m = len(prof); vs = [(l, math.cos(2*math.pi*k/n)*r, math.sin(2*math.pi*k/n)*r) for k in range(n) for r, l in prof]; fs = [(k*m+i, ((k+1) % n)*m+i, ((k+1) % n)*m+i+1, k*m+i+1) for k in range(n) for i in range(m-1)]
    A_.append(malha('aro', vs, fs, ALU)); A_.append(tubo('disco', [(-s*L*.02, 0, 0), (s*L*.06, 0, 0)], [ra_*.80]*2, FRE, 40, 1)); A_.append(tubo('cubo_roda', [(-s*L*.05, 0, 0), (s*L*.30, 0, 0)], [R*.20, R*.17], ALU, 24, 1)); A_.append(tubo('tampinha', [(s*L*.30, 0, 0), (s*L*.335, 0, 0)], [R*.095, R*.085], PINT, 20, 1))
    for k in range(5):
        for d in (-.17, .17):
            a = 2*math.pi*k/5; a1, a2 = a+d*.55, a+d*1.05; p0 = Vector((s*L*.275, math.cos(a1)*R*.13, math.sin(a1)*R*.13)); p1 = Vector((s*L*.36, math.cos(a2)*ra_*.55, math.sin(a2)*ra_*.55)); p2 = Vector((s*L*.41, math.cos(a2)*ra_*.985, math.sin(a2)*ra_*.985)); A_.append(tubo('raio', [p0, p1, p2], [.021, .0155, .019], ALU, 8, 4, 1.25, (0, math.cos(a), math.sin(a))))
        a = 2*math.pi*(k+.5)/5; A_.append(tubo('porca', [(s*L*.29, math.cos(a)*R*.125, math.sin(a)*R*.125), (s*L*.325, math.cos(a)*R*.125, math.sin(a)*R*.125)], [.0095]*2, CRO, 6, 1))
    for q in A_: fora(q)
    o = junta(nome, A_); o.location = (x, y, R); return o
RD = [roda('roda_fe', XF, YF, RF, .215, 1), roda('roda_fd', -XF, YF, RF, .215, -1), roda('roda_te', XT, YT, RT, .265, 1), roda('roda_td', -XT, YT, RT, .265, -1)]
raiz = bpy.data.objects.new('kart', None); sc.collection.objects.link(raiz)
for o in [corpo, placa, vol] + RD: o.parent = raiz
print('TRI carro', {o.name: sum(len(p.vertices)-2 for p in o.data.polygons) for o in bpy.data.objects if o.type == 'MESH'})
if '--exporta' in A:
    bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=os.path.join(AQUI, 'carro.blend')); bpy.ops.object.select_all(action='SELECT')
    bpy.ops.export_scene.gltf(filepath=os.path.join(A[A.index('--exporta')+1], 'carro.glb'), use_selection=True, export_yup=True)
if '--piloto' in A:
    with bpy.data.libraries.load(os.path.join(AQUI, 'personagens', A[A.index('--piloto')+1]+'.blend')) as (de, para): para.objects = de.objects; para.actions = de.actions
    for o in para.objects:
        if o: sc.collection.objects.link(o)
    ar = next(o for o in para.objects if o and o.type == 'ARMATURE'); ar.location = (0, .24, -.17); ar.animation_data.action = bpy.data.actions['dirigir']; sc.frame_set(0)
if '--vistas' in A:
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; nt = w.node_tree; e = nt.nodes.new('ShaderNodeTexEnvironment'); e.image = bpy.data.images.load(os.path.join(AQUI, '..', 'assets', 'ceus', A[A.index('--ceu')+1] if '--ceu' in A else 'table_mountain_2_puresky.hdr')); nt.links.new(e.outputs[0], next(n for n in nt.nodes if n.type == 'BACKGROUND').inputs[0])
    pb = next(n for n in PINT.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); pb.inputs['Coat Weight'].default_value = 1; pb.inputs['Coat Roughness'].default_value = .03
    ch = malha('chao', [(-30, -30, 0), (30, -30, 0), (30, 30, 0), (-30, 30, 0)], [(0, 1, 2, 3)], mat('chao', '#55565a', .8), False); sl = bpy.data.lights.new('sol', 'SUN'); sl.energy = 3.2; sl.angle = .02; so = bpy.data.objects.new('sol', sl); so.rotation_euler = (.75, .25, .6); sc.collection.objects.link(so)
    sc.render.engine = 'BLENDER_EEVEE'; sc.eevee.taa_render_samples = 24; sc.eevee.use_raytracing = True; sc.render.resolution_x, sc.render.resolution_y = 800, 480; sc.view_settings.view_transform = 'AgX'; c = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', c); sc.collection.objects.link(co); sc.camera = co
    VS = {'frente': ((2.3, -3.2, 1.25), (0, -.15, .42), 50), 'tras': ((-2.3, 3.2, 1.45), (0, .1, .45), 50), 'lado': ((4.6, -.05, .75), (0, -.05, .42), 58), 'cima': ((.01, .2, 5.2), (0, 0, 0), 55), 'dentro': ((-.55, 1.15, 1.45), (0, -.25, .55), 40), 'jogo': ((0, 5.0, 2.3), (0, -2, .6), 38)}
    for k in A[A.index('--vistas')+1].split(','):
        p, a, l = VS[k]; co.location = p; co.rotation_euler = (Vector(a)-Vector(p)).to_track_quat('-Z', 'Y').to_euler(); c.lens = l; sc.render.filepath = os.path.join(OUT, f'carro_{k}.png'); bpy.ops.render.render(write_still=True)
