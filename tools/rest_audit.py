"""Leftover original lettering: bright or dark strokes of the Japanese label that were not repainted although they touch repainted ones.
python tools/rest_audit.py            list; also writes work/ui/two.png with the worst ones (original above, English below)"""
import json, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import cv2, numpy as np, images
from PIL import Image

def lum(v): f = v.astype(float); return (f[..., :3] @ np.array([.3, .59, .11])) * f[..., 3] / 255 + 90 * (1 - f[..., 3] / 255)

def one(a):
    n, L = a; d = (images.I / n).read_bytes(); out = []; K = [None] if d[:4] == b'ART2' else images.EXTRA.get(n, [0]); en = images.make(n)[1]
    for j, k in enumerate(K):
        ja = images.Sheet(d).a if k is None else images.Sheet(d, images.clsheet.embedded(d)[k]).a; e = en[j].a
        if ja.shape != e.shape: out.append((0, n, k, 'different size, not compared', ja.shape, e.shape)); continue
        ch = np.abs(ja.astype(int) - e.astype(int)).sum(2) > 30; A = lum(ja); hi = np.abs(A - cv2.medianBlur(np.clip(A, 0, 255).astype(np.uint8), 21)) > 45
        for l in L:
            x, y, w, h = (l[q] for q in ('x', 'y', 'width', 'height')); r = np.s_[max(0, y - 6):y + h + 6, max(0, x - 6):x + w + 6]; i, c = hi[r], ch[r]
            if not c.any() or (c & i).sum() < 30: continue
            z = int((i & ~c & (cv2.dilate((c & i).astype(np.uint8), np.ones((3, 3), np.uint8)) > 0)).sum())
            if z > 14: v = lambda q: np.clip(q[r], 0, 255).astype('uint8'); out.append((z, n, k, l['text'][:24], v(ja), v(e)))
    return out

if __name__ == '__main__':
    D = json.loads((images.R / 'work/ui/labels.json').read_text('utf-8')); G = {}
    for l in (D if isinstance(D, list) else D['labels']): G.setdefault(l['file'], []).append(l)
    with ProcessPoolExecutor(6) as ex: O = [x for r in ex.map(one, G.items()) for x in r]
    for x in [x for x in O if not x[0]]: print(*x[1:])
    O = sorted((x for x in O if x[0]), key=lambda x: -x[0]); print(len(O), 'labels to look at'); im = Image.new('RGB', (1500, 1100), (255, 0, 255)); X = Y = H = 0
    for z, n, k, t, a, b in O:
        def pic(q): q = Image.fromarray(q, 'RGBA'); g = Image.new('RGBA', q.size, (70, 140, 70, 255)); g.alpha_composite(q); g = g.convert('RGB'); g.thumbnail((290, 130)); return g
        p, q = pic(a), pic(b)
        if X + p.width > 1500: X, Y, H = 0, Y + H, 0
        if Y > 1000: print('...'); break
        im.paste(p, (X, Y)); im.paste(q, (X, Y + p.height + 2)); print(z, n, k, t, 'at', X, Y); X += p.width + 6; H = max(H, 2 * p.height + 8)
    im.save(images.R / 'work/ui/two.png')
