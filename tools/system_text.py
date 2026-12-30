"""System-level English: UTF-8 texts of the PSP dialogs and save data (work/translation/en/system_utf8.txt), dialog language, the install
option, save icons, disc title.
The install data on the disc is an encrypted copy of the Japanese archive, so the English build never uses it: every lookup points to a folder
that does not exist and the Install option of the title menu only shows a notice."""
import io, struct, sys
from pathlib import Path
import cv2, numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, str(Path(__file__).parent))
import eb, isocpk
from movie_subs import face
R = Path(__file__).resolve().parent.parent; SEG = eb.SEG
TITLE = 'Nise no Chigiri: Omoide no Saki e'
INSTALL = (0x1C457C, 0x1C73EC, 0x1C9C28, 0x1C9FC0, 0x1CA02C, 0x1CC640)      # ms0:/psp/SAVEDATA/ULJM05915DAT/...
LANG = (0xCAD84, 0xCB614, 0x11EB98)                                        # where the common dialog parameters are filled
ICONS = {0x1D4730: 'new', 0x1FFC00: 'logo', 0x1D95E0: 'system'}


def rows():
    for l in (R / 'work/translation/en/system_utf8.txt').read_text('utf-8').splitlines():
        if l.strip(): a, t = l.split('\t'); yield int(a, 16), t.replace('\\n', '\n')


def png_len(b, o):
    p = o + 8
    while True:
        n, t = struct.unpack_from('>I4s', b, p); p += 12 + n
        if t == b'IEND': return p - o


def label(im, box, bg, text, size, fill, shadow=None):
    """wipe a text area (box) with the inpainted surface and write English in its middle; bg(pixels) = mask of the old letters"""
    a = np.array(im); x0, y0, x1, y1 = box; m = np.zeros(a.shape[:2], np.uint8); m[y0:y1, x0:x1] = bg(a[y0:y1, x0:x1].astype(int)) * 255
    m = cv2.dilate(m, np.ones((3, 3), np.uint8)); a = cv2.inpaint(a, m, 3, cv2.INPAINT_TELEA); im = Image.fromarray(a); S = 4
    f = face(size * S, 700); l = Image.new('L', (im.width * S, im.height * S)); ImageDraw.Draw(l).text(((x0 + x1) * S / 2, (y0 + y1) * S / 2), text, font=f, fill=255, anchor='mm')
    l = l.resize(im.size, Image.BOX)
    if shadow: im.paste(shadow, (1, 1), l)
    im.paste(fill, (0, 0), l); return im


def icon(d):
    """(name, Image) of a new icon for the original PNG bytes; None = keep"""
    im = Image.open(io.BytesIO(d)).convert('RGB'); a = np.asarray(im).astype(int)
    if a[2:20, 20:120].std() < 25 and a.mean() > 150 and abs(a[..., 0] - a[..., 2]).mean() < 12: return 'new', label(im, (26, 26, 118, 54), lambda p: p.max(2) < 170, 'New Save', 17, (20, 20, 24))
    if a[66:78, 60:140, 2].mean() - a[66:78, 60:140, 0].mean() > 20: return 'system', label(im, (56, 63, 143, 79), lambda p: p.min(2) > 95, 'System Data', 13, (255, 255, 255), (10, 20, 50))
    return 'logo', None


def shrink(im, n):
    for q in (0, 256, 192, 128, 96, 64):
        f = io.BytesIO(); (im.quantize(q, method=Image.MEDIANCUT, dither=Image.FLOYDSTEINBERG) if q else im).save(f, 'PNG', optimize=True)
        if f.tell() <= n: return f.getvalue()
    raise ValueError('icon too large')


def apply(b):
    bad = []
    for a, t in rows():
        o = a + SEG; e = b.index(0, o); s = e; x = t.encode('utf-8')
        while b[s] == 0: s += 1
        old = b[o:e].decode('utf-8')
        if b[o - 1] or len(x) > (e - o) // 4 * 4 + 3 or old.count('%s') != t.count('%s'): bad.append((hex(a), len(x), e - o, t)); continue
        b[o:e] = x + bytes(e - o - len(x))
    for a in INSTALL: p = b.index(b'ULJM05915DAT', a + SEG, a + SEG + 40); b[p:p + 12] = b'ULJM05915ENG'
    assert eb.u32(0xCA6A8) == 0x3404001E; struct.pack_into('<I', b, 0xCA6A8 + SEG, 0x340407D0)                # installer: after the notice go to the clean-up state
    n = 0                                                                                                     # dialog language 0 (Japanese) -> 1 (English)
    for a in LANG:
        w = struct.unpack_from('<4I', b, a + SEG)
        if w[0] == w[2] and w[0] >> 16 == 0x8FA4 and w[1] == 0xAC800004 and w[3] == 0xAC800008: struct.pack_into('<2I', b, a + 4 + SEG, 0x34050001, 0xAC850004); n += 1
    if n != len(LANG): bad.append(('dialog language sites', n))
    k = 0
    for o in ICONS:
        p = o; assert b[p:p + 4] == b'\x89PNG'; z = png_len(b, p); name, im = icon(bytes(b[p:p + z]))
        if im: x = shrink(im, z); b[p:p + z] = x + bytes(z - len(x)); k += 1
    if k != 2: bad.append(('icons', k))
    return bad



def sfo(f):
    """disc title in PARAM.SFO"""
    o, n, _ = isocpk.iso_find(f, 'PSP_GAME/PARAM.SFO'); f.seek(o); s = bytearray(f.read(n)); k, v, c = struct.unpack_from('<3I', s, 8)
    for i in range(c):
        a, fm, l, m, q = struct.unpack_from('<HHIII', s, 20 + 16 * i)
        if s[k + a:k + a + 6] == b'TITLE\0': x = TITLE.encode() + b'\0'; s[v + q:v + q + m] = x + bytes(m - len(x)); struct.pack_into('<I', s, 24 + 16 * i, len(x))
    f.seek(o); f.write(s)


if __name__ == '__main__':
    b = bytearray((R / 'work/source/eboot/EBOOT.dec.bin').read_bytes())
    W = Image.new('RGB', (450, 170)); x = 0
    for o in ICONS:
        z = png_len(b, o); d = bytes(b[o:o + z]); n, im = icon(d); W.paste(Image.open(io.BytesIO(d)).convert('RGB'), (x, 0)); print(hex(o), n)
        if im: q = shrink(im, z); print(len(q), 'of', z); W.paste(Image.open(io.BytesIO(q)).convert('RGB'), (x, 84))
        x += 150
    W.resize((900, 340)).save(R / 'work/ui/en/icons.png'); print(apply(b))
