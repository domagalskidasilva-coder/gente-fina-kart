// Corrida online: conversa com o servidor de salas e mantem os carros dos outros no lugar certo.
import { fecha, abre } from './pacote.js';
export const VERSAO = 2; const K = 'gfk-rede', agoraLocal = () => performance.now();
export const online = { nome: '', pers: 'leo', servidor: '' }; try { Object.assign(online, JSON.parse(globalThis.localStorage?.getItem(K) || '{}')); } catch { /* fica o padrao */ }
export const guardaOnline = o => { Object.assign(online, o); globalThis.localStorage?.setItem(K, JSON.stringify(online)); };
export class Rede {
  constructor(url, ao = {}) { this.url = url; this.ao = ao; this.dif = 0; this.melhor = 1e9; this.rtt = 0; this.sala = null; this.eu = 0; this.c = null; this.envio = 0; }
  liga() { return new Promise((ok, erro) => { let ws; try { ws = new WebSocket(this.url); } catch { erro(new Error('endereco')); return; } this.ws = ws; ws.binaryType = 'arraybuffer'; const tarde = setTimeout(() => { erro(new Error('demorou')); ws.close(); }, 7000);
    ws.onopen = () => { clearTimeout(tarde); this.abriu = true; this.pulso(); let n = 0; const r = () => { this.pulso(); this.rel = setTimeout(r, ++n < 8 ? 180 : 2500); }; r(); ok(this); }; ws.onerror = () => { clearTimeout(tarde); erro(new Error('fora do ar')); };
    ws.onclose = () => { clearTimeout(this.rel); if (this.abriu && !this.fechou) this.ao.caiu?.(); }; ws.onmessage = e => { if (typeof e.data === 'string') this.recebe(JSON.parse(e.data)); else this.posicoes(e.data); }; }); }
  manda(o) { if (this.ws?.readyState === 1) this.ws.send(JSON.stringify(o)); } pulso() { this.manda({ t: 'ping', a: agoraLocal() }); } sai() { this.fechou = true; this.manda({ t: 'sai' }); clearTimeout(this.rel); this.ws?.close(); }
  agora() { return agoraLocal() + this.dif; }                                // hora do servidor em ms
  recebe(o) {
    if (o.t === 'pong') { const rtt = agoraLocal() - o.a; this.rtt = this.rtt ? this.rtt * 0.8 + rtt * 0.2 : rtt; if (rtt < this.melhor + 4) { const d = o.s + rtt / 2 - agoraLocal(); this.dif = this.melhor > 1e8 ? d : this.dif + (d - this.dif) * 0.3; this.melhor = Math.min(this.melhor, rtt); } this.melhor += 0.4; return; }
    if (o.t === 'sala') { this.sala = o; if (o.eu) this.eu = o.eu; if (this.c) this.donos(); } if (o.t === 'saiu' && this.vagas) { for (const v of this.vagas) if (v.dono === o.id) { v.dono = 0; v.robo = true; } this.donos(); }
    if (o.t === 'ev') { this.evento(o); return; } this.ao[o.t]?.(o);
  }
  // ---------- durante a corrida ----------
  monta(c, vagas) { this.c = c; this.vagas = vagas; this.ini = 0; c.online = true; c.idc = (vagas.findIndex(v => v.dono === this.eu) + 1) * 100000; for (const [i, k] of c.karts.entries()) { k.vaga = i; k.rede = null; } this.donos(); }
  donos() { if (!this.c) return; const chefe = this.sala?.dono === this.eu; for (const k of this.c.karts) { const v = this.vagas[k.vaga]; k.remoto = v.dono ? v.dono !== this.eu : !chefe; k.humano = !v.robo; if (!k.remoto && v.robo && !k.ia) k.ia = { lado: 0, alvo: 0, desvio: 0, espera: 3, forca: 0.98, fase: k.vaga }; } }
  larga(em) { this.ini = em; } tempo() { return this.ini ? (this.agora() - this.ini) / 1000 - 3.6 : -3.6; }
  posicoes(b) { if (!this.c) return; const { l } = abre(b); for (const s of l) { const k = this.c.karts[s.i]; if (!k?.remoto || !Number.isFinite(s.x + s.z + s.y) || (k.rede && s.t <= k.rede.t)) continue; const a = k.rede, q = a ? s.t - a.t : 0; s.curva = -s.guin; s.puxa = 0; if (q > 0.02 && q < 0.4) { const v0 = Math.hypot(a.vx, a.vz), v1 = Math.hypot(s.vx, s.vz), lim = (v, m) => Math.max(-m, Math.min(m, v)); if (v0 > 4 && v1 > 4) { const d = Math.atan2(s.vx, s.vz) - Math.atan2(a.vx, a.vz), w = lim(Math.atan2(Math.sin(d), Math.cos(d)) / q, 1.6); s.curva = a.curva * 0.35 + w * 0.65; } s.puxa = lim((v1 - v0) / q, 14); } k.rede = s; k.novo = true; } }
  depois(dt) {                                                             // chamado a cada passo: conta o que os meus carros fizeram e manda a posicao deles
    const c = this.c; if (!c) return; for (const v of c.eventos) { const k = v.k; if (!k || k.remoto || v.rede) continue; if (v.tipo === 'usou') { const x = v.coisa; this.manda({ t: 'ev', e: 'usou', i: k.vaga, item: v.item, em: c.t, id: x?.id || 0, s: x?.s ?? k.s, lat: x?.lat ?? k.lat, v: x?.v || 0, alvo: x?.alvo ? x.alvo.vaga : -1 }); } else if (v.tipo === 'acertou') this.manda({ t: 'ev', e: 'acertou', i: k.vaga, de: v.de ? v.de.vaga : -1, com: v.com, id: v.id || 0, em: c.t, perde: v.perde }); else if (v.tipo === 'defendeu') this.manda({ t: 'ev', e: 'defendeu', i: k.vaga, id: v.id || 0, em: c.t }); else if (v.tipo === 'chegada') this.manda({ t: 'ev', e: 'chegada', i: k.vaga, tempo: k.chegou, em: c.t }); }
    this.envio -= dt; if (this.envio > 0) return; this.envio = 0.05; const l = c.karts.filter(k => !k.remoto).map(k => [k.vaga, k]); if (l.length && this.ws?.readyState === 1 && this.ws.bufferedAmount < 20000) this.ws.send(fecha(c.t, l));
  }
  evento(o) {
    const c = this.c, k = c?.karts[o.i]; if (!k?.remoto) return; const de = c.karts[o.de] || null, tira = () => { if (o.id) c.coisas = c.coisas.filter(x => x.id !== o.id); };
    if (o.e === 'usou') c.usouLonge(k, o); else if (o.e === 'acertou') { tira(); c.ev('acertou', k, { de, com: o.com, perde: o.perde, rede: true }); if (de === c.eu) c.st.acerta++; } else if (o.e === 'defendeu') { tira(); c.ev('defendeu', k, { rede: true }); } else if (o.e === 'chegada') { k.chegou = o.tempo; c.ev('chegada', k, { rede: true }); }
  }
}
