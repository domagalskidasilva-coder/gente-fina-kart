"""Pecas do boneco que cada jogador monta dentro do jogo: um corpo, controles do rosto e do porte, cabelos, barbas, oculos, chapeus e roupas no mesmo esqueleto.
As texturas saem em cinza e o jogo poe a cor. Uso: BLENDER_USER_RESOURCES=<pasta>/usuario blender --background --python boneco.py -- --corpo m|f --saida pasta"""
import bpy, bmesh, sys, os, math, json, importlib, random, time, numpy as np
from mathutils import Vector, Matrix, Quaternion
from mathutils.kdtree import KDTree
A = sys.argv[sys.argv.index('--')+1:]; AQUI = os.path.dirname(os.path.abspath(__file__)); arg = lambda k, d=None: A[A.index(k)+1] if k in A else d
SEXO = arg('--corpo', 'm'); masc = SEXO == 'm'; ESC = .75; random.seed(3); ini = time.time(); passo = lambda t: print(f'== {time.time()-ini:.0f}s {t}', flush=True)
PEC = json.load(open(os.path.join(AQUI, 'boneco_pecas.json'), encoding='utf-8')); FONTE = open(os.path.join(AQUI, 'gente.py'), encoding='utf-8').read()
def trecho(a, b): i = FONTE.index(a); exec(compile(FONTE[i:FONTE.index(b, i)], 'gente.py', 'exec'), globals())       # reaproveita as funcoes e as poses das outras pessoas
bpy.ops.wm.read_factory_settings(use_empty=True); MOD = 'bl_ext.user_default.mpfb'
if MOD not in bpy.context.preferences.addons: bpy.ops.preferences.addon_enable(module=MOD)
imp = lambda n: importlib.import_module(MOD+'.'+n); HS = imp('services.humanservice').HumanService; TS = imp('services.targetservice').TargetService; LS = imp('services.locationservice').LocationService; Mhclo = imp('entities.clothes.mhclo').Mhclo; DADOS = LS.get_user_data(); ALV = LS.get_mpfb_data('targets'); sc = bpy.context.scene
rgb = lambda h: np.array([int(h.lstrip('#')[i:i+2], 16)/255 for i in (0, 2, 4)]); lin = lambda c: np.where(np.asarray(c) <= .04045, np.asarray(c)/12.92, ((np.asarray(c)+.055)/1.055)**2.4)
def acha(tipo, nome, ext='.mhclo'): d = os.path.join(DADOS, tipo, nome); return os.path.join(d, next(f for f in sorted(os.listdir(d)) if f.endswith(ext)))
fen = {'gender': 1. if masc else 0., 'age': .48, 'muscle': .58 if masc else .5, 'weight': .5 if masc else .46, 'proportions': .7, 'height': .5, 'cupsize': .4, 'firmness': .6, 'race': {'caucasian': .6, 'african': .2, 'asian': .2}}
info = HS._create_default_human_info_dict(); rel = lambda p: os.path.basename(os.path.dirname(p))+'/'+os.path.basename(p); CLARA, ESCURA = [f'young_{r}_{"male" if masc else "female"}' for r in ('caucasian', 'african')]
info.update(name='b', rig='game_engine', targets=[{'target': 'mouth-angles-up', 'value': .22}, {'target': 'l-eye-scale-incr', 'value': .12}, {'target': 'r-eye-scale-incr', 'value': .12}], eyes='high-poly/high-poly.mhclo', eyebrows='', eyelashes=rel(acha('eyelashes', 'eyelashes02' if masc else 'eyelashes01')), hair='', skin_mhmat=rel(acha('skins', CLARA, '.mhmat')), skin_material_type='GAMEENGINE', clothes_material_type='GAMEENGINE', clothes=[], color_adjustments={}, alternative_materials={}, phenotype=fen)
S = HS.get_default_deserialization_settings(); S['subdiv_levels'] = 0; corpo = HS.deserialize_from_dict(info, S); rig = next(o for o in bpy.data.objects if o.type == 'ARMATURE'); corpo.name = 'pele'
for o in list(bpy.data.objects):
    if o.type == 'MESH' and o is not corpo: o.name = 'olho' if 'high-poly' in o.name else 'cilios'
