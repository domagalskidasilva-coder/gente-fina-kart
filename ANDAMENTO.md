# Gente Fina Kart: andamento (23/12/2026, tarde, versão 0.6)

Corrida de kart com personagens da vida real, em 3D. Pedido por voz em 22/12: modo campanha primeiro; modo normal e ranqueado depois. Em 23/12: mais realista, com assets, base no Mario Kart World, carros e direção no jeito do Forza Horizon, bonecos mais reais e virar aplicativo. Nome provisório. Personagens e pistas originais, sem nada da Nintendo.

## Como abrir
Atalho "Gente Fina Kart" na área de trabalho, ou dois cliques em `jogar.cmd`. F11 troca entre janela e tela cheia. O aplicativo fica em `aplicativo/Gente Fina Kart/` (Electron oficial 45.8.2, funciona sem internet).
Para mexer no código: `npm --prefix D:\projetos\jogo\web run dev -- --open`. Depois de mudar algo: `npm --prefix D:\projetos\jogo\web run build` e `python D:\projetos\jogo\app\monta.py` (atualiza o aplicativo; com o jogo fechado).
A versão 0.1, de navegador, está inteira em `versoes/0.1-navegador/`.

## Colocar uma pessoa de verdade
Arrastar a foto em cima de `escanear.cmd`, escrever o nome e confirmar que a pessoa deixou. A IA lê a foto, o Blender cria o personagem e ele entra na campanha como adversário.
- Ver quem está no jogo: `python D:\projetos\jogo\arte\escanear.py --lista`
- Tirar alguém: `python D:\projetos\jogo\arte\escanear.py --tirar id`
- A foto é lida pelo Claude da conta deste computador (vai para a Anthropic e gasta um pouco do limite). Ela não é copiada para o jogo.
- Escanear o mesmo nome de novo refaz a pessoa. Com mais de 4 escaneados, eles se revezam.

## Pronto
- [x] Aplicativo de Windows: `app/src` (janela), `app/monta.py` (monta), ícone próprio
- [x] Pessoas realistas a partir da ficha: `arte/blender/gente.py` (MakeHuman/MPFB, CC0). Rosto moldado pela foto: `rosto_base.py` + `arte/ferramentas/marcos.py` + `ajusta_rosto.py`, tudo neste computador
- [x] Escaneamento por foto: `escanear.cmd` + `arte/escanear.py` (ficha por IA, rosto medido na foto)
- [x] Carro realista (Car Concept, CC BY 4.0, **crédito obrigatório**: está no menu Créditos e em `CREDITOS.txt`; não pôr de volta as marcas da Khronos)
- [x] Pistas com texturas, céus, plantas e objetos da Poly Haven: `arte/blender/cenario_real.py`, `web/src/cena.js`, `web/src/materiais.js`
- [x] Reflexo da pista na lataria (`reflexoDaPista` em `web/src/main.js`), brilho das luzes e borrão de velocidade (`web/src/brilho.js`; desliga sozinho se o computador não aguentar)
- [x] Física de carro: aderência de pneu por roda, peso que vai para a frente e para trás, derrapagem controlada, 6 marchas, vácuo atrás do adversário, batida e mureta que giram o carro, cones, pneus, tambores e caixas que voam: `web/src/corrida.js` (números em `CARRO` e `FIS`)
- [x] Som gravado de verdade: motor V12 em 11 faixas de rotação (`arte/sons_motor.py`), pneu, batida, nitro, vento (`arte/sons_efeitos.py`) e música por pista, tocados por `web/src/som.js`. **Motor (CC BY 4.0) e pneu (CC BY 3.0) exigem crédito**: está no menu Créditos e em `CREDITOS.txt`
- [x] Efeitos: jato do nitro nos escapamentos, faísca que muda de cor na derrapagem, fumaça de pneu, poeira, riscos de velocidade e câmera com tranco: `web/src/efeitos.js`
- [x] Campanha com 4 pistas, falas, oficina, estrelas e progresso guardado; teclado, controle e toque
- [x] Configurações de som, gráficos, exibição e jogabilidade (`web/src/config.js`), HUD novo, escudo, ondas, faixa de nitro, faróis e LEDs na pista de noite (`web/src/poderes.js`)
- [x] Tela inicial nova e galpão (`web/src/galpao.js`): os carros comprados ficam estacionados, os outros ficam cobertos até comprar
- [x] 6 carros, cada um mais caro: Ferrari 458 (primeiro, de graça), Porsche 911, Lamborghini Urus, Quero-Quero, Carancho e Fórmula 1 (último). Preços, níveis e ligas em `web/src/garagem.js`; modelos convertidos por `arte/blender/prepara_carros.py`; Quero-Quero e Carancho saem de `web/src/carroceria.js`
- [x] 6 peças de 5 níveis, pintura, 10 estampas com a segunda cor (`web/src/estampas.js`), rodas, neon e fogo do nitro
- [x] Corrida preparada antes da largada (tela "Preparando"), sem engasgo: `compila` em `web/src/main.js`
- [x] Progressão: nível de piloto, 3 desafios por vez, sequência de vitórias, primeiro pódio do dia, recorde, corrida limpa e 5 ligas (`web/src/campanha.js`). Quem já jogava não perde nada
- [x] Corrida com amigos, até 8: servidor de salas em `servidor/` (só Node, sem instalar nada), jogo em `web/src/rede.js` e `pacote.js`. No ar na VPS do robô de ofertas (`/opt/gfk-salas`, serviço `gfk-salas`, porta 8787), com ok do usuário. Como mexer: `servidor/LEIA.md`

