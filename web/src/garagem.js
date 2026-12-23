// Garagem: carros, pecas, cores, ligas e desafios. So dados e contas, sem desenho.
export const CARROS = {
  ferrari:  { nome: 'Ferrari 458', tipo: 'Conversível', texto: 'Equilibrada. Boa em tudo, e o ronco já vale a volta.', preco: 0, nivel: 1, fator: 1.0, vm: 1.000, ac: 1.00, cu: 1.000, tb: 1.00, gr: 0.00 },
  porsche:  { nome: 'Porsche 911', tipo: 'Esportivo', texto: 'Arranca como ninguém. Na curva, pede braço.', preco: 1100, nivel: 3, fator: 1.3, vm: 1.016, ac: 1.12, cu: 0.985, tb: 1.05, gr: 0.02 },
  urus:     { nome: 'Lamborghini Urus', tipo: 'Utilitário esportivo', texto: 'Alta e firme. Corta caminho pela grama sem dó.', preco: 3000, nivel: 6, fator: 1.5, vm: 1.012, ac: 1.08, cu: 1.025, tb: 1.05, gr: 0.20 },
  quero:    { nome: 'Quero-Quero', tipo: 'Pista', texto: 'Leve e grudado no chão. Freia tarde e sai antes.', preco: 6800, nivel: 10, fator: 1.9, vm: 1.020, ac: 1.12, cu: 1.070, tb: 1.10, gr: 0.00 },
  carancho: { nome: 'Carancho', tipo: 'Hiperesportivo', texto: 'O mais rápido da rua. O nitro dele demora a acabar.', preco: 15000, nivel: 15, fator: 2.4, vm: 1.045, ac: 1.16, cu: 1.050, tb: 1.25, gr: 0.02 },
  f1:       { nome: 'Fórmula 1', tipo: 'O topo', texto: 'Nada anda junto. Só não inventa de pisar na grama.', preco: 28000, nivel: 20, fator: 3.0, vm: 1.062, ac: 1.24, cu: 1.105, tb: 1.25, gr: -0.06 },
};
export const PECAS = {
  motor: { nome: 'Motor', texto: 'Mais velocidade no fim da reta' }, cambio: { nome: 'Câmbio', texto: 'Arranca melhor e troca marcha mais rápido' }, pneus: { nome: 'Pneus', texto: 'Seguram mais na curva' },
  suspensao: { nome: 'Suspensão', texto: 'Curva mais firme e menos perda na grama' }, turbo: { nome: 'Turbo', texto: 'O turbo da derrapagem dura mais' }, lataria: { nome: 'Lataria', texto: 'Sente menos as pancadas e os itens' },
};
export const TOPO = 5, PRECOS = [70, 150, 320, 600, 1000];
export const semPecas = () => ({ motor: 0, cambio: 0, pneus: 0, suspensao: 0, turbo: 0, lataria: 0 });
export const precoPeca = (carro, n) => n >= TOPO ? undefined : Math.round(PRECOS[n] * CARROS[carro].fator / 10) * 10;
// o que o carro faz de verdade na pista: tudo multiplica a fisica base
export function desempenho(carro = 'ferrari', p = semPecas()) { const c = CARROS[carro]; return { vm: c.vm * (1 + 0.012 * p.motor), ac: c.ac * (1 + 0.028 * p.cambio + 0.008 * p.motor), cu: c.cu * (1 + 0.016 * p.pneus + 0.010 * p.suspensao), tb: c.tb * (1 + 0.08 * p.turbo), gr: c.gr + 0.025 * p.suspensao + 0.012 * p.pneus, res: 1 - 0.09 * p.lataria, troca: 1 - 0.10 * p.cambio }; }
export const BASE = desempenho();
export function pontos(d) { return Math.round(300 + (d.vm - 1) * 2600 + (d.ac - 1) * 420 + (d.cu - 1) * 1500 + (d.tb - 1) * 140 + d.gr * 110 + (1 - d.res) * 70); }
export const classe = n => n < 345 ? 'D' : n < 430 ? 'C' : n < 540 ? 'B' : n < 660 ? 'A' : 'S';
export const barras = d => [['Velocidade', (d.vm - 0.94) / 0.18], ['Arrancada', (d.ac - 0.80) / 0.62], ['Curva', (d.cu - 0.90) / 0.31], ['Turbo', (d.tb - 0.70) / 1.10], ['Fora da pista', (d.gr + 0.10) / 0.50]].map(([n, v]) => [n, Math.max(0.04, Math.min(1, v))]);
// ---------- visual: [id, nome, cor, preco, nivel do piloto, acabamento] ----------
export const VISUAL = {
  cor: { nome: 'Pintura', l: [['carmim', 'Carmim', '#a3202c', 0, 1, 'metal'], ['branco', 'Branco', '#e9ebee', 40, 1, 'metal'], ['preto', 'Preto', '#101114', 40, 1, 'metal'], ['azul', 'Azul Lagoa', '#123f9e', 60, 1, 'metal'], ['amarelo', 'Amarelo', '#f2b705', 60, 2, 'metal'], ['laranja', 'Laranja', '#e4570f', 60, 2, 'metal'], ['verde', 'Verde Mate', '#3c5a2c', 90, 3, 'fosco'], ['grafite', 'Grafite fosco', '#33363b', 120, 4, 'fosco'], ['ciano', 'Ciano', '#0fa3b8', 120, 5, 'metal'], ['rosa', 'Rosa choque', '#d81e74', 160, 6, 'metal'], ['roxo', 'Roxo perolado', '#4b1fa0', 260, 7, 'perola'], ['camaleao', 'Camaleão', '#0c6b57', 420, 9, 'perola'], ['ouro', 'Ouro', '#c48a1c', 700, 12, 'cromo'], ['cromo', 'Cromado', '#c9ced6', 900, 14, 'cromo']] },
  estampa: { nome: 'Estampa', l: [['lisa', 'Lisa', '', 0, 1, 'e-lisa'], ['faixas', 'Faixas de corrida', '', 80, 2, 'e-faixas'], ['duas', 'Duas cores', '', 100, 2, 'e-duas'], ['degrade', 'Degradê', '', 140, 3, 'e-degrade'], ['raio', 'Raio', '', 180, 4, 'e-raio'], ['xadrez', 'Xadrez', '', 200, 5, 'e-xadrez'], ['camuflado', 'Camuflado', '', 240, 6, 'e-camuflado'], ['respingo', 'Respingo', '', 280, 7, 'e-respingo'], ['chamas', 'Chamas', '', 360, 8, 'e-chamas'], ['carbono', 'Fibra de carbono', '', 480, 10, 'e-carbono']] },
  cor2: { nome: 'Cor da estampa', l: [['branca', 'Branca', '#f1f2f4', 0, 1], ['preta', 'Preta', '#0d0e11', 0, 1], ['amarela', 'Amarela', '#ffc21a', 40, 2], ['vermelha', 'Vermelha', '#c8141e', 40, 2], ['azul', 'Azul', '#1a56d6', 40, 3], ['verde', 'Verde limão', '#8fe01e', 60, 4], ['laranja', 'Laranja', '#ff6a13', 60, 5], ['rosa', 'Rosa', '#ff3d9a', 80, 6], ['dourada', 'Dourada', '#d9a32c', 200, 9]] },
  roda: { nome: 'Rodas', l: [['prata', 'Prata', '', 0, 1], ['preta', 'Preta', '#15161a', 60, 1], ['bronze', 'Bronze', '#8a5a2b', 100, 3], ['branca', 'Branca', '#eceff2', 100, 4], ['vermelha', 'Vermelha', '#b3161f', 140, 5], ['dourada', 'Dourada', '#d6a02a', 260, 9]] },
  neon: { nome: 'Neon', l: [['nenhum', 'Sem neon', '', 0, 1], ['azul', 'Azul', '#1f8bff', 120, 2], ['rosa', 'Rosa', '#ff2a9a', 120, 3], ['verde', 'Verde', '#22ff7a', 120, 4], ['roxo', 'Roxo', '#9a3cff', 160, 5], ['laranja', 'Laranja', '#ff7a18', 160, 6], ['gelo', 'Gelo', '#bfeaff', 260, 8], ['arco', 'Arco-íris', 'arco', 600, 11]] },
  chama: { nome: 'Fogo do nitro', l: [['azul', 'Azul', '#5a86ff', 0, 1], ['laranja', 'Laranja', '#ff7a1c', 90, 2], ['verde', 'Verde', '#3cff8a', 150, 5], ['rosa', 'Rosa', '#ff4fc0', 150, 6], ['branca', 'Branca', '#dfe9ff', 300, 10]] },
};
export const visualDe = (tipo, id) => VISUAL[tipo].l.find(x => x[0] === id) || VISUAL[tipo].l[0];
// ---------- nivel do piloto ----------
export const xpDo = n => 130 + 85 * (n - 1);                                              // quanto falta do nivel n para o n + 1
export function nivelDe(xp) { let n = 1; while (xp >= xpDo(n)) { xp -= xpDo(n); n++; } return { n, tem: xp, pede: xpDo(n) }; }
export const premioNivel = n => 60 + 20 * n;
// ---------- ligas: mesmas pistas, adversarios com carro melhor e premio maior ----------
export const LIGAS = [{ nome: 'Bairro', premio: 1, d: {} }, { nome: 'Bronze', premio: 1.6, d: { vm: 1.016, ac: 1.06, cu: 1.018 } }, { nome: 'Prata', premio: 2.4, d: { vm: 1.034, ac: 1.12, cu: 1.040 } }, { nome: 'Ouro', premio: 3.4, d: { vm: 1.054, ac: 1.18, cu: 1.066 } }, { nome: 'Lenda', premio: 5, d: { vm: 1.076, ac: 1.26, cu: 1.098 } }];
// ---------- desafios: tres por vez ----------
export const DESAFIOS = {
  derrapa: { texto: 'Derrapa por 60 segundos no total', n: 60, m: 120 }, rosa: { texto: 'Solta 8 turbos rosa', n: 8, m: 140 }, acerta: { texto: 'Acerta 5 adversários com itens', n: 5, m: 140 }, vence: { texto: 'Vence 3 corridas', n: 3, m: 200 }, podio: { texto: 'Chega 4 vezes entre os três', n: 4, m: 130 }, moeda: { texto: 'Pega 40 moedas na pista', n: 40, m: 120 },
  faixa: { texto: 'Passa em 15 faixas de nitro', n: 15, m: 110 }, capa: { texto: 'Segura 2 pancadas com a capa', n: 2, m: 130 }, limpa: { texto: 'Termina 1 corrida sem raspar na mureta', n: 1, m: 180 }, passa: { texto: 'Ultrapassa 20 carros', n: 20, m: 130 }, item: { texto: 'Usa 12 itens', n: 12, m: 100 }, largada: { texto: 'Faz 2 largadas perfeitas', n: 2, m: 140 },
};
