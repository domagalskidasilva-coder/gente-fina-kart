"""Transforma uma ficha (JSON) em personagem 3D com esqueleto e animacoes.
Uso: blender --background --python pessoa.py -- --ficha fichas/leo.json [--exporta pasta] [--saida pasta]
Para por alguem da vida real no jogo: com a autorizacao da pessoa, olhar a foto, preencher uma ficha e rodar este arquivo.
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import *
FX = A[A.index('--ficha')+1] if '--ficha' in A else 'fichas/leo.json'
F = json.load(open(FX if os.path.isabs(FX) else os.path.join(AQUI, FX), encoding='utf-8'))

# ---------- materiais (cores lidas da foto) ----------
R, OL, SO, CB, RP, TN = (F.get(k, {}) for k in ('rosto', 'olhos', 'sobrancelha', 'cabelo', 'roupa', 'tenis'))
LG = R.get('largura', .805); COR_PELE = F['pele']; COR_ROSA = F.get('corado', COR_PELE); BARBA = F.get('barba', {})
def tom(h, k):      # clareia (k>0) ou escurece (k<0) uma cor em hexa
    c = [int(h[i:i+2], 16) for i in (1, 3, 5)]; return '#%02x%02x%02x' % tuple(int(v+(255-v)*k if k > 0 else v*(1+k)) for v in c)
PELE = mat('pele', COR_PELE, .55, vcor=True)
MOL = mat('roupa', RP.get('cor', '#46474e'), .9); MOL2 = mat('roupa_2', RP.get('cor2', '#2c2d33'), .92)
CAM = mat('camiseta', RP.get('camiseta', '#ece6df'), .85); CALCA = mat('calca', RP.get('calca', '#27324a'), .85)
CAB = mat('cabelo', CB.get('raiz', '#260a0e'), .62, vcor=True); SOB = mat('sobrancelha', SO.get('cor', '#1f1210'), .7)
BRANCO = mat('olho', '#f3efe9', .25); IRIS = mat('iris', OL.get('iris', '#4a2b1a'), .2); PRETO = mat('pupila', '#0a0708', .15)
LUZ = mat('brilho_olho', '#ffffff', .1); METAL = mat('metal', '#c9ccd2', .25, 1)
TENIS = mat('tenis', TN.get('cor', '#eceae6'), .5); VERM = mat('tenis_detalhe', TN.get('detalhe', '#c3202f'), .45); SOLA = mat('sola', TN.get('sola', '#f7f5f2'), .6)

# ---------- cabeca (espaco proprio: raio ~1) ----------
HS, HC = .262, Vector((0, -.012, 1.255))
def H(p): return Vector(p)*HS + HC
def cabeca():
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=7, radius=1); o = bpy.context.object; o.name = 'cabeca'; me = o.data
    cor = me.color_attributes.new('Cor', 'BYTE_COLOR', 'POINT')
    base, rosa, labio, barba = lin(COR_PELE)[:3], lin(COR_ROSA)[:3], lin(F.get('labio', '#b9575a'))[:3], lin(BARBA.get('cor', '#8d6354'))[:3]
    LG, QX, MX, NZ, NL, BC, BO, CHEIA = R.get('largura', .805), R.get('queixo', .27), R.get('maxilar', .055), R.get('nariz', 1), R.get('nariz_larg', 1), R.get('bochecha', 0), R.get('labios', 1), BARBA.get('cheia', 0)
    for i, v in enumerate(me.vertices):
        n = v.co.normalized(); x, y, z = n; ax = abs(x)
        d = Vector((ax, y, z)); f = 1
        px, py, pz = x*LG, y*.94, z*1.08
        if z < 0:                                   # queixo e maxilar
            k = min(1, -z/.95); px *= 1-QX*k**1.9; py *= 1-.13*k**2
            if y > 0: py *= 1-.25*k
        front = max(0, -y)
        def e(c, s): return g(d, Vector(c).normalized(), s)
        desl = 0
        desl += .055*e((.62, -.72, -.12), .19)      # macas do rosto
        desl -= .035*e((.60, -.70, -.48), .17)      # bochecha marcada
        desl -= .105*e((.33, -.93, .09), .115)      # orbita
        desl += .055*e((.33, -.92, .33), .13)       # arcada
        desl += .075*e((0, -.72, -.80), .16)        # queixo
        desl += MX*e((.55, -.35, -.66), .17) + BC*e((.62, -.66, -.34), .24)       # angulo do maxilar
        # nariz: dorso reto, ponta e asas
        for zz, am, s in ((.22, .035, .07), (.12, .055, .065), (.02, .085, .068), (-.08, .125, .075), (-.145, .150, .080)):
            desl += am*.8*NZ*e((0, -1, zz), s)
        desl += .070*NL*e((.085*NL, -.99, -.185), .048)
        desl -= .05*e((.05, -.98, -.27), .035)
        # boca
        desl += .022*e((0, -.92, -.44), .16)
        lar = math.exp(-(ax/.215)**4)
        ang = math.atan2(z, max(1e-3, front))
        zb = -.432 + .010*math.cos(min(1, ax/.20)*math.pi) + R.get('sorriso', 0)*.085*min(1.2, ax/.20)**2
        dz = ang - zb
        ls = lar*math.exp(-((dz-.036)/.026)**2)*(1 if front > .5 else 0); li = lar*math.exp(-((dz+.044)/.034)**2)*(1 if front > .5 else 0)
        fenda = lar*math.exp(-(dz/.011)**2)*(1 if front > .5 else 0)
        desl += (.018*ls + .026*li)*BO - .030*fenda
        bar = 0
        if CHEIA and -.15 < y+1.2 < 1.35:           # barba cheia: volume e cor no maxilar, livre na boca
            m1 = 1/(1+math.exp((ang+.30+.34*max(0, .62-ax)/.62)/.035)) if front > .05 else 1/(1+math.exp((z+.10)/.05))
            m1 *= 1/(1+math.exp((y-.10)/.06)); livre = math.exp(-((dz+.004)/.085)**4)*math.exp(-(ax/.25)**4)*(1 if front > .5 else 0)
            m2 = math.exp(-((ang+.325)/.050)**2)*math.exp(-(ax/.30)**6)*(1 if front > .5 else 0)
            bar = min(1, max(m1, m2)*(1-livre)); desl += CHEIA*(.060+.012*math.sin(x*38)*math.sin(z*31))*bar
        P = Vector((px, py, pz)) + n*desl
        v.co = H(P)
        c = mix(base, rosa, min(.55, .38*e((.5, -.8, -.12), .17) + .45*e((0, -1, -.16), .08)))
        bg = math.exp(-((ang+.330)/.040)**2)*math.exp(-(ax/.25)**4)*(BARBA.get('bigode', 0) if front > .5 else 0)          # bigode ralo
        cv = BARBA.get('queixo', 0)*(e((0, -.72, -.74), .13) + .28*e((.42, -.55, -.72), .20))          # barba rala no queixo
        c = mix(c, barba, min(.62, bg+cv)); c = mix(c, barba, .95*bar)
        if CB.get('estilo') == 'careca' and z > .30: c = mix(c, lin(CB.get('raiz'))[:3], .10)
        c = mix(c, labio, min(.85, .9*max(ls, li)))
        c = mix(c, lin('#6b2a2c')[:3], min(.8, fenda))
        cor.data[i].color = c
    me.materials.append(PELE); me.shade_smooth()
    md = o.modifiers.new('d', 'DECIMATE'); md.ratio = 14000/len(me.polygons); aplica(o); return o
def pinta(o, hexa):
    a = o.data.color_attributes.new('Cor', 'BYTE_COLOR', 'POINT'); c = lin(hexa)
    for d in a.data: d.color = c
    return o
def olhos():
    r = []
    for s in (-1, 1):
        c = Vector((s*.285, -.715, .085)); R = .165
        r.append(esfera('olho', H(c), R*HS, BRANCO, 3))
        fr = Vector((s*.03, -1, -.02)).normalized()
        for nome, m, raio, av in (('iris', IRIS, .098, .134), ('pupila', PRETO, .054, .150)):   # calotas
            o = esfera(nome, (0, 0, 0), (1, .42, 1), m, 3)
            for v in o.data.vertices: v.co = H(c + fr*av + Vector((v.co.x*raio, v.co.y*raio, v.co.z*raio)))
            r.append(o)
        r.append(esfera('brilho', H(c + fr*.176 + Vector((.032, 0, .036))), .0165*HS, LUZ, 2))
        # palpebras: calotas de pele cobrindo o topo (olhar serio) e a base
        for corte, giro, esp in ((OL.get('abertura', .34), -14, 1.09), (-.70, 0, 1.045)):
            o = esfera('palpebra', (0, 0, 0), 1, PELE, 4); me = o.data
            bm = bmesh.new(); bm.from_mesh(me)
            lim = (lambda v: v.co.z < corte) if corte > 0 else (lambda v: v.co.z > corte)
            bmesh.ops.delete(bm, geom=[v for v in bm.verts if lim(v) or v.co.y > .45], context='VERTS'); bm.to_mesh(me); bm.free()
            M = Matrix.Rotation(math.radians(giro*0), 3, 'X') @ Matrix.Rotation(math.radians(s*(6 if corte > 0 else -3)), 3, 'Y')
            for v in me.vertices: v.co = H(c + (M @ v.co)*R*esp)
            md = o.modifiers.new('e', 'SOLIDIFY'); md.thickness = .012*HS; md.offset = 1; aplica(o)
            pinta(o, tom(COR_PELE, -.07) if corte > 0 else COR_PELE); r.append(o)
        # linha dos cilios
        ps = [H(c + Vector((s*k*.150, -math.sqrt(max(0, .186**2-(k*.150)**2))*.93, .062 - .055*k*k + .010*k))) for k in (-1, -.5, 0, .5, 1)]
        r.append(tubo('cilio', ps, [.004*HS*2, .013*HS, .016*HS, .015*HS, .006*HS], PRETO, 6, 4))
        # sobrancelha grossa, reta, levemente caida pra dentro
        an = SO.get('animo', 0); ps = [H((s*x, y, z)) for x, y, z in ((.085+.03*an, -.925, .285+.095*an), (.20, -.915, .335+.075*an), (.36, -.845, .365+.040*an), (.52, -.70, .325-.01*an))]
        r.append(tubo('sobrancelha', ps, [v*HS*SO.get('grossa', 1) for v in (.036, .062, .052, .012)], SOB, 10, 6, .55, (0, -1, .2)))
    return r
def orelhas():
    r = []
    for s in (-1, 1):
        o = esfera('orelha', (0, 0, 0), 1, PELE, 4)
        for v in o.data.vertices:
            x, y, z = v.co; y2 = y*.115*(1.15 if z > 0 else .85); z2 = z*.21; conc = -.05*math.exp(-((y*1.4)**2+(z-.1)**2)/.25) if x*s > 0 else 0
            v.co = H((s*(.835 + abs(x)*.045*(1 if x*s > 0 else -1) + conc + .10*max(0, y)), .02 + y2, .02 + z2))
        pinta(o, tom(COR_PELE, -.06)); r.append(o)
        if not F.get('argola'): continue
        cen = Vector((s*.895, -.03, -.235)); ps = [H(cen + Vector((s*.012*math.sin(a), .058*math.cos(a), .070*math.sin(a)))) for a in [2*math.pi*k/10 for k in range(11)]]
        r.append(tubo('argola', ps, [.016*HS]*2, METAL, 8, 3))
    return r
def meio_tom(a, b, k):                                     # mistura de dois hexas
    f = lambda h: [int(h.lstrip('#')[i:i+2], 16) for i in (0, 2, 4)]; return '#' + ''.join('%02x' % round(x+(y-x)*k) for x, y in zip(f(a), f(b)))
def cabelo():
    tufos = []; est = CB.get('estilo', 'espetado')
    if est == 'careca': return tufos
    CR, CS = CB['raiz'], CB['cores']
    def tufo(raiz, meio, ponta, r, cor1, cor2, i):
        o = tubo('tufo', [H(raiz), H(meio), H(ponta)], [r*.8*HS, r*1.05*HS, r*.70*HS, .003*HS], CAB, 7, 4, .50, (0, -1, .5))
        a = o.data.color_attributes.new('Cor', 'BYTE_COLOR', 'POINT'); n = len(o.data.vertices)
        for k, d in enumerate(a.data): d.color = mix(lin(cor1)[:3], lin(cor2)[:3], (k/n)**1.15)
        tufos.append(o)
    def fio(pts, rs, achata=.45, seg=8, n=4, cor=None):
        o = tubo('fio', [H(p) for p in pts], [v*HS for v in rs], CAB, seg, n, achata, (0, -1, .5)); c2 = cor or random.choice(CS)
        a = o.data.color_attributes.new('Cor', 'BYTE_COLOR', 'POINT'); m = len(o.data.vertices)
        for k, d in enumerate(a.data): d.color = mix(lin(CR)[:3], lin(c2)[:3], min(1, .25+k/m))
        tufos.append(o)
    def casca(linha, fator=1.0, cor=None, mt=None):
        o = esfera('base_cabelo', (0, 0, 0), 1, mt or CAB, 5); bm = bmesh.new(); bm.from_mesh(o.data)
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < linha(v.co)], context='VERTS'); bm.to_mesh(o.data); bm.free()
        for v in o.data.vertices: x, y, z = v.co; v.co = H((x*(LG+.055)*fator, y*.985*fator, z*1.125*fator))
        md = o.modifiers.new('e', 'SOLIDIFY'); md.thickness = .03*HS; md.offset = 1; aplica(o)
        if not mt: pinta(o, cor or CR)
        tufos.append(o); return o
    nuca = lambda v: .52 if v.y < -.42 else (.05 if v.y < -.02 else -.50 + .25*max(0, .35-v.y))      # testa, lado, nuca
    if est == 'cacheado':
        casca(nuca); V = CB.get('volume', 1); bolas = []
        for k in range(150):
            z = 1 - (k+.5)/150*1.45; a = k*2.39996; q = math.sqrt(max(0, 1-z*z)); x, y = q*math.cos(a), q*math.sin(a)
            if z < nuca(Vector((x, y, z))) - .02: continue
            rr = random.uniform(.15, .21)*V; k2 = 1.02+.13*V+random.uniform(-.03, .05)
            bolas.append(esfera('cacho', H((x*(LG+.05)*k2, y*.97*k2, z*1.10*k2)), rr*HS, CAB, 2))
        o = funde(junta('cachos', bolas), .0085, 3, 9000); a = o.data.color_attributes.new('Cor', 'BYTE_COLOR', 'POINT')
        for v, d in zip(o.data.vertices, a.data):
            p = (v.co-HC)/HS; w = max(0, min(1, (p.length-1.10)/.26/V)); d.color = mix(lin(CR)[:3], lin(CS[int(abs(p.x*3+p.z*2)) % len(CS)])[:3], w)
        tufos.append(o); return tufos
    def sup(az, el, off=0):                                # ponto sobre a cabeca: az 0 = frente, 90 = lado
        a, b = math.radians(az), math.radians(el); k = 1+off
        return (math.sin(a)*math.cos(b)*(LG+.075)*k, -math.cos(a)*math.cos(b)*1.0*k, math.sin(b)*1.14*k)
    if est == 'curto':                                     # corte curto: topo em mechas, lados baixos ou raspados
        rasp = CB.get('lados') == 'raspado'; al = max(.2, min(1.6, CB.get('volume', 1))); dr = CB.get('direcao', 'lado')
        casca(lambda v: .60 - .30*max(0, abs(v.x)-.45) if v.y < -.42 else (.10 if v.y < -.02 else -.46 + .25*max(0, .35-v.y)), 1.0 if not rasp else .985, meio_tom(COR_PELE, CR, .62) if rasp else None)
        dx, dy = {'lado': (.34, -.12), 'frente': (.03, -.36), 'tras': (.02, .40)}[dr]
        def topo(x, y, off):
            q = max(.02, 1-(x/(LG+.075))**2-(y/1.0)**2); n = Vector((x/(LG+.075), y, math.sqrt(q)*1.14)); n.normalize(); return Vector((x, y, 1.14*math.sqrt(q))) + n*off
        for j in range(9):
            y = (.62-j*.165) if dr != 'tras' else (-.70+j*.165)
            for i in range(11):
                x = ((i/10*2-1)*.60 + random.uniform(-.03, .03))*(1 if abs(y) < .55 else .80); h = al*(.105 if y < -.35 else .075); ln = random.uniform(.85, 1.15)
                if (x/(LG+.075))**2 + y*y > .80: continue
                f = lambda k: (max(-.80, min(.80, x+dx*k*ln)), max(-.74 if dr == 'frente' else -.86, min(.90, y+dy*k*ln)))
                fio([topo(x, y, -.02), topo(*f(.45), h*.9), topo(*f(1), h*1.05), topo(*f(1.45), h*.35)], [.055, .095, .080, .012], .52, 7, 3)
        if not rasp:
            for k in range(30):
                az = 62 + 236*k/29; b = -2 if 80 < az < 100 or 260 < az < 280 else (12 if az < 80 or az > 280 else -26)
                fio([sup(az, 48, .0), sup(az, 30, .045), sup(az, max(b+8, 8 if b > -10 else -12), .04), sup(az, b, .0)], [.06, .095, .080, .012], .42, 7, 3)
        return tufos
    if est in ('coque', 'longo'):
        casca(nuca, 1.0, meio_tom(CR, CS[0], .75) if CB.get('franja') is False else None)
        if est == 'coque':
            for k in range(44):
                az = k/44*360; lado = min(az, 360-az); el0 = 33 if lado < 40 else (6 if lado < 95 else -24)
                p = [Vector(sup(az, el0, .0)), Vector(sup(az, el0+(80-el0)*.45, .045)), Vector(sup(az+(8 if az < 180 else -8), 76, .03)).lerp(Vector((0, .30, 1.12)), .4), Vector((0, .36, 1.14))]
                fio(p, [.045, .085, .075, .04], .5)
            b = esfera('coque', H((0, .38, 1.27)), (.31*HS, .29*HS, .25*HS), CAB, 4); pinta(b, CS[0]); tufos.append(b)
            for k in range(9):
                a = 2*math.pi*k/9; fio([(.29*math.cos(a), .38+.27*math.sin(a), 1.13), (.27*math.cos(a+.7), .38+.25*math.sin(a+.7), 1.38), (.06*math.cos(a+1.5), .38+.05*math.sin(a+1.5), 1.52)], [.05, .085, .03])
        else:
            C = CB.get('comprimento', 1.0); n = 25
            for k in range(n):                             # de um lado ao outro, passando pelas costas
                az = 64 + (360-128)*k/(n-1); q = 1-abs(k/(n-1)*2-1); zf = -1.00*C-.16*q
                b = Vector(sup(az, 0, .10)); c = Vector((b.x*.97, b.y*.97, zf*.62)); d = Vector((b.x*.86, b.y*.88, zf + random.uniform(-.04, .04)))
                fio([sup(az*.5+90 if az < 180 else az*.5+90, 84, .02), sup(az, 42, .05), b, c, d], [.06, .13, .150, .14, .035], .40, 8, 4)
            if CB.get('franja') is False:                  # sem franja: repartido no meio, caindo dos lados
                for s in (-1, 1):
                    for k in range(9):
                        q = k/8; fio([(s*.02, -.66+q*.70, .84+.30*min(1, q*2.2)), sup(s*(30+q*42), 52, .07), sup(s*(58+q*18), 16, .11), Vector(sup(s*(62+q*16), 0, .12))+Vector((0, 0, -.40*C)), Vector(sup(s*(64+q*14), 0, .02))+Vector((0, 0, -.88*C))], [.05, .10, .115, .11, .03], .40, 8, 4)
            else:
              for k in range(15):                          # franja
                u = k/14*2-1; fio([(u*.18, -.30, 1.13), (u*.46, -.72, .92), (u*.63, -.90+.22*u*u, .60), (u*.68, -.93+.32*u*u, .40-.10*u*u)], [.05, .095, .085, .02], .42)
        return tufos
    if est == 'bone':
        casca(nuca)
        BN = mat('bone', CB.get('bone', '#1f3f9c'), .8); BN2 = mat('bone_aba', CB.get('bone_aba', CB.get('bone', '#1f3f9c')), .8)
        casca(lambda v: .40 if v.y < 0 else .40-.10*v.y, 1.085, None, BN)
        tufos.append(tubo('aro_bone', [H((math.sin(a)*(LG+.055)*1.02, -math.cos(a)*.985*1.02, .44-.03*math.cos(a+math.pi))) for a in [2*math.pi*k/24 for k in range(25)]], [.045*HS]*2, BN2, 8, 2))
        vs, fs = [], []; n, m = 18, 7                      # aba curva
        for j in range(m+1):
            for i in range(n+1):
                a = (i/n*2-1)*1.05; q = j/m; vs.append(H((math.sin(a)*(LG+.09)*(1-.06*q), -math.cos(a)*1.02 - q*.62*math.cos(a*.95)**.6, .475 - .13*q - .16*(math.sin(a)**2)*q)))
        for j in range(m):
            for i in range(n): k = j*(n+1)+i; fs.append((k, k+n+1, k+n+2, k+1))
        o = malha('aba', vs, fs, BN2); md = o.modifiers.new('e', 'SOLIDIFY'); md.thickness = .05*HS; aplica(o); tufos.append(o)
        tufos.append(esfera('botao', H((0, 0, 1.235)), .05*HS, BN2, 2)); return tufos
    # calota base
    o = esfera('base_cabelo', (0, 0, 0), 1, CAB, 5)
    bm = bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < .50 - (.62 if v.co.y > -.35 else .0) - .25*max(0, abs(v.co.x)-.55)], context='VERTS'); bm.to_mesh(o.data); bm.free()
    for v in o.data.vertices: x, y, z = v.co; v.co = H((x*.850, y*.970, z*1.125))
    pinta(o, CB['raiz']); tufos.append(o)
    # cabelo curto e baguncado: mechas finas, pra cima e pra frente
    fila = 0
    for z0, y0, larg, nn, sobe, frente in ((.665, -.735, .60, 15, .20, .13), (.77, -.655, .64, 15, .22, .16), (.89, -.52, .64, 15, .25, .18), (.99, -.36, .60, 13, .26, .17), (1.06, -.16, .54, 11, .24, .14)):
        fila += 1
        for k in range(nn):
            j = lambda a: random.uniform(-a, a)
            u = (k/(nn-1))*2-1 + j(.05); x0 = u*larg; yy = y0 + .30*u*u; zz = z0 - .24*u*u
            lado = u*.13 + j(.11); c = random.uniform(.80, 1.25)
            meio = (x0 + lado*.35, yy - frente*.55*c + j(.02), zz + sobe*.75*c)
            ponta = (x0 + lado*1.25, yy - frente*1.35*c + j(.05), zz + sobe*(.98 if fila > 1 else .80)*c + j(.05))
            cor = CB.get('luzes', '#a98074') if random.random() < CB.get('p_luzes', 0) else random.choice(CB['cores'])
            tufo((x0, yy + .03, zz - .03), meio, ponta, random.uniform(.080, .112), CB['raiz'], cor, k)
    # costeletas
    for s in (-1, 1): tufo((s*.80, -.16, .34), (s*.835, -.24, .14), (s*.80, -.27, -.06), .07, CB['raiz'], CB['cores'][0], 0)
    return tufos
def capuz():
    NU, NV = 56, 20; vs, fs = [], []
    def P(a, t):
        cx, cz = math.sin(a), math.cos(a); q = t*math.pi*.5
        y = -.34 + .06*max(0, cz) - .20*max(0, -cz)**1.5 + 1.40*math.sin(q)
        inc = 1 + .13*math.sin(min(1, t*2.0)*math.pi*.5); r = math.cos(q)**.70
        x = cx*1.02*inc*r; z = cz*(1.23 if cz > 0 else 1.30)*(1 + .3*(inc-1))*r
        z += .09*math.exp(-((t-.42)/.25)**2)*max(0, cz)                              # bico do capuz
        z -= .10*t*t
        x *= 1 - .05*math.exp(-((t-.55)/.2)**2)*max(0, cz)
        k = .016*math.sin(a*7+t*6)*math.sin(t*math.pi) - .022*math.exp(-(cx/.05)**2)*(cz > 0)*math.sin(min(1, t*3)*math.pi*.5)   # dobras e costura
        return H((x*(1+k), y, z*(1+k)))
    for j in range(NV):
        for i in range(NU): vs.append(P(2*math.pi*i/NU, (j/NV)**.85))
    vs.append(sum((P(2*math.pi*i/NU, .999) for i in range(NU)), Vector())/NU); topo = len(vs)-1
    for j in range(NV-1):
        for i in range(NU): i2 = (i+1) % NU; fs.append((j*NU+i, (j+1)*NU+i, (j+1)*NU+i2, j*NU+i2))
    for i in range(NU): fs.append(((NV-1)*NU+i, topo, (NV-1)*NU+(i+1) % NU))
    o = malha('capuz', vs, fs, MOL)
    md = o.modifiers.new('l', 'SMOOTH'); md.iterations = 3; md.factor = .5
    vg = o.vertex_groups.new(name='tras'); vg.add([i for i in range(len(vs)) if i >= NU*(NV-5)], 1, 'ADD'); md.vertex_group = 'tras'; md.iterations = 14
    md = o.modifiers.new('e', 'SOLIDIFY'); md.thickness = .075*HS; md.offset = -1
    md = o.modifiers.new('s', 'SUBSURF'); md.levels = 1
    aplica(o); o.vertex_groups.clear()
    borda = [Vector(vs[i]) for i in range(0, NU, 2)]; borda.append(borda[0])
    b = tubo('borda_capuz', borda, [.060*HS]*2, MOL, 10, 2, 1, (0, 1, 0)); r = [o, b]
    if RP.get('listra'):                                # listra de corrida no capuz, vista por tras
        ls, lf = [], []; m, q = 22, 4
        for j in range(m+1):
            for i in range(q+1):
                p = P((i/q*2-1)*.155, .05 + .80*j/m); _, lo, no, _ = o.closest_point_on_mesh(HC + (p-HC)*1.25); ls.append(lo + no*.014*HS)
        for j in range(m):
            for i in range(q): k = j*(q+1)+i; lf.append((k, k+1, k+q+2, k+q+1))
        r.append(malha('listra', ls, lf, mat('listra', RP['listra'], .8)))
    return r

def oculos():
    q = F.get('oculos')
    if not q: return []
    m = mat('armacao', q.get('cor', '#1b1b1f'), .3); rs = []
    for s in (-1, 1):
        c = Vector((s*.300, -.945, .075)); w, h = q.get('l', .215), q.get('a', .185)
        rs.append(tubo('aro', [H(c + Vector((math.cos(a)*w, abs(math.cos(a))*0 + (.10 if math.cos(a)*s > 0 else 0)*abs(math.cos(a)), math.sin(a)*h))) for a in [2*math.pi*k/20 for k in range(21)]], [.024*HS]*2, m, 8, 2, 1, (0, -1, 0)))
        rs.append(tubo('haste', [H((s*.515, -.85, .11)), H((s*(LG+.02), -.50, .12)), H((s*(LG+.045), .0, .10))], [.022*HS]*2, m, 6, 3))
    rs.append(tubo('ponte', [H((-.09, -1.0, .11)), H((0, -1.06, .13)), H((.09, -1.0, .11))], [.022*HS]*2, m, 6, 3)); return rs
def gola_caida():       # capuz caido nas costas
    ps = [Vector((.118*math.sin(a), .012-.098*math.cos(a), .985 - .035*math.cos(a))) for a in [2*math.pi*k/18 for k in range(19)]]
    o1 = tubo('gola_capuz', ps, [.036, .036, .050, .058, .050, .036, .036], MOL, 12, 2)
    o2 = esfera('gola_saco', (0, .125, .925), (.120, .060, .085), MOL, 4); return [funde(junta('gola_capuz', [o1, o2]), .008, 6, 2600)]

# ---------- corpo ----------
def anel(z, rx, ry, y=0, n=36, e=2.4):
    r = []
    for k in range(n):
        a = 2*math.pi*k/n; c, s = math.cos(a), math.sin(a)
        r.append(Vector((math.copysign(abs(c)**(2/e), c)*rx, math.copysign(abs(s)**(2/e), s)*ry+y, z)))
    return r
def loft(nome, aneis, m):
    n = len(aneis[0]); vs = [p for a in aneis for p in a]; fs = []
    for j in range(len(aneis)-1):
        for k in range(n): k2 = (k+1) % n; fs.append((j*n+k, j*n+k2, (j+1)*n+k2, (j+1)*n+k))
    fs.append(tuple(reversed(range(n)))); fs.append(tuple((len(aneis)-1)*n+k for k in range(n)))
    return malha(nome, vs, fs, m)
OMB, COT, PUN = Vector((.150, .005, .885)), Vector((.300, .012, .715)), Vector((.402, -.030, .560))
QUA, JOE, TOR = Vector((.083, 0, .500)), Vector((.103, -.012, .290)), Vector((.108, .012, .085))
def E(v, s): return Vector((v.x*s, v.y, v.z))
def corpo():
    r = []
    tipo = RP.get('tipo', 'capuz'); curta = tipo == 'camiseta'; bar = F.get('barriga', 0)
    t = loft('tronco', [anel(z, a*(1+.35*bar*math.exp(-((z-.62)/.13)**2)), b*(1+.9*bar*math.exp(-((z-.62)/.13)**2)), y-.05*bar*math.exp(-((z-.62)/.13)**2)) for z, a, b, y in ((.485, .150, .118, 0), (.53, .172, .134, 0), (.62, .176, .137, -.004), (.72, .172, .132, -.004), (.82, .172, .124, 0), (.90, .150, .108, .004), (.96, .098, .088, .008), (1.0, .070, .070, .008))], MOL)
    ps = [t]
    for s in (-1, 1):
        if curta:
            fim = OMB.lerp(COT, .80); ps.append(tubo('manga', [E(Vector((.09, .005, .90)), s), E(OMB, s), E(fim, s)], [.080, .082, .080], MOL, 16, 6))
            r.append(pinta(tubo('braco', [E(OMB.lerp(COT, .45), s), E(COT, s), E(COT.lerp(PUN, .5), s), E(PUN+(PUN-COT).normalized()*.04, s)], [.050, .048, .046, .034], PELE, 14, 6), tom(COR_PELE, -.03)))
        else: ps.append(tubo('manga', [E(Vector((.09, .005, .90)), s), E(OMB, s), E(COT, s), E(PUN, s)], [.082, .085, .070, .066, .060], MOL, 16, 7))
    r.append(funde(junta('moletom', ps), .0085, 10, 13000))
    if not curta: r.append(loft('barra', [anel(z, a*(1+.10*bar), b*(1+.25*bar), -.02*bar) for z, a, b in ((.462, .146, .115), (.468, .156, .124), (.505, .158, .126), (.512, .150, .119))], MOL2))
    if curta:                                                    # faixa no peito
        fx = mat('estampa', RP.get('cor2', '#ffffff'), .85)
        r.append(loft('faixa_peito', [anel(z, a*(1+.35*bar*math.exp(-((z-.62)/.13)**2)), b*(1+.9*bar*math.exp(-((z-.62)/.13)**2)), -.004-.05*bar*math.exp(-((z-.62)/.13)**2)) for z, a, b in ((.728, .160, .120), (.730, .1800, .1390), (.785, .1790, .1345), (.787, .160, .118))], fx))
    bolso = []                                                   # bolso canguru
    n, k = 16, 10
    for j in range(k+1):
        z = .525 + .125*j/k; w = .112 - .040*max(0, (j/k-.25)/.75)**1.2
        for i in range(n+1):
            x = (i/n*2-1)*w; bolso.append(Vector((x, -.141*(max(0, 1-(abs(x)/.176)**2.4))**(1/2.4) - .010, z)))
    b = malha('bolso', bolso, [(j*(n+1)+i, j*(n+1)+i+1, (j+1)*(n+1)+i+1, (j+1)*(n+1)+i) for j in range(k) for i in range(n)], MOL)
    md = b.modifiers.new('e', 'SOLIDIFY'); md.thickness = .014; md.offset = -1; md = b.modifiers.new('b', 'BEVEL'); md.width = .005; md.segments = 3; aplica(b)
    if tipo in ('capuz', 'capuz_baixo'): r.append(b)
    else: bpy.data.objects.remove(b)
    if tipo == 'capuz_baixo': r += gola_caida()
    if tipo == 'jaqueta':
        r.append(tubo('ziper', [(0, -.120, .50), (0, -.139-.12*bar, .62), (0, -.139, .74), (0, -.128, .86), (0, -.104, .955)], [.010]*2, METAL, 8, 5, .5))
        r.append(tubo('gola_jaqueta', [Vector((.088*math.sin(a), .004-.082*math.cos(a), .985-.018*math.cos(a))) for a in [.45+(2*math.pi-.9)*k/16 for k in range(17)]], [.022, .030, .030, .022], MOL2, 10, 2))
    r.append(tubo('gola', [Vector((.066*math.sin(a), -.030-.060*math.cos(a), 1.006-.030*math.cos(a))) for a in [2*math.pi*q/14 for q in range(15)]], [.017]*2, CAM, 10, 2, 1, (0, 0, 1)))
    r.append(pinta(tubo('pescoco', [(0, .008, .93), (0, .002, 1.02), (0, -.004, 1.12)], [.066, .060, .064], PELE, 18, 4), tom(COR_PELE, -.09)))
    for s in (-1, 1):                                            # cordoes
        if tipo in ('capuz', 'capuz_baixo'): r.append(tubo('cordao', [(s*.045, -.108, .985), (s*.052, -.138, .930), (s*.055, -.150, .860), (s*.058, -.153, .800)], [.0075]*2, MOL2, 8, 5))
        if tipo in ('capuz', 'capuz_baixo'): r.append(tubo('ponteira', [(s*.058, -.153, .802), (s*.0585, -.153, .778)], [.009]*2, METAL, 8, 2))
        d = (PUN-COT).normalized()
        if not curta: r.append(tubo('punho', [E(PUN-d*.012, s), E(PUN+d*.012, s), E(PUN+d*.034, s)], [.050, .056, .048], MOL2, 18, 4))
        mao = [esfera('palma', E(PUN+d*.070, s), (.036, .043, .046), PELE, 3)]
        for k, (dy, comp) in enumerate(((-.030, .058), (-.010, .066), (.011, .062), (.030, .050))):
            b0 = PUN + d*.092 + Vector((.006, dy, 0)); m1 = b0 + d*comp*.55 + Vector((.004, 0, 0)); p1 = b0 + d*comp + Vector((-.012, 0, -.004))
            mao.append(tubo('dedo', [E(b0, s), E(m1, s), E(p1, s)], [.0145, .0145, .012, .007], PELE, 10, 4))
        b0 = PUN + d*.058 + Vector((-.012, -.030, 0)); mao.append(tubo('polegar', [E(b0, s), E(b0+d*.030+Vector((-.012, -.018, 0)), s), E(b0+d*.056+Vector((-.012, -.020, 0)), s)], [.017, .016, .013, .007], PELE, 10, 4))
        r.append(pinta(funde(junta('mao', mao), .0042, 5, 2600), tom(COR_PELE, -.03)))
    pe = [loft('quadril', [anel(z, a, b) for z, a, b in ((.435, .120, .098), (.48, .146, .114), (.53, .146, .112))], CALCA)]
    for s in (-1, 1): pe.append(tubo('perna', [E(QUA, s), E((QUA+JOE)/2, s), E(JOE, s), E((JOE+TOR)/2, s), E(TOR, s)], [.086, .084, .074, .070, .062], CALCA, 18, 5))
    r.append(funde(junta('calca', pe), .009, 8, 6000))
    for s in (-1, 1):
        cx = s*.110
        up = [esfera('bico', (cx, -.085, .050), (.056, .078, .042), TENIS, 4), esfera('calcanhar', (cx, .030, .062), (.050, .056, .052), TENIS, 4), esfera('peito', (cx, -.028, .078), (.046, .066, .044), TENIS, 4)]
        r.append(funde(junta('tenis', up), .006, 6, 3000))
        an = []
        for z, k in ((.0, .95), (.006, 1.0), (.026, 1.0), (.032, .95)):
            an.append([Vector((cx + .062*k*math.cos(a)*(1-.10*math.sin(a)), -.035 + .135*k*math.sin(a), z)) for a in [2*math.pi*q/32 for q in range(32)]])
        r.append(loft('sola', an, SOLA))
        r.append(tubo('cano', [(cx, .018, .098), (cx, .016, .122)], [.054, .056], VERM, 18, 2))
        for lado in (-1, 1): r.append(tubo('faixa', [(cx+lado*.052, -.060, .040), (cx+lado*.054, -.020, .066), (cx+lado*.047, .030, .092)], [.006, .010, .007], VERM, 8, 5, .6))
        for q in range(3): r.append(tubo('cadarco', [(cx-.026, -.078+q*.022, .090+q*.011), (cx, -.082+q*.022, .099+q*.011), (cx+.026, -.078+q*.022, .090+q*.011)], [.0045]*2, SOLA, 6, 4))
    return r


CAB_OBJ = [cabeca()] + olhos() + orelhas() + cabelo() + oculos() + (capuz() if RP.get('tipo', 'capuz') == 'capuz' else [])
CORPO_OBJ = corpo()
if '--leve' in A:                                # versao de corrida: menos triangulos, olhos intactos
    for o in CAB_OBJ + CORPO_OBJ:
        n = o.name.split('.')[0]; tri = sum(len(p.vertices)-2 for p in o.data.polygons)
        k = {'cabeca': .42, 'moletom': .30, 'calca': .32, 'mao': .32, 'tenis': .34, 'cachos': .40, 'capuz': .55, 'gola_capuz': .4}.get(n, .5 if tri > 260 else 1)
        if n in ('iris', 'pupila', 'brilho', 'olho', 'palpebra'): k = 1 if tri < 300 else .6
        if k < 1: md = o.modifiers.new('d', 'DECIMATE'); md.ratio = k; aplica(o)

# ---------- esqueleto ----------
arm = bpy.data.armatures.new('esqueleto'); ARM = bpy.data.objects.new('boneco', arm); sc.collection.objects.link(ARM)
bpy.context.view_layer.objects.active = ARM; bpy.ops.object.mode_set(mode='EDIT')
OSSOS = {'raiz': ((0, 0, 0), (0, 0, .15), None), 'quadril': ((0, 0, .50), (0, 0, .60), 'raiz'), 'coluna': ((0, 0, .60), (0, 0, .76), 'quadril'),
         'peito': ((0, 0, .76), (0, .004, .98), 'coluna'), 'cabeca': ((0, .004, 1.0), (0, 0, 1.55), 'peito')}
for l, s in (('E', 1), ('D', -1)):
    d = (PUN-COT).normalized()
    OSSOS.update({'braco.'+l: (E(OMB, s), E(COT, s), 'peito'), 'antebraco.'+l: (E(COT, s), E(PUN, s), 'braco.'+l), 'mao.'+l: (E(PUN, s), E(PUN+d*.13, s), 'antebraco.'+l),
                  'coxa.'+l: (E(QUA, s), E(JOE, s), 'quadril'), 'canela.'+l: (E(JOE, s), E(TOR, s), 'coxa.'+l), 'pe.'+l: (E(TOR, s), (s*.110, -.13, .03), 'canela.'+l)})
for n, (a, b, pai) in OSSOS.items():
    e = arm.edit_bones.new(n); e.head = a; e.tail = b
    if pai: e.parent = arm.edit_bones[pai]
bpy.ops.object.mode_set(mode='OBJECT')
def dist(p, a, b):
    a, b = Vector(a), Vector(b); ab = b-a; k = max(0, min(1, (p-a).dot(ab)/ab.length_squared)); return (p-(a+ab*k)).length
def pesa(o, ossos, pot=5):
    grupos = {n: o.vertex_groups.new(name=n) for n in ossos}
    for v in o.data.vertices:
        if len(ossos) == 1: grupos[ossos[0]].add([v.index], 1, 'REPLACE'); continue
        w = sorted(((1/(dist(v.co, *OSSOS[n][:2])+.004)**pot, n) for n in ossos), reverse=True)[:4]; tot = sum(x for x, _ in w)
        for x, n in w:
            if x/tot > .01: grupos[n].add([v.index], x/tot, 'REPLACE')
def lado(o): return 'E' if sum(v.co.x for v in o.data.vertices) > 0 else 'D'
for o in CAB_OBJ: pesa(o, ['cabeca'])
for o in CORPO_OBJ:
    n = o.name.split('.')[0]; l = lado(o)
    if n in ('moletom', 'faixa_peito'): pesa(o, ['quadril', 'coluna', 'peito', 'braco.E', 'braco.D', 'antebraco.E', 'antebraco.D'], 4)
    elif n in ('barra', 'bolso'): pesa(o, ['quadril', 'coluna'], 3)
    elif n == 'braco': pesa(o, ['braco.'+l, 'antebraco.'+l], 5)
    elif n == 'ziper': pesa(o, ['quadril', 'coluna', 'peito'], 4)
    elif n in ('gola', 'cordao', 'ponteira', 'gola_capuz', 'gola_jaqueta'): pesa(o, ['peito'])
    elif n == 'pescoco': pesa(o, ['peito', 'cabeca'], 3)
    elif n == 'punho': pesa(o, ['antebraco.'+l])
    elif n == 'mao': pesa(o, ['mao.'+l])
    elif n == 'calca': pesa(o, ['quadril', 'coxa.E', 'coxa.D', 'canela.E', 'canela.D'], 5)
    elif n == 'cano': pesa(o, ['canela.'+l])
    else: pesa(o, ['pe.'+l])
CORPO = junta('boneco_malha', CAB_OBJ + CORPO_OBJ); CORPO.parent = ARM
md = CORPO.modifiers.new('esq', 'ARMATURE'); md.object = ARM

# ---------- animacoes ----------
sc.render.fps = 30
for pb in ARM.pose.bones: pb.rotation_mode = 'QUATERNION'
def gira(pb, x=0, y=0, z=0):      # graus nos eixos do mundo, a partir da pose de descanso
    M = pb.bone.matrix_local.to_3x3(); R = Matrix.Rotation(math.radians(z), 3, 'Z') @ Matrix.Rotation(math.radians(y), 3, 'Y') @ Matrix.Rotation(math.radians(x), 3, 'X')
    pb.rotation_quaternion = (M.inverted() @ R @ M).to_quaternion()
def anima(nome, dur, pose, passo=2):
    ac = bpy.data.actions.new(nome); ac.use_fake_user = True
    if not ARM.animation_data: ARM.animation_data_create()
    ARM.animation_data.action = ac; ant = {}
    for f in range(0, dur+1, passo):
        P = pose(f/dur)
        for pb in ARM.pose.bones:
            gira(pb, *P.get(pb.name, (0, 0, 0)))
            q = pb.rotation_quaternion
            if pb.name in ant and ant[pb.name].dot(q) < 0: pb.rotation_quaternion = -q
            ant[pb.name] = pb.rotation_quaternion.copy(); pb.keyframe_insert('rotation_quaternion', frame=f)
        q = ARM.pose.bones['quadril']; M = q.bone.matrix_local.to_3x3(); q.location = M.inverted() @ Vector(P.get('_desloca', (0, 0, 0))); q.keyframe_insert('location', frame=f)
S = lambda t, fase=0: math.sin(2*math.pi*(t+fase))
BR = 27      # abaixa os bracos da pose A
def parado(t):
    r = S(t); return {'peito': (1.5*r, 0, 0), 'cabeca': (-1.5*r, 1.2*S(t, .25), 2*S(t, .1)), 'braco.E': (0, BR+1.5*r, 0), 'braco.D': (0, -BR-1.5*r, 0), 'antebraco.E': (-14, 0, 0), 'antebraco.D': (-14, 0, 0), '_desloca': (0, 0, -.004+.004*r)}
def corre(t):
    a = S(t); b = S(t, .25); P = {'coluna': (9, 0, -7*a), 'peito': (5, 0, -7*a), 'cabeca': (-11, 0, 13*a), 'quadril': (0, 0, 7*a), '_desloca': (0, 0, -.018+.030*abs(b))}
    for l, k in (('E', 1), ('D', -1)):
        P['coxa.'+l] = (-14 - 44*a*k, 0, 0); P['canela.'+l] = (30 + 40*max(0, -b*k) + 14*a*k, 0, 0); P['pe.'+l] = (8 - 14*a*k, 0, 0)
        P['braco.'+l] = (6 + 46*a*k, k*BR, 0); P['antebraco.'+l] = (-78, 0, 0)
    return P
def vibra(t):
    a = abs(S(t)); return {'cabeca': (-8+6*a, 0, 0), 'peito': (-5, 0, 0), 'braco.E': (0, -92-14*a, 0), 'braco.D': (0, 92+14*a, 0), 'antebraco.E': (0, -30, 0), 'antebraco.D': (0, 30, 0), 'coxa.E': (-18*(1-a), 0, 0), 'coxa.D': (-18*(1-a), 0, 0), 'canela.E': (34*(1-a), 0, 0), 'canela.D': (34*(1-a), 0, 0), 'pe.E': (-16*(1-a), 0, 0), 'pe.D': (-16*(1-a), 0, 0), '_desloca': (0, 0, -.018*(1-a)+.09*a)}
def dirige(v):                    # sentado, maos no volante; v = -1 (direita) .. 1 (esquerda)
    def pose(t):
        r = S(t); P = {'quadril': (-6, 0, 0), 'coluna': (4, -5*v, 0), 'peito': (6+.6*r, -7*v, 4*v), 'cabeca': (-4-.6*r, -6*v, 13*v), '_desloca': (0, 0, .004*r)}
        for l, k in (('E', 1), ('D', -1)):
            P['coxa.'+l] = (-84, 0, k*11); P['canela.'+l] = (22, 0, 0); P['pe.'+l] = (-4, 0, 0)
            P['braco.'+l] = (-46 - 13*v*k, k*30, -k*6); P['antebraco.'+l] = (-38 + 10*v*k, 0, -k*34)
        return P
    return pose
anima('dirigir', 30, dirige(0), 5); anima('virar_e', 30, dirige(1), 5); anima('virar_d', 30, dirige(-1), 5)
anima('parado', 60, parado); anima('correr', 18, corre, 1); anima('comemorar', 36, vibra)
ARM.animation_data.action = bpy.data.actions['parado']; sc.frame_set(0)
if '--pose' in A: ARM.animation_data.action = bpy.data.actions[A[A.index('--pose')+1]]; sc.frame_set(0)
print('TRI', F['id'], sum(len(p.vertices)-2 for p in CORPO.data.polygons))
if '--exporta' in A:
    d = A[A.index('--exporta')+1]; nome = F['id'] + ('_corrida' if '--leve' in A else '')
    if '--leve' not in A: bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=os.path.join(AQUI, 'personagens', nome+'.blend'))
    for x in bpy.context.selected_objects: x.select_set(False)
    ARM.select_set(True); CORPO.select_set(True)
    bpy.ops.export_scene.gltf(filepath=os.path.join(d, nome+'.glb'), use_selection=True, export_animation_mode='ACTIONS', export_yup=True)
