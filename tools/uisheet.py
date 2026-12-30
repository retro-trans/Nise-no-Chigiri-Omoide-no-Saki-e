"""contact sheets of system images:  python tools/uisheet.py out.png name name ...   (labels, grey background)"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw
sys.path.insert(0, str(Path(__file__).parent))
import art2
R = Path(__file__).resolve().parent.parent
def load(n):
    p = R / 'work/source/install/system' / n
    im = art2.image(p.read_bytes()); a = im.getchannel('A')
    if a.getextrema()[1] <= 0x80: im.putalpha(a.point(lambda v: min(255, v * 2)))
    return im
def sheet(names, out, cols=2, bg=(90, 90, 110)):
    I = [(n, load(n)) for n in names]; rows = [I[i:i + cols] for i in range(0, len(I), cols)]; W = max(sum(i.width + 6 for _, i in r) for r in rows); H = sum(max(i.height for _, i in r) + 18 for r in rows)
    m = Image.new('RGB', (W, H), bg); d = ImageDraw.Draw(m); y = 0
    for r in rows:
        x = 0
        for n, i in r: d.text((x + 2, y + 2), n + ' %dx%d' % i.size, fill=(255, 255, 0)); m.paste(i, (x, y + 16), i); d.rectangle((x, y + 15, x + i.width, y + 16 + i.height), outline=(200, 60, 200)); x += i.width + 6
        y += max(i.height for _, i in r) + 18
    m.save(out)
if __name__ == '__main__': sheet(sys.argv[2:], sys.argv[1])
