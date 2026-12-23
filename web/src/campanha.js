// Progresso guardado neste computador: moedas, nivel do piloto, garagem, ligas e desafios.
import { ETAPAS } from './dados.js'; import { CARROS, VISUAL, TOPO, LIGAS, DESAFIOS, semPecas, precoPeca, desempenho, nivelDe, premioNivel, visualDe } from './garagem.js';
const K = 'gente-fina-kart-1', carroNovo = () => ({ pecas: semPecas(), cor: 'carmim', estampa: 'lisa', cor2: 'branca', roda: 'prata', neon: 'nenhum', chama: 'azul' });
const zero = () => ({ versao: 2, liberada: 0, estrelas: {}, tempos: {}, derrotas: {}, moedas: 0, taca: false, viu: false, xp: 0, carro: 'ferrari', carros: { ferrari: carroNovo() }, tem: { cor: ['carmim'], estampa: ['lisa'], cor2: ['branca', 'preta'], roda: ['prata'], neon: ['nenhum'], chama: ['azul'] }, liga: 0, ligas: {}, seq: 0, dia: '', corridas: 0, desafios: [], feitos: 0 });
export let prog = zero(); try { prog = arruma(JSON.parse(localStorage.getItem(K) || '{}')); } catch { /* comeca do zero */ }
function arruma(g) {                                                       // quem ja jogava antes da garagem nao perde nada
  const p = { ...zero(), ...g }; p.tem = { ...zero().tem, ...g.tem }; if (g.pecas && !g.carros) for (const [a, n] of Object.entries(g.pecas)) if (a in p.carros.ferrari.pecas) p.carros.ferrari.pecas[a] = Math.min(TOPO, Math.round(n * 5 / 3)); delete p.pecas; p.versao = 2;
  for (const id of Object.keys(p.carros)) { if (!CARROS[id]) { delete p.carros[id]; continue; } p.carros[id] = { ...carroNovo(), ...p.carros[id], pecas: { ...semPecas(), ...p.carros[id].pecas } }; } if (!p.carros[p.carro]) p.carro = 'ferrari'; p.carros.ferrari ||= carroNovo(); p.desafios = p.desafios.filter(d => DESAFIOS[d.id]); sorteiaDesafios(p); return p;
}
function sorteiaDesafios(p) { const l = Object.keys(DESAFIOS); let i = p.feitos * 5 + p.desafios.length; while (p.desafios.length < 3) { const id = l[i++ % l.length]; if (!p.desafios.some(d => d.id === id)) p.desafios.push({ id, n: 0 }); } }
export const salva = () => localStorage.setItem(K, JSON.stringify(prog)); export function zera() { prog = arruma({}); salva(); }
export const alivio = (id, liga = 0) => 0.013 * Math.min(7, prog.derrotas[id + (liga || '')] || 0);          // perdeu a mesma etapa: os adversarios aliviam um pouco
export const meuCarro = () => prog.carros[prog.carro], minhaForca = (id = prog.carro) => desempenho(id, prog.carros[id]?.pecas || semPecas()), nivel = () => nivelDe(prog.xp);
export const estilo = (id = prog.carro, prova = {}) => { const c = { ...carroNovo(), ...prog.carros[id], ...prova }, [, , hex, , , acab] = visualDe('cor', c.cor); return { carro: id, cor: hex, acab, estampa: c.estampa, cor2: visualDe('cor2', c.cor2)[2], roda: visualDe('roda', c.roda)[2], neon: visualDe('neon', c.neon)[2], chama: visualDe('chama', c.chama)[2] }; };
export const estrelasDe = (e, liga = 0) => (liga ? prog.ligas[liga]?.[e.id] : prog.estrelas[e.id]) || 0, ligaAberta = l => l === 0 || (prog.taca && l <= prog.liga + 1), etapaAberta = (i, l) => l > 0 ? ligaAberta(l) : i <= prog.liberada;
const paga = v => { if (prog.moedas < v) return false; prog.moedas -= v; return true; };
export function compraPeca(p) { const c = meuCarro(), v = precoPeca(prog.carro, c.pecas[p]); if (v === undefined || !paga(v)) return false; c.pecas[p]++; salva(); return true; }
export function compraCarro(id) { const c = CARROS[id]; if (prog.carros[id] || nivel().n < c.nivel || !paga(c.preco)) return false; prog.carros[id] = { ...carroNovo(), cor: meuCarro().cor, estampa: meuCarro().estampa, cor2: meuCarro().cor2, roda: meuCarro().roda, neon: meuCarro().neon, chama: meuCarro().chama }; prog.carro = id; salva(); return true; }
export function usaCarro(id) { if (!prog.carros[id]) return false; prog.carro = id; salva(); return true; }
export function poeVisual(tipo, id) { const x = VISUAL[tipo].l.find(v => v[0] === id); if (!x) return false; if (!prog.tem[tipo].includes(id)) { if (nivel().n < x[4] || !paga(x[3])) return false; prog.tem[tipo].push(id); } meuCarro()[tipo] = id; salva(); return true; }
// fim da corrida: soma premios um por um, para a tela mostrar
export function conclui(i, pos, moedas, tempo, st = {}, liga = 0) {
  const e = ETAPAS[i], L = LIGAS[liga], passou = pos <= e.meta, est = passou ? Math.max(1, 4 - pos) : 0, antes = nivel(), ganhos = [], soma = (nome, v) => { v = Math.round(v); if (v > 0) { ganhos.push([nome, v]); prog.moedas += v; } return v; }, chave = e.id + (liga || ''), hoje = new Date().toLocaleDateString('sv');
  const premio = soma(`${pos}º lugar${liga ? `, liga ${L.nome}` : ''}`, (e.premio[pos - 1] || 10) * L.premio); soma('Moedas da pista', moedas * (1 + 0.5 * liga)); prog.corridas++;
  prog.seq = pos === 1 ? prog.seq + 1 : 0; if (prog.seq > 1) soma(`${prog.seq} vitórias seguidas`, premio * Math.min(0.5, 0.1 * prog.seq)); if (pos <= 3 && prog.dia !== hoje) { prog.dia = hoje; soma('Primeiro pódio do dia', 100); } if (st.limpa) soma('Corrida limpa', 25 * L.premio); if (tempo && prog.tempos[chave] && tempo < prog.tempos[chave]) soma('Recorde teu', 30 * L.premio);
  if (tempo && (!prog.tempos[chave] || tempo < prog.tempos[chave])) prog.tempos[chave] = tempo; prog.derrotas[chave] = passou ? 0 : (prog.derrotas[chave] || 0) + 1;
  if (liga) { const g = prog.ligas[liga] ||= {}; g[e.id] = Math.max(g[e.id] || 0, est); } else prog.estrelas[e.id] = Math.max(prog.estrelas[e.id] || 0, est);
  const nova = !liga && passou && prog.liberada === i; if (nova) prog.liberada = i + 1; const taca = !liga && passou && i === ETAPAS.length - 1 && !prog.taca; if (!liga && passou && i === ETAPAS.length - 1) prog.taca = true;
  let subiu = 0; if (liga && liga === prog.liga + 1 && ETAPAS.every(x => prog.ligas[liga]?.[x.id])) { prog.liga = liga; subiu = liga; soma(`Liga ${L.nome} vencida`, 400 * L.premio); }
  const { prontos, andam, xp, agora, abre } = premia(soma, st, pos, antes, liga);
  salva(); return { premio, moedas, passou, est, nova, taca, liga, subiu, ganhos, total: ganhos.reduce((a, g) => a + g[1], 0), xp, antes, agora, prontos, andam, abre };
}
function premia(soma, st, pos, antes, liga) {
  // desafios
  const feito = { ...st, vence: pos === 1 ? 1 : 0, podio: pos <= 3 ? 1 : 0, limpa: st.limpa ? 1 : 0 }, prontos = [], andam = []; let xp = 40 + Math.max(0, 7 - pos) * 18 * (1 + 0.35 * liga);
  prog.desafios = prog.desafios.filter(d => { const D = DESAFIOS[d.id]; d.n = Math.min(D.n, d.n + (feito[d.id] || 0)); if (d.n >= D.n) { prontos.push(D.texto); soma('Desafio cumprido', D.m * (1 + 0.4 * liga)); xp += 70; prog.feitos++; return false; } andam.push({ ...D, tem: d.n }); return true; }); sorteiaDesafios(prog);
  prog.xp += Math.round(xp); const agora = nivel(); for (let n = antes.n + 1; n <= agora.n; n++) soma(`Chegou ao nível ${n}`, premioNivel(n));
  const abre = agora.n > antes.n ? [...Object.values(CARROS).filter(c => c.nivel > antes.n && c.nivel <= agora.n).map(c => `carro ${c.nome}`), ...Object.values(VISUAL).flatMap(v => v.l.filter(x => x[4] > antes.n && x[4] <= agora.n).map(x => `${v.nome.toLowerCase()} ${x[1].toLowerCase()}`))] : [];
  return { prontos, andam, xp: Math.round(xp), agora, abre };
}
// corrida com amigos: paga pela quantidade de gente que ficou para tras
export function concluiOnline(pos, n, gente, moedas, st = {}) {
  const antes = nivel(), ganhos = [], soma = (nome, v) => { v = Math.round(v); if (v > 0) { ganhos.push([nome, v]); prog.moedas += v; } return v; }, hoje = new Date().toLocaleDateString('sv'); prog.corridas++;
  soma(`${pos}º lugar`, 40 + (n - pos) * 22); soma('Moedas da pista', moedas); if (gente > 1) soma(`Correu com ${gente - 1} amigo${gente > 2 ? 's' : ''}`, 25 * (gente - 1)); if (pos <= 3 && gente > 1 && prog.dia !== hoje) { prog.dia = hoje; soma('Primeiro pódio do dia', 100); } if (st.limpa) soma('Corrida limpa', 25);
  const p = premia(soma, st, pos, antes, 0); salva(); return { ...p, ganhos, antes, moedas, subiu: 0, total: ganhos.reduce((a, g) => a + g[1], 0) };
}
