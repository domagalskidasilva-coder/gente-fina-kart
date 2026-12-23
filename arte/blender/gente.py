"""Pessoa realista a partir da ficha (a mesma do escaneamento), com MPFB/MakeHuman (base CC0). Frente = -Y, metros, tamanho real.
Uso: BLENDER_USER_RESOURCES=<pasta>/usuario blender --background --python gente.py -- --ficha fichas/leo.json [--exporta pasta] [--saida pasta --vistas rosto,corpo,carro --prefixo leo_]"""
import bpy, sys, os, math, json, importlib, colorsys, random, numpy as np
from mathutils import Vector, Matrix, Quaternion
A = sys.argv[sys.argv.index('--')+1:]; AQUI = os.path.dirname(os.path.abspath(__file__)); arg = lambda k, d=None: A[A.index(k)+1] if k in A else d
F = json.load(open(arg('--ficha'), encoding='utf-8')); ID = F['id']; ESC = .75; random.seed(3)
bpy.ops.wm.read_factory_settings(use_empty=True); MOD = 'bl_ext.user_default.mpfb'
if MOD not in bpy.context.preferences.addons: bpy.ops.preferences.addon_enable(module=MOD)
imp = lambda n: importlib.import_module(MOD+'.services.'+n); HS = imp('humanservice').HumanService; LS = imp('locationservice').LocationService; DADOS = LS.get_user_data(); sc = bpy.context.scene
rgb = lambda h: np.array([int(h.lstrip('#')[i:i+2], 16)/255 for i in (0, 2, 4)]); lin = lambda c: np.where(np.asarray(c) <= .04045, np.asarray(c)/12.92, ((np.asarray(c)+.055)/1.055)**2.4)
# ---------- ficha -> corpo e rosto
R, O, C, B, V = F['rosto'], F['olhos'], F['cabelo'], F.get('barba', {}), F['roupa']; E = F.get('real', {}); g = E.get('corpo', 1 if B else (.0 if C['estilo'] in ('coque', 'longo') else .5)); idade = E.get('idade', .52); lum = float(rgb(F['pele']) @ [.3, .59, .11]); esc = max(0, min(1, (.70-lum)/.30))
kk = lambda v, m, a: max(-1, min(1, (v-m)/a)); T = []
def alvo(neg, pos, v, lados=False):
    for p in ('l-', 'r-') if lados else ('',):
        if abs(v) > .02: T.append({'target': p+(pos if v > 0 else neg), 'value': round(min(1, abs(v)), 3)})
alvo('head-scale-horiz-decr', 'head-scale-horiz-incr', kk(R['largura'], .80, .08)*.55); alvo('chin-height-decr', 'chin-height-incr', kk(R['queixo'], .25, .08)*.6); alvo('chin-width-decr', 'chin-width-incr', kk(R.get('maxilar', .03), .03, .06)*.6); alvo('cheek-volume-decr', 'cheek-volume-incr', kk(R.get('bochecha', .01), .01, .04)*.7, True)
nz, nl = R.get('nariz', 1), R.get('nariz_larg', 1); alvo('nose-scale-depth-decr', 'nose-scale-depth-incr', kk(nz, 1, .45)*.7); alvo('nose-scale-vert-decr', 'nose-scale-vert-incr', kk(nz, 1, .45)*.45); alvo('nose-width2-decr', 'nose-width2-incr', kk(nl, 1.05, .4)*.8); alvo('nose-flaring-decr', 'nose-flaring-incr', kk(nl, 1.05, .4)*.6)
lb = R.get('labios', 1.1); alvo('mouth-upperlip-volume-decr', 'mouth-upperlip-volume-incr', kk(lb, 1.1, .8)); alvo('mouth-lowerlip-volume-decr', 'mouth-lowerlip-volume-incr', kk(lb, 1.1, .8)); alvo('eye-height2-decr', 'eye-height2-incr', kk(O['abertura'], .40, .12)*.7, True); alvo('eye-scale-decr', 'eye-scale-incr', .12, True)
s = R.get('sorriso', .4); alvo('', 'mouth-angles-up', s*.75); alvo('', 'mouth-scale-horiz-incr', s*.35); alvo('', 'mouth-dimples-in', s*.4)
if F.get('barriga'): alvo('', 'stomach-tone-decr', F['barriga']*.8); alvo('', 'head-fat-incr', F['barriga']*.5)
for k, v in E.get('alvos', {}).items(): T.append({'target': k, 'value': v})
peso = E.get('peso', .5+.4*F.get('barriga', 0)-(.18 if R['largura'] < .75 else 0)); masc = g > .5; faixa = 'old' if idade > .8 else 'middleage' if idade > .62 else 'young'
pele = E.get('pele_base') or (f"{faixa}_{'african' if esc > .55 else 'caucasian'}_{'male' if masc else 'female'}")
def acha(tipo, nome, ext): d = os.path.join(DADOS, tipo, nome); return nome+'/'+next(f for f in sorted(os.listdir(d)) if f.endswith(ext))
est = C['estilo']; cab = '' if E.get('cabelo') == 'tufos' else E.get('cabelo') or {'careca': '', 'curto': 'short04' if masc else 'short02', 'espetado': 'short01', 'cacheado': 'afro01', 'coque': 'bob02', 'longo': 'long01' if C.get('comprimento', 1) > .9 else 'bob01', 'bone': 'short02'}[est]
iris = rgb(O['iris']); h, l, st = colorsys.rgb_to_hls(*iris); olho = 'brown' if l < .27 or st < .12 and l < .4 else 'grey' if st < .15 else 'blue' if .5 < h < .72 else 'green' if .18 < h <= .5 else 'brownlight'
tipo = V['tipo']; roupa = E.get('roupa') or {'camiseta': 'toigo_basic_tucked_t-shirt' if masc else 'joepal_crude_t-shirt_female', 'jaqueta': 'toigo_fisherman_sweater', 'capuz': 'toigo_fisherman_sweater', 'capuz_baixo': 'toigo_fisherman_sweater'}[tipo]; calca = E.get('calca', 'toigo_wool_pants')
roupas = [r for r in (roupa, calca, 'shoes05') if r]
if F.get('oculos'): roupas.append(E.get('oculos', 'spamrakuen_tbm_glasses_frames_01'))
if est == 'bone': roupas.append('toigo_maga_hat')
if B.get('cheia'): roupas.append(E.get('barba', 'grinsegold_beard_sigmund_wip'))
elif B.get('bigode', 0) > 1: roupas.append('rehmanpolanski_moustache_viking')
if E.get('rosto_foto'): T = [{'target': 'rosto-'+ID, 'value': 1.0}]
info = HS._create_default_human_info_dict(); info.update(name=ID, rig='game_engine', targets=T, eyes='high-poly/high-poly.mhclo', eyebrows='' if E.get('rosto_foto') else acha('eyebrows', E.get('sobrancelha', 'eyebrow001' if masc else 'eyebrow009'), '.mhclo'), eyelashes=acha('eyelashes', 'eyelashes02' if masc else 'eyelashes01', '.mhclo'), hair=acha('hair', cab, '.mhclo') if cab else '', skin_mhmat=acha('skins', pele, '.mhmat'), skin_material_type='GAMEENGINE', clothes_material_type='GAMEENGINE', clothes=[acha('clothes', r, '.mhclo') for r in roupas], color_adjustments={}, alternative_materials={})
info['phenotype'] = {'gender': g, 'age': idade, 'muscle': E.get('musculo', .55), 'weight': peso, 'proportions': E.get('proporcao', .7), 'height': E.get('altura', .5), 'cupsize': .4, 'firmness': .6, 'race': E.get('raca', {'caucasian': 1-esc*.85, 'african': esc*.85, 'asian': 0.0})}
S = HS.get_default_deserialization_settings(); S['subdiv_levels'] = 0; corpo = HS.deserialize_from_dict(info, S); rig = next(o for o in bpy.data.objects if o.type == 'ARMATURE'); pecas = [o for o in bpy.data.objects if o.type == 'MESH']; print('PECAS', [(o.name, len(o.data.polygons)) for o in pecas], 'alvos', len(T), pele, olho)
FOTO = E.get('rosto_foto')                                             # rosto medido na foto: um ajuste so + pele propria
bpy.context.view_layer.objects.active = corpo
if corpo.data.shape_keys:                                              # congela o corpo ja na forma final
    corpo.shape_key_add(name='final', from_mix=True); q = np.empty(len(corpo.data.vertices)*3, np.float32); corpo.data.shape_keys.key_blocks['final'].data.foreach_get('co', q); corpo.shape_key_clear(); corpo.data.vertices.foreach_set('co', q); corpo.data.update()
