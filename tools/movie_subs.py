"""Timed English captions drawn over the original movies (no video is re-encoded).

work/translation/en/movies/op.txt, ed.txt:  start-end (seconds) TAB lines separated by |   (* = heading, a~b = two columns)
render() turns the cues into run-length coded grey+alpha pictures: one 96 KB block per movie (opening, endings 1-8, ending 9), stored in
INSTALL.cpk in the slot of the unused script 70.  The player routine sits in the debug movie menu that nothing calls (0x603C0-0x607A0):
  start  replaces the memset of the picture buffer: also loads the block of this movie behind the buffer (allocation enlarged by 96 KB)
  frame  replaces the copy of a decoded frame into the picture buffer: also counts frames and blends the cue of this frame over it
python tools/movie_subs.py            previews over real frames -> work/movies/preview_*.png"""
import struct, sys
from pathlib import Path
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, str(Path(__file__).parent))
import eb
from name_entry import asm, drop_relocs
R = Path(__file__).resolve().parent.parent; SEG = eb.SEG; T = R / 'work/translation/en/movies'
BLOCK, SLOT, FPS = 0x18000, 'script/70', 30000 / 1001
HOST, HOST_END = 0x603C0, 0x607A0


def face(size, weight):
    f = ImageFont.truetype(str(R / 'tools/fonts/NotoSerifJP-VF.ttf'), size); f.set_variation_by_axes([weight]); return f


def cues(name):
    for l in (T / name).read_text('utf-8').splitlines():
        if l.strip(): t, x = l.split('\t'); a, b = map(float, t.split('-')); yield round(a * FPS), round(b * FPS), x.split('|')


