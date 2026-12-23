// Botoes que a pessoa pode trocar, no teclado e no controle, e o nome de cada um para mostrar na tela.
import { cfg, muda } from './config.js';
export const ACOES = [['acel', 'Acelerar'], ['freio', 'Frear e dar ré'], ['esq', 'Virar para a esquerda'], ['dirt', 'Virar para a direita'], ['deriva', 'Derrapar'], ['usa', 'Usar item'], ['volta', 'Voltar para a pista'], ['tras', 'Olhar para trás'], ['cam', 'Trocar a câmera'], ['fala', 'Conversar com a sala'], ['pausa', 'Pausar']];
const NOME = Object.fromEntries(ACOES), RESERVADA = /^(Escape|Tab|F\d+|Meta.*|ContextMenu|PrintScreen|)$/;
const FIXO = { ArrowUp: '↑', ArrowDown: '↓', ArrowLeft: '←', ArrowRight: '→', Space: 'Espaço', ShiftLeft: 'Shift', ShiftRight: 'Shift direito', ControlLeft: 'Ctrl', ControlRight: 'Ctrl direito', AltLeft: 'Alt', AltRight: 'Alt Gr', Enter: 'Enter', NumpadEnter: 'Enter num.', Escape: 'Esc', Backspace: 'Apagar', CapsLock: 'Caps Lock', Delete: 'Del', Insert: 'Ins', Home: 'Home', End: 'End', PageUp: 'Pg Up', PageDown: 'Pg Dn', NumpadAdd: 'Num +', NumpadSubtract: 'Num −', NumpadMultiply: 'Num *', NumpadDivide: 'Num /', NumpadDecimal: 'Num ,' };
let letras = null; navigator.keyboard?.getLayoutMap?.().then(m => { letras = m; }).catch(() => { });   // respeita o teclado da pessoa (ABNT2, AZERTY...)
export const nomeTecla = c => !c ? '' : FIXO[c] || letras?.get(c)?.toUpperCase() || c.replace(/^(Key|Digit)/, '').replace(/^Numpad/, 'Num ');
const XB = ['A', 'B', 'X', 'Y', 'LB', 'RB', 'LT', 'RT', 'View', 'Menu', 'L3', 'R3', 'Direcional ↑', 'Direcional ↓', 'Direcional ←', 'Direcional →', 'Xbox'], PS = ['X', 'Círculo', 'Quadrado', 'Triângulo', 'L1', 'R1', 'L2', 'R2', 'Create', 'Options', 'L3', 'R3', 'Direcional ↑', 'Direcional ↓', 'Direcional ←', 'Direcional →', 'PS'];
export const controle = () => [...(navigator.getGamepads?.() || [])].find(g => g?.connected) || null;
export const nomeBotao = i => (/054c|playstation|dualse|dualsh/i.test(controle()?.id || '') ? PS : XB)[i] || `Botão ${i + 1}`;
export const tecla = a => nomeTecla(cfg.teclas[a][0] || cfg.teclas[a][1]);                  // a principal, para as dicas na tela
export const dona = c => ACOES.find(([a]) => cfg.teclas[a].includes(c))?.[0];
// Troca: se a tecla ja era de outra acao, as duas trocam de lugar; nenhuma acao fica sem tecla.
export function trocaTecla(a, vaga, code) {
  if (RESERVADA.test(code)) return `${nomeTecla(code) || 'Essa tecla'} não dá para usar. Tenta outra.`;
  const T = structuredClone(cfg.teclas), antes = T[a][vaga], outra = dona(code); if (antes === code) return `${NOME[a]} já é ${nomeTecla(code)}.`;
  T[a][vaga] = code; let resto = '';
  if (outra === a) T[a][1 - vaga] = antes;
  else if (outra) { const i = T[outra].indexOf(code); T[outra][i] = antes; if (!T[outra][0] && !T[outra][1]) return `${nomeTecla(code)} é a única tecla de ${NOME[outra]}. Troca aquela primeiro.`; resto = antes ? ` ${NOME[outra]} ficou com ${nomeTecla(antes)}.` : ` ${NOME[outra]} ficou só com ${nomeTecla(T[outra][1 - i])}.`; }
  muda('teclas', T); return `${NOME[a]} agora é ${nomeTecla(code)}.${resto}`;
}
export function trocaBotao(a, i) {
  if (i === 14 || i === 15) return 'Esse lado do direcional já serve para virar. Tenta outro.';
  const B = structuredClone(cfg.botoes), antes = B[a][0], outra = Object.keys(B).find(k => k !== a && B[k].includes(i)); if (antes === i && B[a].length === 1) return `${NOME[a]} já é ${nomeBotao(i)}.`;
  B[a] = [i]; if (outra) { B[outra] = B[outra].filter(x => x !== i); if (!B[outra].length) B[outra] = [antes]; } muda('botoes', B);
  return `${NOME[a]} agora é ${nomeBotao(i)}.${outra ? ` ${NOME[outra]} ficou com ${B[outra].map(nomeBotao).join(' ou ')}.` : ''}`;
}