MH = {'olho': os.path.join(DADOS, 'eyes', 'high-poly', 'high-poly.mhclo'), 'cilios': acha('eyelashes', 'eyelashes02' if masc else 'eyelashes01')}; TIPO = {'olho': 'olho', 'cilios': 'cilios'}
passo('corpo pronto')
# ---------- quanto cada controle mexe em cada ponto do corpo
def mix(o): o.shape_key_add(name='tmp', from_mix=True); k = o.data.shape_keys.key_blocks['tmp']; q = np.empty(len(o.data.vertices)*3, np.float32); k.data.foreach_get('co', q); o.shape_key_remove(k); return q.reshape(-1, 3).astype(np.float64)
BASE = mix(corpo); bas = np.empty(len(BASE)*3, np.float32); corpo.data.shape_keys.key_blocks[0].data.foreach_get('co', bas); bas = bas.reshape(-1, 3); MEXE = {}
def alvo(nome, lista):
    d = np.zeros_like(BASE)
    for t, v in lista:
        for p in ([t.replace('*', 'l'), t.replace('*', 'r')] if t[0] == '*' else [t]):
            pasta = next(x for x in os.listdir(ALV) if os.path.exists(os.path.join(ALV, x, p+'.target.gz'))); k = TS.load_target(corpo, os.path.join(ALV, pasta, p+'.target.gz'), weight=0., name='tmp_'+p); q = np.empty(len(BASE)*3, np.float32); k.data.foreach_get('co', q); corpo.shape_key_remove(k); d += (q.reshape(-1, 3)-bas)*v
    MEXE[nome] = d
PAR = {'larg': [('head-scale-horiz', .8)], 'cheio': [('head-fat', .8), ('*-cheek-volume', .3)], 'queixo': [('chin-height', .8), ('chin-prominent', .3)], 'maxilar': [('chin-width', .9), ('chin-bones', .5)], 'macas': [('*-cheek-bones', .9)], 'nariz': [('nose-scale-depth', .8), ('nose-scale-vert', .5)], 'narizl': [('nose-width2', .8), ('nose-flaring', .6), ('nose-width3', .5)], 'labios': [('mouth-upperlip-volume', 1), ('mouth-lowerlip-volume', 1)], 'boca': [('mouth-scale-horiz', .8)], 'olhos': [('*-eye-scale', .8)], 'abertos': [('*-eye-height2', .8)], 'orelhas': [('*-ear-scale', .8), ('*-ear-wing', .5)]}
for n, l in PAR.items(): alvo(n+'-', [(t+'-decr', v) for t, v in l]); alvo(n+'+', [(t+'-incr', v) for t, v in l])
for n, a, b in (('ponta', [('nose-point-down', .8), ('nose-hump-incr', .4)], [('nose-point-up', .8), ('nose-curve-concave', .4)]), ('sorriso', [('mouth-angles-down', .8)], [('mouth-angles-up', .7), ('mouth-dimples-in', .4)]), ('dist', [('*-eye-trans-in', .8)], [('*-eye-trans-out', .8)]), ('sobr', [('eyebrows-trans-down', .8)], [('eyebrows-trans-up', .8)])): alvo(n+'-', a); alvo(n+'+', b)
def macro(**k): f = {**fen, **k}; h = HS.create_human(True, True, True, False, .1, f); q = mix(h); bpy.data.objects.remove(h); return q
ref = macro()
for n, k in {'magro': {'weight': .18, 'muscle': .35}, 'forte': {'muscle': .98, 'weight': .60}, 'cheinho': {'weight': .92, 'muscle': .42}}.items(): MEXE[n] = (macro(**k)-ref)*(1.25+{'magro': .75, 'forte': .65, 'cheinho': 1.15}[n]*np.clip((BASE[:, 2].max()*.875-BASE[:, 2])/(BASE[:, 2].max()*.06), 0, 1))[:, None]   # o corpo muda bastante, a cabeca so um pouco
passo(f'{len(MEXE)} controles')
# ---------- pecas
OBJ = {'olho': bpy.data.objects['olho'], 'cilios': bpy.data.objects['cilios']}
def poe(tipo, nome, regra=''):
    f = acha('hair' if tipo == 'cabelo' else 'eyebrows' if tipo == 'sobrancelha' else 'clothes', nome); antes = set(bpy.data.objects); o = HS.add_mhclo_asset(f, corpo, asset_type={'cabelo': 'Hair', 'sobrancelha': 'Eyebrows'}.get(tipo, 'Clothes'), subdiv_levels=0, material_type='GAMEENGINE'); n = nome; o.name = n; OBJ[n] = o; MH[n] = f; TIPO[n] = tipo; REGRA[n] = regra