# ---------- materiais simples (servem no jogo): imagem recolorida + rugosidade
def px(im): a = np.empty(im.size[0]*im.size[1]*4, np.float32); im.pixels.foreach_get(a); return a.reshape(im.size[1], im.size[0], 4)
def nova(nome, a): im = bpy.data.images.new(nome, a.shape[1], a.shape[0], alpha=True); im.pixels.foreach_set(np.clip(a, 0, 1).astype(np.float32).ravel()); im.update(); im.pack(); return im
def material(nome, im, rug, alfa=None, normal=None, dupla=False, fnormal=1):
    m = bpy.data.materials.new(nome); m.use_nodes = True; nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); b.inputs['Roughness'].default_value = rug; b.inputs['Specular IOR Level'].default_value = .4
    if im is not None: t = nt.nodes.new('ShaderNodeTexImage'); t.image = im; nt.links.new(t.outputs['Color'], b.inputs['Base Color'])
    if alfa == 'corte':
        q = nt.nodes.new('ShaderNodeMath'); q.operation = 'GREATER_THAN'; q.inputs[1].default_value = .42; nt.links.new(t.outputs['Alpha'], q.inputs[0]); nt.links.new(q.outputs[0], b.inputs['Alpha'])
    elif alfa: nt.links.new(t.outputs['Alpha'], b.inputs['Alpha']); m.surface_render_method = 'BLENDED'
    if normal: t2 = nt.nodes.new('ShaderNodeTexImage'); t2.image = normal; normal.colorspace_settings.name = 'Non-Color'; n = nt.nodes.new('ShaderNodeNormalMap'); n.inputs['Strength'].default_value = fnormal; nt.links.new(t2.outputs['Color'], n.inputs['Color']); nt.links.new(n.outputs['Normal'], b.inputs['Normal'])
    m.use_backface_culling = not dupla; return m
def imagens(o):
    r = {}
    for m in o.data.materials:
        for n in (m.node_tree.nodes if m and m.node_tree else []):
            if n.type == 'TEX_IMAGE' and n.image: nm = (n.image.name+n.image.filepath).lower(); r.setdefault('normal' if 'norm' in nm else 'ao' if '_ao' in nm else 'cor', n.image)
    return r
def tinge(a, cor, forca=1, contraste=1, esc_=.80):                               # troca a cor mantendo a textura
    l = a[..., :3] @ np.array([.3, .59, .11]); w = a[..., 3] > .3; med = float(l[w].mean()) if w.any() else .5; k = (np.clip((l/max(med, .02)-1)*contraste+1, .15, 1.75)*esc_)[..., None]; r = a.copy(); r[..., :3] = a[..., :3]*(1-forca)+np.clip(k*np.asarray(cor), 0, 1)*forca; return r
