"""EBOOT patches: proportional English text.  Input is the decrypted EBOOT; addresses are module addresses (file = +0xC0).
All edits are inside existing instructions; relocated words keep their relocation type, nothing moves."""
import struct
import font
SEG = 0xC0
SPACE = 0x40C0            # 6.0 (high half of the float)
MEASURE = 0x4120          # 10.0: average advance used by the pop-up size estimate
CODE = {                  # address: (original word, new word)
    0x2C6D8: (0x8C844B30, 0x8C844B38),    # lw a0, glyph width (was the constant cell width)
    0x2C6DC: (0x24840004, 0x24840000 | (-font.OVER & 0xFFFF)),   # advance = width - overlap
    0x2C6E0: (0x8FA5001C, 0xAFA40038),    # sw a0, 0x38(sp)   (unused stack slot)
    0x2C6E4: (0xA4A4001C, 0x34040020),    # li a0, 32         (quad width, a1 still points at the glyph entry)
    0x2C6EC: (0x00000000, 0xA4A4001C),    # sh a0, 0x1c(a1)   (branch delay slot)
    0x2C718: (0x3C054194, 0xC7AD0038),    # lwc1 f13, 0x38(sp)
    0x2C71C: (0x44856800, 0x46806B60),    # cvt.s.w f13, f13
    0x2C724: (0x4600630D, 0x4600630C),    # round instead of trunc
    0x2C224: (0x3C054194, 0x3C050000 | SPACE), 0x2C230: (0x4600630D, 0x4600630C),
    0x2C290: (0x3C054194, 0x3C050000 | SPACE),
    0xF5CD8: (0x34050020, 0x3405003E),    # map: day numeral after the word "Day"
    0x7FA64: (0x8FA40000, 0x290200E7),    # Config, side labels: v0 = x < 0xE7 (only Low / Slow; the replaced lw was redundant)
    0x7FAA4: (0x8FA60010, 0x000210C0), 0x7FAB0: (0x00000000, 0x01023023),    # a2 = x - 8 * v0: text drawn clear of the slider, which follows the stored x
    0x80A18: (0x3406009A, 0x34060091), 0x80FD4: (0x24C60104, 0x24C600FB),    # Config > Sound and Per Voice: the same
    0xA0C44: (0x3C044194, 0x3C040000 | MEASURE), 0xA0C20: (0x3C044148, 0x3C0440A0),
}


def patch(raw):
    b = bytearray(raw)
    for a, (old, new) in CODE.items():
        cur = struct.unpack_from('<I', b, a + SEG)[0]
        if cur != old: raise ValueError('unexpected word %08x at %x' % (cur, a))
        struct.pack_into('<I', b, a + SEG, new)
    adv = font.install(b)
    for c in adv:                          # characters the original treated as blank
        if b[0x2149B0 + SEG + c] == 0xFF and c != 0x20: b[0x2149B0 + SEG + c] = 0
    return b, adv


if __name__ == '__main__':
    from pathlib import Path
    r = Path(__file__).resolve().parent.parent; b, adv = patch((r / 'work/source/eboot/EBOOT.dec.bin').read_bytes()); print('ok', len(b), len(adv))
