# Servidor de salas do Gente Fina Kart

Um arquivo só em Node (20 ou mais novo), sem instalar mais nada. Guarda as salas na memória: reiniciar o servidor fecha as salas abertas.

- Rodar neste computador: `node servidor.mjs` (porta 8787, só aqui dentro).
- Conferir se está no ar: abrir `/saude`.
- Testes: `node --test --test-force-exit testes/online.test.mjs` e `python testes/amigos.py pasta`, na pasta `web`. Contra o servidor publicado: `SALAS_URL=wss://srv2301908.hstgr.cloud:8787` e `NODE_EXTRA_CA_CERTS=../servidor/cert-publico.pem`.

## Onde está no ar

Na VPS do robô de ofertas, separado dele: pasta `/opt/gfk-salas`, serviço `gfk-salas`, usuário próprio, no máximo 200 MB de memória e 40% do processador. Se faltar memória, ele é fechado antes do robô.

- Parar: `systemctl stop gfk-salas`. Ligar: `systemctl start gfk-salas`. Ver o que houve: `journalctl -u gfk-salas -n 50`.
- Atualizar: copiar `servidor.mjs` e `ws.mjs` para `/opt/gfk-salas`, dar `chmod 644` e `systemctl restart gfk-salas`.

## Segurança da conexão

O certificado foi feito na própria VPS (`/etc/gfk-salas`, vale 10 anos). O aplicativo só aceita esse, pela digital gravada em `web/public/servidor.json` e conferida em `app/src/main.cjs`. Trocou o certificado ou a VPS: atualizar `servidor.json` e montar o aplicativo de novo.