## Testes (em `web/testes`)
Regras: `node --test testes/*.test.mjs`. Progressão inteira com a economia de verdade: `node testes/tentativas.mjs fraco|mediano|bom 90`. Online: `node --test --test-force-exit testes/online.test.mjs` e `python testes/amigos.py pasta`.
Navegador (com `npx vite preview --port 4391`): `campanha.py pasta`, `celular.py pasta`, `som.py`, `memoria.py`, `escaneado.py pasta`, `tela.py pasta bairro,serra`, `perto.py pasta pista` (fotos de perto), `telas_menu.py pasta`, `fps.py 0123` (quadros por segundo), `gasto.py pista` (o que pesa), `efeitos.py pasta` (fotos de nitro, derrapagem e batida), `defeitos.py pasta` (carro de todos os lados), `grava_som.py pasta pista seg` (grava o som da corrida e desenha o espectro).
Física e dificuldade: `node testes/fisica.mjs` e `node testes/dificuldade.mjs pista 10`.
Aplicativo: `"aplicativo\Gente Fina Kart\Gente Fina Kart.exe" --teste=pasta` confere sozinho, sem abrir janela, e grava `app.json` e duas fotos.

## Medido em 23/12
11/11 testes de corrida, 19/19 da campanha pela tela, memória estável em 20 trocas de pista, menus e celular sem erro. Em 1920x1080 (RX 580, LoL fechado), com os carros novos: 87 a 114 quadros por segundo. Maior engasgo na largada: 0,05 s (era 1,5 s). Com amigos: 18/18 neste computador, e corrida de verdade pelo servidor publicado com erro médio de posição de 0,7 m.
Física: 0 a 100 km/h em 1,40 s, final 205 km/h sem nitro. Vitória do piloto simulado mediano em 10 corridas: bairro 8, serra 8 (10 com peças), praia 2 (7 com peças); no centro só vale 1º e quem dirige bem passa em 4, ou 9 com peças.
Som: pico de -1,4 dB, sem estourar.

## Falta
- [ ] Teste por uma pessoa de verdade: até agora só piloto automático e teclado simulado. O som foi medido, não ouvido. Controle não foi testado.
- [ ] Escaneamento novo testado com o Leonardo e com um rosto inventado; falta com fotos de outras pessoas de verdade
- [ ] Carros de marca: o Urus é só para uso não comercial, e as licenças da Ferrari e do Porsche não foram confirmadas (`CREDITOS.txt`). Serve para jogar entre amigos; para vender ou publicar, trocar os modelos e os nomes
- [ ] Escanear de dentro da tela do jogo (hoje é pelo `escanear.cmd`)
- [ ] Modo normal e modo ranqueado (o ranqueado precisa de contas)

Regra: nada publicado, nenhuma conta criada, nenhum gasto sem o ok no chat.

## Entrou na 0.6
- [x] Boneco montável: corpo, porte, pele, 16 controles do rosto, 23 cabelos, barbas, roupas, chapéus e óculos (`web/src/boneco.js`, `eu.js`, tela "Teu piloto"). Peças geradas por `arte/blender/boneco.py` e `boneco_labios.py` (rodar os dois, nessa ordem, para m e f). O Leonardo continua no jogo
- [x] Salas: pública ou privada, 0/2/4/6 bots, itens liberados, impacto ou fantasma, tirar jogador, conversa por Enter (`conversa.js`)
- [x] C olha para trás, V troca a câmera (perto, normal, longe, capô, dentro), teclas trocáveis, direção fácil
- [x] Velocímetro de cada carro (`mostrador.js`), painel da corrida novo e ícones dos itens em 3D (`arte/blender/icones.py`)
- [x] Pacotes de Windows e Linux: `python app/monta.py pacotes`. Teste de Linux no GitHub: `.github/workflows/linux.yml`
- [x] Servidor das salas na versão 2; quem ainda tem a 0.5 joga só com quem tem a 0.5

Testes: regras 16/16, campanha 19/19, amigos 30/30, configurações 36/36, boneco 10/10.

## Pedido para a 0.7
- [ ] Uno branco com escada em cima, Fusca antigo, Kombi e Mobilete, cada um com a sua velocidade
- [ ] Bandeirinha na antena, chapéu em cima do carro e adesivos, como no Rocket League
