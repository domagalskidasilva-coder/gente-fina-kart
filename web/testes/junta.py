import sys
from PIL import Image
S, sai, *n = sys.argv[1:]; I = [Image.open(f'{S}/{x}.png').convert('RGB') for x in n]; w, h = I[0].size; c = 2; s = Image.new('RGB', (w*c, h*((len(I)+1)//c)))
for k, i in enumerate(I): s.paste(i.resize((w, h)), ((k % c)*w, (k//c)*h))
s.save(f'{S}/{sai}.png')
