# bash elenco.sh "leo nair ..." vistas "opcoes"  -> renderiza em paralelo (3 por vez) e monta a folha
S=C:/Users/fxzin/AppData/Local/Temp/claude/s/807290713693/scratchpad/bon; B=/d/Programas/blender-5.3.1/blender.exe; D=D:/projetos/jogo/arte/blender
echo $1 | tr ' ' '\n' | xargs -P 3 -I{} sh -c "$B --background --python-exit-code 3 --python $D/pessoa.py --python $D/fotos.py -- --ficha fichas/{}.json --saida $S --prefixo {}_ --vistas $2 $3 2>&1 | grep -E 'Error|Traceback|TRI |line [0-9]+' | grep -v Deprec | sed 's/^/{}: /'"
python -c "
from PIL import Image
P='$1'.split(); V='$2'.split(','); W,H=300,375
s=Image.new('RGB',(W*len(P),H*len(V)))
for i,p in enumerate(P):
  for j,v in enumerate(V):
    try: s.paste(Image.open(f'$S/{p}_{v}.png').convert('RGB').resize((W,H)),(i*W,j*H))
    except Exception as e: print(p,v,'sem imagem')
s.save('$S/elenco.png')"
