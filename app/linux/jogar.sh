#!/bin/sh
# Abre o Gente Fina Kart. Na Steam: Adicionar um jogo não-Steam, e escolhe este arquivo.
cd "$(dirname "$(readlink -f "$0")")" || exit 1
# O jogo usa a proteção (sandbox) do Chromium. Alguns Linux, como o Ubuntu 24.04, só deixam depois de um comando.
if ! unshare -Ur true 2>/dev/null && [ "$(stat -c '%u %a' chrome-sandbox 2>/dev/null)" != "0 4755" ]; then
  m="Falta uma permissão para o jogo abrir. Roda isto uma vez no terminal:

sudo chown root:root \"$PWD/chrome-sandbox\" && sudo chmod 4755 \"$PWD/chrome-sandbox\""
  echo "$m"
  if command -v zenity >/dev/null 2>&1; then zenity --error --no-markup --width=560 --text="$m" 2>/dev/null; elif command -v kdialog >/dev/null 2>&1; then kdialog --error "$m" 2>/dev/null; fi
  exit 1
fi
exec ./gente-fina-kart "$@"