REGRA = {}
for tipo, l in PEC.items():
    for n in l: poe(tipo, n, l[n] if isinstance(l, dict) else '')
    passo(tipo)
class Encaixe:                                                          # mesma conta do MakeHuman: cada ponto da roupa preso em tres pontos do corpo
    def __init__(s, f): m = Mhclo(); m.load(f); n = len(m.verts); s.i = np.array([m.verts[k]['verts'] for k in range(n)]); s.w = np.array([m.verts[k]['weights'] for k in range(n)], float); s.o = np.array([tuple(m.verts[k]['offsets']) for k in range(n)], float); s.e = (m.x_scale, m.z_scale, m.y_scale); s.some = [v for v in m.delverts if v < len(BASE)]
    def __call__(s, V):
        tam = [abs(V[e[0], c]-V[e[1], c])/e[2] if e else .1 for e, c in zip(s.e, (0, 1, 2))]; return (V[s.i]*s.w[..., None]).sum(1)+s.o*np.array(tam)
def coords(o): q = np.empty(len(o.data.vertices)*3, np.float32); o.data.vertices.foreach_get('co', q); return q.reshape(-1, 3).astype(np.float64)
DELTA = {'pele': MEXE}; SOME = {}
for n, o in OBJ.items():
    e = Encaixe(MH[n]); b = e(BASE); er = np.abs(b-coords(o)).max()
    if er > .002: print('ENCAIXE diferente', n, round(float(er), 4))
    DELTA[n] = {k: e(BASE+d)-b for k, d in MEXE.items()}; SOME[n] = e.some
passo('encaixes')
# ---------- corpo na forma final, sem as partes de ajuda
pecas = [corpo, *OBJ.values()]; bpy.context.view_layer.objects.active = corpo; corpo.shape_key_clear(); corpo.data.vertices.foreach_set('co', BASE.astype(np.float32).ravel()); corpo.data.update()
for o in OBJ.values():
    if o.data.shape_keys: o.shape_key_clear()
    for md in list(o.modifiers):
        if md.type != 'ARMATURE': o.modifiers.remove(md)
for md in list(corpo.modifiers):
    if md.type != 'ARMATURE': corpo.modifiers.remove(md)
