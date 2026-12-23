# Gente Fina Kart

Corrida de kart em 3D com carros realistas, itens, campanha e corrida com amigos pela internet. Feito com three.js, Electron e Blender.

![Corrida](docs/corrida.jpg)

## Baixar e jogar

Pega o arquivo na página de **Releases** deste repositório.

| Sistema | Arquivo | Como abrir |
| --- | --- | --- |
| Windows 10 e 11 | `gente-fina-kart-VERSAO-windows-x64.zip` | Descompacta e abre `Gente Fina Kart.exe`. Se o Windows avisar que não conhece o programa, clica em **Mais informações** e **Executar assim mesmo** |
| Linux 64 bits | `gente-fina-kart-VERSAO-linux-x64.tar.gz` | `tar -xzf` no arquivo e abre `jogar.sh` |
| Steam no Linux | o mesmo do Linux | Jogos, **Adicionar um jogo não-Steam**, e escolhe o `jogar.sh`. Não precisa do Proton |

Quem vai jogar junto precisa da mesma versão. O `SOMAS.txt` serve para conferir se o arquivo baixou inteiro.

## Teclas

| Ação | Tecla |
| --- | --- |
| Acelerar, frear, virar | W, S, A, D ou setas |
| Derrapar | Espaço |
| Usar item | E |
| Olhar para trás | C (segura) |
| Trocar a câmera | V |
| Conversar na sala | Enter |
| Janela ou tela cheia | F11 |

Todas podem ser trocadas em Configurações, Controles. Tem também a direção fácil, em que o carro acelera e freia sozinho, e controle de videogame.

## Mexer no código

```
cd web
npm install
npm run dev
```

- `web/src`: o jogo. `web/testes`: testes de regra (`node --test testes/*.test.mjs`) e de tela (Python com Playwright).
- `servidor`: salas para jogar com amigos, só Node. Ver `servidor/LEIA.md`.
- `app`: janela do aplicativo. `python app/monta.py pacotes` faz o zip do Windows e o tar.gz do Linux. Os pacotes oficiais do Electron ficam em `app/baixado`, com o `SHASUMS256.txt` e o `versao.txt` da mesma versão.
- `arte`: scripts de Blender e de som. Os arquivos baixados (modelos, texturas, peças do MakeHuman) não ficam no repositório; os resultados prontos estão em `web/public`.

## Créditos e licenças

Tudo em [CREDITOS.txt](CREDITOS.txt). O modelo do Urus só pode ser usado sem fins comerciais, e as licenças dos modelos da Ferrari e do Porsche não foram confirmadas. Por isso o repositório é fechado e o jogo é só para jogar entre amigos: para publicar ou vender, é preciso trocar esses carros e os nomes.
