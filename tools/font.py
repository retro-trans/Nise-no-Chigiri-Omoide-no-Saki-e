"""Game font ("FU" blob inside the EBOOT) and the English variable-width set.

Blob at vaddr 0x214B80: header 0x20 (u16 'FU', u16 range count, u32 record offset idx .., offsets at +0x14 ranges,
+0x18 records, +0x1C data) | ranges {first, end(exclusive), first record} u32x3 | records {u8 w, u8 h, u16 size,
u32 data offset} | data: nibbles, high first; low 3 bits = level, bit 3 = the next 3 nibbles are a 12-bit run length.
Cell is at most 32x32, drawn as a 32x32 quad.  Text space is 640x~362 units shown on 480x272 (0.75 px per unit).

English set: ASCII 0x20-0x7E plus single-byte slots of the half-width kana area (CHARMAP).
python tools/font.py  -> writes work/ui/font_sheet.png (original Latin set above, English set below)
"""
import struct, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parent.parent
FONT = 0x214B80; SEG = 0xC0
LEVEL = [0, 3, 4, 5, 7, 10, 13, 15]
CHARMAP = {'\u2014': 0xB1, '\u2026': 0xB2, '\u201C': 0xB3, '\u201D': 0xB4, '\u2018': 0xB5, '\u2019': 0xB6, '\u2013': 0xB7,
           '\u00E9': 0xB8, '\u014D': 0xB9, '\u016B': 0xBA, '\u014C': 0xBB, '\u00EF': 0xBC, '\u266A': 0xBD, '\u2665': 0xBE,
           '\u00F1': 0xBF, '\u00EA': 0xC0, '\u00E0': 0xC1, '\u00D7': 0xC2, '\u25CB': 0xC3, '\u25B3': 0xC4, '\u25A1': 0xC5,
           '\u2192': 0xC6, '\u2190': 0xC7, '\u00B7': 0xC8}
SIZE, WEIGHT, XSCALE, BASE, TRACK, GAIN = 23.0, 640, 0.90, 22, -0.7, 1.4     # cell units, wght axis, horizontal squeeze, baseline row, tracking, contrast


def ranges(d):
    n = struct.unpack_from('<H', d, FONT + SEG + 2)[0]; o = struct.unpack_from('<3I', d, FONT + SEG + 0x14)
    b = FONT + SEG; return [struct.unpack_from('<3I', d, b + o[0] + 12 * i) for i in range(n)], b + o[0], b + o[1], b + o[2]


def record(d, code):
    R, _, rec, dat = ranges(d)
    for a, e, i in R:
        if a <= code < e: w, h, z, o = struct.unpack_from('<BBHI', d, rec + 8 * (i + code - a)); return w, h, z, dat + o
    return None


def glyph(d, code):
    w, h, z, p = record(d, code); out = []; n = [x for b in d[p:p + 1024] for x in (b >> 4, b & 15)]; k = 0
    while len(out) < w * h:
        v = n[k]; k += 1; c = 1
        if v & 8: c = n[k] << 8 | n[k + 1] << 4 | n[k + 2]; k += 3
        out += [v & 7] * c
    return np.array(out[:w * h], np.uint8).reshape(h, w)


def pack(g):
    n, f, i = [], g.ravel().tolist(), 0
    while i < len(f):
        j = i
        while j < len(f) and f[j] == f[i] and j - i < 4095: j += 1
        c = j - i
        n += [f[i]] * c if c < 5 else [f[i] | 8, c >> 8, c >> 4 & 15, c & 15]
        i = j
    if len(n) & 1: n.append(0)
    return bytes(a << 4 | b for a, b in zip(n[::2], n[1::2]))


OVER = 3      # cell width = advance + OVER: outlines of neighbours overlap (the EBOOT patch subtracts it)


def english():
    """{code: level array 29 x (advance + OVER)}; fill = levels 5-15, two outline rings = 4 and 3 like the original"""
    S = 8; f = ImageFont.truetype(str(ROOT / 'tools/fonts/NotoSerifJP-VF.ttf'), int(SIZE * S)); f.set_variation_by_axes([WEIGHT])
    lut = np.abs(np.arange(16)[:, None] - np.array(LEVEL)[None]).argmin(1).astype(np.uint8); out = {}
    for ch, code in [(chr(c), c) for c in range(0x20, 0x7F)] + sorted(CHARMAP.items(), key=lambda x: x[1]):
        ch = '...' if ch == '\u2026' else ch      # baseline dots, not the centred Japanese ellipsis
        adv = f.getlength(ch) / S * XSCALE; l, t, r, b = f.getbbox(ch, anchor='ls'); sq = XSCALE
        if adv > 27: sq *= 27 / adv; adv = 27
        im = Image.new('L', (40 * S, 29 * S)); ImageDraw.Draw(im).text((4 * S, BASE * S), ch, 255, f, anchor='ls')
        w = 6 if ch == ' ' else max(4, round(adv + TRACK)); W = min(32, w + OVER)
        ink = (r - l) / S * sq; shift = 2 + (w - 1 - ink) / 2 - l / S * sq + 0.0       # ink centred in its advance
        q = im.resize((round(40 * S * sq), 29 * S), Image.LANCZOS)
        c = Image.new('L', (W * S, 29 * S)); c.paste(q, (round((shift - 4 * sq) * S), 0))
        a = np.clip(np.asarray(c.resize((W, 29), Image.BOX), float) / 255 * GAIN, 0, 1)
        on = a > 0.12; p1 = np.pad(on, 2)
        def grow(m, k):
            o = m.copy()
            for dy, dx in k: o |= np.roll(np.roll(m, dy, 0), dx, 1)
            return o
        cross = [(0, 1), (0, -1), (1, 0), (-1, 0)]; diag = cross + [(1, 1), (1, -1), (-1, 1), (-1, -1)]
        r1 = grow(p1, diag); r2 = grow(r1, cross); r1, r2 = r1[2:-2, 2:-2], r2[2:-2, 2:-2]
        v = np.where(on, np.round(4 + 11 * a), np.where(r1, 4, np.where(r2, 3, 0))).astype(int); out[code] = lut[v]
    return out