vgb = corpo.vertex_groups['body'].index; NB = np.array([any(g.group == vgb for g in v.groups) for v in corpo.data.vertices]); topo = BASE[NB, 2].max(); olh = coords(OBJ['olho']); OZ = olh[:, 2].mean(); OY = olh[:, 1].min(); U = (topo-OZ)/.115; nomes_ = {g.index: g.name for g in corpo.vertex_groups if g.name in rig.data.bones}; nz_ = rig.data.bones['neck_01'].head_local.z
def osso(v): q = [(g.weight, nomes_[g.group]) for g in v.groups if g.group in nomes_]; return max(q)[1] if q else ''
OSSO = [osso(v) for v in corpo.data.vertices]
def tt(v, n): b = rig.data.bones[n]; return (v-b.head_local).dot(b.tail_local-b.head_local)/max(1e-6, b.length**2)
def coberto(n, i, v):                                                  # a pele que fica embaixo de cada roupa some no jogo
    r, t, b = REGRA[n], TIPO[n], OSSO[i]; cima, baixo = t in ('blusa', 'conjunto') and ('aberta' not in r) and v.z > ZMIN[n]+.03, t in ('calca', 'conjunto') and (t == 'conjunto' or v.z < ZMAX[n]-.03)
    if n == 'female_sportsuit01': baixo = v.z < rig.data.bones['spine_01'].head_local.z-.01
    if cima and b in ('spine_01', 'spine_02'): return True
    if cima:
        longa = 'longa' in r or n in ('male_casualsuit01', 'male_casualsuit03', 'male_casualsuit05', 'male_elegantsuit01', 'female_elegantsuit01')
        if b in ('spine_02', 'spine_03'): return v.z < nz_-(.075 if longa else .16)
        if longa and (b[:8] in ('upperarm', 'clavicle') and v.z < nz_-.03 or b[:8] == 'lowerarm' and tt(v, b) < .80): return True
    if baixo and (b[:6] == 'pelvis' or b == 'spine_01'): return True
    if baixo and b[:5] == 'thigh': return tt(v, b) < (.16 if 'curta' in r else .30 if n == 'female_elegantsuit01' else 2)
    if baixo and b[:4] == 'calf' and 'curta' not in r and n != 'female_elegantsuit01': return tt(v, b) < .80
    return False
ZMIN = {n: coords(o)[:, 2].min() for n, o in OBJ.items()}; ZMAX = {n: coords(o)[:, 2].max() for n, o in OBJ.items()}
CORTA = [n for n in OBJ if TIPO[n] in ('blusa', 'conjunto', 'calca', 'tenis')]; bits = np.zeros(len(BASE), np.int64)
for k, n in enumerate(CORTA):
    ss_ = {i for i in SOME[n] if TIPO[n] == 'tenis' or ZMIN[n]+.03 < BASE[i, 2] < ZMAX[n]-.03 and not (n == 'female_sportsuit01' and OSSO[i][:5] == 'spine')}
    for v in corpo.data.vertices:
        if NB[v.index] and (v.index in ss_ or coberto(n, v.index, v.co)): bits[v.index] |= 1 << k
bl = [k for k, n in enumerate(CORTA) if TIPO[n] in ('blusa', 'conjunto')]; ca = [k for k, n in enumerate(CORTA) if TIPO[n] in ('calca', 'conjunto')]
sempre = np.all([(bits >> k) & 1 for k in bl], 0) | np.all([(bits >> k) & 1 for k in ca], 0); intimo = np.array([b in ('pelvis', 'spine_01', 'spine_02') or b == 'spine_03' and BASE[i, 2] < nz_-.10 or b[:5] == 'thigh' and tt(Vector(BASE[i]), b) < .25 for i, b in enumerate(OSSO)])
# ---------- materiais
trecho('def px(im)', 'im = bpy.data.images.load('); BR = .62
def cinza(o, rug, alfa=None, contraste=1, t=512, nome=None, normal=False, natural=False, dupla=True):
    q = imagens(o); i = q.get('cor'); nome = nome or o.name
    if natural or not i: im = menor(i, t) if i else None
    else: im = nova('t_'+nome[-22:], tinge(px(menor(i, t)), np.ones(3), 1, contraste, BR))
    m = material(nome[:60], im, rug, alfa if i else None, menor(q['normal'], 256) if normal and 'normal' in q else None, dupla)
    if not i: next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Base Color'].default_value = (*lin([BR*.8]*3), 1)
    troca(o, m)
