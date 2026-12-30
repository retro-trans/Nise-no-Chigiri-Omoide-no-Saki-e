"""Review helper.  sheets N: write side-by-side sheets (row TAB speaker TAB Japanese TAB English) and split them into N slices
| show script:row...: print rows | same | tidy
| apply FILE...: put the lines "script:row TAB new English TAB reason" of fix files into the translation (dry run without --write)"""
import re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import scenes
R = Path(__file__).resolve().parent.parent; T = R / 'work/translation/en/script'; W = R / 'work/review'


def read(p): return [l.split('\t', 1) for l in p.read_text('utf-8').splitlines() if '\t' in l]


def sheets(n):
    size = {}
    for s in scenes.retail():
        p = R / 'work/source/sheets' / (s + '.txt')
        if not p.exists() or '\t' not in p.read_text('utf-8'): continue      # 3000 has no text
        E = dict(read(T / (s + '.txt'))); o = []
        for l in p.read_text('utf-8').splitlines():
            f = l.split('\t')
            if len(f) == 3: o.append('%s\t%s\t%s\t%s' % (f[0], f[1], f[2], E.get(f[0], '')))
        (W / 'sheets' / (s + '.txt')).write_text('\n'.join(o) + '\n', 'utf-8', newline='\n'); size[s] = (sum(map(len, o)), len(o))
    order = sorted(size, key=lambda s: (int(s) >= 1000, int(s))); tot = sum(v[0] for v in size.values()); out = [[]]; acc = 0
    for s in order:
        if acc >= tot * len(out) / n and len(out) < n: out.append([])
        out[-1].append(s); acc += size[s][0]
    for k, L in enumerate(out, 1): print('%d\t%d rows\t%d chars\t%s' % (k, sum(size[s][1] for s in L), sum(size[s][0] for s in L), ' '.join(L)))


def apply(files, write):
    D = {}; n = 0
    for f in files:
        for k, l in enumerate(Path(f).read_text('utf-8').splitlines(), 1):
            if not l.strip(): continue
            q = l.split('\t'); m = re.fullmatch(r'(\d+):(\d+)', q[0])
            if len(q) != 3 or not m: print('BAD LINE', f, k, l[:80]); continue
            s, r = m.groups()
            if s not in D: D[s] = dict(read(T / (s + '.txt')))
            if r not in D[s]: print('NO ROW', q[0]); continue
            a, b = D[s][r], q[1]
            if a == b: continue
            for w in ('@M', '@S'):
                if (w in a) != (w in b): print('NAME TAG', q[0], w)
            if a.count('{') != b.count('{') or b.count('{') != b.count('}'): print('LINKS', q[0])
            if re.search('[\u3040-\u30ff\u4e00-\u9fff#]', b): print('JAPANESE OR TAG', q[0]); continue
            D[s][r] = b; n += 1
    if write:
        for s, d in D.items(): (T / (s + '.txt')).write_text(''.join('%s\t%s\n' % x for x in d.items()), 'utf-8', newline='\n')
    print('%d rows changed in %d scripts%s' % (n, len(D), '' if write else ' (dry run)'))


def proof(n):
    """English-only sheets (row TAB speaker TAB English) in work/review/proof, one file per slice"""
    L = []; (W / 'proof').mkdir(exist_ok=True)
    for p in sorted((W / 'sheets').glob('*.txt'), key=lambda p: (int(p.stem) >= 1000, int(p.stem))):
        E = dict(read(T / p.name)); o = ['=== ' + p.stem]
        for l in p.read_text('utf-8').splitlines():
            r, k = l.split('\t')[:2]; o.append('%s\t%s\t%s' % (r, SPK.get(k, k), E.get(r, '')))
        L.append((p.stem, o))
    tot = sum(sum(map(len, o)) for _, o in L); acc = 0; out = [[]]
    for s, o in L:
        if acc >= tot * len(out) / n and len(out) < n: out.append([])
        out[-1].append((s, o)); acc += sum(map(len, o))
    for k, x in enumerate(out, 1):
        t = '\n'.join('\n'.join(o) for _, o in x) + '\n'; (W / 'proof' / ('p%02d.txt' % k)).write_text(t, 'utf-8', newline='\n')
        print('p%02d %s-%s, %d rows, %d lines, %d chars' % (k, x[0][0], x[-1][0], sum(len(o) - 1 for _, o in x), t.count('\n'), len(t)))


def same():
    """equal Japanese pages (12 characters or more) whose English differs between scripts"""
    D = {}
    for p in sorted((W / 'sheets').glob('*.txt'), key=lambda p: int(p.stem)):
        E = dict(read(T / p.name))
        for l in p.read_text('utf-8').splitlines():
            r, k, j, _ = l.split('\t')
            if len(j) >= 12: D.setdefault((k, j), {}).setdefault(E.get(r, ''), []).append('%s:%s' % (p.stem, r))
    n = 0; o = []
    for (k, j), v in D.items():
        if len(v) > 1: n += 1; o.append('%s\t%s' % (k, j)); o += ['\t%s\t%s' % (' '.join(i), t) for t, i in v.items()]
    (W / 'same.txt').write_text('\n'.join(o) + '\n', 'utf-8'); print(n, 'Japanese pages with more than one English text -> work/review/same.txt')


def tidy():
    c = 0
    for p in T.glob('*.txt'):
        a = p.read_text('utf-8'); b = a.translate({0x201C: '"', 0x201D: '"', 0x2018: "'", 0x2019: "'", 0x2026: '...'}).replace('!?', '?!')
        if a != b: p.write_text(b, 'utf-8', newline='\n'); c += 1
    print(c, 'files tidied')


def show(ids):
    sys.stdout.reconfigure(encoding='utf-8')
    for x in ids:
        s, r = x.split(':'); j = next((l.split('\t') for l in (R / 'work/source/sheets' / (s + '.txt')).read_text('utf-8').splitlines() if l.startswith(r + '\t')), ['', '?', '?'])
        print(x, j[1], '|', j[2], '\n   =>', dict(read(T / (s + '.txt'))).get(r))


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] in ('same', 'tidy'): sys.exit(globals()[a[0]]())
    if a[0] == 'proof':
        import scenes as S; SPK = {k: v for k, v in S.names().items()}; SPK.update({'<choice>': '<choice>'}); sys.exit(proof(int(a[1])))
    if a[0] == 'show': sys.exit(show(a[1:]))
    if a[0] == 'sheets': sheets(int(a[1]))
    else: apply([x for x in a[1:] if x != '--write'], '--write' in a)
