// Configuracoes guardadas neste computador. Quem precisa de uma delas escuta com aoMudar.
const K = 'gfk-config';
const TECLAS = { acel: ['KeyW', 'ArrowUp'], freio: ['KeyS', 'ArrowDown'], esq: ['KeyA', 'ArrowLeft'], dirt: ['KeyD', 'ArrowRight'], deriva: ['Space', 'ShiftLeft'], usa: ['KeyE', 'ControlLeft'], volta: ['KeyR', ''], tras: ['KeyC', ''], cam: ['KeyV', ''], fala: ['Enter', ''], pausa: ['KeyP', ''] };   // Esc sempre pausa
const BOTOES = { acel: [7, 0], freio: [6, 1], deriva: [5, 4], usa: [2, 3], volta: [8], tras: [11], cam: [12], pausa: [9] };
export const PADRAO = { geral: 35, motor: 80, efeitos: 80, musica: 55, qualidade: 'auto', sombra: 'normal', desfoque: 50, brilho: true, camera: 'normal', tremor: 60, hud: 100, fps: false, nivel: 'normal', sensib: 50, ajuda: false, vibra: true, direcao: 'normal', chat: true, painel: 'carro', teclas: TECLAS, botoes: BOTOES };
export const cfg = { ...PADRAO }; try { const g = JSON.parse(localStorage.getItem(K) || '{}'); for (const k in PADRAO) if (typeof g[k] === typeof PADRAO[k]) cfg[k] = g[k]; } catch { /* comeca no padrao */ }
const inteiro = (o, base, vale) => o && Object.keys(base).every(a => Array.isArray(o[a]) && o[a].length && o[a].some(x => x !== '') && o[a].every(vale));   // guardado estragado volta ao padrao
if (!inteiro(cfg.teclas, TECLAS, (x, i) => typeof x === 'string' && i < 2)) cfg.teclas = TECLAS; if (!inteiro(cfg.botoes, BOTOES, x => Number.isInteger(x) && x >= 0)) cfg.botoes = BOTOES;
const escuta = []; export const aoMudar = f => { escuta.push(f); };
export function muda(k, v) { cfg[k] = v; try { localStorage.setItem(K, JSON.stringify(cfg)); } catch { /* sem espaco: vale so agora */ } for (const f of escuta) f(k, v); }
const pc = v => `${v}%`;
export const CAMERAS = [['perto', 'Perto'], ['normal', 'Normal'], ['longe', 'Longe'], ['capo', 'No capô'], ['dentro', 'Dentro do carro']];
export const ABAS = {
  Som: [['geral', 'Volume geral', pc], ['motor', 'Motor', pc], ['efeitos', 'Batidas, pneu e nitro', pc], ['musica', 'Música', pc]],
  Gráficos: [['qualidade', 'Qualidade', [['auto', 'Automática'], ['baixa', 'Baixa'], ['media', 'Média'], ['alta', 'Alta']]], ['sombra', 'Sombras', [['nao', 'Sem'], ['normal', 'Normais'], ['nitida', 'Nítidas']]], ['desfoque', 'Desfoque de velocidade', pc], ['brilho', 'Brilho das luzes', [[true, 'Ligado'], [false, 'Desligado']]]],
  Exibição: [['camera', 'Câmera', CAMERAS], ['tremor', 'Tremor da câmera', pc], ['hud', 'Tamanho do painel', pc, 70, 130], ['painel', 'Velocímetro', [['carro', 'Do carro'], ['simples', 'Simples']]], ['fps', 'Mostrar quadros por segundo', [[true, 'Sim'], [false, 'Não']]]],
  Jogabilidade: [['nivel', 'Dificuldade', [['facil', 'Fácil'], ['normal', 'Normal'], ['dificil', 'Difícil']]], ['direcao', 'Direção', [['facil', 'Fácil'], ['normal', 'Normal']]], ['sensib', 'Resposta do volante', pc], ['ajuda', 'Ajuda para fazer a curva', [[true, 'Ligada'], [false, 'Desligada']]], ['vibra', 'Vibração do controle', [[true, 'Ligada'], [false, 'Desligada']]], ['chat', 'Conversa com a sala', [[true, 'Mostrar'], [false, 'Esconder']]]],
  Controles: [],
};