MEDIA = {}
def pele(nome, arq):
    im = bpy.data.images.load(arq); im = menor(im, 1024); a = px(im); h_, w_ = a.shape[:2]; uv = uvs_de(corpo, lambda c: OZ-.06*U < c.z < OZ-.02*U and c.y < OY+.05 and .02 < abs(c.x) < .06); am = a[(np.clip(uv[:, 1], 0, .999)*h_).astype(int), (np.clip(uv[:, 0], 0, .999)*w_).astype(int), :3]; med = np.median(am, 0); MEDIA[nome] = [round(float(x), 4) for x in med]
    ul = corpo.data.uv_layers.active.data                                 # a pele que a roupa sempre cobre vira cor lisa
    for p in corpo.data.polygons:
        if all(intimo[v] for v in p.vertices):
            q = np.array([ul[li].uv[:] for li in p.loop_indices])*[w_, h_]; x0, y0 = np.maximum(np.floor(q.min(0)).astype(int)-1, 0); x1, y1 = np.ceil(q.max(0)).astype(int)+2; a[y0:y1, x0:x1, :3] = med
    return material(nome, nova('t_'+nome, a), .52)
ARQP = lambda n: (lambda d: os.path.join(d, next(f for f in sorted(os.listdir(d)) if f.endswith('.png') and 'norm' not in f.lower())))(os.path.join(DADOS, 'skins', n))
GUARDA = []; im0 = imagens(corpo)['cor']; a_c = bpy.path.abspath(im0.filepath); MP = pele('pele', a_c); GUARDA.append(pele('pele_escura', ARQP(ESCURA))); troca(corpo, MP); print('PELE', a_c, ARQP(ESCURA), MEDIA)
for c in ('brown', 'brownlight', 'green', 'blue', 'grey', 'bluegreen'): GUARDA.append(material('olho_'+c, menor(bpy.data.images.load(os.path.join(DADOS, 'eyes', 'materials', c+'_eye.png')), 256), .08, 'corte'))
troca(OBJ['olho'], GUARDA[1])
for n, o in OBJ.items():
    t = TIPO[n]
    if t == 'cabelo': cinza(o, .62, 'corte', .12 if n == 'elvs_micky_afro' else .42 if n in ('bob01', 'braid01') else .9, 512, 'cabelo_'+n)
    elif t == 'sobrancelha': cinza(o, .8, 'mistura', 1, 256)
    elif t == 'cilios': cinza(o, .8, 'mistura', 1, 256, 'cilios')
    elif t == 'barba': cinza(o, .85, 'corte', 1.1, 512)
    elif t == 'oculos': cinza(o, .25, 'mistura', 1, 256, natural=True)
    elif t == 'chapeu':
        if n == 'toigo_maga_hat': o.data.materials.clear(); troca(o, material(n, None, .85, dupla=True))
        else: cinza(o, .5 if 'helmet' in n else .9, None, 1, 512, natural=n in ('joepal_xmas_cap', 'culturalibre_warrior_helmet'))
    elif t in ('blusa', 'conjunto', 'calca', 'tenis'): cinza(o, .7 if t == 'tenis' else .92, None, .85, 512, normal=t != 'tenis', natural='natural' in REGRA[n])