def install(buf):
    """Put the English set into a bytearray of the EBOOT; returns {code: advance}."""
    R, rng, rec, dat = ranges(buf); G = english()
    a0, e0, i0 = next(r for r in R if r[0] == 0x83BF)      # donor: Greek small letters, never used by the game
    assert e0 - a0 >= 21, 'no donor range'
    # ASCII 0x20-0x69 -> records 0-73, 0x6A-0x7E -> donor records, 0xA6-0xDF keeps records 74-131
    new = [(0x20, 0x6A, 0), (0x6A, 0x7F, i0), (0xA6, 0xE0, 74)] + [(0xFFFE, 0xFFFE, 0)] * 3
    assert [r[0] for r in R[:6]] == [0x28, 0x2B, 0x41, 0x5F, 0x61, 0xA6]
    k = next(j for j, r in enumerate(R) if r[0] == a0); 
    for j, r in enumerate(new): struct.pack_into('<3I', buf, rng + 12 * j, *r)
    # donor range keeps only its tail
    struct.pack_into('<3I', buf, rng + 12 * k, a0 + 21, e0, i0 + 21)
    # free data: records 0-131 and the donor records
    free = []
    for lo, hi in ((0, 132), (i0, i0 + 21)):
        x = [struct.unpack_from('<BBHI', buf, rec + 8 * j) for j in range(lo, hi)]
        s = x[0][3]; e = x[-1][3] + x[-1][2]; free.append([s, e])
    blank = np.zeros((29, 6 + OVER), np.uint8); idx = {}
    for c in range(0x20, 0x6A): idx[c] = c - 0x20
    for c in range(0x6A, 0x7F): idx[c] = i0 + c - 0x6A
    for c in range(0xA6, 0xE0): idx[c] = 74 + c - 0xA6
    adv, cache = {}, {}
    for c, i in idx.items():
        g = G.get(c, blank); p = pack(g); adv[c] = g.shape[1] - OVER
        if p not in cache:
            slot = next((s for s in free if s[1] - s[0] >= len(p) + 1), None)
            if slot is None: raise ValueError('font data full')
            cache[p] = slot[0]; buf[dat + slot[0]:dat + slot[0] + len(p)] = p; slot[0] += len(p)
        struct.pack_into('<BBHI', buf, rec + 8 * i, g.shape[1], 29, len(p), cache[p])
    return adv


def enc(s):
    """English text -> game bytes (tags pass through; characters outside the set fall back to Shift-JIS)."""
    o = bytearray()
    for ch in s:
        if ch in CHARMAP: o.append(CHARMAP[ch])
        elif ch < '\x7f': o += ch.encode('ascii')
        else: o += ch.encode('cp932')
    return bytes(o)


if __name__ == '__main__':
    d = (ROOT / 'work/source/eboot/EBOOT.dec.bin').read_bytes(); b = bytearray(d); adv = install(b)
    print('advances', {chr(k): v for k, v in adv.items() if k < 0x7F})
    t = "The quick brown fox jumps over the lazy dog. I'm counting on you, Lord Kenshin!"
    print('sample units', sum(adv[ord(c)] for c in t), 'per char %.2f' % (sum(adv[ord(c)] for c in t) / len(t)))
    B = 90; im = np.full((330, 1000), B, float); x, y = 0, 0
    def put(dd, c, a=None):
        global x, y
        if record(dd, c) is None: return
        g = np.array(LEVEL)[glyph(dd, c)]; a = a or g.shape[1] + 1
        if x + g.shape[1] > 990: x = 0; y += 32
        al = np.select([g == 0, g == 3], [0, .5], 1.0); col = np.clip(g - 4, 0, 11) / 11 * 255; s = im[y:y + g.shape[0], x:x + g.shape[1]]
        s[:] = s * (1 - al) + col * al; x += a
    for c in b'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789.,()': put(d, c)
    for c in (0x8ABF, 0x8E9A, 0x82A0): put(d, c)
    x, y = 0, 100
    for c in list(range(0x21, 0x7F)) + sorted(CHARMAP.values()): put(b, c)
    x, y = 0, y + 40
    for l in (t, '\u201cThis is\u2026 Lord Kenshin\u2019s spring, isn\u2019t it?\u201d Akatsuki muttered\u2014quietly.'):
        for c in enc(l): put(b, c, adv[c])
        x = 0; y += 30
    Image.fromarray(im.astype(np.uint8)).resize((2000, 660), Image.NEAREST).save(ROOT / 'work/ui/font_sheet.png')