def menor(im, t):
    m = max(im.size)
    if m > t: im = im.copy(); im.scale(im.size[0]*t//m, im.size[1]*t//m)
    return im
def troca(o, m): o.data.materials.clear(); o.data.materials.append(m); o.data.polygons.foreach_set('material_index', [0]*len(o.data.polygons))
def uvs_de(o, cond):
    u = o.data.uv_layers.active.data; return np.array([u[li].uv[:] for p in o.data.polygons for li in p.loop_indices if cond(o.data.vertices[o.data.loops[li].vertex_index].co)])
im = bpy.data.images.load(os.path.join(AQUI, '..', 'referencia', 'medidas', ID+'_pele.png')) if FOTO else menor(imagens(corpo)['cor'], 2048); a = px(im); vgb = corpo.vertex_groups['body'].index; topo = max(v.co.z for v in corpo.data.vertices if any(q.group == vgb for q in v.groups))
ol = next(o for o in pecas if 'high-poly' in o.name); OZ = sum(v.co.z for v in ol.data.vertices)/len(ol.data.vertices); OY = min(v.co.y for v in ol.data.vertices); U = (topo-OZ)/.115; cab_z = OZ-.055; uv = uvs_de(corpo, lambda c: OZ-.06*U < c.z < OZ-.02*U and c.y < OY+.05 and .02 < abs(c.x) < .06); h_, w_ = a.shape[:2]; am = a[(np.clip(uv[:, 1], 0, .999)*h_).astype(int), (np.clip(uv[:, 0], 0, .999)*w_).astype(int), :3]; med = np.median(am, 0); alvo_ = rgb(F['pele'])*np.array([1.0, .985, .97]); ganho = 1+(alvo_/np.maximum(med, .05)-1)*.85; a[..., :3] = a[..., :3]*np.array([.95, .905, .87]) if FOTO else np.clip(a[..., :3]*np.clip(ganho, .45, 1.9), 0, 1); print('PELE media', med.round(2), 'ganho', ganho.round(2))
if B and not B.get('cheia') and not FOTO:                                           # barba rala pintada na pele: pontos no maxilar e no buco
    u = corpo.data.uv_layers.active.data; masc_ = np.zeros((h_, w_), np.float32); yy, xx = np.mgrid[0:h_, 0:w_]; sm = lambda a_, b_, v_: (lambda q_: q_*q_*(3-2*q_))(max(0, min(1, (v_-a_)/(b_-a_))))
    for p in corpo.data.polygons:
        c = p.center; zq = (c.z-OZ)/U; qx = abs(c.x)/U
        if not (-.165 < zq < -.03 and c.y < OY+.11): continue
        linha = -.092+.052*sm(.034, .066, qx); queixo = (1-sm(linha-.012, linha+.004, zq))*sm(-.160, -.135, zq)*(1-.75*math.exp(-((qx)/.022)**2)*math.exp(-((zq+.080)/.010)**2)); bigode = math.exp(-((zq+.0585)/.0065)**2)*(1-sm(.026, .036, qx))
        forca = max(B.get('queixo', 0)*queixo, B.get('bigode', 0)*bigode)
        if forca < .05: continue
        q = np.array([u[li].uv[:] for li in p.loop_indices])*[w_, h_]; cx, cy = q.mean(0); rr = max(np.ptp(q[:, 0]), np.ptp(q[:, 1]))*.75; x0, x1, y0, y1 = [int(v) for v in (max(0, cx-rr*2), min(w_, cx+rr*2), max(0, cy-rr*2), min(h_, cy+rr*2))]; d = np.exp(-(((xx[y0:y1, x0:x1]-cx)**2+(yy[y0:y1, x0:x1]-cy)**2)/(rr*rr))); masc_[y0:y1, x0:x1] = np.maximum(masc_[y0:y1, x0:x1], d*forca)
    rn = np.random.default_rng(2).random((h_, w_)); pelo = np.clip(masc_*.95*(rn < .60)+masc_*.34, 0, .86)[..., None]; a[..., :3] = a[..., :3]*(1-pelo)+rgb(B['cor'])*.62*pelo
def linha_cabelo(c): return OZ+U*float(np.interp((c.y-OY)/U, [-.02, .030, .050, .066, .080, .100, .120, .200], [.072, .066, .045, .012, -.004, .012, -.030, -.062]))
if E.get('cabelo') == 'tufos':
    u = corpo.data.uv_layers.active.data; mk = np.zeros((h_, w_), np.float32); yy, xx = np.mgrid[0:h_, 0:w_]
    for p in corpo.data.polygons:
        c = p.center; k = (c.z-linha_cabelo(c))/(.010*U)
        if k < -1 or c.z < OZ-.07*U or abs(c.x) > .10*U: continue
        q = np.array([u[li].uv[:] for li in p.loop_indices])*[w_, h_]; x0, y0 = np.floor(q.min(0)).astype(int)-2; x1, y1 = np.ceil(q.max(0)).astype(int)+3; x0, y0 = max(0, x0), max(0, y0); mk[y0:y1, x0:x1] = np.maximum(mk[y0:y1, x0:x1], min(1, (k+1)/2))
    bl = mk.copy()
    for _ in range(6): bl = (bl+np.roll(bl, 3, 0)+np.roll(bl, -3, 0)+np.roll(bl, 3, 1)+np.roll(bl, -3, 1))/5
    rn = np.random.default_rng(4).random((h_, w_)); k = np.clip(bl*(.80+.35*(rn-.5)), 0, .95)[..., None]; a[..., :3] = a[..., :3]*(1-k)+rgb(C['raiz'])*.75*k
PELE = nova('pele_'+ID, a); troca(corpo, material('pele', PELE, .52)); feito = {corpo.name}
def ache(p): return [o for o in pecas if p in o.name.lower() and o.name not in feito]
def aplica(o, cor, rug, alfa=None, forca=1, contraste=1, dupla=True, normal=True, t=1024, nome=None, fn=1, brilho=.80):
    q = imagens(o); i = q.get('cor'); m = material((nome or o.name.split('.')[-1])[:24], nova('t_'+(nome or o.name)[-20:], tinge(px(menor(i, t)), rgb(cor), forca, contraste, brilho)) if i and cor else (menor(i, t) if i else None), rug, alfa if i else None, menor(q['normal'], t) if normal and 'normal' in q else None, dupla, fn)
    if not i: next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Base Color'].default_value = (*lin(rgb(cor or '#888888')), 1)
    troca(o, m); feito.add(o.name)
corc = (C.get('cores') or [C['raiz']])[0]
for o in [o for o in pecas if o is not corpo]:
    n = o.name.lower()
    if cab and cab in n: aplica(o, corc, .62, 'corte', 1, .9, nome='cabelo', brilho=.62)
    elif 'eyebrow' in n: aplica(o, F['sobrancelha']['cor'], .8, 'mistura', 1, nome='sobrancelha', t=512)
    elif 'eyelash' in n: aplica(o, '#15100e', .8, 'mistura', 1, nome='cilios', t=512)
    elif 'high-poly' in n or 'eyes' in n:
        im = bpy.data.images.load(os.path.join(DADOS, 'eyes', 'materials', olho+'_eye.png')); troca(o, material('olho', menor(im, 512), .08, 'corte')); feito.add(o.name)
    elif 'teeth' in n: aplica(o, None, .35, nome='dentes', t=512)
    elif roupa in n: aplica(o, None if E.get('roupa_natural') else V['cor'], .92, None, 1, .8, nome='roupa')
    elif calca and calca in n: aplica(o, V['calca'], .9, None, 1, .9, nome='calca')
    elif 'shoes' in n: aplica(o, None, .7, nome='tenis', t=512)
    elif 'maga' in n: o.data.materials[0] = None; q = material('bone', None, .85, dupla=True); next(x for x in q.node_tree.nodes if x.type == 'BSDF_PRINCIPLED').inputs['Base Color'].default_value = (*lin(rgb(C['bone'])), 1); troca(o, q); feito.add(o.name)
    elif 'beard' in n or 'moust' in n: aplica(o, B['cor'], .85, 'corte', 1, 1.1, nome='barba')
    elif 'glass' in n: aplica(o, F['oculos']['cor'], .25, 'mistura', .9, nome='oculos', t=512)
    else: aplica(o, None, .7)
# ---------- aplica mascaras e formas
def infla(o, d):
    nn = [v.normal.copy() for v in o.data.vertices]; kb = o.data.shape_keys.key_blocks if o.data.shape_keys else None
    for v, n in zip(o.data.vertices, nn):
        v.co += n*d
        if kb:
            for k in kb: k.data[v.index].co += n*d
for o in pecas:
    if roupa in o.name: infla(o, .006)
    if calca and calca in o.name: infla(o, -.002)
for o in pecas:
    bpy.context.view_layer.objects.active = o
    if o.data.shape_keys: o.shape_key_add(name='final', from_mix=True); [o.shape_key_remove(k) for k in list(o.data.shape_keys.key_blocks) if k.name != 'final']; o.shape_key_remove(o.data.shape_keys.key_blocks['final'])
    for md in list(o.modifiers):
        if md.type == 'ARMATURE': continue
        try: bpy.ops.object.modifier_apply(modifier=md.name)
        except RuntimeError: o.modifiers.remove(md)
    if o is corpo:                                                     # tira a pele que fica embaixo da calca
        import bmesh; nomes_ = {g_.index: g_.name for g_ in o.vertex_groups if g_.name in rig.data.bones}; longa = roupa in ('toigo_fisherman_sweater',) or roupa.startswith('male_casualsuit05'); nz_ = rig.data.bones['neck_01'].head_local.z
        def some(v):
            q = [(g_.weight, nomes_[g_.group]) for g_ in v.groups if g_.group in nomes_]
            if not q: return False
            n = max(q)[1]; b_ = rig.data.bones[n]; t_ = (v.co-b_.head_local).dot(b_.tail_local-b_.head_local)/max(1e-6, b_.length**2)
            if n[:5] in ('pelvi', 'thigh') or n == 'spine_01': return True
            if n[:4] == 'calf': return t_ < .80
            if n in ('spine_02', 'spine_03'): return v.co.z < nz_-(.075 if longa else .16)
            return longa and (n[:8] in ('upperarm', 'clavicle') and v.co.z < nz_-.03 or n[:8] == 'lowerarm' and t_ < .80)
        sm_ = [some(v) for v in o.data.vertices]; bm = bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[f for f in bm.faces if all(sm_[v.index] for v in f.verts)], context='FACES'); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); bm.to_mesh(o.data); bm.free()
    o.data.shade_smooth(); [setattr(o, 'hide_render', False)]
