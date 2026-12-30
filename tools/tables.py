"""Data tables in script/ (u32 count, u32 8, fixed-width records padded with 0xFF): 10 places, 11 glossary, 35 music titles,
37 fortune lines, 41/42 costume and expression labels, 51 chapter synopses.   python tools/tables.py -> check only"""
import re, struct, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import check, font, scenes
T = scenes.ROOT / 'work/translation/en'; SRC = scenes.SRC
KANA = {}
for row in ('a i u e o|\u3042\u3044\u3046\u3048\u304a', 'ka ki ku ke ko|\u304b\u304d\u304f\u3051\u3053', 'sa shi su se so|\u3055\u3057\u3059\u305b\u305d', 'ta chi tsu te to|\u305f\u3061\u3064\u3066\u3068',
            'na ni nu ne no|\u306a\u306b\u306c\u306d\u306e', 'ha hi fu he ho|\u306f\u3072\u3075\u3078\u307b', 'ma mi mu me mo|\u307e\u307f\u3080\u3081\u3082', 'ya yu yo|\u3084\u3086\u3088', 'ra ri ru re ro|\u3089\u308a\u308b\u308c\u308d',
            'wa o n|\u308f\u3092\u3093', 'ga gi gu ge go|\u304c\u304e\u3050\u3052\u3054', 'za ji zu ze zo|\u3056\u3058\u305a\u305c\u305e', 'da ji zu de do|\u3060\u3062\u3065\u3067\u3069', 'ba bi bu be bo|\u3070\u3073\u3076\u3079\u307c', 'pa pi pu pe po|\u3071\u3074\u3077\u307a\u307d'):
    r, k = row.split('|'); KANA.update(zip(k, r.split()))


def romaji(s):
    o = ''; i = 0
    while i < len(s):
        c = s[i]; n = s[i + 1:i + 2]
        if n in '\u3083\u3085\u3087' and n and c in KANA:
            b = KANA[c]; v = {'\u3083': 'a', '\u3085': 'u', '\u3087': 'o'}[n]; o += (b[:-1] if b in ('shi', 'chi', 'ji') else b[:-1] + 'y') + v; i += 2; continue
        if c == '\u3063' and n in KANA: o += 't' if KANA[n][0] == 'c' else KANA[n][0]
        elif c in KANA: o += KANA[c]
        elif c == '\u30fc': o += o[-1:]
        else: o += {'\u30fb': ' ', '\uff08': ' (', '\uff09': ')', '\u3043': 'i'}.get(c, '')
        i += 1
    return o[:1].upper() + o[1:]


def rows(d):
    n, h = struct.unpack_from('<2I', d); z = (len(d) - h) // n; return n, h, z


def put(buf, o, size, t, bad, tag):
    b = font.enc(t)
    if len(b) >= size: bad.append((tag, len(b) + 1, size, t)); b = b[:size - 1]
    buf[o:o + size] = b + b'\0' + b'\xff' * (size - len(b) - 1)


def tidy(t, unit, lines, tag, bad, limit=46):
    """wrap to a pixel limit and, for the synopsis, to a byte limit per row"""
    L = check.wrap(check.smart(t), unit)
    if len(L) > lines or max(len(x) for x in L) >= limit: L = check.greedy(check.smart(t), unit)
    if len(L) > lines: bad.append((tag, 'lines', len(L), lines, t))
    return L


def build(name):
    """(new file bytes, problems)"""
    d = (SRC / name).read_bytes(); n, h, z = rows(d); b = bytearray(d); bad = []
    lines = lambda f: (T / f).read_text('utf-8').splitlines()
    if name in ('10', '35'):
        L = lines({'10': 'places.txt', '35': 'music.txt'}[name]); assert len(L) == n
        for k, t in enumerate(L): put(b, h + z * k, 40 if name == '10' else 50, check.smart(t), bad, '%s:%d' % (name, k))
    elif name == '11':
        L = [l.split('|') for l in lines('glossary_table.txt')]; assert [int(x[0]) for x in L] == list(range(n))
        for k, (_, t, x) in enumerate(L):
            o = h + z * k; r = romaji(d[o + 74:o + 114].split(b'\0')[0].decode('cp932')); t = check.smart(t[:1].upper() + t[1:])
            put(b, o + 34, 40, t, bad, '11:%d' % k); put(b, o + 74, 40, '' if r.lower().replace(' ', '') == t.lower().replace(' ', '') else r[:39], bad, '11:%d' % k)
            put(b, o + 114, 300, '#n'.join(tidy(x, GLOSS, 8, '11:%d' % k, bad)), bad, '11:%d' % k)
    elif name == '37':
        L = [l.split('\t')[1] for l in lines('fortunes.txt')]; assert len(L) == n
        for k, t in enumerate(L):
            o = h + z * k; ja = d[o + 72:o + z].split(b'\0')[0].decode('cp932')
            if ('#Name' in ja) != ('@N' in t): bad.append(('37:%d' % k, 'name', ja, t))
            put(b, o + 72, z - 72, '#n'.join(x.replace('@N', '#Name[0]') for x in tidy(t.replace('@N', '@M'), check.LINE, 3, '37:%d' % k, bad)).replace('@M', '#Name[0]'), bad, '37:%d' % k)
    elif name in ('41', '42'):
        M = dict(l.split('|') for l in lines('labels.txt'))
        for k in range(n):
            o = h + z * k + 4; e = next((i for i in range(40) if d[o + i] in (0, 255)), 0); s = d[o:o + e].decode('cp932')
            if s: put(b, o, 40, ': '.join(M[x] for x in s.split('_')), bad, '%s:%d' % (name, k))
    elif name == '51':
        L = lines('synopsis.txt'); assert len(L) * 6 == n
        for k, t in enumerate(L):
            w, cur = [], ''
            for x in check.smart(t).split():             # a row holds 45 characters
                y = (cur + ' ' + x).strip()
                if len(y) > z - 5 or check.width(y) > SYN: w.append(cur); cur = x
                else: cur = y
            w.append(cur)
            if len(w) > 6: bad.append(('51:%d' % k, 'over by', len(' '.join(w[6:])), t))
            for j in range(6): put(b, h + z * (6 * k + j) + 4, z - 4, w[j] if j < len(w) else '', bad, '51:%d.%d' % (k, j))
    return bytes(b), bad


GLOSS, SYN = 400, 483       # line widths (text units) of the glossary page and the synopsis box
NAMES = ('10', '11', '35', '37', '41', '42', '51')
if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    for x in NAMES:
        r, bad = build(x); print(x, len(r), 'problems', len(bad)); [print('  ', y) for y in bad[:25]]
