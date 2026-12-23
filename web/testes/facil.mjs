// Direcao facil: sem tocar em nada nao pode ganhar sozinha, mas tem que andar bem; com quem vira, derrapa e usa item, da para vencer. node testes/facil.mjs [corridas]
import { criaPista } from '../src/pista.js'; import { Corrida } from '../src/corrida.js'; import { PISTAS, ETAPAS } from '../src/dados.js'; import { desempenho } from '../src/garagem.js';
const T = +(process.argv[2] || 10), P = 1 / 60;
const jeitos = {
  'sem tocar em nada': () => ({ dir: 0 }),
  'so usa os itens': (c, k) => ({ dir: 0, usa: !!k.item }),
  'vira mal, atrasado, e usa itens': (c, k, m) => { m.push(Math.sign(Math.round(c.pensa(k, 0).dir * 1.6))); return { dir: m.length > 18 ? m[m.length - 18] : 0, usa: !!k.item && k.item !== 'escudo' }; },
  'derrapa e usa itens': (c, k) => { const q = c.derrapa(k, c.pensa(k, 0)); return { dir: q.dir, deriva: q.deriva, usa: !!k.item }; } };
for (const e of ETAPAS) { const p = criaPista(PISTAS[e.pista]), ids = [e.rival, ...['beto', 'juju', 'bia', 'magrao', 'nair'].filter(x => x !== e.rival)]; console.log(`${e.id} (meta ${e.meta})`);
  for (const [n, f] of Object.entries(jeitos)) { let ok = 0, pos = 0, tp = 0, fora = 0, q = 0, lar = 0; for (let s = 1; s <= T; s++) { const c = new Corrida(p, [...ids.map(id => ({ id, d: undefined })).map(x => ({ id: x.id, d: desempenho() })), { id: 'leo', humano: true, d: desempenho() }], { voltas: e.voltas, nivel: e.nivel, rival: e.rival, semente: s * 77 }), k = c.eu, m = []; let g = 0;
      while (!k.chegou && g++ < 16000) { const x = { acel: 0, freio: 0, dir: 0, deriva: false, usa: false, volta: false, ...(c.t >= 0 ? f(c, k, m) : {}) }; c.facilita(k, x, P); c.passo(P, x); for (const v of c.eventos) if (v.tipo === 'turbo' && v.k === k && c.t < 0.1) lar++; c.eventos.length = 0; q++; fora += Math.abs(k.lat) > p.larg / 2; } ok += k.pos <= e.meta; pos += k.pos; tp += c.t; }
    console.log(`   ${n}: passa ${ok}/${T}, posicao media ${(pos / T).toFixed(1)}, tempo ${(tp / T).toFixed(1)} s, fora da pista ${(fora / q * 100).toFixed(1)}%`); } }
