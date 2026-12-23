import sys
from PIL import Image
S='C:/Users/fxzin/AppData/Local/Temp/claude/s/807290713693/scratchpad/mini/'; linhas=[l.split(',') for l in sys.argv[2:]]; h=[max(Image.open(S+n+'.png').size[1] for n in l) for l in linhas]; w=max(sum(Image.open(S+n+'.png').size[0] for n in l) for l in linhas); s=Image.new('RGB',(w,sum(h)),'#444'); y=0
for l,a in zip(linhas,h):
    x=0
    for n in l: i=Image.open(S+n+'.png').convert('RGB'); s.paste(i,(x,y)); x+=i.size[0]
    y+=a
s.save(S+sys.argv[1]+'.png')
