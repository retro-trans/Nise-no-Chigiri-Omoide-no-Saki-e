"""Labels whose English ink lies outside the rows and columns the original lettering used (the game may crop there): python tools/ink_audit.py [slack]"""
import json, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np, images

def one(a):
    n, L, slack = a; out = []
    try: en = images.make(n)[1]
    except Exception as e: return [(n, 'error', repr(e)[:80])]
    d = (images.I / n).read_bytes(); K = [None] if d[:4] == b'ART2' else images.EXTRA.get(n, [0])
    for j, k in enumerate(K):
        ja = images.Sheet(d).a if k is None else images.Sheet(d, images.clsheet.embedded(d)[k]).a; e = en[j].a
        for l in L:
            if len(K) > 1 and j and '#' in l['id'] and not l.get('part'): pass
            x, y, w, h = (l[q] for q in ('x', 'y', 'width', 'height')); g = 14; r = np.s_[max(0, y - g):y + h + g, max(0, x - 4):x + w + 4]
            if ja[r].size == 0: continue
            diff = np.abs(ja[r].astype(int) - e[r].astype(int)).sum(2) > 90                 # touched pixels
            A = ja[r][..., 3].astype(int); B = e[r][..., 3].astype(int)
            if (A < 40).mean() < .3: continue                                                # opaque picture: no crop problem visible here
            ia, ib = diff & (A > 110), diff & (B > 110)
            if ia.sum() < 12 or ib.sum() < 12: continue
            f = lambda m: (np.where(m.any(1))[0][[0, -1]], np.where(m.any(0))[0][[0, -1]]); (ay, ax), (by, bx) = f(ia), f(ib)
            up, dn = ay[0] - by[0], by[1] - ay[1]
            if up > slack or dn > slack + 3: out.append((n, k, l['text'][:22], 'up %d down %d' % (up, dn), 'ja rows %d-%d en rows %d-%d' % (*(ay + max(0, y - g)), *(by + max(0, y - g)))))
    return out

if __name__ == '__main__':
    D = json.loads((images.R / 'work/ui/labels.json').read_text('utf-8')); s = int(sys.argv[1]) if len(sys.argv) > 1 else 4; G = {}
    for l in (D if isinstance(D, list) else D['labels']): G.setdefault(l['file'], []).append(l)
    with ProcessPoolExecutor(6) as ex:
        for r in ex.map(one, [(n, L, s) for n, L in G.items()]):
            for x in r: print(*x)
