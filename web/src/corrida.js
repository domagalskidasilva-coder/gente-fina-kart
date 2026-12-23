// Regras e fisica da corrida: direcao, derrapagem, itens, posicoes e adversarios. Sem desenho, para poder testar.
// ader = quanto o pneu segura de lado (m/s2); marchas = ate que parte da velocidade maxima vai cada uma
import { BASE } from './garagem.js';
// Carro: a, b = distancia do centro de massa aos eixos; alt = altura dele; inercia = quanto resiste a rodar; meia/comp/cen = caixa de batida. Massa = 1
export const CARRO = { a: 1.05, b: 1.05, alt: 0.34, inercia: 1.15, meia: 0.83, comp: 1.60, cen: 0.17, quica: 0.10, atrito: 0.34, pancada: 3.6 };
export const FIS = { vmax: 31, acel: 11.4, pot: 182, arrasto: 0.0042, freio: 23, re: 7, giro: 2.0, grama: 0.52, vacuo: 0.055, perde: 0.15, derivaV: 0.975, ader: 20.5, marchas: [0.16, 0.30, 0.46, 0.66, 0.90, 1.40] };
export const segura = (v, G = 1) => FIS.ader * G * (1 + 0.28 * (v / FIS.vmax) ** 2);   // com velocidade o ar empurra o carro para o chao
const lim = (v, a, b) => Math.max(a, Math.min(b, v)), dif = a => Math.atan2(Math.sin(a), Math.cos(a));
export const NIVEIS = [0.7, 1.55, 2.6], TURBOS = [0.75, 1.3, 1.9];
export const DERIVA = [0.78, 0.60];                                     // giro na derrapagem: neutro e quanto o volante abre ou fecha
export function sorteio(semente) { let a = semente >>> 0; return () => { a = (a + 0x6D2B79F5) >>> 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }

// pneu: a forca de lado cresce com o angulo de deslize, chega no pico perto de 8 graus e depois cai um pouco (escorrega)
const pneu = a => Math.sin(1.35 * Math.atan(16.5 * a));
const cantos = k => { const c = k.corpo, hx = Math.sin(c), hz = Math.cos(c), m = CARRO.meia, f = CARRO.cen + CARRO.comp, t = CARRO.cen - CARRO.comp; return [[f, m], [f, -m], [t, m], [t, -m]].map(([l, d]) => [hx * l - hz * d, hz * l + hx * d]); };   // relativo ao carro
const velEm = (k, r) => [k.vx - k.guin * r[1], k.vz + k.guin * r[0]];                       // velocidade de um ponto do carro
const empurra = (k, jx, jz, r) => { k.vx += jx; k.vz += jz; const g = -(jx * r[1] - jz * r[0]) / (CARRO.inercia * CARRO.pancada); k.guin += lim(g, -1.3, 1.3); };   // impulso num ponto: anda e roda
const FACIL = 0.97;                                                                     // na direcao facil o carro anda um pouco menos: deixar no automatico nao basta para vencer
export class Corrida {
  constructor(pista, pilotos, op = {}) {
    this.pista = pista; this.voltas = op.voltas || 3; this.nivel = op.nivel || 0.93; this.rival = op.rival; this.itens = op.itens || {}; this.fantasma = op.contato === 'fantasma'; this.rnd = sorteio(op.semente || 1);
    this.st = { derrapa: 0, rosa: 0, acerta: 0, moeda: 0, faixa: 0, capa: 0, passa: 0, item: 0, largada: 0, limpa: true }; this.t = -3.6; this.eventos = []; this.coisas = []; this.fim = false; this.idc = 0;
    this.karts = pilotos.map((p, i) => {
      const s = pista.L - 9 - i * 4.6, lat = i % 2 ? 2.7 : -2.7, q = pista.ponto(s, lat);
      return { id: p.id, humano: !!p.humano, d: { ...BASE, ...p.d }, x: q.x, z: q.z, y: q.y, ang: q.ang, v: 0, vy: 0, ar: false, vx: 0, vz: 0, corpo: q.ang, ax: 0, ay: 0, esterco: 0, patina: 0, vacuo: 0, raspa: 0, alinha: 0, dir: 0, deriva: 0, carga: 0, desliza: 0, turbo: 0, tonto: 0, tontoTotal: 1, tontoLado: 1, engasgo: 0, imune: 0, escudo: 0,
        item: null, roleta: 0, moedas: 0, s, lat, i: pista.idx(s), volta: -1, prog: s - pista.L, pos: i + 1, chegou: 0, tVolta: 0, melhor: 0, preso: 0, contramao: 0, fora: false, zebra: false, largou: 0, volante: 0, guin: 0, marcha: 1, troca: 0, giro: 0.14, saindo: 0, freando: false,
        ia: p.humano ? null : { lado: (this.rnd() * 2 - 1) * 1.5, alvo: 0, desvio: 0, espera: 2 + this.rnd() * 4, forca: p.forca ?? (0.965 + this.rnd() * 0.05), fase: this.rnd() * 9 } };
    });
    this.eu = this.karts.find(k => k.humano) || this.karts[0];
    const d = pista.def, fil = pista.larg / 2 - 2;
    this.caixas = (d.caixas || []).flatMap(f => [-1, -0.34, 0.34, 1].map(l => { const q = pista.ponto(f * pista.L, l * fil); return { x: q.x, z: q.z, y: q.y, some: 0 }; })); if (['turbo', 'oleo', 'pneu', 'escudo', 'buzina'].every(n => this.itens[n] === false)) this.caixas = [];   // sala sem itens: nem caixa aparece
    this.moedas = (d.moedas || []).flatMap((f, j) => [0, 1, 2, 3, 4].map(k => { const s = f * pista.L + k * 3.2, q = pista.ponto(s, pista.linha[pista.idx(s)] * 0.8 + (j % 2 ? 1.2 : -1.2)); return { x: q.x, z: q.z, y: q.y, some: 0 }; }));
    // objetos soltos na beira da pista: cone, tambor, pneu e caixa. Voam quando alguem bate
    const rs = sorteio(Math.round(pista.L * 7)); this.soltos = []; const poe = (tipo, s, lat, alt = 0) => { const q = pista.ponto(s, lat); this.soltos.push({ tipo, x: q.x, z: q.z, y: q.y, alt, ang: rs() * 6.28, volta: 0 }); };
    for (let i = 0, ult = -99; i < pista.N; i += 3) { const cu = pista.curva[i], s = i * pista.passo; if (Math.abs(cu) < 0.016 || s - ult < 26 || (s < 40 || s > pista.L - 30)) continue; ult = s; const fora = Math.sign(cu), b = pista.larg / 2 + 1.5, k = Math.floor(rs() * 4), ap = Math.min(1.1, pista.limite - pista.larg / 2 - 2.3);
      if (k === 0) for (let j = 0; j < 5; j++) poe('cone', s + j * 2.4, fora * (b + ap * 0.5)); else if (k === 1) for (let j = 0; j < 3; j++) poe('tambor', s + j * 1.5, fora * (b + ap)); else if (k === 2) for (let j = 0; j < 3; j++) for (let h = 0; h < 3; h++) poe('pneu', s + j * 1.05, fora * (b + ap), h * 0.235); else for (const [a, l, h] of [[0, 0, 0], [0.75, 0.05, 0], [0.35, 0, 0.62], [1.6, -0.1, 0]]) poe('caixa', s + a, fora * (b + ap + l), h); }
    this.turbos = (d.turbos || []).map(([f, l]) => { const q = pista.ponto(f * pista.L, l); return { ...q, s: f * pista.L, lat: l }; });
  }
  ev(tipo, k, x) { this.eventos.push({ tipo, k, ...x }); if (k !== this.eu) { if (tipo === 'acertou' && x.de === this.eu && !x.rede) this.st.acerta++; return; } if (!k || k.chegou) return; const s = this.st;   // contas para os desafios
    if (tipo === 'turbo') { if (x.chao) s.faixa++; else if (this.t < 0.1) s.largada++; else if (x.nivel === 3) s.rosa++; } else if (tipo === 'moeda') s.moeda++; else if (tipo === 'defendeu') s.capa++; else if (tipo === 'usou') s.item++; else if (tipo === 'batida' && !x.com && this.t > 3) s.limpa = false; }
  passo(dt, entrada) {
    const antes = this.t; this.t += dt;
    if (antes < 0) for (const n of [3, 2, 1]) if (antes < -n && this.t >= -n) this.ev('conta', null, { n });
    if (antes < 0 && this.t >= 0) { this.ev('largou'); for (const k of this.karts) if (k.largou > 0.02 && k.largou < 0.95) { k.turbo = 0.9; this.ev('turbo', k, { nivel: 1 }); } else if (k.largou >= 1.9) { k.engasgo = 0.9; this.ev('engasgou', k); } }
    for (const k of this.karts) if (k.remoto) this.longe(k, dt); else this.kart(k, k.humano && !k.chegou ? entrada : this.pensa(k, dt), dt);
    this.batidas(); this.derruba(); this.anda(dt); const p0 = this.eu.pos; this.ordem(); if (!this.eu.chegou) { if (this.eu.deriva) this.st.derrapa += dt; if (this.t > 4 && this.eu.pos < p0) this.st.passa += p0 - this.eu.pos; }
  }
  // carro de outro jogador: a posicao vem pela internet e e levada ate agora pela velocidade e pelo giro; o erro some aos poucos
  longe(k, dt) {
    const P = this.pista, s = k.rede; if (!s) { k.v = k.vx = k.vz = 0; return; } const turbo = k.turbo, sub = s.t + 0.35, e = lim(this.t - s.t, 0, 0.35), g = (s.curva ?? -s.guin) * e, V = Math.hypot(s.vx, s.vz) || 1, A = Math.max(0, 1 + (s.puxa || 0) * e * 0.5 / V), c = Math.cos(g / 2) * A, n = Math.sin(g / 2) * A, vx = s.vx * c + s.vz * n, vz = s.vz * c - s.vx * n, x = s.x + vx * e, z = s.z + vz * e, co = s.corpo - (s.guin + (-(s.curva ?? -s.guin) - s.guin) * Math.min(1, e * 3)) * e;
    if (k.novo) { k.novo = false; const ex = k.x - x, ez = k.z - z; k.erro = ex * ex + ez * ez > 90 ? [0, 0, 0] : [ex, ez, dif(k.corpo - co)]; } const E = k.erro || (k.erro = [0, 0, 0]), f = Math.exp(-9 * dt); E[0] *= f; E[1] *= f; E[2] *= f; const v0 = k.v; k.x = x + E[0]; k.z = z + E[1]; k.corpo = co + E[2];
    const c2 = Math.cos(g), n2 = Math.sin(g), para = this.t > sub ? Math.max(0, 1 - (this.t - sub) * 2) : 1; k.vx = (s.vx * c2 + s.vz * n2) * para; k.vz = (s.vz * c2 - s.vx * n2) * para; k.guin = s.guin; this.rumo(k); const m = Math.min(1, dt * 10); k.ax += (lim((k.v - v0) / dt, -30, 30) - k.ax) * m; k.ay += (lim(k.v * k.guin, -30, 30) - k.ay) * m;
    for (const c of ['marcha', 'moedas', 'freando', 'acel', 'roleta', 'item']) k[c] = s[c]; for (const c of ['volante', 'esterco', 'giro', 'patina']) k[c] += (s[c] - k[c]) * Math.min(1, dt * 14); k.deriva = s.deriva; k.carga = s.carga + (s.deriva ? e : 0); for (const c of ['turbo', 'escudo', 'imune', 'tonto']) k[c] = Math.max(0, s[c] - (this.t - s.t)); if (k.tonto > 0) { k.tontoTotal = Math.max(k.tonto, k.tontoTotal > 1.6 ? 1 : k.tontoTotal); k.tontoLado = s.tontoLado; }
    if (k.turbo > turbo + 0.3) this.ev('turbo', k, { nivel: 1, rede: true }); const p = P.projeta(k.x, k.z, k.i), ar = k.ar; k.s = p.s; k.lat = p.lat; k.i = p.i; k.volta = s.volta + (((s.prog % P.L) + P.L) % P.L > P.L * 0.8 && p.s < P.L * 0.2 ? 1 : 0); k.prog = k.volta * P.L + p.s; k.fora = Math.abs(p.lat) > P.larg / 2 + 0.7; k.ar = s.ar; k.y = s.ar ? Math.max(p.y, k.y + (s.y - k.y) * Math.min(1, dt * 16)) : p.y; k.vy = 0; if (ar && !k.ar) this.ev('pouso', k, { rede: true });
    for (const c of this.caixas) if (c.some <= this.t && (c.x - k.x) ** 2 + (c.z - k.z) ** 2 < 2.4) { c.some = this.t + 5; this.ev('caixa', k, { x: c.x, y: c.y, z: c.z, rede: true }); } for (const c of this.moedas) if (c.some <= this.t && (c.x - k.x) ** 2 + (c.z - k.z) ** 2 < 1.9) c.some = this.t + 14;
  }
  usouLonge(k, o) {                                                          // item usado por outro jogador
    const at = Math.max(0, this.t - o.em); this.ev('usou', k, { item: o.item, rede: true }); if (o.item === 'oleo') { const p = this.pista.ponto(o.s, o.lat); this.coisas.push({ id: o.id, tipo: 'oleo', s: o.s, lat: o.lat, x: p.x, z: p.z, y: p.y, dono: k, ate: o.em + 28, arma: o.em + 0.4 }); }
    if (o.item === 'pneu') this.coisas.push({ id: o.id, tipo: 'pneu', s: o.s + o.v * at, lat: o.lat, x: k.x, z: k.z, y: k.y, dono: k, ate: o.em + 7, arma: o.em, v: o.v, alvo: this.karts[o.alvo] }); if (o.item === 'buzina') this.buzina(k);
  }
  buzina(k) { for (const o of this.karts) if (o !== k && !o.remoto) { const dx = o.x - k.x, dz = o.z - k.z, d = Math.hypot(dx, dz) || 1; if (d < 10) { this.acerta(o, k, 0.7, 'buzina'); o.vx += dx / d * 9; o.vz += dz / d * 9; } } }
  kart(k, e, dt) {
    const P = this.pista, M = k.d.vm, G = k.d.cu;
    for (const c of ['turbo', 'imune', 'escudo', 'engasgo']) k[c] = Math.max(0, k[c] - dt);
    if (this.t < 0) { k.largou = e.acel > 0.5 ? k.largou + dt : 0; k.volante += (e.dir - k.volante) * Math.min(1, dt * 9); k.giro += ((e.acel > 0.5 ? 0.62 + 0.10 * Math.sin(this.t * 21) : 0.14) - k.giro) * Math.min(1, dt * 7); return; }
    if (k.roleta > 0) { k.roleta -= dt; if (k.roleta <= 0) { k.item = this.sorteia(k); this.ev('item', k); } }
    if (k.tonto > 0) { k.tonto -= dt; const fr_ = Math.exp(-1.5 * dt); k.vx *= fr_; k.vz *= fr_; k.v *= fr_; k.deriva = 0; k.carga = 0; e = { acel: 0, freio: 0, dir: e.dir * 0.45, deriva: false, usa: false }; }
    const vel = Math.abs(k.v); k.volante += (e.dir - k.volante) * Math.min(1, dt * (k.sens || 1) * (Math.abs(e.dir) < Math.abs(k.volante) ? 8.5 : 6.6 - 2.6 * lim(vel / FIS.vmax, 0, 1))); k.freando = e.freio > 0 && k.v > 1; k.acel = e.acel;
    // freio de mao: solta a traseira e o carro entra de lado
    const min = FIS.vmax * 0.42;
    if (e.deriva && !k.deriva && !k.soltar && Math.abs(e.dir) > 0.3 && k.v > min && !k.ar) { k.deriva = Math.sign(e.dir); k.carga = 0; k.guin += k.deriva * 0.45; this.ev('pulo', k); }
    if (!e.deriva) k.soltar = false;
    if (k.deriva) {
      const n0 = NIVEIS.filter(n => k.carga >= n).length; if (!k.fora) k.carga += dt * (0.85 + 0.4 * Math.max(0, k.volante * k.deriva));
      const n1 = NIVEIS.filter(n => k.carga >= n).length; if (n1 > n0) this.ev('carga', k, { nivel: n1 });
      if (!e.deriva || k.v < min * 0.8) { if (n1 && !e.freio) { k.turbo = Math.max(k.turbo, TURBOS[n1 - 1] * k.d.tb); this.ev('turbo', k, { nivel: n1 }); } k.deriva = 0; k.carga = 0; k.alinha = 0.75; }
    }
    // velocidade
    const lat = Math.abs(k.lat); k.fora = lat > P.larg / 2 + 0.7; k.zebra = !k.ar && !k.fora && lat > P.larg / 2 - 1.0 && Math.abs(k.v) > 4;
    let vm = FIS.vmax * M * (1 + 0.006 * Math.min(10, k.moedas)) * (k.ritmo || 1) * (1 + FIS.vacuo * k.vacuo); if (k.fora && !k.turbo) vm *= Math.min(0.95, FIS.grama + k.d.gr); if (k.turbo > 0) vm = Math.max(vm, FIS.vmax * M * 1.36); if (k.deriva) vm *= FIS.derivaV;
    // cambio automatico: cada troca corta o motor por um instante
    const R = FIS.marchas, fr = Math.abs(k.v) / (FIS.vmax * M); if (k.troca > 0) k.troca -= dt; else if (k.marcha < 6 && fr > R[k.marcha - 1] * 0.97) { k.marcha++; k.troca = 0.12 * k.d.troca; this.ev('marcha', k, { sobe: true }); } else if (k.marcha > 1 && fr < R[k.marcha - 2] * 0.86) { k.marcha--; k.troca = 0.06; this.ev('marcha', k, { sobe: false }); }
    const topo = k.marcha === 6 ? 1.27 : R[k.marcha - 1]; k.giro += (lim(fr / topo + (k.deriva ? 0.09 + 0.07 * k.volante * k.deriva + 0.035 * Math.sin(this.t * 7.3 + k.s * 0.11) : 0) + (k.patina > 0.2 ? k.patina * 0.12 : 0), 0.14, 1.03) - k.giro) * Math.min(1, dt * 16); const forca = (1.10 - 0.8 * (k.giro - 0.74) ** 2) * (k.troca > 0 ? 0.3 : 1) * (k.engasgo > 0 ? 0.45 : 1);
    // forca para a frente: motor, turbo, freio, ar e subida
    let fx = 0; if (k.turbo > 0) fx = lim((vm - k.v) * 6, -8, 36); else if (k.v > vm) fx = (vm - k.v) * (k.fora ? 3.4 : 1.3); else if (e.acel > 0) { const F = v => Math.min(FIS.acel, FIS.pot / Math.max(6, v)) - FIS.arrasto * v * v, r = F(vm); fx = Math.min((vm - k.v) / dt, forca * e.acel * lim((F(k.v) - r) * 1.12 + 1.1, 0.4, 20) * k.d.ac * M); }
    const inc = (P.y[(k.i + 2) % P.N] - P.y[(k.i + P.N - 2) % P.N]) / (4 * P.passo); let freia = 0; if (e.freio > 0) { if (k.v > 0.4) freia = FIS.freio * e.freio; else if (!(e.acel > 0)) fx = k.v > -FIS.re ? -9 : 0; } if (!e.acel && !e.freio && !k.turbo) freia = 5;
    k.patina += ((e.acel > 0 && !k.ar && k.turbo <= 0 ? (k.engasgo > 0 ? 1 : lim((FIS.acel * forca * e.acel) / 12.6 - 0.72 - k.v / 15, 0, 1)) : 0) - k.patina) * Math.min(1, dt * 9);
    // direcao: o volante pede um giro; o pneu da frente entrega o que consegue
    const fv = lim(Math.abs(k.v) / 7, 0, 1) * (1 - 0.30 * lim(k.v / FIS.vmax, 0, 1.2)) * Math.sign(k.v || 1), y = k.deriva ? k.deriva * (DERIVA[0] + DERIVA[1] * k.volante * k.deriva) : k.volante;
    const ader = segura(vel, G) * (k.fora ? 0.62 : 1) * (k.deriva ? 1.24 : 1), teto = ader / Math.max(6, vel), quer = y * FIS.giro * G * fv, pede = lim(quer, -teto * 1.04, teto * 1.04); k.saindo = k.ar || k.deriva ? 0 : lim(Math.abs(quer) / teto - 1, 0, 1); k.alinha = Math.max(0, k.alinha - dt);
    const vx0 = k.vx, vz0 = k.vz, n = 4, h = dt / n, C = CARRO; for (let q = 0; q < n; q++) this.roda(k, h, fx - inc * 7 * Math.sign(k.v || 1), freia, pede, ader, C);
    if (!k.ar) { const hx = Math.sin(k.corpo), hz = Math.cos(k.corpo), ax = (k.vx - vx0) / dt, az = (k.vz - vz0) / dt; k.ax += (lim(ax * hx + az * hz, -40, 40) - k.ax) * 0.5; k.ay += (lim(ax * -hz + az * hx, -40, 40) - k.ay) * 0.5; }
    k.x += k.vx * dt; k.z += k.vz * dt; let p = P.projeta(k.x, k.z, k.i); p = this.mureta(k, p, dt); this.rumo(k);
    // voltas
    const ds = p.s - k.s; if (ds < -P.L / 2) { k.volta++; if (k.volta > 0) this.volta(k); else k.tVolta = this.t; } else if (ds > P.L / 2) k.volta--;
    k.s = p.s; k.lat = p.lat; k.i = p.i; k.prog = k.volta * P.L + p.s;
    // altura e saltos
    if (k.ar) { k.vy -= 24 * dt; k.y += k.vy * dt; if (k.y <= p.y) { if (k.vy < -5) this.ev('pouso', k); k.y = p.y; k.ar = false; k.vy = 0; } }
    else { const sob = (p.y - k.y) / dt; if (sob < k.vy - 26 * dt - 1.6 && k.v > 15) { k.ar = true; k.y += k.vy * dt; } else { k.y = p.y; k.vy = sob; } }
    // contramao e resgate
    const frente = Math.sin(k.ang) * p.tx + Math.cos(k.ang) * p.tz; k.contramao = frente < -0.3 && k.v > 3 ? k.contramao + dt : 0;
    k.preso = Math.abs(k.v) < 1.5 && (e.acel || k.ia) && k.tonto <= 0 ? k.preso + dt : 0; if (e.volta || k.preso > 2.5 || (k.ia && frente < -0.2 && k.preso > 1)) this.resgata(k, p);
    // pista: aceleradores, caixas e moedas
    for (const b of this.turbos) if (!k.ar && Math.abs(dif((k.s - b.s) * 2 * Math.PI / P.L)) * P.L / (2 * Math.PI) < 3.4 && Math.abs(k.lat - b.lat) < 2.4) { if (k.turbo < 0.7 && !(k.faixa > this.t)) { k.vx += Math.sin(k.corpo) * 2.6; k.vz += Math.cos(k.corpo) * 2.6; this.ev('turbo', k, { nivel: 2, chao: true, b: this.turbos.indexOf(b) }); } k.faixa = this.t + 0.6; k.turbo = Math.max(k.turbo, 1.15); }
    for (const c of this.caixas) if (c.some <= this.t && (c.x - k.x) ** 2 + (c.z - k.z) ** 2 < 2.4) { c.some = this.t + 5; this.ev('caixa', k, { x: c.x, y: c.y, z: c.z }); if (!k.item && k.roleta <= 0) k.roleta = 1.1; }
    for (const c of this.moedas) if (c.some <= this.t && (c.x - k.x) ** 2 + (c.z - k.z) ** 2 < 1.9) { c.some = this.t + 14; k.moedas++; this.ev('moeda', k); }
    if (e.usa && k.item && k.tonto <= 0) this.usa(k);
  }
  // um passinho da fisica do carro (240 por segundo)
  roda(k, h, fx, freia, pede, ader, C) {
    const hx = Math.sin(k.corpo), hz = Math.cos(k.corpo); let u = k.vx * hx + k.vz * hz, s = -k.vx * hz + k.vz * hx;                 // para a frente e para a direita
    if (k.ar) { k.corpo -= k.guin * h; k.guin *= 1 - 0.6 * h; return; }
    if (freia > 0) { const d = Math.min(Math.abs(u), freia * h); u -= Math.sign(u) * d; } u += fx * h;
    if (k.deriva || k.alinha > 0) {                                      // derrapagem controlada: o caminho curva pela aderencia e a traseira fica de lado
      const v = Math.hypot(u, s) || 0.01, b = Math.atan2(-s, Math.max(0.01, Math.abs(u))), alvo = k.deriva ? k.deriva * (0.44 + 0.05 * Math.min(1, k.carga)) + k.volante * 0.12 : 0, gira = lim(pede, -ader / Math.max(6, v), ader / Math.max(6, v));
      k.rumoV = Math.atan2(k.vx, k.vz) - gira * h; const vn = Math.max(0, v - (k.deriva ? FIS.perde : 0.8) * v * Math.abs(Math.sin(b)) * h); const d = u < 0 ? -1 : 1; if (d > 0) { k.vx = Math.sin(k.rumoV) * vn; k.vz = Math.cos(k.rumoV) * vn; }
      const erro = alvo - dif(Math.atan2(k.vx, k.vz) - k.corpo); k.guin += lim((k.deriva ? 24 : 17) * erro - 8.6 * (k.guin - gira), -9.5, 9.5) * h; k.corpo -= k.guin * h; k.esterco = lim(-b * 0.9 + pede * 0.05, -0.5, 0.5); return;
    }
    const au = Math.max(4, Math.abs(u)), peso = lim(C.alt / (C.a + C.b) * k.ax / 24, -0.16, 0.16), Cf = ader * (0.49 - peso) * 1.03, Cr = ader * (0.51 + peso) * 1.05;
    const tras = Math.min(0.80, (Math.abs(fx) * 0.55 + freia * 0.30) / Cr), Cl = Cr * Math.sqrt(1 - tras * tras), des = u > 0 ? pede : pede;
    const Ff = lim(0.5 * des * u + C.inercia * (des - k.guin) / (C.a * (0.075 + 0.075 * Math.min(1, au / 22))), -Cf, Cf), ar = Math.atan2(s - C.b * k.guin, au), Fr = -Cl * pneu(ar);
    const baixo = lim((Math.abs(u) - 1) / 4, 0, 1); s += (Ff + Fr) * h * baixo; k.guin += (C.a * Ff - C.b * Fr) / C.inercia * h * baixo; if (baixo < 1) { const m = Math.min(1, (1 - baixo) * 14 * h); k.guin += (des - k.guin) * m; s -= s * m; }
    if (Math.abs(ar) > 0.30) k.guin -= k.guin * 3.2 * h;                  // controle de estabilidade: evita rodar sozinho
    k.esterco += (lim(Math.atan2(s + C.a * k.guin, au) + 0.11 * Ff / Cf, -0.55, 0.55) - k.esterco) * Math.min(1, h * 30);
    k.vx = hx * u - hz * s; k.vz = hz * u + hx * s; k.corpo -= k.guin * h;
  }
  rumo(k) {                                                               // v, ang e desliza sao lidos da fisica: ang = para onde o carro anda, corpo = para onde aponta
    const hx = Math.sin(k.corpo), hz = Math.cos(k.corpo), u = k.vx * hx + k.vz * hz, d = u < -0.3 ? -1 : 1; k.v = d * Math.hypot(k.vx, k.vz); if (Math.abs(k.v) < 0.02) k.v = 0;
    k.ang = Math.atan2(k.vx * d + hx * 1.2, k.vz * d + hz * 1.2); k.desliza = dif(k.ang - k.corpo);
  }
  // mureta: a quina que encostou recebe a pancada, com quique e atrito
  mureta(k, p, dt) {
    const P = this.pista; k.raspa = Math.max(0, k.raspa - dt * 4); if (Math.abs(p.lat) < P.limite - 1.9) return p; const L = Math.sign(p.lat), nx = -p.tz * L, nz = p.tx * L; let fundo = 0, r = null, n = 0;
    for (const c of cantos(k)) { const l = p.lat * L + c[0] * nx + c[1] * nz - (P.limite - 0.10); if (l > fundo + 0.04) { fundo = l; r = [...c]; n = 1; } else if (r && l > fundo - 0.04) { r[0] = (r[0] * n + c[0]) / (n + 1); r[1] = (r[1] * n + c[1]) / (n + 1); n++; } }
    if (!r) return p; k.x -= nx * fundo; k.z -= nz * fundo; const v = velEm(k, r), vn = v[0] * nx + v[1] * nz; if (vn > 0) {
      const cr = nx * r[1] - nz * r[0], j = (1 + (vn > 2.5 ? CARRO.quica : 0)) * vn / (1 + cr * cr / (CARRO.inercia * CARRO.pancada)), vt = v[0] * p.tx + v[1] * p.tz, jt = lim(vt, -CARRO.atrito * j, CARRO.atrito * j); empurra(k, -nx * j - p.tx * jt, -nz * j - p.tz * jt, r);
      if (vn > 2.5) { this.ev('batida', k, { forca: vn, x: k.x + r[0], z: k.z + r[1] }); if (k.deriva && vn > 6) { k.deriva = 0; k.carga = 0; k.soltar = true; } } } k.raspa = 1; k.raspaEm = [r[0], r[1]];
    // alinha devagar com a mureta para o carro nao ficar preso de bico
    const t = Math.atan2(p.tx, p.tz), d = dif(k.corpo - t), re = Math.abs(d) > Math.PI / 2, dd = re ? dif(d - Math.PI) : d; k.corpo -= dd * Math.min(1, dt * 2.0); return P.projeta(k.x, k.z, k.i);
  }
  derruba() {
    for (const k of this.karts) if (!k.fora && Math.abs(k.lat) < this.pista.larg / 2 - 1) continue; else { const hx = Math.sin(k.corpo), hz = Math.cos(k.corpo); for (const [i, o] of this.soltos.entries()) { if (o.volta > this.t) continue; const dx = o.x - k.x, dz = o.z - k.z; if (dx * dx + dz * dz > 6) continue; const f = dx * hx + dz * hz - CARRO.cen, d = -dx * hz + dz * hx; if (Math.abs(f) > CARRO.comp + 0.25 || Math.abs(d) > CARRO.meia + 0.25 || Math.abs(k.v) < 1) continue;
      const m = { cone: 0.012, tambor: 0.05, pneu: 0.03, caixa: 0.015 }[o.tipo]; k.vx *= 1 - m; k.vz *= 1 - m; o.volta = this.t + 14; this.ev('derruba', k, { i, vx: k.vx, vz: k.vz, lado: d }); } }
  }
  resgata(k, p) { const q = this.pista.ponto(p.s, 0); Object.assign(k, { x: q.x, z: q.z, y: q.y + 1.2, ar: true, vy: 0, ang: q.ang, corpo: q.ang, vx: Math.sin(q.ang) * 5, vz: Math.cos(q.ang) * 5, v: 5, desliza: 0, guin: 0, marcha: 1, preso: 0, deriva: 0, carga: 0, alinha: 0, imune: 1.5, contramao: 0 }); this.ev('resgate', k); }
  volta(k) {
    const t = this.t - k.tVolta; k.tVolta = this.t; if (!k.melhor || t < k.melhor) k.melhor = t;
    if (k.volta >= this.voltas && !k.chegou) { k.chegou = this.t; this.ev('chegada', k); if (k === this.eu) this.fim = true; } else if (!k.chegou) this.ev('volta', k, { n: k.volta + 1, t });
  }
  sorteia(k) {
    const f = (k.pos - 1) / Math.max(1, this.karts.length - 1);
    const T = { turbo: 0.25 + f * 1.1, oleo: 1.0 - f * 0.75, pneu: k.pos === 1 ? 0 : 0.45 + f * 0.5, escudo: 0.65 - f * 0.25, buzina: 0.30 }; for (const n in T) if (this.itens[n] === false) delete T[n]; if (k.pos === 1 && T.pneu === 0 && Object.keys(T).length === 1) T.pneu = 1; let r = this.rnd() * Object.values(T).reduce((a, b) => a + b);
    for (const [n, v] of Object.entries(T)) if ((r -= v) <= 0) return n; return 'turbo';
  }
  usa(k) {
    const n = k.item; k.item = null; let coisa = null;
    if (n === 'turbo') k.turbo = Math.max(k.turbo, 1.7 * (1 + (k.d.tb - 1) * 0.5));
    if (n === 'escudo') k.escudo = 8;
    if (n === 'oleo') { const p = this.pista.ponto(k.s - 3.2, k.lat); this.coisas.push(coisa = { id: ++this.idc, tipo: 'oleo', s: k.s - 3.2, lat: k.lat, x: p.x, z: p.z, y: p.y, dono: k, ate: this.t + 28, arma: this.t + 0.4 }); }
    if (n === 'pneu') this.coisas.push(coisa = { id: ++this.idc, tipo: 'pneu', s: k.s + 2.6, lat: k.lat, i: k.i, x: k.x, z: k.z, y: k.y, dono: k, ate: this.t + 7, arma: this.t, v: Math.max(38, k.v + 13), alvo: this.karts.filter(o => o.prog > k.prog && !o.chegou).sort((a, b) => a.prog - b.prog)[0] });
    this.ev('usou', k, { item: n, coisa: coisa && { ...coisa } }); if (n === 'buzina') this.buzina(k);
  }
  acerta(k, de, t, com = '', id = 0) {
    if (k.remoto || k.imune > 0 || k.tonto > 0) return false;
    if (k.escudo > 0) { k.escudo = 0; k.imune = 0.8; this.ev('defendeu', k, { id }); return true; }
    t *= k.d.res; const seg = 0.72 + 0.28 * (1 - k.d.res); k.tonto = t; k.tontoTotal = t; k.tontoLado = de && dif(Math.atan2(k.x - de.x, k.z - de.z) - k.corpo) > 0 ? 1 : -1; k.vx *= seg; k.vz *= seg; k.imune = t + 1.6; k.turbo = 0; const perde = Math.min(3, k.moedas); k.moedas -= perde; this.ev('acertou', k, { de, perde, com, id }); return true;
  }
  anda(dt) {
    for (const c of this.coisas) {
      if (c.tipo === 'pneu') {
        c.s += c.v * dt; if (c.alvo && !c.alvo.chegou) { const g = c.alvo.prog - (c.dono.prog + 0); c.lat += lim(c.alvo.lat - c.lat, -1, 1) * dt * (Math.abs(((c.alvo.s - c.s + this.pista.L * 1.5) % this.pista.L) - this.pista.L / 2) < 30 ? 9 : 2) * (g > 0 ? 1 : 0); }
        const p = this.pista.ponto(c.s, c.lat); c.x = p.x; c.z = p.z; c.y = p.y; c.ang = p.ang;
      }
      for (const k of this.karts) if (this.t > c.arma && !(c.dono === k && (c.tipo === 'pneu' || this.t < c.arma + 1.2)) && Math.abs(k.y - c.y) < 1.4 && (k.x - c.x) ** 2 + (k.z - c.z) ** 2 < (c.tipo === 'oleo' ? 2.0 : 2.6)) if (this.acerta(k, c.dono, c.tipo === 'oleo' ? 0.95 : 1.15, c.tipo, c.id)) { c.ate = 0; break; }
    }
    this.coisas = this.coisas.filter(c => c.ate > this.t);
  }
  batidas() {                                                              // carro com carro: duas caixas viradas, impulso no ponto de contato
    const K = this.karts, C = CARRO, I = C.inercia * C.pancada; for (const k of K) k.vacuo = Math.max(0, k.vacuo - 0.025); if (this.t < 0) return;
    for (let a = 0; a < K.length; a++) for (let b = a + 1; b < K.length; b++) {
      const p = K[a], q = K[b], dx = q.x - p.x, dz = q.z - p.z, d2 = dx * dx + dz * dz; if (Math.abs(p.y - q.y) > 1.2) continue;
      if (d2 > 14) { if (d2 < 260) for (const [f, t] of [[p, q], [q, p]]) { const fx = t.x - f.x, fz = t.z - f.z, hx = Math.sin(f.ang), hz = Math.cos(f.ang), l = fx * hx + fz * hz, s = Math.abs(-fx * hz + fz * hx); if (l > 3 && s < 1.3 && f.v > 16 && t.v > 14) f.vacuo = Math.min(1, f.vacuo + 0.045); } continue; } if (this.fantasma) continue;   // vacuo: atras de outro carro o ar segura menos
      const ph = [Math.sin(p.corpo), Math.cos(p.corpo)], qh = [Math.sin(q.corpo), Math.cos(q.corpo)], cx = dx + (qh[0] - ph[0]) * C.cen, cz = dz + (qh[1] - ph[1]) * C.cen; let fundo = 9, nx = 0, nz = 0, sep = false;
      for (const [ex, ez] of [ph, [-ph[1], ph[0]], qh, [-qh[1], qh[0]]]) { const r = h => C.comp * Math.abs(h[0] * ex + h[1] * ez) + C.meia * Math.abs(-h[1] * ex + h[0] * ez), dd = cx * ex + cz * ez, o = r(ph) + r(qh) - Math.abs(dd); if (o <= 0) { sep = true; break; } if (o < fundo) { fundo = o; const g = dd < 0 ? -1 : 1; nx = ex * g; nz = ez * g; } } if (sep) continue;
      // ponto de contato: media das quinas de um que estao dentro do outro
      let sx = 0, sz = 0, n = 0; const den = (x, z, h) => Math.abs((x - h[0] * C.cen) * h[0] + (z - h[1] * C.cen) * h[1]) <= C.comp + 0.02 && Math.abs(-x * h[1] + z * h[0]) <= C.meia + 0.02; for (const c of cantos(p)) if (den(c[0] - dx, c[1] - dz, qh)) { sx += c[0]; sz += c[1]; n++; } for (const c of cantos(q)) if (den(c[0] + dx, c[1] + dz, ph)) { sx += c[0] + dx; sz += c[1] + dz; n++; } if (n) { sx /= n; sz /= n; } else { sx = dx / 2; sz = dz / 2; }
      p.x -= nx * fundo / 2; p.z -= nz * fundo / 2; q.x += nx * fundo / 2; q.z += nz * fundo / 2; const rp = [sx, sz], rq = [sx - dx, sz - dz], vp = velEm(p, rp), vq = velEm(q, rq), rvx = vp[0] - vq[0], rvz = vp[1] - vq[1], vn = rvx * nx + rvz * nz; if (vn <= 0) continue;
      const c1 = nx * rp[1] - nz * rp[0], c2 = nx * rq[1] - nz * rq[0], j = (1 + (vn > 2 ? C.quica : 0)) * vn / (2 + (c1 * c1 + c2 * c2) / I), tx = -nz, tz = nx, jt = lim((rvx * tx + rvz * tz) / 2.6, -0.22 * j, 0.22 * j), jx = nx * j + tx * jt, jz = nz * j + tz * jt; empurra(p, -jx, -jz, rp); empurra(q, jx, jz, rq); this.rumo(p); this.rumo(q);
      if (vn > 1.6) this.ev('encosto', p, { com: q, forca: vn, x: p.x + sx, z: p.z + sz });
    }
  }
  ordem() { [...this.karts].sort((a, b) => (a.chegou && b.chegou ? a.chegou - b.chegou : a.chegou ? -1 : b.chegou ? 1 : b.prog - a.prog)).forEach((k, i) => { k.pos = i + 1; }); }
  // piloto que sabe derrapar: entra na curva, segura e solta quando ela abre
  derrapa(k, e) {
    const P = this.pista, cv = d => P.curvaLinha[P.idx(k.s + d)], media = (a, b) => { let m = 0; for (let i = 0; i < 6; i++) m += cv(a + (b - a) * i / 5) / 6; return m; }; if (this.t < 0.5 || k.tonto > 0) return e;
    const y = e.dir, perto = media(1, 14), longe = media(5, 20);
    if (!k.deriva) { if (Math.abs(longe) > 0.0135 && Math.abs(perto) > 0.011 && k.v > 14 && Math.sign(-longe) === Math.sign(y) && Math.abs(y) > 0.16) { e.deriva = true; e.dir = Math.sign(y) * Math.max(0.32, Math.abs(y)); } return e; }
    const D = k.deriva, segue = Math.sign(-perto) === D && Math.abs(perto) > 0.007, falta = NIVEIS.some(n => n > k.carga && n - k.carga < 0.22) && Math.sign(-perto) === D; e.dir = lim((y * D - DERIVA[0]) / DERIVA[1], -1, 1) * D; e.deriva = (segue || falta) && Math.abs(k.lat) < P.limite - 1.6; return e;
  }
  // ---- adversarios: usam a mesma direcao do jogador ----
  // direcao facil: larga na hora certa, acelera, freia antes da curva e puxa o volante. Quem joga ainda vira, derrapa e usa os itens
  facilita(k, e, dt) {
    if (this.t < 0) { e.acel = this.t > -0.6 ? 1 : 0; return e; } if (k.chegou) return e; const a = this.pensa(k, dt);
const m = this.pista.larg / 2 - 1.2, beira = lim((Math.abs(k.lat) - m * 0.4) / (m * 0.4), 0, 1), contra = e.dir * a.dir < 0; k.ritmo = FACIL;
    if (!e.freio) { e.acel = a.freio > 0.12 ? 0 : 1; e.freio = a.freio > 0.12 ? a.freio : 0; }
    if (!e.deriva) e.dir = lim(e.dir * 0.7 * (contra ? 1 - beira : 1) + a.dir * (e.dir ? 0.45 + 0.55 * beira : 0.8), -1, 1); return e;
  }
  pensa(k, dt) {
    const P = this.pista, a = k.ia || (k.ia = { lado: 0, alvo: 0, desvio: 0, espera: 3, forca: 0.97, fase: 0 }), e = { acel: 1, freio: 0, dir: 0, deriva: false, usa: false };
    if (this.t < 0) { e.acel = this.t > -0.25 - (a.forca - 0.9) * 3 ? 1 : 0; return e; }
    const eu = this.eu, dist = eu === k || this.online ? 0 : eu.prog - k.prog; k.ritmo = eu === k ? 1 : (this.nivel * a.forca + lim(dist / 90, -1, 1) * (dist > 0 ? (this.nivel > 0.92 ? 0.075 : 0.05) : 0.05) + (k.id === this.rival ? 0.018 : 0)) * (k.chegou ? 0.8 : 1);
    // desvia de quem esta na frente e das pocas
    let quer = 0; for (const o of this.karts) if (o !== k) { const f = o.prog - k.prog; if (f > 0.5 && f < 8 + k.v * 0.2 && Math.abs(o.lat - k.lat) < 2.1 && o.v < k.v + 1) quer = o.lat > 0.5 ? -2.6 : o.lat < -0.5 ? 2.6 : (a.lado > 0 ? 2.6 : -2.6); }
    for (const c of this.coisas) if (c.tipo === 'oleo') { const q = P.projeta(c.x, c.z), f = (q.s - k.s + P.L) % P.L; if (f < 20 && Math.abs(q.lat - k.lat) < 1.8 && a.forca > 0.97) quer = q.lat > 0 ? -2.4 : 2.4; }
    a.desvio += (quer - a.desvio) * Math.min(1, dt * 2.2);
    const s = k.s + 6.5 + k.v * 0.42, mx = P.larg / 2 - 1.5, lat = lim(P.linha[P.idx(s)] + a.lado + a.desvio + Math.sin(this.t * 0.5 + a.fase) * 0.6, -mx, mx), q = P.ponto(s, lat);
    const erro = dif(Math.atan2(q.x - k.x, q.z - k.z) - k.ang); e.dir = lim(-erro * 3.1, -1, 1);
    // ponto de freada: ate que velocidade da para chegar em cada curva que vem
    const G = k.d.cu * (0.90 + 0.05 * lim(this.nivel, 0.8, 1)); let vc = 99; for (let d = 1; d < 9 + k.v * 1.25; d += 2) { const cu = Math.abs(P.curvaLinha[P.idx(k.s + d)]); if (cu > 0.012) { const den = cu - FIS.ader * G * 0.28 / FIS.vmax ** 2, v2 = den > 0.004 ? FIS.ader * G / den : 1600; vc = Math.min(vc, Math.sqrt(v2 + 2 * 17 * Math.max(0, d - 2))); } } if (k.v > vc) { e.acel = 0; e.freio = lim((k.v / vc - 1.015) * 14, 0, 1); }
    if (Math.abs(erro) > 0.55 && k.v > 12) { e.acel = 0; e.freio = 0.5; }
    if (k.id === this.rival && !k.humano && this.nivel > 0.92) this.derrapa(k, e);
    if (k.item) { a.espera -= dt; const tras = this.karts.some(o => o !== k && k.prog - o.prog > 2 && k.prog - o.prog < 14), perto = this.karts.some(o => o !== k && Math.hypot(o.x - k.x, o.z - k.z) < 8), reto = Math.abs(P.curvaLinha[P.idx(k.s + 14)]) < 0.012;
      if (a.espera <= 0 && ({ turbo: reto, oleo: tras, pneu: reto && k.pos > 1, escudo: true, buzina: perto }[k.item] || a.espera < -9)) { e.usa = true; a.espera = 1.5 + this.rnd() * 4; } }
    return e;
  }
}
