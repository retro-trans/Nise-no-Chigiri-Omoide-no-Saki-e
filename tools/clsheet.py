"""thumbnails of every image embedded in CL3L containers:  python tools/clsheet.py out.png cell dir/name ..."""
import re, sys
from pathlib import Path
from PIL import Image, ImageDraw
sys.path.insert(0, str(Path(__file__).parent))
import art2
R = Path(__file__).resolve().parent.parent / 'work/source/install'
def embedded(d): return [m.start() for m in re.finditer(b'ART2', d) if d[m.start() + 4] == 8]
if __name__ == '__main__':
    out, cell = sys.argv[1], int(sys.argv[2]); T = []
    for p in sys.argv[3:]:
        d = (R / p).read_bytes()
        for k, o in enumerate(embedded(d)):
            im = art2.image(d, o); a = im.getchannel('A')
            if a.getextrema()[1] <= 0x80: im.putalpha(a.point(lambda v: min(255, v * 2)))
            s = '%s#%d %dx%d' % (p.split('/')[-1], k, im.width, im.height); im.thumbnail((cell, cell)); T.append((s, im))
    n = max(1, 1500 // (cell + 4)); m = Image.new('RGB', (n * (cell + 4), (len(T) + n - 1) // n * (cell + 16)), (90, 90, 110)); d = ImageDraw.Draw(m)
    for i, (s, im) in enumerate(T): x, y = i % n * (cell + 4), i // n * (cell + 16); d.text((x, y), s, fill=(255, 255, 0)); m.paste(im, (x, y + 12), im)
    m.save(out); print(len(T))