def tecido(nome, cor, rug=.95, tex='jogging_melange', rep=1, brilho=.62):
    pt_ = os.path.join(AQUI, '..', 'assets', 'texturas', tex); i = bpy.data.images.load(pt_+'_cor.jpg'); n = bpy.data.images.load(pt_+'_normal.jpg'); return material(nome, nova('t_'+nome, tinge(px(menor(i, 512)), rgb(cor), 1, 1.0, brilho)), rug, None, menor(n, 512), True, 1.0)
def malha(nome, vs, fs, uv, mat, pesos, sub=0, grosso=0, normais=None):
    import bmesh
    me = bpy.data.meshes.new(nome); me.from_pydata([tuple(v) for v in vs], [], fs); ul = me.uv_layers.new(name='uv')
    for lp in me.loops: ul.data[lp.index].uv = uv[lp.vertex_index]
    o = bpy.data.objects.new(nome, me); sc.collection.objects.link(o); me.materials.append(mat); me.shade_smooth()
    if not normais: bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    for g_, f in pesos.items():
        vg = o.vertex_groups.new(name=g_)
        for v in me.vertices:
            w = f(v.co)
            if w > .001: vg.add([v.index], w, 'REPLACE')
    bpy.ops.object.select_all(action='DESELECT'); bpy.context.view_layer.objects.active = o; o.select_set(True)
    if grosso: md = o.modifiers.new('g', 'SOLIDIFY'); md.thickness = grosso; md.offset = 1; bpy.ops.object.modifier_apply(modifier='g')
    if sub: md = o.modifiers.new('s', 'SUBSURF'); md.levels = sub; bpy.ops.object.modifier_apply(modifier='s')
    if normais: me.normals_split_custom_set_from_vertices([tuple(n) for n in normais])
    md = o.modifiers.new('a', 'ARMATURE'); md.object = rig; o.parent = rig; pecas.append(o); return o
def tubo(pts, r, n=8, ref=(0, 1, 0)):
    vs, fs, uv = [], [], []
    for i, p in enumerate(pts):
        d = (Vector(pts[min(i+1, len(pts)-1)])-Vector(pts[max(i-1, 0)])).normalized(); a_ = d.cross(Vector(ref)).normalized(); b_ = d.cross(a_)
        for k in range(n): q = 6.28318*k/n; vs.append(Vector(p)+(a_*math.cos(q)+b_*math.sin(q))*r); uv.append((k/n*.2, i*.12))
    fs = [(i*n+k, i*n+(k+1) % n, (i+1)*n+(k+1) % n, (i+1)*n+k) for i in range(len(pts)-1) for k in range(n)]+[tuple(range(n))[::-1], tuple((len(pts)-1)*n+k for k in range(n))]; return vs, fs, uv
