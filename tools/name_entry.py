"""English name entry.  The keyboard is data: 12 groups of 5 cells, a cell -> key map and one 100-byte record per key.
Every cell becomes one key that types its letter at once (the kana/kanji pop-up is skipped).  The entry screen works with
two-byte letters; widen() converts a stored name when the screen opens, narrow() converts it back to normal letters on confirm.
Both live in the pop-up opener (0xFE044-0xFE2C8), which nothing calls any more."""
import struct
import numpy as np
import eb, font
SEG = eb.SEG
GRID, MAP, KEYS = 0x3259CC, 0x325990, 0x325A50
CELLS = 'ABCDEFGHIJKLMNO' 'PQRSTUVWXYZ’-.!' 'abcdefghijklmno' 'pqrstuvwxyz?&~,'
# the two-byte set has no ’ . , : they are drawn into the unused Greek letters chi, psi, omega
SYM = {'’': 0x83D4, '-': 0x817C, '.': 0x83D5, '!': 0x8149, '?': 0x8148, '&': 0x8195, '~': 0x8160, ',': 0x83D6}
HOST, HOST_END = 0xFE044, 0xFE2C8
R = {n: i for i, n in enumerate('zero at v0 v1 a0 a1 a2 a3 t0 t1 t2 t3 t4 t5 t6 t7 s0 s1 s2 s3 s4 s5 s6 s7 t8 t9 k0 k1 gp sp fp ra'.split())}


def wide(c):
    return struct.pack('>H', SYM[c]) if c in SYM else bytes([0x82, ord(c) + (0x20 if c >= 'a' else 0x1F)])


def asm(src, at):
    """tiny two-pass assembler: only the instructions used here and in movie_subs.py; '.word' for data"""
    L = [l.split('#')[0].strip() for l in src.strip().splitlines()]; lab = {}; n = 0; out = []
    for l in L:
        if l.endswith(':'): lab[l[:-1]] = at + 4 * n
        elif l: n += 1
    I = lambda op, s, t, i: op << 26 | s << 21 | t << 16 | i & 0xFFFF
    pc = at
    for l in L:
        if not l or l.endswith(':'): continue
        op, *a = l.replace(',', ' ').replace('(', ' ').replace(')', ' ').split(); num = lambda x: lab[x] if x in lab else int(x, 0)
        br = lambda x: (num(x) - pc - 4) >> 2
        if op == 'nop': w = 0
        elif op == '.word': w = num(a[0])
        elif op in ('addiu', 'ori', 'sltiu'): w = I({'addiu': 9, 'ori': 13, 'sltiu': 11}[op], R[a[1]], R[a[0]], num(a[2]))
        elif op in ('lbu', 'sb', 'sw', 'lw'): w = I({'lbu': 36, 'sb': 40, 'sw': 43, 'lw': 35}[op], R[a[2]], R[a[0]], num(a[1]))
        elif op in ('beq', 'bne'): w = I({'beq': 4, 'bne': 5}[op], R[a[0]], R[a[1]], br(a[2]))
        elif op == 'b': w = I(4, 0, 0, br(a[0]))
        elif op == 'bal': w = I(1, 0, 17, br(a[0]))
        elif op == 'move': w = R[a[1]] << 21 | R[a[0]] << 11 | 0x21
        elif op == 'jr': w = R[a[0]] << 21 | 8
        elif op in ('addu', 'subu', 'and', 'or', 'slt', 'sltu'): w = R[a[1]] << 21 | R[a[2]] << 16 | R[a[0]] << 11 | {'addu': 33, 'subu': 35, 'and': 36, 'or': 37, 'slt': 42, 'sltu': 43}[op]
        elif op in ('sll', 'srl'): w = R[a[1]] << 16 | R[a[0]] << 11 | num(a[2]) << 6 | {'sll': 0, 'srl': 2}[op]
        elif op == 'srlv': w = R[a[2]] << 21 | R[a[1]] << 16 | R[a[0]] << 11 | 6
        elif op == 'multu': w = R[a[0]] << 21 | R[a[1]] << 16 | 25
        elif op == 'mflo': w = R[a[0]] << 11 | 18
        elif op == 'lui': w = I(15, 0, R[a[0]], num(a[1]))
        elif op == 'andi': w = I(12, R[a[1]], R[a[0]], num(a[2]))
        elif op == 'lhu': w = I(37, R[a[2]], R[a[0]], num(a[1]))
        elif op == 'jal': w = 0x0C000000 | num(a[0]) >> 2
        else: raise ValueError(l)
        out.append(w); pc += 4
    return struct.pack('<%dI' % len(out), *out), lab


