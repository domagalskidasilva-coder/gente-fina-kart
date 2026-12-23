#!/bin/bash
# uso: testa_gente.sh "leo nair" "rosto,carro" ; cada pessoa em um processo, dois por vez, prioridade baixa
S=C:/Users/fxzin/AppData/Local/Temp/claude/s/807290713693/scratchpad; export BLENDER_USER_RESOURCES=D:/projetos/jogo/arte/blender/usuario; cd /d/projetos/jogo/arte/blender
echo "$1" | tr ' ' '\n' | xargs -P ${3:-3} -I{} bash -c "nice -n 19 /d/Programas/blender-5.3.1/blender.exe -t 2 --background --python-exit-code 3 --python gente.py -- --ficha fichas/{}.json --saida $S/mini --vistas $2 --carro $S/glb/carro_leve.glb $4 2>&1 | grep -E '^(PELE|TRI|ARQ|Trace|[A-Za-z]*Error)|line [0-9]' | cut -c1-300 | sed 's/^/{}: /'"
