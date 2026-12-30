"""Japanese left in ANY instruction of the scripts of a built image, by operation: python tools/leftover.py [iso]"""
import re, sys
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import isobuild, scenes
from stcm2l import Script
JA = re.compile('[\u3041-\u3096\u30a1-\u30fa\u4e00-\u9fff]')

def one(a):
    n, d = a; out = []
    for k, i in enumerate(Script(d).ins):
        for b in (i.blocks() or []):
            if b[1]: continue
            try: t = b[3].rstrip(b'\0').decode('cp932')
            except UnicodeDecodeError: continue
            if JA.search(t): out.append(('call' if i.call else hex(i.op), n, k, t))
    return out

if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8'); f = open(sys.argv[1] if len(sys.argv) > 1 else isobuild.ROOT / 'work/output/test.iso', 'rb'); c = isobuild.cpk(f)
    with ProcessPoolExecutor(5) as ex: R = [x for r in ex.map(one, [(n, c.read('script/' + n)) for n in ['0'] + scenes.retail()], chunksize=16) for x in r]
    G = defaultdict(Counter); W = defaultdict(set)
    for op, n, k, t in R: G[op][t] += 1; W[op].add(n)
    for op, v in sorted(G.items()): print(op, 'scripts', len(W[op]), 'distinct', len(v), [t[:24] for t, _ in v.most_common(26)])