passo('materiais')
# ---------- barba rala, cavanhaque, bigode e cabelo raspado: pintados numa pelicula colada na pele
sm = lambda a_, b_, v_: (lambda q_: q_*q_*(3-2*q_))(np.clip((v_-a_)/(b_-a_), 0, 1)); Z, QX = (BASE[:, 2]-OZ)/U, np.abs(BASE[:, 0])/U; frente = (Z > -.170) & (Z < -.022) & (BASE[:, 1] < OY+.11) & NB
queixo = (1-sm(-.092+.052*sm(.034, .066, QX)-.012, -.092+.052*sm(.034, .066, QX)+.004, Z))*np.clip((Z-np.interp((BASE[:, 1]-OY)/U, [0, .035, .075, .11], [-.134, -.130, -.112, -.098]))/.014, 0, 1)*(1-.75*np.exp(-(QX/.022)**2)*np.exp(-((Z+.080)/.010)**2))*frente; bigode = np.exp(-((Z+.0585)/.0070)**2)*(1-sm(.026, .036, QX))*frente
centro = 1-sm(.020, .032, QX); linha = OZ+U*np.interp((BASE[:, 1]-OY)/U, [-.02, .030, .050, .066, .080, .100, .120, .200], [.072, .066, .045, .012, -.004, .012, -.030, -.062]); couro = np.clip((BASE[:, 2]-linha)/(.008*U), 0, 1)*NB*(QX < .10)*(BASE[:, 2] > OZ-.07*U)
def pelicula(nome, f, tam, denso):
    me = corpo.data; ul = me.uv_layers.active.data; fs = [p for p in me.polygons if max(f[v] for v in p.vertices) > .02]; ids = sorted({v for p in fs for v in p.vertices}); novo = {v: k for k, v in enumerate(ids)}; uv = np.array([[ul[li].uv[:] for li in p.loop_indices] for p in fs]); u0, u1 = uv.reshape(-1, 2).min(0), uv.reshape(-1, 2).max(0); uv = (uv-u0)/(u1-u0)*.98+.01
    im = np.zeros((tam, tam), np.float32)
    for p, q in zip(fs, uv):
        q = q*tam; w = [f[v] for v in p.vertices]
        for a, b, c in ((0, 1, 2), (0, 2, 3)):
            P0, P1, P2 = q[a], q[b], q[c]; x0, y0 = np.maximum(np.floor(np.minimum(np.minimum(P0, P1), P2)).astype(int)-1, 0); x1, y1 = np.minimum(np.ceil(np.maximum(np.maximum(P0, P1), P2)).astype(int)+2, tam); yy, xx = np.mgrid[y0:y1, x0:x1]; d = (P1[1]-P2[1])*(P0[0]-P2[0])+(P2[0]-P1[0])*(P0[1]-P2[1])
            if abs(d) < 1e-9: continue
            l0 = ((P1[1]-P2[1])*(xx-P2[0])+(P2[0]-P1[0])*(yy-P2[1]))/d; l1 = ((P2[1]-P0[1])*(xx-P2[0])+(P0[0]-P2[0])*(yy-P2[1]))/d; l2 = 1-l0-l1; ok = (l0 > -.05) & (l1 > -.05) & (l2 > -.05); im[y0:y1, x0:x1] = np.where(ok, np.maximum(im[y0:y1, x0:x1], l0*w[a]+l1*w[b]+l2*w[c]), im[y0:y1, x0:x1])
    rn = np.random.default_rng(2).random((tam, tam)); rn = (rn+np.roll(rn, 1, 0)+np.roll(rn, 2, 0))/3; al = np.clip(im*denso*(.55+.75*rn), 0, .94)*np.clip(im*3, 0, 1); px_ = np.ones((tam, tam, 4), np.float32); px_[..., :3] = (BR*(.86+.14*rn))[..., None]; px_[..., 3] = al
    m2 = bpy.data.meshes.new(nome); nn = np.array([me.vertices[v].normal[:] for v in ids]); m2.from_pydata([tuple(x) for x in BASE[ids]+nn*.0009], [], [[novo[v] for v in p.vertices] for p in fs]); u2 = m2.uv_layers.new(name='uv')
    for p, q in zip(m2.polygons, uv):
        for li, x in zip(p.loop_indices, q): u2.data[li].uv = x
    o = bpy.data.objects.new(nome, m2); sc.collection.objects.link(o); m2.materials.append(material(nome, nova('t_'+nome, px_), .9, 'mistura')); m2.shade_smooth()
    for g in corpo.vertex_groups:
        if g.name in rig.data.bones: o.vertex_groups.new(name=g.name)
    for k, v in enumerate(ids):
        for g in me.vertices[v].groups:
            if g.group in nomes_: o.vertex_groups[nomes_[g.group]].add([k], g.weight, 'REPLACE')
    md = o.modifiers.new('a', 'ARMATURE'); md.object = rig; o.parent = rig; pecas.append(o); OBJ[nome] = o; TIPO[nome] = 'pelicula'; DELTA[nome] = {k: d[ids] for k, d in MEXE.items()}
