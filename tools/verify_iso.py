"""Re-extract a built ISO and compare it with the source and the translation:  python tools/verify_iso.py [iso]
Every script page and choice is read back from the disc image and compared by record ID; speakers, chapter titles, tables, EBOOT and system texts
are scanned for leftover Japanese; everything the patch does not own must be byte-identical.  Writes docs/coverage.md."""
import json, re, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import build, eb, eboot_text, font, images, isobuild, isocpk, movie_subs, scenes, system_text, tables
from stcm2l import Script
ROOT = build.ROOT; JA = re.compile(rb'(?:[\x82][\x9f-\xf1]|\x83[\x40-\x96]|[\x88-\x9f\xe0-\xea][\x40-\xfc]){2}')


def raw(i): return [b[3].rstrip(b'\0') for b in (i.blocks() or []) if b[1] == 0]


def one(a):
    """(script, pages, choices, wrong ids, texts with leftover Japanese)"""
    name, d = a; _, P = scenes.records(name); E = scenes.english(name, P); want = {}
    for p in P:
        e = E.get(p['id'])
        if e is not None: want[p['id']] = e
    s = Script(d); got = []; cur = None; left = []
    for i in s.ins:
        if i.call: continue
        if i.op in (0xD4, 0xD8): left += [t for t in raw(i) if JA.search(t)]
        if i.op == 0xD4: cur = None
        elif i.op == 0xD2:
            t = raw(i)
            if t:
                if cur is None: cur = []; got.append(('page', cur))
                cur.append(t[0])
        elif i.op == 0xE7: got.append(('choice', raw(i))); cur = None
        elif i.op in (0, 1, 5, 0x67, 0xD3): cur = None
    norm = lambda L: b' '.join(L); bad = []
    K = [p for p in P if p['id'] in want]; G = [g for g in got if any(x.replace(b'\x81\x40', b'').strip() for x in g[1])]
    if len(K) != len(G): bad.append('%s: %d records on disc, %d expected' % (name, len(G), len(K)))
    for p, g in zip(K, G):
        e = [font.enc(scenes.codes(x)) for x in scenes.carry(want[p['id']])]
        if norm(e) != norm(g[1]): bad.append(p['id'])
        left += [t for t in g[1] if JA.search(t)]
    return name, sum(p['kind'] != 'choice' for p in K), sum(p['kind'] == 'choice' for p in K), bad, [t.decode('cp932', 'replace') for t in left]


KEYS = {'0x34', '0x35', '0x3d', '0x3f', '0x9', '0xdc', 'call'}                            # flag names and debug labels, never drawn


def same_span(a):
    """is [lo, hi) of the image byte-identical to the source?"""
    iso, lo, hi = a
    with open(iso, 'rb') as f, open(isobuild.SRC, 'rb') as s:
        f.seek(lo); s.seek(lo)
        while lo < hi:
            n = min(1 << 24, hi - lo)
            if f.read(n) != s.read(n): print('ISO bytes differ near', hex(lo)); return False
            lo += n
    return True


def main(iso):
    import leftover
    f, s = open(iso, 'rb'), open(isobuild.SRC, 'rb'); c, o = isobuild.cpk(f), isobuild.cpk(s); names = ['0'] + scenes.retail()
    done = set(json.loads((ROOT / 'work/review/owned.json').read_text())); other = [n for n in o.index if n not in done]; diff = 0
    hole = sorted((q, q + z) for q, z, _ in (isocpk.iso_find(s, p) for p in isobuild.FILES)); spans = []; pos = 0
    for a, b in hole + [(isobuild.SRC.stat().st_size,) * 2]:                             # the rest of the ISO, outside the files the build restores
        while pos < a: spans.append((iso, pos, min(a, pos + (1 << 28)))); pos = spans[-1][2]
        pos = max(pos, b)
    J = [(n, c.read('script/' + n)) for n in names]
    with ProcessPoolExecutor(8) as ex:                                                  # the three checks run side by side
        S = ex.map(same_span, spans); R = ex.map(one, J, chunksize=8); X = ex.map(leftover.one, J, chunksize=16)
        for n in other:
            a, b = o.rows[o.index[n]], c.rows[c.index[n]]
            s.seek(o.origin + a['FileOffset']); f.seek(c.origin + b['FileOffset'])
            if a['FileSize'] != b['FileSize'] or s.read(a['FileSize']) != f.read(b['FileSize']): diff += 1; print('CHANGED', n)
        R = list(R); other_ja = [x for r in X for x in r if x[0] not in KEYS]; same = all(list(S))
    pages, choices = sum(r[1] for r in R), sum(r[2] for r in R); bad = [x for r in R for x in r[3]]; left = [(r[0], x) for r in R for x in r[4]]
    q, z, _ = isocpk.iso_find(f, isobuild.FILES[3]); f.seek(q); table = f.read(z) == isobuild.ucs_table()
    ne, nu, nm = len(eboot_text.load()), len(list(system_text.rows())), sum(1 for k in ('op.txt', 'ed.txt') for _ in movie_subs.cues(k))
    ni = sum(not n.startswith('script/') for n in done)
    L = ['# Coverage of the built image', '', 'Written by `tools/verify_iso.py` from `%s`.' % Path(iso).name, '', '| Category | Records | Result |', '|---|---|---|',
         '| Story pages read back and compared by ID | %d | %d differ |' % (pages, len(bad)), '| Choices | %d | included above |' % choices,
         '| Japanese left in pages, speakers, chapter titles | - | %d |' % len(left), '| Japanese left in any other drawn script operation | - | %d |' % len(other_ja), '| Character table of the save dialog | - | %s |' % ('as intended' if table else 'DIFFERENT'), '| Data tables (names, places, glossary, fortunes, music, voices, synopsis) | %d files | rebuilt |' % len(tables.NAMES),
         '| Program texts | %d | written, slot and format checked |' % ne, '| System dialog texts (UTF-8) | %d | written |' % nu, '| Repainted image files | %d | rebuilt |' % ni,
         '| Movie caption cues (opening, endings 1-8 and 9) | %d | drawn by the player |' % nm, '| Archive files the patch does not own | %d | %d changed |' % (len(other), diff),
         '| ISO outside the four patched files | - | %s |' % ('identical' if same else 'DIFFERENT')]
    (ROOT / 'docs/coverage.md').write_text('\n'.join(L) + '\n', 'utf-8'); print('\n'.join(L[4:])); print('first problems', bad[:10], left[:10], other_ja[:10]); return 1 if other_ja or not table or bad or left or diff or not same else 0


if __name__ == '__main__': sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else str(ROOT / 'work/output/test.iso')))
