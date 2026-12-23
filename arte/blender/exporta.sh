# refaz todos os modelos do jogo a partir dos scripts
B=/d/Programas/blender-5.3.1/blender.exe; D=D:/projetos/jogo/arte/blender; W=D:/projetos/jogo/web/public/modelos; R=D:/projetos/jogo/web/public/rostos; mkdir -p $R $W
f() { grep -E "Error|Traceback|TRI "; }
export B D W R
for p in leo nair beto juju magrao bia; do echo "$B --background --python-exit-code 3 --python $D/pessoa.py --python $D/fotos.py -- --ficha fichas/$p.json --leve --exporta $W --retrato --saida $R --prefixo ${p}_"; done > /tmp/lista
echo "$B --background --python-exit-code 3 --python $D/pessoa.py -- --ficha fichas/leo.json --exporta $W" >> /tmp/lista
echo "$B --background --python-exit-code 3 --python $D/cenario.py -- --exporta $W" >> /tmp/lista
echo "$B --background --python-exit-code 3 --python $D/kart.py -- --exporta $W" >> /tmp/lista
tr '\n' '\0' < /tmp/lista | xargs -0 -P 3 -I{} bash -c "{} 2>&1 | grep -E 'Error|Traceback|TRI '"