ss = lambda a_, b_, v: (lambda q: q*q*(3-2*q))(max(0., min(1., (v-a_)/(b_-a_))))
if E.get('moletom'):                                                   # moletom com capuz levantado, como na foto
    MOL = tecido('moletom', V['cor'], .97); so = next(o for o in pecas if roupa in o.name); troca(so, MOL)
    for d in so.data.uv_layers.active.data: d.uv = (d.uv[0]*7, d.uv[1]*7)
    from mathutils import noise
    nb = rig.data.bones['neck_01'].head_local; cy = OY+.088*U; cz = OZ+.012*U; nu, nv = 44, 18; vs, uv = [], []
    for i in range(nu+1):
        a_ = math.radians(-160+320*i/nu); ca, sa = math.cos(a_), math.sin(a_); baixo = ss(.15, -.85, ca)
        for k in range(nv+1):
            v = k/nv; f = math.cos(v*math.pi/2)**.62; larg = (.113-.026*baixo)*U; alt_ = (.142 if ca > 0 else .188)*U; x = sa*larg*(.90+.10*math.sin(min(1, v*2.2)*math.pi/2)+.05*math.sin(v*math.pi))*max(f, .02)
            z = cz+ca*alt_*max(f, .02)*(1+.05*math.sin(v*math.pi)*(ca > 0))-.014*U*v*v; frente = cy-(.088*U*(.55+.45*max(0, ca)))*(1-baixo)-(.052*U)*baixo; tras = cy+.128*U+.018*U*max(0, -ca); y = frente+(tras-frente)*math.sin(v*math.pi/2)**.92
            pq = Vector((x, y, z)); r_ = Vector((sa, 0, ca)); dob = noise.noise(Vector((sa*2.2, v*2.6, ca*2.2+3)))*.010+noise.noise(Vector((sa*5, v*3.5+7, ca*5)))*.0055+.0045*math.sin(a_*5+v*7)*baixo; vs.append(pq+(r_*max(f, .15)+Vector((0, math.sin(v*1.57), 0))*.6)*dob*U*ss(0, .12, v+.03)); uv.append((i/nu*4.2, v*2.4))
    fs = [(i*(nv+1)+k, (i+1)*(nv+1)+k, (i+1)*(nv+1)+k+1, i*(nv+1)+k+1) for i in range(nu) for k in range(nv)]
    alto = lambda c: ss(nb.z+.02, nb.z+.085, c.z); PC = {'head': alto, 'neck_01': lambda c: (1-alto(c))*.35, 'spine_03': lambda c: (1-alto(c))*.65}
    beira = [vs[i*(nv+1)]+Vector((0, -.004, 0)) for i in range(nu+1)]; cap = malha('capuz', vs, fs, uv, MOL, PC, 1, .007)
    a_, b_, c_ = tubo(beira, .0058*U, 8); malha('beira', a_, b_, c_, MOL, PC, 0)
    pts = [Vector((math.sin(q)*(.092+.012*abs(math.sin(q))), nb.y+.005-math.cos(q)*(.075+.010*(math.cos(q) > 0)), nb.z-.012-.030*max(0, math.cos(q))+.020*max(0, -math.cos(q)))) for q in [6.28318*i/40 for i in range(41)]]; a_, b_, c_ = tubo(pts, .0205, 12, (0, 0, 1)); malha('gola', a_, b_, c_, MOL, {'spine_03': lambda c: .7, 'neck_01': lambda c: .3}, 0)
    CAM_ = material('camiseta', None, .85, dupla=True); next(x for x in CAM_.node_tree.nodes if x.type == 'BSDF_PRINCIPLED').inputs['Base Color'].default_value = (*lin(rgb(V.get('camiseta', '#ece6df'))), 1)
    pts = [Vector((math.sin(q)*.070, nb.y-.004-math.cos(q)*.066, nb.z+.008-.026*max(0, math.cos(q))+.012*max(0, -math.cos(q)))) for q in [6.28318*i/36 for i in range(37)]]; a_, b_, c_ = tubo(pts, .0075, 8, (0, 0, 1)); malha('camiseta', a_, b_, c_, CAM_, {'spine_03': lambda c: .5, 'neck_01': lambda c: .5}, 0)
    COR_ = tecido('cordao', V.get('cor2', V['cor']), .9, brilho=.75)
    sup = [v.co.copy() for v in so.data.vertices]
    for x in (1, -1):
        p0 = Vector((x*.034, nb.y-.098, nb.z-.028)); pts = [p0]
        for q in range(1, 15): z = p0.z-.0165*q; xx = x*(.034+.010*math.sin(q*.35)); fr = min((c.y for c in sup if abs(c.x-xx) < .03 and abs(c.z-z) < .02), default=p0.y); pts.append(Vector((xx, min(fr-.006, p0.y+.002*q), z)))
        a_, b_, c_ = tubo(pts, .0036, 6); malha('cordao', a_, b_, c_, COR_, {'spine_03': lambda c: ss(nb.z-.24, nb.z-.10, c.z), 'spine_02': lambda c: 1-ss(nb.z-.24, nb.z-.10, c.z)}, 0)