def title(L):
    """opening: white lettering with a dark rim, bottom centre"""
    f = face(22 if len(L) == 1 else 15, 700); S = 4; F = face((22 if len(L) == 1 else 15) * S, 700); h = 27 if len(L) == 1 else 19
    w = max(int(f.getlength(x)) for x in L) + 12; H = h * len(L) + 6; m = Image.new('L', (w * S, H * S)); o = Image.new('L', m.size); dm, do = ImageDraw.Draw(m), ImageDraw.Draw(o)
    for k, x in enumerate(L):
        p = (w * S // 2, (3 + h * k + h // 2) * S); dm.text(p, x, font=F, fill=255, anchor='mm'); do.text(p, x, font=F, fill=255, anchor='mm', stroke_width=9)
    m, o = (np.asarray(i.resize((w, H), Image.BOX)).astype(float) / 255 for i in (m, o)); o = np.maximum(o, cv2.GaussianBlur(o, (0, 0), 1.6) * .8)
    return (480 - w) // 2, 264 - H, m / np.maximum(o, 1e-3), o


def panel(L, left, W=0, H0=0):
    """endings: a dark panel (at least W x H0) over the Japanese credits, white text"""
    for size in (12, 11, 10):
        n, b = face(size, 500), face(size, 700); g = 8; cols = [x.split('~') for x in L if '~' in x]
        c0 = max((n.getlength(c[0]) for c in cols), default=0) + g; wide = max([c0 + n.getlength(c[1]) for c in cols] + [b.getlength(x[1:]) if x[:1] == '*' else n.getlength(x) for x in L if '~' not in x])
        lh = size + 5; H = sum(lh if x else lh // 2 for x in L) + 12; w = int(wide) + 18
        if (w <= 214 or not left) and H <= 250: break
    assert w <= (214 if left else 400) and H <= 256, (L, w, H)
    w = max(w, W); y0 = max(0, H0 - H) // 2; H = max(H, H0); S = 4; N, B = face(size * S, 500), face(size * S, 700); m = Image.new('L', (w * S, H * S)); d = ImageDraw.Draw(m); y = y0 + 6
    for x in L:
        if not x: y += lh // 2; continue
        yy = (y + lh // 2) * S; bx = 9 if left else (w - wide) / 2
        if '~' in x: a, c = x.split('~'); d.text((bx * S, yy), a, font=N, fill=215, anchor='lm'); d.text(((bx + c0) * S, yy), c, font=N, fill=255, anchor='lm')
        else:
            h = x[0] == '*'; t = x[1:] if h else x; F = B if h else N
            d.text((9 * S, yy) if left else (w * S / 2, yy), t, font=F, fill=205 if h else 255, anchor='lm' if left else 'mm')
        y += lh
    m = np.asarray(m.resize((w, H), Image.BOX)).astype(float) / 255; a = np.ones((H, w))
    return m, a, w, H


def pack(g, a, text2=False):
    """grey/alpha 0..1 -> runs: 00 end, 01 next row, 02-7F skip n, 80-8F run of 1-16 pixels of one value, 90-9F run of 16-256 (steps of 16), A0-BF groups of 4 pixels with 2-bit greys
    (opaque, panels only), C0-FF literal"""
    if text2: v = (np.round(np.clip(g, 0, 1) * 3).astype(int) * 5 << 4) | np.round(np.clip(a, 0, 1) * 15).astype(int)
    else: v = (np.round(np.clip(g, 0, 1) * 15).astype(int) << 4) | np.round(np.clip(a, 0, 1) * 15).astype(int)
    o = bytearray()
    for r in v:
        r = [0 if x & 15 == 0 else int(x) for x in r]; k = 0; n = len(r)
        while n and not r[n - 1]: n -= 1
        while k < n:
            j = k + 1
            while j < n and r[j] == r[k]: j += 1
            if not r[k]:
                z = j - k; k = j
                while z > 1: q = min(z, 127); q -= z - q == 1; o.append(q); z -= q
                if z: o += b'\x80\0'
            elif j - k >= (9 if text2 else 3) or (text2 and (r[k] & 15 != 15 or n - k < 4)): q = min((j - k) // 16, 16); z = 16 * q or j - k; o += bytes([0x8F + q if q else 0x7F + z, r[k]]); k += z
            elif text2:
                s = k
                while k + 4 <= n and k - s < 128 and all(x & 15 == 15 for x in r[k:k + 4]) and not (k > s and k + 9 <= n and len(set(r[k:k + 9])) == 1): k += 4
                if k == s: o += bytes([0x80, r[k]]); k += 1; continue
                o.append(0x9F + (k - s) // 4); o += bytes(sum((r[q + t] >> 4) // 5 << 2 * t for t in range(4)) for q in range(s, k, 4))
            else:
                s = k
                while k < n and k - s < 64 and r[k] and not (k + 2 < n and r[k] == r[k + 1] == r[k + 2]): k += 1
                o += bytes([0xBF + k - s]) + bytes(r[s:k])
        o.append(1)
    return bytes(o) + b'\0'


TAIL = {79.0: 304, 83.3: 236}      # endings 1-8: two cards whose original lines run on below the picture, up to this x (rows 212-235)


def block(kind):
    """kind 0 opening, 1 endings 1-8 (credits on the left), 2 ending 9 (credits centred)"""
    head = bytearray(16); data = bytearray(); C = []
    for s, e, L in cues('op.txt' if not kind else 'ed.txt'):
        if not kind and len(L) == 1: x, y, g, a = title(L)
        elif not kind: g, a, w, H = panel(L, 0); x = (480 - w) // 2; y = 268 - H
        else:
            # first pages: whole width; then ending 9 centred, endings 1-8 left of the picture
            k = 0 if s < 18 * FPS else kind; g, a, w, H = panel(L, k == 1, (396, 214, 250)[k], (140, 246, 246)[k])
            x = 6 if k == 1 else (480 - w) // 2; y = 74 if not k else 16
            to = next((v for t, v in TAIL.items() if k == 1 and round(t * FPS) == s), 0)
            if to: z = to - x - w; g = np.pad(g, ((0, 0), (0, z))); a = np.pad(a, ((0, 0), (0, z))); a[207 - y:, w:] = 1
        C.append((s, e, x, y, g, a))
    for s, e, x, y, g, a in C: head += struct.pack('<2HI2HI', s, e, 16 * (len(C) + 2) + len(data), x, y, 0); data += pack(g, a, kind > 0)
    b = bytes(head) + b'\xff' * 16 + bytes(data); assert len(b) <= BLOCK, len(b); return b + bytes(BLOCK - len(b))


CODE = '''
start:                          # a0 = picture buffer
    addiu sp sp -0x20
    sw ra 0x1c(sp)
    sw s0 0x18(sp)
    sw s1 0x14(sp)
    jal 0x136288                # the replaced memset
    move s0 a0
    lui t0 8
    ori t0 t0 0x8000
    addu s0 s0 t0               # caption block behind the picture
    ori t1 zero 0xffff
    sw zero 0(s0)
    sw t1 0x10(s0)              # no cues
    lw t0 0x20(sp)              # movie path of the caller: movie/xxx
    lbu t1 6(t0)
    ori t1 t1 0x20
    ori t2 zero 0x65            # e(d)
    beq t1 t2 s_end
    lbu t3 8(t0)
    ori t2 zero 0x6f            # o(p)
    bne t1 t2 s_out
    nop
    b s_load
    move s1 zero
s_end:
    ori t2 zero 0x39            # ending 9
    bne t3 t2 s_load
    ori s1 zero 1
    ori s1 zero 2
s_load:
    bal here
    nop
here:
    addiu a0 ra PATH
    ori a1 zero 1
    jal 0x1c3b30                # sceIoOpen
    move a2 zero
    slt t0 v0 zero
    bne t0 zero s_out
    sll t1 s1 16                # block number * 0x18000
    sll t0 s1 15
    addu t1 t1 t0
    move s1 v0
    move a0 v0
    lui a2 BASEHI
    ori a2 a2 BASELO
    addu a2 a2 t1
    move a3 zero
    jal 0x1c3b38                # sceIoLseek
    move t0 zero
    move a0 s1
    move a1 s0
    lui a2 1
    jal 0x1c3af8                # sceIoRead
    ori a2 a2 0x8000
    jal 0x1c3b08                # sceIoClose
    move a0 s1
s_out:
    lw ra 0x1c(sp)
    lw s0 0x18(sp)
    lw s1 0x14(sp)
    jr ra
    addiu sp sp 0x20
frame:                          # a0 = picture buffer, a1 = decoded frame, a2 = size
    addiu sp sp -0x20
    sw ra 0x1c(sp)
    sw s0 0x18(sp)
    sw s1 0x14(sp)
    move s1 zero                # bit position inside a 2-bit group
    jal 0x1c3808                # the replaced copy
    move s0 a0
    lui t0 8
    ori t0 t0 0x8000
    addu t7 s0 t0               # caption block
    lw t9 0(t7)
    addiu t0 t9 1
    sw t0 0(t7)
    addiu t8 t7 0x10
    lui a0 0xff
    ori a0 a0 0xff              # red and blue mask
cue:
    lhu t0 0(t8)
    ori t1 zero 0xffff
    beq t0 t1 done
    lhu t1 2(t8)
    slt t2 t9 t0
    bne t2 zero next
    slt t2 t9 t1
    beq t2 zero next
    lw a1 4(t8)
    addu a1 a1 t7
    lhu t0 0xa(t8)
    lhu t1 8(t8)
    sll t0 t0 11
    sll t1 t1 2
    addu t0 t0 t1
    addu a2 s0 t0               # row
    move a3 a2                  # pixel
code:
    lbu t0 0(a1)
    beq t0 zero next
    addiu a1 a1 1
    ori t1 zero 1
    beq t0 t1 newrow
    sltiu t2 t0 0x80
    bne t2 zero skip
    ori t4 zero 1               # 1 = one byte per pixel
    sltiu t2 t0 0xc0
    beq t2 zero count
    andi t3 t0 0x3f
    andi t3 t0 0x1f
    sltiu t2 t0 0xa0
    beq t2 zero group
    move t4 zero                # 0 = run of one value
    andi t3 t0 0xf
    sltiu t2 t0 0x90
    bne t2 zero count
    nop
    sll t3 t3 4                 # long run
    b count
    addiu t3 t3 15
group:
    ori t4 zero 2               # 2 = 2-bit greys, four pixels per byte
    sll t3 t3 2
    addiu t3 t3 3
count:
    addiu t3 t3 1
pixel:
    lbu t0 0(a1)
    sltiu t5 t4 2
    bne t5 zero blend
    nop
    srlv t0 t0 s1
    andi t0 t0 3
    sll t5 t0 6
    sll t0 t0 4
    addu t0 t0 t5
    ori t0 t0 15
    addiu s1 s1 2
    andi s1 s1 7
    bne s1 zero blend
    nop
    addiu a1 a1 1
blend:
    lw v0 0(a3)
    srl t1 t0 4
    sll t2 t1 4
    or t1 t1 t2                 # grey 0-255
    andi t0 t0 15
    srl t2 t0 3
    addu t0 t0 t2               # alpha 0-16
    ori t2 zero 16
    subu t2 t2 t0
    and t5 v0 a0
    multu t5 t2
    mflo t5
    sll t6 t1 16
    or t6 t6 t1
    multu t6 t0
    mflo t6
    addu t5 t5 t6
    srl t5 t5 4
    and t5 t5 a0
    andi t6 v0 0xff00
    multu t6 t2
    mflo t6
    sll v1 t1 8
    multu v1 t0
    mflo v1
    addu t6 t6 v1
    srl t6 t6 4
    andi t6 t6 0xff00
    or t5 t5 t6
    sw t5 0(a3)
    addiu a3 a3 4
    addiu t3 t3 -1
    beq t3 zero endrun
    ori t0 zero 1
    bne t4 t0 pixel
    nop
    b pixel
    addiu a1 a1 1
endrun:
    sltiu t0 t4 2
    beq t0 zero code
    nop
    b code
    addiu a1 a1 1
skip:
    sll t0 t0 2
    b code
    addu a3 a3 t0
newrow:
    addiu a2 a2 0x800
    b code
    move a3 a2
next:
    b cue
    addiu t8 t8 0x10
done:
    lw ra 0x1c(sp)
    lw s0 0x18(sp)
    lw s1 0x14(sp)
    jr ra
    addiu sp sp 0x20
path:
'''
FILE = b'disc0:/PSP_GAME/USRDIR/INSTALL.cpk\0'


def code(base):
    s = CODE.replace('BASEHI', str(base >> 16)).replace('BASELO', str(base & 0xFFFF)); _, l = asm(s.replace('PATH', '0'), HOST)
    c, l = asm(s.replace('PATH', str(l['path'] - l['here'])), HOST); return c + FILE + bytes(-len(FILE) % 4), l


def apply(b, base):
    """patch the EBOOT (bytearray); base = offset of the caption blocks inside INSTALL.cpk"""
    c, l = code(base); assert HOST + len(c) <= HOST_END, len(c)
    X = eb.xrefs(); assert not any(HOST <= a < HOST_END and any(not HOST <= r < HOST_END for r in q) for a, q in X.items()), 'debug menu is referenced'
    # keep as many relocation entries of the old code as the new jal instructions need, neutralise the rest
    sites = [HOST + 4 * k for k, (w,) in enumerate(struct.iter_unpack('<I', c[:l['path'] - HOST])) if w >> 26 == 3]
    sh = struct.unpack_from('<I', b, 32)[0]; n = struct.unpack_from('<H', b, 48)[0]
    for i in range(n):
        t, _, _, o, z = struct.unpack_from('<5I', b, sh + 40 * i + 4)
        if t != 0x700000A0: continue
        for p in range(o, o + z // 8 * 8, 8):
            a, f = struct.unpack_from('<2I', b, p)
            if HOST <= a < HOST_END and f & 0xFF == 4 and sites: struct.pack_into('<I', b, p, 0x40000000 | sites.pop())
    assert not sites; drop_relocs(b, HOST, HOST_END)
    sh_fix(b); b[HOST + SEG:HOST_END + SEG] = c + bytes(HOST_END - HOST - len(c))
    for a, old, new in ((0xC5EB8, 0x136288, l['start']), (0xC65E8, 0x1C3808, l['frame'])):
        assert eb.u32(a) == 0x0C000000 | old >> 2; struct.pack_into('<I', b, a + SEG, 0x0C000000 | new >> 2)
    assert eb.u32(0xC5E40) == 0x3C040009; assert eb.u32(0xC5E44) == 0x24848000; struct.pack_into('<2I', b, 0xC5E40 + SEG, 0x3C04000A, 0)     # picture buffer 0x88000 -> 0xA0000


def sh_fix(b):
    """moved relocation entries were marked with bit 30 so that drop_relocs left them alone"""
    sh = struct.unpack_from('<I', b, 32)[0]; n = struct.unpack_from('<H', b, 48)[0]
    for i in range(n):
        t, _, _, o, z = struct.unpack_from('<5I', b, sh + 40 * i + 4)
        if t != 0x700000A0: continue
        for p in range(o, o + z // 8 * 8, 8):
            a, = struct.unpack_from('<I', b, p)
            if a & 0x40000000: struct.pack_into('<I', b, p, a & ~0x40000000)


def show(img, blk, frame):
    """the player routine in Python, for previews"""
    p = 16; img = img.astype(int)
    while True:
        s, e, o, x, y, _ = struct.unpack_from('<2HI2HI', blk, p); p += 16
        if s == 0xFFFF: return img.astype(np.uint8)
        if not s <= frame < e: continue
        cx = x
        while blk[o]:
            c = blk[o]; o += 1
            if c == 1: y += 1; cx = x; continue
            if c < 0x80: cx += c; continue
            n = (c & 63) + 1 if c >= 0xC0 else (c & 31) + 1 if c >= 0xA0 else (c & 15) + 1 if c < 0x90 else (c & 15) * 16 + 16
            if c < 0xA0: v = [blk[o]] * n; o += 1
            elif c < 0xC0: v = [(q >> 2 * t & 3) * 80 | 15 for q in blk[o:o + n] for t in range(4)]; o += n
            else: v = blk[o:o + n]; o += n
            for q in v: a = q & 15; a += a >> 3; img[y, cx] = (img[y, cx] * (16 - a) + (q >> 4) * 17 * a) >> 4; cx += 1


if __name__ == '__main__':
    import subprocess
    from concurrent.futures import ThreadPoolExecutor
    def run(m, k):
        blk = block(k); F = [(s + e) // 2 for s, e, _ in cues('op.txt' if not k else 'ed.txt')]
        r = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(R / 'work/movies/src' / (m + '.pmf')), '-vf', 'select=' + '+'.join('eq(n\\,%d)' % f for f in F), '-fps_mode', 'passthrough', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
        I = [show(i, blk, f) for i, f in zip(np.frombuffer(r, np.uint8).reshape(-1, 272, 480, 3), F)]
        while len(I) % 3: I.append(np.zeros_like(I[0]))
        Image.fromarray(np.vstack([np.hstack(I[i:i + 3]) for i in range(0, len(I), 3)])).save(R / ('work/movies/preview_%s.png' % m)); return m, len(blk.rstrip(b'\0')), 'bytes'
    with ThreadPoolExecutor(3) as ex: print(*ex.map(run, ('op', 'ed1', 'ed9'), (0, 1, 2)))
    print('routine', len(code(0x123456)[0]), 'of', HOST_END - HOST)
