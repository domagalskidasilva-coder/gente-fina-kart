import sys
from PIL import Image
S, ns, W, saida = sys.argv[1], sys.argv[2].split(','), int(sys.argv[3]), sys.argv[4]
a = [Image.open(f'{S}/j_{n}.png').convert('RGB') for n in ns]; a = [i.resize((W, int(i.height*W/i.width))) for i in a]; h = a[0].height; c = 2
s = Image.new('RGB', (W*c, h*((len(a)+1)//c)))
for k, i in enumerate(a): s.paste(i, ((k % c)*W, (k//c)*h))
s.save(f'{S}/{saida}.png')