if E.get('cabelo') == 'tufos':                                         # tufos: tiras curvas com fios recortados
    bm_ = corpo.data; ar = []; 
    for p in bm_.polygons:
        c = p.center
        if abs(c.x) < .11*U and c.z > linha_cabelo(c) and c.z > OZ-.05*U and (not E.get('moletom') or c.y < OY+.115*U): ar.append((p.area, c.copy(), p.normal.copy()))
    ac_ = np.cumsum([q[0] for q in ar]); rr = np.random.default_rng(7); vs, fs, uv, no, tom = [], [], [], [], []; cen = Vector((0, OY+.09*U, OZ+.02*U)); nt_ = E.get('tufos', 1500)
    for _ in range(nt_):
        k = min(int(np.searchsorted(ac_, rr.random()*ac_[-1])), len(ar)-1); c, n = ar[k][1], ar[k][2]; c = c+Vector(rr.normal(0, .003, 3)); cima = ss(.02*U, .075*U, c.z-OZ); fr = ss(.055*U, .0, c.y-OY)*cima; lado_ = Vector((c.x, 0, 0)).normalized() if abs(c.x) > 1e-4 else Vector((1, 0, 0))
        comp = U*((.013+.034*cima)*rr.uniform(.75, 1.25)+.010*fr); flu = (Vector((0, -1, .12))*(.55+.5*cima)+Vector((rr.normal(0, .38), rr.normal(0, .25), rr.normal(0, .22))))*cima+Vector((0, .35, -1))*(1-cima); flu = (flu-n*flu.dot(n)); flu.normalize(); d0 = (n*(.30+.62*cima)+flu*(.95-.30*cima)).normalized(); w_c = U*rr.uniform(.0058, .0098)*(.75+.35*cima); la = d0.cross(n); la = la.normalized() if la.length > .05 else flu.cross(n).normalized(); gi = Quaternion(d0, rr.normal(0, .5)); la = gi @ la; b0 = len(vs); p_ = c-n*.0025; d = d0.copy(); ns = 5; vr = rr.integers(4)
        for i in range(ns+1):
            t = i/ns; wq = w_c*(1-.35*t*t); vs += [p_-la*wq/2, p_+la*wq/2]; uv += [((vr+.03)/4, t*.985), ((vr+.97)/4, t*.985)]; nn = ((p_-cen).normalized()*.65+n*.35).normalized(); no += [nn, nn]; d = (d+flu*(.20+.22*cima)*(1 if i > 0 else .4)+Vector((0, 0, -.10*cima-.05))).normalized(); p_ = p_+d*comp/ns
        fs += [(b0+2*i, b0+2*i+1, b0+2*i+3, b0+2*i+2) for i in range(ns)]
    ti_ = bpy.data.images.load(os.path.join(AQUI, 'tufos.png')); q = px(menor(ti_, 1024)); l = q[..., 0]; yy = np.linspace(0, 1, q.shape[0])[:, None]; cr = rgb(C['raiz'])*.85; cm = rgb((C.get('cores') or [C['raiz']])[0]); cl = rgb(C.get('luzes', '#a98074')); pf_ = np.clip((yy-.12)/.55, 0, 1)[..., None]; cb = cr*(1-pf_)+cm*.92*pf_; fio = (np.sin(np.linspace(0, 330, q.shape[1]))*np.sin(np.linspace(0, 91, q.shape[1])) > .72)[None, :, None]*np.clip((yy-.45)/.4, 0, 1)[..., None]*C.get('p_luzes', 0)*4; cb = cb*(1-fio)+cl*fio; q[..., :3] = np.clip(cb*(.36+.70*l[..., None]), 0, 1)
    malha('tufos', vs, fs, uv, material('cabelo', nova('t_cabelo', q), .58, 'corte', None, True), {'head': lambda c: 1.0}, normais=no)
if F.get('argola'):                                                    # argola na orelha direita (a que aparece na foto)
    or_ = [v.co for v in corpo.data.vertices if v.co.x < -.058*U and abs(v.co.z-(OZ-.030*U)) < .010*U and OY+.05*U < v.co.y < OY+.13*U]
    if or_: lb_ = min(or_, key=lambda c: c.z); pts = [Vector((lb_.x-.0005, lb_.y-.001+math.cos(q)*.0052, lb_.z+.0035-.0052+math.sin(q)*.0058)) for q in [6.28318*i/20 for i in range(21)]]; a_, b_, c_ = tubo(pts, .0011, 6); mt = material('metal', None, .22); bs = next(x for x in mt.node_tree.nodes if x.type == 'BSDF_PRINCIPLED'); bs.inputs['Base Color'].default_value = (.75, .75, .78, 1); bs.inputs['Metallic'].default_value = 1; malha('argola', a_, b_, c_, mt, {'head': lambda c: 1.0}, 0)
# ---------- poses
if est == 'bone' and cab:                                               # cabelo que ficaria por cima do bone sai
    import bmesh
    for o in pecas:
        if cab in o.name.lower(): bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_center_median().z > OZ+(.012+.030*max(0, min(1, (OY+.10*U-f.calc_center_median().y)/(.08*U))))*U], context='FACES'); bm.to_mesh(o.data); bm.free()
import time; T0 = time.time()
def mods(v):                                                           # sem deformar as malhas enquanto calcula as poses (bem mais rapido)
    for o in pecas:
        o.hide_viewport = not v
        for md in o.modifiers: md.show_viewport = v
mods(False); PB = rig.pose.bones; upd = bpy.context.view_layer.update; rig.location = (0, 0, 0); rig.animation_data_clear()
for b in PB: b.rotation_mode = 'QUATERNION'; [b.constraints.remove(c) for c in list(b.constraints)]
def zera():
    for b in PB: b.matrix_basis = Matrix()
    upd()
def gira(b, q): b = PB[b]; M = b.matrix.copy(); p = M.translation.copy(); b.matrix = Matrix.Translation(p) @ q.to_matrix().to_4x4() @ M.to_3x3().to_4x4(); upd()
def aponta(b, d): gira(b, (PB[b].tail-PB[b].head).rotation_difference(Vector(d)))
def membro(a, b, alvo, polo):                                         # dois ossos ate o alvo, dobra para o lado do polo
    p = PB[a].head.copy(); fim = PB[b].tail.copy(); L1, L2 = (PB[b].head-p).length, (fim-PB[b].head).length; v = Vector(alvo)-p; d = min(v.length, (L1+L2)*.998); v.normalize(); x = (L1*L1-L2*L2+d*d)/(2*d); h = math.sqrt(max(0, L1*L1-x*x)); q = Vector(polo); q = (q-v*q.dot(v)).normalized(); j = p+v*x+q*h; aponta(a, j-p); aponta(b, (p+v*d)-PB[b].head)
def _palma(s):                                                        # normal da palma pela posicao dos dedos
    q = rig.data.bones; a_ = q['index_01_'+s].head_local-q['pinky_01_'+s].head_local; d = q['middle_01_'+s].head_local-q['hand_'+s].head_local; n = a_.cross(d).normalized(); return q['hand_'+s].matrix_local.to_3x3().inverted() @ (-n if s == 'l' else n)
