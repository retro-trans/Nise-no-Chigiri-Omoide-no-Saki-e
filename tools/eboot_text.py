"""EBOOT strings: work/translation/en/eboot.txt ("vaddr TAB English") written into the original string slots.
'$' = the usual message prefix, 'P76:a|b' = pop-up lines centred on the widest one at scale 0.76."""
import re, struct, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import eb, font, check
SEG = 0xC0; PRE = '#Scale[0.76]#Speed[0]#Color[7]'


def load():
    return [(int(l.split('\t')[0], 16), l.split('\t', 1)[1]) for l in (font.ROOT / 'work/translation/en/eboot.txt').read_text('utf-8').splitlines() if l.strip()]


def render(t):
    if t.startswith('P76'):                                # P76@190: = lines centred on x 190 (a box of fixed size)
        at, t = t[3:].split(':', 1); L = [check.smart(x) for x in t.split('|')]; w = [check.width(x) * .76 for x in L]; W = max(w) if not at else 2 * int(at[1:]) - 16
        return '#Scale[0.76]' + '#n'.join('#Pos[%d,%d]%s' % (8 + (W - a) / 2, 25 * n, x) for n, (x, a) in enumerate(zip(L, w)))
    return check.smart(t.replace('$', PRE) if t[0] == '$' else t)


POOL = [0x1CE874, 0x1CEE64, 0x1CEEFC]      # debug-only strings (memory card library asserts) that make room for longer text


DONE = {}


def room(x, a, pool):
    k = next(i for i, (s, e) in enumerate(pool) if e - s > len(x) and (s + 0x8000) >> 16 == (a + 0x8000) >> 16); n = pool[k][0]; pool[k][0] += (len(x) + 4) // 4 * 4; return n


def move(buf, a, x, pool):
    """put a string into the pool and repoint every reference; the lui half stays valid (same 64 KB window)"""
    n = DONE.get(x)                                        # equal texts share one copy
    if n is None or (n + 0x8000) >> 16 != (a + 0x8000) >> 16: n = room(x, a, pool); DONE[x] = n
    assert (n + 0x8000) >> 16 == (a + 0x8000) >> 16
    R = {r: t for r, t, _ in eb.relocs()}; refs = eb.xrefs().get(a, []); assert refs
    for r in refs:
        w = struct.unpack_from('<I', buf, r + SEG)[0]
        struct.pack_into('<I', buf, r + SEG, n if R[r] == 2 else w & 0xFFFF0000 | n & 0xFFFF)
    buf[n + SEG:n + SEG + len(x) + 1] = x + b'\0'


def apply(buf):
    """patches a bytearray EBOOT; returns the list of strings that do not fit"""
    DONE.clear(); bad = []; late = []; pool = [[p, buf.index(0, p + SEG) - SEG] for p in POOL]        # + room left behind shorter English strings
    for a, t in load():
        o = a + SEG; e = buf.index(0, o); s = e
        while s < len(buf) and buf[s] == 0: s += 1
        slot = min(s - o, (e - o) // 4 * 4 + 4); x = font.enc(render(t))
        if o and buf[o - 1] != 0: bad.append((hex(a), 'not a string start')); continue
        if len(x) >= slot and (len(x) < 12 or a in (0x1C782C, 0x1C796C)): late.append((a, x)); continue
        if len(x) >= slot: bad.append((hex(a), len(x) + 1, slot, t)); continue
        old = buf[o:e].decode('cp932')
        if sorted(re.findall(r'%\d*\w', old)) != sorted(re.findall(r'%\d*\w', re.sub(r'%\d\$', '%', t))): bad.append((hex(a), 'format', old, t))
        buf[o:o + slot] = x + b'\0' * (slot - len(x)); f = (len(x) + 4) // 4 * 4
        if slot - f >= 12: pool.append([a + f, a + slot])
    for a, x in late: move(buf, a, x, pool)
    X = eb.xrefs()
    for a, t in load():                                    # names copied with a fixed length (li a2, n; jal memcpy) into 12- or 20-byte cells
        n = len(font.enc(render(t))) + 1
        for r in X.get(a, []):
            q, c = struct.unpack_from('<2I', buf, r + 4 + SEG)
            if q >> 16 == 0x3406 and c == 0x0C000000 | 0x1361B4 >> 2 and q & 0xFFFF < n:
                if n > 12: bad.append((hex(a), 'cell', t))
                struct.pack_into('<I', buf, r + 4 + SEG, 0x34060000 | n)
    return bad


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8'); import patch_eboot
    b, _ = patch_eboot.patch((font.ROOT / 'work/source/eboot/EBOOT.dec.bin').read_bytes())
    for x in apply(b): print(x)
    print('strings', len(load()))
