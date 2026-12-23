import test from 'node:test'; import assert from 'node:assert/strict';
import { criaPista } from '../src/pista.js'; import { Corrida } from '../src/corrida.js'; import { PISTAS, ETAPAS } from '../src/dados.js';
const ids = ['beto', 'juju', 'bia', 'magrao', 'nair'];
for (const [id, d] of Object.entries(PISTAS)) test(`pista ${id}: tamanho, curvas e distancia entre trechos`, t => {
  const p = criaPista(d); let raio = 1e9, perto = 1e9, sub = 0;
  for (let i = 0; i < p.N; i++) { raio = Math.min(raio, 1 / Math.max(1e-6, Math.abs(p.curva[i]))); sub = Math.max(sub, Math.abs(p.y[(i + 1) % p.N] - p.y[i]) / p.passo); for (let j = i + 50; j < p.N - 50 + Math.min(0, i); j++) { if (p.N - (j - i) < 50) break; perto = Math.min(perto, Math.hypot(p.x[i] - p.x[j], p.z[i] - p.z[j])); } }
  t.diagnostic(`${Math.round(p.L)} m, raio minimo ${raio.toFixed(1)}, trechos a ${perto.toFixed(1)} m, rampa ${sub.toFixed(2)}, limite ${p.limite}`);
  assert.ok(raio > p.limite + 1, 'curva fechada demais para a mureta de dentro'); assert.ok(perto > p.limite * 2 + 4, 'trechos encostando'); assert.ok(p.L > 550 && p.L < 1100);
  for (const s of [0, 33, p.L / 2, p.L - 1]) for (const l of [-5, 0, 5]) { const q = p.ponto(s, l), r = p.projeta(q.x, q.z); assert.ok(Math.abs(r.lat - l) < 0.35, `lat ${l} virou ${r.lat}`); assert.ok(Math.abs(r.s - s) < 1.2 || Math.abs(r.s - s) > p.L - 1.2); }
});
for (const e of ETAPAS) test(`corrida ${e.id}: todos terminam`, t => {
  const p = criaPista(PISTAS[e.pista]); let ganhos = 0, vence = {}, tempos = [], cont = {};
  for (let sem = 1; sem <= 6; sem++) {
    const c = new Corrida(p, [...ids.map(id => ({ id })), { id: 'leo', humano: false }], { voltas: e.voltas, nivel: e.nivel, rival: e.rival, semente: sem }); c.eu = c.karts[5];
    let n = 0; while (c.karts.some(k => !k.chegou) && n++ < 60 * 260) { c.passo(1 / 60, {}); for (const v of c.eventos) cont[v.tipo] = (cont[v.tipo] || 0) + 1; c.eventos.length = 0; for (const k of c.karts) assert.ok(Number.isFinite(k.x + k.z + k.v + k.y), 'numero invalido'); }
    assert.ok(c.karts.every(k => k.chegou), 'alguem nao terminou'); const o = [...c.karts].sort((a, b) => a.chegou - b.chegou); vence[o[0].id] = (vence[o[0].id] || 0) + 1; tempos.push(o[0].chegou); if (c.eu.pos <= e.meta) ganhos++;
    assert.ok(o[5].chegou - o[0].chegou < 30, 'pelotao espalhado demais');
  }
  t.diagnostic(`tempo ${(tempos.reduce((a, b) => a + b) / 6).toFixed(1)} s, venceu ${JSON.stringify(vence)}, piloto neutro bateu a meta ${ganhos}/6, eventos ${JSON.stringify(cont)}`);
  assert.ok((cont.resgate || 0) < 12, 'muita gente presa');
});
