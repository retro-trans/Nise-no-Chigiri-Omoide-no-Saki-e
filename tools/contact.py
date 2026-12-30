"""python tools/contact.py OUT.jpg DIR [first last] [columns] [width]: contact sheet of an autoplay folder"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw
a = sys.argv; L = [p for p in sorted(Path(a[2]).glob('*.png')) if not p.name.startswith('_')]
L = L[int(a[3]) if len(a) > 3 else 0:int(a[4]) if len(a) > 4 else None]; W = int(a[5]) if len(a) > 5 else 7; w = int(a[6]) if len(a) > 6 else 270; h = w * 272 // 480
o = Image.new('RGB', (W * (w + 2), -(-len(L) // W) * (h + 2)), (255, 0, 255)); d = ImageDraw.Draw(o)
for k, p in enumerate(L): o.paste(Image.open(p).resize((w, h), Image.LANCZOS), (k % W * (w + 2), k // W * (h + 2))); d.text((k % W * (w + 2) + 2, k // W * (h + 2)), p.stem, fill=(255, 255, 0))
o.save(a[1], quality=88)