PALMA = {s: _palma(s) for s in 'lr'}
def dedos(s, ang, pol=.5):
    for f in ('index', 'middle', 'ring', 'pinky', 'thumb'):
        for k in (1, 2, 3):
            n = f'{f}_0{k}_{s}'; pal = (PB['hand_'+s].matrix.to_3x3() @ PALMA[s]).normalized(); d = (PB[n].tail-PB[n].head).normalized(); eixo = d.cross(pal)
            if eixo.length > .05: gira(n, Quaternion(eixo.normalized(), ang*(pol if f == 'thumb' else 1)*(.75 if k == 1 else 1)))
def mao(s, d, palma):
    aponta('hand_'+s, d); n = PB['hand_'+s].matrix.to_3x3() @ PALMA[s]; e = Vector(d).normalized(); a1 = (n-e*n.dot(e)).normalized(); b1 = Vector(palma); b1 = (b1-e*b1.dot(e)).normalized(); gira('hand_'+s, Quaternion(e, math.atan2(e.dot(a1.cross(b1)), a1.dot(b1))))
VOL_C, VOL_N, VOL_X, VOL_Y = None, None, None, None
def acha_volante():
    global VOL_C, VOL_N, VOL_X, VOL_Y
    j = json.load(open(os.path.join(AQUI, 'volante.json'))); VOL_C, VOL_N = Vector(j['c']), Vector(j['n']); VOL_X = Vector((1, 0, 0)); VOL_Y = VOL_N.cross(VOL_X).normalized(); VOL_Y = VOL_Y if VOL_Y.z > 0 else -VOL_Y
acha_volante(); QUADRIL = Vector((0, -.575, .325)); RAIO = .181          # em metros do carro original
def base_sentada(resp=0, lean=0):
    zera(); p = PB['pelvis']
    def poe(): M = p.matrix.copy(); M.translation += QUADRIL-(PB['thigh_l'].head+PB['thigh_r'].head)/2; p.matrix = M; upd()
    poe(); gira('pelvis', Quaternion((1, 0, 0), -.34)); poe()
    gira('spine_01', Quaternion((1, 0, 0), .06)); gira('spine_02', Quaternion((1, 0, 0), .09+resp)); gira('spine_03', Quaternion((1, 0, 0), .07)); gira('spine_02', Quaternion((0, 1, 0), lean)); aponta('neck_01', (lean*.4, -.16, 1)); aponta('head', (0, -.05, 1))
    for s, x in (('l', 1), ('r', -1)): membro('thigh_'+s, 'calf_'+s, (.135, -1.335, .20) if s == 'l' else (-.085, -1.345, .205), (x*.28, 0, 1)); aponta('foot_'+s, (x*.12 if s == 'l' else -.02, -.86, .30 if s == 'l' else .22)); 
def dirige(v, resp=0):
    base_sentada(resp, -v*.05); gira('neck_01', Quaternion((0, 0, 1), v*.10)); gira('head', Quaternion((0, 0, 1), v*.20)); gira('head', Quaternion((0, 1, 0), -v*.06))
    for s, x in (('l', 1), ('r', -1)):
        a = (.10 if x > 0 else math.pi-.10)+SV*v*1.05; r = VOL_X*math.cos(a)+VOL_Y*math.sin(a); tg = VOL_N.cross(r).normalized(); borda = VOL_C+r*RAIO; esteira = -VOL_N*.86+Vector((-x*.10, 0, .30)); d_mao = (esteira-r*.18).normalized()   # punho atras do aro, palma virada para o meio
        punho = borda+r*.030+VOL_N*.052-d_mao*.030; gira('clavicle_'+s, Quaternion((0, 0, 1), x*.14)); membro('upperarm_'+s, 'lowerarm_'+s, punho, (x*.75, .25, -1)); mao(s, d_mao, -r); dedos(s, 1.12, .55)
SV = 1.0
def em_pe(t=0, festa=0):
    zera(); y = math.sin(t*2*math.pi); gira('spine_02', Quaternion((1, 0, 0), .015*y)); gira('head', Quaternion((0, 0, 1), .10*math.sin(t*2*math.pi+.6)*(1-festa)))
    for s, x in (('l', 1), ('r', -1)):
        if festa: h = abs(math.sin(t*2*math.pi)); o = PB['upperarm_'+s].head; membro('upperarm_'+s, 'lowerarm_'+s, o+Vector((x*(.20+.05*h), -.06, .44+.06*h)), (x*1, .2, -.1)); mao(s, (x*.1, -.05, 1), (-x, 0, 0)); dedos(s, 1.25, .7)
        else: aponta('upperarm_'+s, (x*.17, .02, -1)); aponta('lowerarm_'+s, (x*.10, -.16, -1)); mao(s, (x*.02, -.10, -1), (-x, -.1, 0)); dedos(s, .30, .3)
    if festa: gira('head', Quaternion((1, 0, 0), .16)); p = PB['pelvis']; M = p.matrix.copy(); M.translation.z += .05*abs(math.sin(t*2*math.pi)); p.matrix = M; upd()
def anima(nome, quadros, f, passo=6):
    ac = bpy.data.actions.new(nome); ac.use_fake_user = True; rig.animation_data_create(); rig.animation_data.action = ac
    for q in range(0, quadros+1, passo):
        f(q/quadros)
        for b in PB:
            b.keyframe_insert('rotation_quaternion', frame=q)
            if b.name in ('pelvis', 'Root'): b.keyframe_insert('location', frame=q)
