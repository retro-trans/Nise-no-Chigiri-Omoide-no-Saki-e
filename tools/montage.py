"""python tools/montage.py out.png width name[:x,y,w,h[,scale]] ...  (names in work/ui/en)"""
import sys
from pathlib import Path
from PIL import Image
D = Path(__file__).resolve().parent.parent / 'work/ui/en'; L = []
for a in sys.argv[3:]:
    n, _, b = a.partition(':'); i = Image.open(D / (n + '.png'))
    if b: x, y, w, h, *s = map(float, b.split(',')); i = i.crop((int(x), int(y), int(x + w), int(y + h))); i = i.resize((int(i.width * s[0]), int(i.height * s[0])), Image.LANCZOS) if s else i
    L.append(i)
W = int(sys.argv[2]); P = []; x = y = h = 0
for i in L:
    if x and x + i.width > W: x = 0; y += h + 4; h = 0
    P.append((i, x, y)); x += i.width + 4; h = max(h, i.height)
m = Image.new('RGB', (W, y + h), (255, 0, 255))
for i, x, y in P: m.paste(i, (x, y))
m.save(sys.argv[1])
