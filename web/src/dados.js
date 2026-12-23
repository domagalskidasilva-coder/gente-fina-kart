// Pistas, elenco e campanha. Pontos da pista: [x, z, altura].
export const PISTAS = {
  bairro: { nome: 'Volta do Bairro', tema: 'bairro', largura: 14.5, acostamento: 4.5,
    pontos: [[0, 0], [0, 70], [-6, 130], [-45, 166], [-96, 152], [-112, 106], [-88, 64], [-97, 18], [-140, -12], [-152, -66], [-112, -106], [-52, -102], [-9, -62]],
    turbos: [[0.04, 0], [0.62, -2.5]], caixas: [0.17, 0.47, 0.80], moedas: [0.09, 0.30, 0.55, 0.70, 0.92] },
  serra: { nome: 'Descida da Serra', tema: 'serra', largura: 13.5, acostamento: 3.6,
    pontos: [[0, 0, 0], [8, 68, 3], [44, 124, 8], [108, 140, 14], [152, 102, 19], [134, 48, 21], [86, 24, 20], [80, -28, 15], [130, -58, 13], [142, -118, 9], [92, -154, 6], [30, -138, 3], [-2, -92, 1], [-6, -44, 0]],
    turbos: [[0.05, 0], [0.33, 2], [0.60, 0]], caixas: [0.14, 0.42, 0.73], moedas: [0.08, 0.24, 0.52, 0.66, 0.88] },
  praia: { nome: 'Beira-Mar', tema: 'praia', largura: 14, acostamento: 5,
    pontos: [[0, 0, 0], [0, 78, 0], [28, 134, 1], [84, 150, 2], [122, 116, 2], [112, 70, 1], [142, 30, 3], [192, 18, 4], [218, -28, 3], [192, -78, 1], [134, -84, 0], [92, -44, 1], [50, -58, 2], [42, -110, 1], [4, -128, 0], [-22, -84, 0], [-10, -38, 0]],
    turbos: [[0.05, -2], [0.40, 0], [0.86, 2]], caixas: [0.15, 0.45, 0.76], moedas: [0.10, 0.27, 0.36, 0.60, 0.92] },
  centro: { nome: 'Centro à Noite', tema: 'centro', largura: 13, acostamento: 2.6,
    pontos: [[0, 0], [0, 66], [2, 112], [30, 136], [72, 136], [94, 158], [98, 200], [128, 222], [168, 206], [176, 162], [152, 128], [154, 88], [180, 60], [178, 14], [150, -8], [112, -6], [90, -30], [88, -74], [60, -96], [22, -86], [2, -48]],
    turbos: [[0.05, 0], [0.31, 0], [0.70, 1.5]], caixas: [0.13, 0.40, 0.62, 0.84], moedas: [0.08, 0.24, 0.50, 0.74, 0.92] },
};
export const ELENCO = {
  leo: { nome: 'Leonardo', carro: 'ferrari', cor: '#a3202c', cor2: '#f2efe8', numero: 7 },
  beto: { nome: 'Tio Beto', carro: 'porsche', cor: '#1e6b3a', cor2: '#ffd23c', numero: 51, frase: 'Vizinho que conserta tudo, menos a própria pressa.' },
  juju: { nome: 'Juju', carro: 'urus', cor: '#f28a1c', cor2: '#1f3f9c', numero: 22, frase: 'Entrega lanche no bairro e nunca chegou atrasada.' },
  bia: { nome: 'Bia', carro: 'quero', cor: '#1f9a94', cor2: '#fbfaf3', numero: 13, frase: 'Fala pouco. Nas curvas, nem isso.' },
  magrao: { nome: 'Magrão', carro: 'carancho', cor: '#d9a520', cor2: '#2b2d33', numero: 99, frase: 'Diz que já foi piloto. Ninguém viu.' },
  nair: { nome: 'Dona Nair', carro: 'f1', cor: '#7a4a9c', cor2: '#f3c9dd', numero: 68, frase: 'Campeã há 31 anos seguidos.' },
};
export const INVENTADOS = ['beto', 'juju', 'bia', 'magrao', 'nair'];
export const ESCANEADOS = [];                                              // pessoas de verdade, postas por arte/escanear.py
export function poePessoas(lista) { for (const p of lista) if (/^p_[a-z0-9]{1,14}$/.test(p.id) && !ELENCO[p.id]) { ELENCO[p.id] = { nome: String(p.nome).replace(/[<>&"]/g, '').slice(0, 16), carro: ['porsche', 'urus', 'quero', 'ferrari'][ESCANEADOS.length % 4], cor: p.cor, cor2: p.cor2, numero: +p.numero }; ESCANEADOS.push(p.id); } }
export function tiraPessoa(id) { delete ELENCO[id]; const i = ESCANEADOS.indexOf(id); if (i >= 0) ESCANEADOS.splice(i, 1); }
// quem larga contra o jogador: o rival da etapa, depois os escaneados (rodizio se passar de 4) e completa com os inventados
export function grade(rival, rodada = 0) { const n = ESCANEADOS.length, g = ESCANEADOS.map((_, i) => ESCANEADOS[(i + (n > 4 ? rodada : 0)) % n]).slice(0, 4); return [rival, ...g, ...INVENTADOS.filter(x => x !== rival)].slice(0, 5); }
export const ETAPAS = [
  { id: 'bairro', pista: 'bairro', voltas: 3, rival: 'beto', meta: 3, nivel: 0.885, premio: [60, 40, 25],
    antes: ['beto', 'Bah, a rua é pequena e o meu kart é largo. Chega entre os três e eu te deixo subir a serra.'], ganhou: ['beto', 'Olha só! Já pode subir a serra. A Juju te espera lá em cima.'], perdeu: ['beto', 'Faltou pouco. Segura a derrapagem nas curvas e solta pra ganhar turbo.'] },
  { id: 'serra', pista: 'serra', voltas: 3, rival: 'juju', meta: 3, nivel: 0.918, premio: [80, 55, 35],
    antes: ['juju', 'Faço essa descida todo dia com a mochila cheia. Tenta me acompanhar.'], ganhou: ['juju', 'Tu desce bem! Agora vai pra praia, que lá não tem morro pra te ajudar.'], perdeu: ['juju', 'Na descida, freia antes da curva, não dentro dela.'] },
  { id: 'praia', pista: 'praia', voltas: 3, rival: 'bia', meta: 2, nivel: 0.941, premio: [100, 70, 45],
    antes: ['bia', 'Primeiro ou segundo. Terceiro não conta.'], ganhou: ['bia', 'Tá. Foi boa. A final é no centro, à noite. A Dona Nair vai estar lá.'], perdeu: ['bia', 'Tu olha demais pro mar.'] },
  { id: 'centro', pista: 'centro', voltas: 4, rival: 'nair', meta: 1, nivel: 0.952, premio: [200, 90, 60],
    antes: ['nair', 'Trinta e um anos ganhando esta corrida, e não pretendo parar. Pra levar a taça, só chegando na frente.'], ganhou: ['nair', 'Até que enfim alguém pra me aposentar. A taça é tua. Cuida bem da rua.'], perdeu: ['nair', 'Volta amanhã. Eu vou estar aqui.'] },
];
export const ITENS = {
  turbo: { nome: 'Nitro', texto: 'Turbo forte por um instante' }, oleo: { nome: 'Óleo', texto: 'Deixa uma poça para quem vem atrás' },
  pneu: { nome: 'Pneu solto', texto: 'Rola atrás do próximo da frente' }, escudo: { nome: 'Escudo', texto: 'Protege de uma pancada' }, buzina: { nome: 'Buzina', texto: 'Empurra quem está perto' },
};