anima('dirigir', 60, lambda t: dirige(0, .010*math.sin(t*6.283)), 10); anima('virar', 120, lambda t: dirige(t*2-1), 6)      # virar: 0 = tudo para um lado, meio = reto, fim = tudo para o outro
if '--leve' not in A: anima('parado', 60, em_pe, 10); anima('comemorar', 36, lambda t: em_pe(t, 1), 6)
mods(True); print('POSES s', round(time.time()-T0, 1)); tri = lambda: {o.name.split('.')[-1]: sum(len(p.vertices)-2 for p in o.data.polygons) for o in pecas}; print('TRI', sum(tri().values()), tri())
# ---------- fotos
if '--vistas' in A:
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; nt = w.node_tree; e = nt.nodes.new('ShaderNodeTexEnvironment'); e.image = bpy.data.images.load(os.path.join(AQUI, '..', 'assets', 'ceus', 'kloofendal_48d_partly_cloudy_puresky.hdr')); bg = next(n for n in nt.nodes if n.type == 'BACKGROUND'); nt.links.new(e.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = .8
    sl = bpy.data.lights.new('sol', 'AREA'); sl.energy = 22; sl.size = 1.2; so = bpy.data.objects.new('sol', sl); sc.collection.objects.link(so)
    sc.render.engine = 'BLENDER_EEVEE'; sc.eevee.taa_render_samples = 24; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; c = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', c); sc.collection.objects.link(co); sc.camera = co; pre = arg('--prefixo', ID+'_')
    def foto(n, p, a, l, tx, ty, luz):
        co.location = p; co.rotation_euler = (Vector(a)-Vector(p)).to_track_quat('-Z', 'Y').to_euler(); c.lens = l; so.location = luz; so.rotation_euler = (Vector(a)-Vector(luz)).to_track_quat('-Z', 'Y').to_euler(); sc.render.resolution_x, sc.render.resolution_y = tx, ty; sc.render.filepath = os.path.join(arg('--saida'), pre+n+'.png'); bpy.ops.render.render(write_still=True)
    for v in arg('--vistas').split(','):
        z = OZ+.0
        if v in ('rosto', 'corpo', 'retrato', 'perfil', 'frente'): rig.animation_data.action = bpy.data.actions.get('parado'); (em_pe(0) if not rig.animation_data.action else sc.frame_set(0))
        if v == 'rosto': foto(v, (.28, -.95, z+.04), (0, 0, z), 75, 520, 560, (1, -1.6, z+.8))
        if v == 'perfil': foto(v, (.95, -.35, z+.04), (0, 0, z), 75, 520, 560, (1.4, -1.2, z+.8))
        if v == 'frente': foto(v, (-.16, -1.0, z-.01), (0, 0, z-.02), 70, 520, 560, (-.4, -1.6, z+.3))
        if v == 'corpo': foto(v, (.7, -3.6, 1.2), (0, 0, topo*.5), 60, 420, 640, (1.5, -2.6, 2.6))
        if v[:3] == 'pub': rig.animation_data.action = bpy.data.actions['comemorar' if v != 'pub_c' else 'parado']; sc.frame_set({'pub_a': 9, 'pub_b': 3, 'pub_c': 10}[v]); sc.render.film_transparent = True; sc.render.image_settings.color_mode = 'RGBA'; foto(v, (0, -9, 1.35), (0, 0, 1.06), 148, 256, 512, (2.5, -5, 4.5)); sc.render.film_transparent = False
        if v == 'retrato': sc.render.film_transparent = True; sc.render.image_settings.color_mode = 'RGBA'; foto(v, (.34, -1.25, z+.03), (0, 0, z-.045), 78, 384, 384, (1, -1.6, z+.8)); sc.render.film_transparent = False
        if v.startswith('carro'):
            rig.animation_data.action = bpy.data.actions['virar']; sc.frame_set({'_e': 120, '_d': 0}.get(v[-2:], 60))
            if 'corpo_carro' not in bpy.data.objects: bpy.ops.import_scene.gltf(filepath=arg('--carro')); k = next(o for o in bpy.context.selected_objects if o.name.startswith('kart')); k.name = 'corpo_carro'; [setattr(m, 'surface_render_method', 'BLENDED') or [setattr(b.inputs[q], 'default_value', x) for b in m.node_tree.nodes if b.type == 'BSDF_PRINCIPLED' for q, x in (('Alpha', .10), ('Transmission Weight', 0))] for m in bpy.data.materials if m.name == 'vidro']; k.scale = (1/ESC,)*3; k.location.z = json.load(open(os.path.join(AQUI, 'volante.json')))['z0']; upd()
            c.clip_start = 2.9 if v == 'carro_lado' else .02; foto(v, *{'carro_lado': ((-3.2, -.75, .95), (0, -.75, .72), 58), 'carro_maos': ((-.75, -.35, 1.45), (0, -.86, .66), 50), 'carro_frente': ((.35, -3.1, 1.35), (0, -.6, .80), 75), 'carro': ((-.75, -1.9, 1.75), (0, -.65, .72), 50), 'carro_e': ((.9, .8, 1.9), (0, -.8, .75), 42), 'carro_tras': ((0, 4.6, 2.7), (0, -.4, .75), 50)}[v], 640, 560, (-1.5, -2.5, 3))
if '--exporta' in A:
    rig.name = 'pessoa'; t = 512 if '--leve' in A and ID != 'leo' else 1024
    for im in bpy.data.images:
        if im.size[0] > t: im.scale(t, max(1, im.size[1]*t//im.size[0])); im.pack()
    if '--leve' in A and ID != 'leo':
        for o in pecas:
            n = sum(len(p.vertices)-2 for p in o.data.polygons); mt = o.data.materials[0].name
            if n > 1500 and mt not in ('olho',): bpy.context.view_layer.objects.active = o; md = o.modifiers.new('d', 'DECIMATE'); md.ratio = {'pele': .34, 'cabelo': .5, 'roupa': .45}.get(mt.split('.')[0], .3); bpy.ops.object.modifier_move_to_index(modifier='d', index=0); bpy.ops.object.modifier_apply(modifier='d')
    bpy.ops.object.select_all(action='DESELECT')
    for o in pecas+[rig]: o.hide_set(False); o.select_set(True)
    f = os.path.join(arg('--exporta'), ID+('_corrida' if '--leve' in A else '')+'.glb'); bpy.ops.export_scene.gltf(filepath=f, use_selection=True, export_yup=True, export_image_format='WEBP', export_image_quality=86, export_animation_mode='ACTIONS', export_def_bones=False, export_skins=True, export_morph=False); print('ARQ', round(os.path.getsize(f)/1e6, 2), 'MB', sum(tri().values()))
