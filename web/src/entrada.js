// Teclado, controle e toque viram a mesma entrada.
const t = {}, um = { usa: false, pausa: false, volta: false, cam: false, fala: false }; export const toque = { dir: 0, deriva: false, freio: false, usa: false, ativo: false };
import { cfg, aoMudar } from './config.js'; let MAPA = {}; const monta = () => { MAPA = { ShiftRight: 'deriva' }; for (const a in cfg.teclas) for (const c of cfg.teclas[a]) if (c) MAPA[c] = a; MAPA.Escape = 'pausa'; for (const k in t) t[k] = false; }; monta(); aoMudar(k => { if (k === 'teclas') monta(); }); export const ehDoJogo = c => estado.jogando && c in MAPA;
export const estado = { jogando: false };
export function vibra(forte, fraco, ms) { const g = [...(navigator.getGamepads?.() || [])].find(Boolean); g?.vibrationActuator?.playEffect?.('dual-rumble', { duration: ms, strongMagnitude: Math.min(1, forte), weakMagnitude: Math.min(1, fraco) }).catch(() => { }); }
addEventListener('keydown', e => { const m = MAPA[e.code]; if (!m || e.defaultPrevented || e.target?.tagName === 'INPUT') return; if (estado.jogando) { e.preventDefault(); if (!e.repeat && m in um) um[m] = true; } t[m] = true; });
addEventListener('keyup', e => { const m = MAPA[e.code]; if (m) t[m] = false; }); addEventListener('blur', () => { for (const k in t) t[k] = false; });
let gp = {}; export function le() {
  const B = a => cfg.botoes[a].some(i => b(i));
  const g = [...(navigator.getGamepads?.() || [])].find(Boolean), b = i => g?.buttons[i]?.pressed; let gx = 0; if (g) { gx = Math.abs(g.axes[0]) > 0.14 ? g.axes[0] : (b(15) ? 1 : 0) - (b(14) ? 1 : 0); for (const n of ['usa', 'pausa', 'volta', 'cam']) for (const i of cfg.botoes[n]) { if (b(i) && !gp[i]) um[n] = true; gp[i] = b(i); } }
  if (toque.usa) { um.usa = true; toque.usa = false; }
  const r = { acel: t.acel || B('acel') || (toque.ativo && !toque.freio) ? 1 : 0, freio: t.freio || B('freio') || toque.freio ? 1 : 0, dir: Math.max(-1, Math.min(1, (t.dirt ? 1 : 0) - (t.esq ? 1 : 0) + gx + toque.dir)), deriva: !!(t.deriva || B('deriva') || toque.deriva), tras: !!(t.tras || B('tras') || toque.tras), usa: um.usa, volta: um.volta, pausa: um.pausa, cam: um.cam, fala: um.fala }; um.usa = um.volta = um.pausa = um.cam = um.fala = false; return r;
}