pelicula('barba_rala', np.maximum(queixo, bigode*.9), 512, .62); pelicula('barba_cheia', np.maximum(queixo, bigode), 512, .95); pelicula('barba_cavanhaque', np.maximum(queixo*centro, bigode), 512, .9); pelicula('barba_bigode', bigode, 256, .95); pelicula('cabelo_raspado', couro, 1024, .80)
passo('peliculas')
# ---------- limpa, simplifica e guarda os controles em cada peca
LIM = {'cabelo': 5200, 'blusa': 4200, 'conjunto': 5600, 'calca': 2600, 'tenis': 1800, 'chapeu': 2400, 'oculos': 1500, 'barba': 2600, 'olho': 1500, 'cilios': 700, 'sobrancelha': 500}
def tris(o): return sum(len(p.vertices)-2 for p in o.data.polygons)
bm = bmesh.new(); bm.from_mesh(corpo.data); ly = bm.verts.layers.int.new('orig'); bm.verts.ensure_lookup_table()
for v in bm.verts: v[ly] = v.index
fora = [f for f in bm.faces if any(not NB[v.index] for v in f.verts) or all(sempre[v.index] for v in f.verts)]; bmesh.ops.delete(bm, geom=fora, context='FACES'); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); bm.to_mesh(corpo.data); bm.free(); orig = np.array([d.value for d in corpo.data.attributes['orig'].data]); corpo.data.attributes.remove(corpo.data.attributes['orig'])
at = corpo.data.attributes.new('_corta', 'FLOAT', 'POINT'); at.data.foreach_set('value', bits[orig].astype(np.float32)); DELTA['pele'] = {k: d[orig] for k, d in MEXE.items()}
ILHAS = {}; PEITO = []; CINTO = rig.data.bones['spine_01'].head_local.z+.012
def ilhas(o):                                                           # separa a calca da parte de cima nos conjuntos
    bm = bmesh.new(); bm.from_mesh(o.data); vis = set(); cintura = rig.data.bones['spine_01'].head_local.z; baixo = []
    for f in bm.faces:
        if f.index in vis: continue
        pil, il = [f], []; vis.add(f.index)
        while pil:
            x = pil.pop(); il.append(x)
            for e in x.edges:
                for y in e.link_faces:
                    if y.index not in vis: vis.add(y.index); pil.append(y)
        zs = [v.co.z for x in il for v in x.verts]; ILHAS.setdefault(o.name, []).append((len(il), round(min(zs), 2), round(max(zs), 2)))
        if max(zs) < cintura+.12: baixo += [x.index for x in il]
        if min(zs) > cintura+.02 and len(il) > 300: PEITO[:] = [x.index for x in il]
    if o.name == 'male_casualsuit01': baixo = [f.index for f in bm.faces if f.calc_center_median().z < CINTO]
    if o.name == 'male_worksuit01': baixo = [f.index for f in bm.faces]; [baixo.remove(x) for x in PEITO]
    bm.free(); return baixo
def guarda_formas(o, D):
    cs = [k for k, d in D.items() if np.abs(d).max() > .0004]
    if not cs: return
    b = coords(o); o.shape_key_add(name='Basis', from_mix=False)
    for k in cs: d = D[k].copy(); d[np.abs(d).max(1) < .0003] = 0; s = o.shape_key_add(name=k, from_mix=False); s.data.foreach_set('co', (b+d).astype(np.float32).ravel()); s.value = 0
