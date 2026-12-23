// Carrocerias: molda o mesmo carro em modelos diferentes e coloca aerofolio, para-lama largo, barra de luz e outras pecas por cima.
import * as THREE from 'three'; import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
const lim = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v)), sv = (a, b, x) => { x = lim((x - a) / (b - a)); return x * x * (3 - 2 * x); }, sino = (x, c, l) => Math.exp(-(((x - c) / l) ** 2)), EF = 1.17, ET = -0.99;   // eixos da frente e de tras
// cada forma recebe [x, y, z] (x para a esquerda, y para cima, z para a frente) e devolve o ponto no lugar novo
export const FORMAS = {
  base: { alto: 0, roda: 1, lado: 0 },
  quero: { alto: -0.026, roda: 1, lado: 0.012, f(p) {
    const [x, y, z] = p, a = Math.abs(x); p[0] += Math.sign(x) * (0.022 * sino(z, ET, 0.42) + 0.022 * sino(z, EF, 0.40)) * sv(0.42, 0.74, a) - x * 0.05 * sino(z, 0.1, 0.45) * sv(0.6, 0.8, a) * (1 - sv(0.42, 0.62, y)); if (z > 1.36) p[2] = 1.36 + (z - 1.36) * 1.16; p[1] -= 0.030 * sv(1.2, 1.7, z) * sv(0.25, 0.5, y) + 0.030 * sv(-0.7, -1.3, z) * sv(0.45, 0.65, y); } },
  carancho: { alto: -0.022, roda: 1.02, lado: 0.03, f(p) {
    const [x, y, z] = p, a = Math.abs(x); if (z < -1.02) p[2] = -1.02 + (z + 1.02) * 1.62; if (z > 1.36) p[2] = 1.36 + (z - 1.36) * 1.22; p[0] += Math.sign(x) * (0.045 * sino(z, ET, 0.55) + 0.020 * sino(z, EF, 0.40)) * sv(0.42, 0.74, a) - x * 0.10 * sv(-1.15, -1.75, p[2]); p[1] -= 0.040 * sv(-1.0, -1.7, p[2]) * sv(0.42, 0.64, y) + 0.025 * sv(1.3, 1.8, p[2]) * sv(0.25, 0.5, y); } },
};
// carros com modelo proprio: onde o piloto senta (somado ao lugar dele no carro base), por onde sai o fogo do nitro e o raio da roda
export const PROPRIOS = {
  ferrari: { banco: [0.268, 0.050, -0.485], cano: [0.45, 0.03, -0.26], raio: 0.270 }, porsche: { banco: [0.270, 0.020, -0.350], cano: [1.55, 0.05, -0.24], raio: 0.262 },
  urus: { banco: [0.270, 0.230, -0.210], cano: [1.45, 0.05, -0.18], raio: 0.272 }, f1: { banco: [0.006, 0.020, -0.550], cano: [0.08, 0.20, -0.36], raio: 0.288 },
};
function molda(geo, m, f) {                                                               // desloca os vertices e refaz as normais pela derivada da forma
  const g = geo.clone(), P = g.attributes.position, N = g.attributes.normal, n = P.count, pos = new Float32Array(n * 3), nor = new Float32Array(n * 3), v = new THREE.Vector3(), q = new THREE.Vector3(), nm = new THREE.Matrix3().getNormalMatrix(m), e = 0.004, J = new THREE.Matrix3(), a = [0, 0, 0], b = [0, 0, 0], c = [0, 0, 0], d = [0, 0, 0];
  for (let i = 0; i < n; i++) { v.fromBufferAttribute(P, i).applyMatrix4(m); q.fromBufferAttribute(N, i).applyMatrix3(nm); a[0] = b[0] = c[0] = d[0] = v.x; a[1] = b[1] = c[1] = d[1] = v.y; a[2] = b[2] = c[2] = d[2] = v.z; b[0] += e; c[1] += e; d[2] += e; f(a); f(b); f(c); f(d); J.set((b[0] - a[0]) / e, (c[0] - a[0]) / e, (d[0] - a[0]) / e, (b[1] - a[1]) / e, (c[1] - a[1]) / e, (d[1] - a[1]) / e, (b[2] - a[2]) / e, (c[2] - a[2]) / e, (d[2] - a[2]) / e).invert().transpose(); q.applyMatrix3(J).normalize(); pos.set(a, i * 3); nor[i * 3] = q.x; nor[i * 3 + 1] = q.y; nor[i * 3 + 2] = q.z; }
  g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setAttribute('normal', new THREE.BufferAttribute(nor, 3)); g.computeBoundingSphere(); g.computeBoundingBox(); return g;
}
// ---------- pecas por cima ----------
function sonda(geos) {                                                                    // mede a lataria: altura num ponto, ponta da frente e de tras, largura
  const G = new Map(), c = 0.045, pts = []; for (const g of geos) { const p = g.attributes.position; for (let i = 0; i < p.count; i++) { const x = p.getX(i), y = p.getY(i), z = p.getZ(i); pts.push(x, y, z); const k = Math.round(x / c) + ',' + Math.round(z / c); if (!(G.get(k) >= y)) G.set(k, y); } }
  const topo = (x, z, r = 2) => { let m = -9; const a = Math.round(x / c), b = Math.round(z / c); for (let i = -r; i <= r; i++) for (let j = -r; j <= r; j++) m = Math.max(m, G.get((a + i) + ',' + (b + j)) ?? -9); return m > -9 ? m : 0.6; };
  const ponta = (s, x, y0, y1, dx = 0.05) => { let m = -9; for (let i = 0; i < pts.length; i += 3) if (Math.abs(pts[i] - x) < dx && pts[i + 1] > y0 && pts[i + 1] < y1) m = Math.max(m, pts[i + 2] * s); return m > -9 ? m * s : s * 1.5; };
  const lado = (z, y0, y1) => { let m = 0; for (let i = 0; i < pts.length; i += 3) if (Math.abs(pts[i + 2] - z) < 0.05 && pts[i + 1] > y0 && pts[i + 1] < y1) m = Math.max(m, Math.abs(pts[i])); return m || 0.82; }; return { topo, ponta, lado };
}
const limpa = g => { const h = g.index ? g.toNonIndexed() : g; for (const k of Object.keys(h.attributes)) if (k !== 'position' && k !== 'normal') h.deleteAttribute(k); return h; };
function malha(nu, nv, f, fecha = false) { const p = [], ix = []; for (let i = 0; i <= nu; i++) for (let j = 0; j <= nv; j++) p.push(...f(i / nu, j / nv)); for (let i = 0; i < nu; i++) for (let j = 0; j < nv; j++) { const a = i * (nv + 1) + j, b = a + nv + 1; ix.push(a, b, a + 1, a + 1, b, b + 1); } const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); g.setIndex(ix); g.computeVertexNormals(); return limpa(g); }
function chapa(pts, esp, plano) { const s = new THREE.Shape(pts.map(p => new THREE.Vector2(p[0], p[1]))), g = new THREE.ExtrudeGeometry(s, { depth: esp, bevelEnabled: true, bevelSize: 0.003, bevelThickness: 0.003, bevelSegments: 1, curveSegments: 10 }), p = g.attributes.position; for (let i = 0; i < p.count; i++) { const a = p.getX(i), b = p.getY(i), c = p.getZ(i); if (plano === 'zy') p.setXYZ(i, c - esp / 2, b, a); else p.setXYZ(i, a, c, b); } const h = limpa(g); h.computeVertexNormals(); return h; }
const tubo = (pts, r, n = 40) => limpa(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts.map(p => new THREE.Vector3(...p)), false, 'catmullrom', 0.35), n, r, 8)), move = (g, x, y, z) => (g.translate(x, y, z), g);
function asa({ y, z, larg, corda, inc = 0.16, queda = 0.03, esp = 0.12 }) {                 // perfil de asa ao contrario, com as pontas mais finas
  const c = Math.cos(inc), s = Math.sin(inc); return malha(36, 22, (u, w) => { const x = (u * 2 - 1), k = corda * (1 - 0.18 * x ** 4), t = w * 2, em = t <= 1, q = em ? t : 2 - t, h = 5 * esp * (0.2969 * Math.sqrt(q) - 0.126 * q - 0.3516 * q * q + 0.2843 * q ** 3 - 0.1036 * q ** 4) * k, cur = -0.055 * k * Math.sin(Math.PI * q), a = (0.5 - q) * k, b = (em ? h : -h) + cur; return [x * larg / 2, y - queda * x * x + a * -s + b * c, z + a * c + b * s]; });
}
const EXTRAS = {
  quero(s) {
    const l = [], zt = s.ponta(-1, 0.3, 0.55, 1), y = 1.045, z = zt + 0.10; l.push(['preto', asa({ y, z, larg: 1.56, corda: 0.30, inc: 0.15 })], ['preto', asa({ y: y + 0.075, z: z - 0.155, larg: 1.54, corda: 0.095, inc: 0.62, queda: 0.03 })]);
    for (const x of [-1, 1]) { l.push(['pintura', chapa([[z + 0.20, y - 0.115], [z + 0.18, y + 0.075], [z - 0.20, y + 0.135], [z - 0.235, y - 0.075], [z - 0.10, y - 0.140]], 0.012, 'zy').translate(x * 0.785, 0, 0)]); const b = s.topo(0.42, z + 0.24); l.push(['preto', chapa([[z + 0.40, b - 0.02], [z + 0.30, b + 0.14], [z + 0.12, y + 0.045], [z - 0.02, y + 0.052], [z - 0.04, y + 0.022], [z + 0.10, y + 0.005], [z + 0.21, b + 0.09], [z + 0.24, b - 0.02]], 0.014, 'zy').translate(x * 0.42, 0, 0)]); }
    divisor(l, s, 0.075); for (const x of [-1, 1]) for (const [dz, dy, k] of [[0, 0, 1], [-0.10, 0.075, 0.8]]) { const zz = s.ponta(1, 0.60, 0.2, 0.6) - 0.10 + dz; l.push(['preto', chapa([[0, 0.05], [0.15 * k, -0.02], [0.13 * k, -0.17 * k], [0, -0.14 * k]].map(([a, b]) => [x * (s.lado(zz, 0.2, 0.5) - 0.03 + a), zz + b]), 0.008, 'xz').translate(0, 0.27 + dy, 0)]); } difusor(l, s); saias(l, s); return l;
  },
  carancho(s) {
    const l = [], zt = s.ponta(-1, 0.3, 0.45, 1);     l.push(['preto', asa({ y: s.topo(0.4, zt + 0.12) + 0.125, z: zt + 0.055, larg: 1.40, corda: 0.24, inc: 0.10, queda: 0.05 })]); for (const x of [-0.40, 0.40]) { const b = s.topo(x, zt + 0.14); l.push(['preto', chapa([[zt + 0.22, b - 0.03], [zt + 0.13, b + 0.112], [zt + 0.03, b + 0.106], [zt + 0.10, b - 0.03]], 0.018, 'zy').translate(x, 0, 0)]); }
    divisor(l, s, 0.050); difusor(l, s); saias(l, s); return l;
  },
};
function divisor(l, s, sai) { const o = [], d = []; for (let i = 0; i <= 24; i++) { const x = -0.80 + i / 24 * 1.6, z = s.ponta(1, x, 0.06, 0.42, 0.06); o.push([x, z + sai * (1 - 0.35 * Math.abs(x / 0.8) ** 4)]); d.unshift([x, z - 0.22]); } l.push(['preto', chapa([...o, ...d], 0.010, 'xz').translate(0, 0.088, 0)]); for (const x of [-0.42, 0.42]) { const z = s.ponta(1, x, 0.06, 0.42); l.push(['cromo', tubo([[x, 0.098, z + sai * 0.7], [x, 0.20, z - 0.01]], 0.005, 4)]); } }
function difusor(l, s) { const z = s.ponta(-1, 0.2, 0.08, 0.4); for (const x of [-0.52, -0.17, 0.17, 0.52]) l.push(['preto', chapa([[z + 0.34, 0.075], [z - 0.045, 0.075], [z - 0.055, 0.135], [z + 0.03, 0.215], [z + 0.34, 0.115]], 0.010, 'zy').translate(x, 0, 0)]); }
function saias(l, s) { for (const x of [-1, 1]) l.push(['preto', malha(20, 4, (u, w) => { const z = -0.60 + u * 1.36, L = s.lado(z, 0.08, 0.30), P = [[-0.04, 0.105], [0.028, 0.100], [0.034, 0.088], [0.026, 0.078], [-0.04, 0.078]][Math.round(w * 4)]; return [x * (L + P[0] * Math.sin(Math.PI * Math.min(1, Math.min(u, 1 - u) * 6 + 0.02) / 2)), P[1], z]; })]); }
const feitos = new Map(); let MP, ML, MC;
export function materiaisExtras() { MP ||= new THREE.MeshPhysicalMaterial({ name: 'carbono', color: '#121418', roughness: 0.42, metalness: 0.25, clearcoat: 0.6, clearcoatRoughness: 0.25, side: THREE.DoubleSide }); ML ||= new THREE.MeshStandardMaterial({ name: 'farol_rali', color: '#fff6dc', emissive: '#fff0c8', emissiveIntensity: 1.6, roughness: 0.2 }); MC ||= new THREE.MeshStandardMaterial({ name: 'cromado', color: '#d6dade', metalness: 1, roughness: 0.18 }); return { preto: MP, luz: ML, cromo: MC }; }
// troca as geometrias do carro montado pelas do modelo escolhido e pendura as pecas. O resultado fica guardado
export function vesteCarro(g, id, cheio, pintura) {
  const R = PROPRIOS[id]; if (R) return { alto: 0, banco: R.banco, cano: R.cano[2], canoX: R.cano[0], canoY: R.cano[1], raio: R.raio };
  const F = FORMAS[id] || FORMAS.base, ch = id + cheio, rodas = ['fe', 'fd', 'te', 'td'].map(n => g.getObjectByName('roda_' + n)); if (F.f) {
    g.updateMatrixWorld(true); const inv = g.matrixWorld.clone().invert(), ms = []; g.traverse(o => { if (!o.isMesh) return; for (let p = o; p && p !== g; p = p.parent) if (/^(roda|pinca|volante)/.test(p.name)) return; ms.push(o); }); let c = feitos.get(ch);
    if (!c) { c = { geos: ms.map(o => molda(o.geometry, new THREE.Matrix4().multiplyMatrices(inv, o.matrixWorld), F.f)) }; const lat = c.geos.filter((_, i) => /^pintura/.test(ms[i].material.name)), R = rodas.map(r => ({ x: r.position.x, y: r.position.y * F.roda - F.alto, z: r.position.z })), por = {}; for (const [m, q] of EXTRAS[id]?.(sonda(lat), R) || []) (por[m] ||= []).push(q); c.extras = Object.entries(por).map(([m, l]) => [m, mergeGeometries(l)]); feitos.set(ch, c); }
    ms.forEach((o, i) => { o.geometry = c.geos[i]; let a = o; while (a.parent !== g) a = a.parent; o.removeFromParent(); o.position.set(0, 0, 0); o.quaternion.identity(); o.scale.set(1, 1, 1); g.add(o); }); const M = { ...materiaisExtras() }; g.traverse(o => { if (o.isMesh && o.material.name === 'lanterna') M.lanterna = o.material; }); for (const [m, q] of c.extras) { const o = new THREE.Mesh(q, m === 'pintura' ? pintura : M[m] || M.preto); o.name = 'extra_' + m; o.castShadow = m !== 'luz'; o.receiveShadow = true; g.add(o); }
    for (const o of [...g.children]) if (!o.isMesh && !o.children.length && !/^(roda|pinca|volante)/.test(o.name)) o.removeFromParent();
  }
  for (const n of ['fe', 'fd', 'te', 'td']) for (const t of ['roda_', 'pinca_']) { const o = g.getObjectByName(t + n); o.position.x += Math.sign(o.position.x) * F.lado; o.position.y *= F.roda; o.scale.multiplyScalar(F.roda); } for (const o of g.children) if (!/^(roda|pinca)_/.test(o.name)) o.position.y += F.alto;
  const p = [0.3, 0.15, -1.455]; F.f?.(p); return { alto: F.alto, banco: [0, 0, 0], canoX: 1, canoY: 0, cano: p[2] + 1.455, raio: 0.288 * F.roda };
}