CODE = '''
widen:                      # a0 = destination, a1 = source
    move t8 ra
    bal here1
    nop
here1:
    addiu t7 ra TABLE1      # symbol table
    move ra t8
w_next:
    lbu t0 0(a1)
    addiu a1 a1 1
    beq t0 zero w_end
    addiu t1 t0 -0x30
    sltiu t2 t1 10
    bne t2 zero w_82
    addiu t3 t0 0x1f
    addiu t1 t0 -0x41
    sltiu t2 t1 26
    bne t2 zero w_82
    nop
    addiu t1 t0 -0x61
    sltiu t2 t1 26
    bne t2 zero w_82
    addiu t3 t0 0x20
    move t6 t7
w_sym:
    lbu t4 0(t6)
    beq t4 zero w_two       # not a symbol: already a two-byte letter
    nop
    beq t4 t0 w_found
    nop
    b w_sym
    addiu t6 t6 4
w_found:
    lbu t5 1(t6)
    lbu t3 2(t6)
    b w_put
    nop
w_two:
    move t5 t0
    lbu t3 0(a1)
    beq t3 zero w_end
    nop
    b w_put
    addiu a1 a1 1
w_82:
    ori t5 zero 0x82
w_put:
    sb t5 0(a0)
    sb t3 1(a0)
    b w_next
    addiu a0 a0 2
w_end:
    jr ra
    sb zero 0(a0)
narrow:                     # a0 = destination, a1 = source
    move t8 ra
    bal here2
    nop
here2:
    addiu t7 ra TABLE2
    move ra t8
n_next:
    lbu t0 0(a1)
    beq t0 zero n_end
    lbu t1 1(a1)
    beq t1 zero n_end
    addiu a1 a1 2
    ori t2 zero 0x82
    bne t0 t2 n_sym0
    addiu t3 t1 -0x4f
    sltiu t2 t3 10
    bne t2 zero n_put
    addiu t4 t1 -0x1f
    addiu t3 t1 -0x60
    sltiu t2 t3 26
    bne t2 zero n_put
    nop
    addiu t3 t1 -0x81
    sltiu t2 t3 26
    bne t2 zero n_put
    addiu t4 t1 -0x20
n_sym0:
    move t6 t7
n_sym:
    lbu t4 0(t6)
    beq t4 zero n_two
    lbu t2 1(t6)
    bne t2 t0 n_more
    lbu t2 2(t6)
    beq t2 t1 n_put
    nop
n_more:
    b n_sym
    addiu t6 t6 4
n_two:
    sb t0 0(a0)
    sb t1 1(a0)
    b n_next
    addiu a0 a0 2
n_put:
    sb t4 0(a0)
    b n_next
    addiu a0 a0 1
n_end:
    jr ra
    sb zero 0(a0)
table:
'''


def drop_relocs(b, lo, hi):
    """turn relocations inside [lo, hi) into R_MIPS_NONE"""
    sh = struct.unpack_from('<I', b, 32)[0]; n = struct.unpack_from('<H', b, 48)[0]; c = 0
    for i in range(n):
        t, _, _, o, z = struct.unpack_from('<5I', b, sh + 40 * i + 4)
        if t != 0x700000A0: continue
        for p in range(o, o + z // 8 * 8, 8):
            a, f = struct.unpack_from('<2I', b, p)
            if lo <= a < hi and f & 0xFF: struct.pack_into('<I', b, p + 4, f & ~0xFF); c += 1
    return c


def code():
    """(routines, addresses); also used by the unit test"""
    tab = b''.join(font.enc(c)[:1] + struct.pack('>H', v) + b'\0' for c, v in SYM.items()) + bytes(4)
    s = CODE.replace('TABLE1', '0').replace('TABLE2', '0'); _, l = asm(s, HOST)
    # ra after bal = address of here + 0 (bal + 8)
    s = CODE.replace('TABLE1', str(l['table'] - l['here1'])).replace('TABLE2', str(l['table'] - l['here2']))
    c, l = asm(s, HOST); return c + tab, l


def apply(b):
    assert len(CELLS) == 60 and all(len(font.enc(c)) == 1 for c in CELLS)
    b[MAP + SEG:MAP + SEG + 60] = bytes(range(60))
    for g in range(12):
        s = b''.join(wide(c) for c in CELLS[5 * g:5 * g + 5]) + b'\0'; b[GRID + SEG + 11 * g:GRID + SEG + 11 * g + 11] = s
    for k, c in enumerate(CELLS):
        r = bytearray(100); struct.pack_into('<I', r, 0, 1); r[4:6] = wide(c); struct.pack_into('<I', r, 0x58, 1); b[KEYS + SEG + 100 * k:KEYS + SEG + 100 * k + 100] = r
    for ch in '’.,':
        w, h, z, p = font.record(b, SYM[ch]); g = font.glyph(b, font.enc(ch)[0]); m = np.zeros((h, w), np.uint8); x = (w - g.shape[1]) // 2
        m[:, x:x + g.shape[1]] = g; q = font.pack(m); assert len(q) <= z, (ch, len(q), z); b[p:p + len(q)] = q
    c, l = code(); assert HOST + len(c) <= HOST_END, len(c)
    assert eb.xrefs().get(HOST) == [0xFEB90], eb.xrefs().get(HOST)
    drop_relocs(b, HOST, HOST_END); b[HOST + SEG:HOST_END + SEG] = c + bytes(HOST_END - HOST - len(c))
    # key press: type the letter instead of opening the pop-up
    lo, hi = 0xFEB8C, 0xFEBE8; drop_relocs(b, lo, hi)
    k, _ = asm('''sb zero 5(a0)
        sb zero 6(a0)
        sb zero 7(a0)
        sb zero 8(a0)
        ori a1 zero 1
        sb a1 0x32(a0)
        sw a1 0xc(sp)
        b 0xff2c0
        nop''', lo); b[lo + SEG:hi + SEG] = k + bytes(hi - lo - len(k))
    assert eb.u32(0xFEB20) == 0x34040001; struct.pack_into('<I', b, 0xFEB20 + SEG, 0x34040000)          # pop-up state stays 0
    for a, t in ((0xFD670, l['widen']), (0xFEA7C, l['narrow'])):
        assert eb.u32(a) == 0x0C000000 | 0x136494 >> 2; struct.pack_into('<I', b, a + SEG, 0x0C000000 | t >> 2)


if __name__ == '__main__':
    c, l = code(); print('routines', len(c), 'of', HOST_END - HOST, 'bytes')
    import capstone
    for i in capstone.Cs(capstone.CS_ARCH_MIPS, capstone.CS_MODE_MIPS32 | capstone.CS_MODE_LITTLE_ENDIAN).disasm(c, HOST): print('%x %s %s' % (i.address, i.mnemonic, i.op_str))