def prepara(o, n):
    b = coords(o); D = DELTA[n]; bpy.ops.object.select_all(action='DESELECT'); bpy.context.view_layer.objects.active = o; o.select_set(True); lim = LIM.get(TIPO.get(n)); nt = tris(o)
    if TIPO.get(n) in ('blusa', 'conjunto', 'calca'): o.data.vertices.foreach_set('co', (b+np.array([v.normal[:] for v in o.data.vertices])*(.006 if TIPO[n] == 'blusa' else -.001 if TIPO[n] == 'calca' else .007 if n == 'female_sportsuit01' else .002)).astype(np.float32).ravel()); o.data.update()
    if lim and nt > lim*1.1:
        md = o.modifiers.new('d', 'DECIMATE'); md.ratio = lim/nt; bpy.ops.object.modifier_move_to_index(modifier='d', index=0); bpy.ops.object.modifier_apply(modifier='d'); kd = KDTree(len(b))
        for i, c in enumerate(b): kd.insert(c, i)
        kd.balance(); idx, w = [], []
        for v in o.data.vertices: q = kd.find_n(v.co, 3); ww = np.array([1/(x[2]+1e-5) for x in q]); idx.append([x[1] for x in q]+[q[0][1]]*(3-len(q))); w.append(list(ww/ww.sum())+[0]*(3-len(q)))
        idx, w = np.array(idx), np.array(w)[..., None]; D = {k: (d[idx]*w).sum(1) for k, d in D.items()}
    o.data.shade_smooth(); return D, nt
conta = {}
for n, o in [('pele', corpo), *list(OBJ.items())]:
    D, nt = prepara(o, n)
    if TIPO.get(n) == 'conjunto' and 'natural' not in REGRA[n]:
        bx = set(ilhas(o))
        if bx and len(bx) < len(o.data.polygons):
            c2 = o.copy(); c2.data = o.data.copy(); sc.collection.objects.link(c2); c2.name = n+'__calca'; pecas.append(c2); OBJ[c2.name] = c2
            for q, fica in ((o, False), (c2, True)):
                bm = bmesh.new(); bm.from_mesh(q.data); ly = bm.verts.layers.int.new('orig')
                for v in bm.verts: v[ly] = v.index
                bm.faces.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[f for f in bm.faces if (f.index in bx) != fica], context='FACES'); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); bm.to_mesh(q.data); bm.free(); og = np.array([d.value for d in q.data.attributes['orig'].data]); q.data.attributes.remove(q.data.attributes['orig']); guarda_formas(q, {k: d[og] for k, d in D.items()}); conta[q.name] = tris(q)
            continue
    guarda_formas(o, D); conta[n] = (nt, tris(o))
print('TRIS', conta); print('ILHAS', ILHAS); passo('formas')
# ---------- poses (as mesmas das outras pessoas) e arquivo
est, cab = '', ''; trecho('import time; T0 = time.time()', "# ---------- fotos"); passo('poses')
for k, m in enumerate(GUARDA):
    me = bpy.data.meshes.new('guarda'); me.from_pydata([(0, 0, 0), (.001, 0, 0), (0, .001, 0)], [], [(0, 1, 2)]); ul = me.uv_layers.new(name='uv'); ul.data[1].uv = (1, 0); ul.data[2].uv = (0, 1); me.materials.append(m); o = bpy.data.objects.new('guarda_'+m.name, me); sc.collection.objects.link(o)
rig.name = 'pessoa'; rig['dados'] = json.dumps({'media': MEDIA, 'brilho': BR, 'corta': CORTA, 'oz': OZ, 'oy': float(OY), 'u': U}); bpy.ops.object.select_all(action='DESELECT')
for o in sc.objects: o.hide_set(False); o.select_set(True)
f = os.path.join(arg('--saida'), f'boneco_{SEXO}.glb'); bpy.ops.export_scene.gltf(filepath=f, use_selection=True, export_yup=True, export_image_format='WEBP', export_image_quality=84, export_animation_mode='ACTIONS', export_def_bones=False, export_skins=True, export_morph=True, export_morph_normal=False, export_try_sparse_sk=True, export_attributes=True, export_extras=True); print('ARQ', round(os.path.getsize(f)/1e6, 2), 'MB'); passo('fim')
