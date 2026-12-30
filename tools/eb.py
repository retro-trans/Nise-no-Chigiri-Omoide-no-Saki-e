"""EBOOT helper: relocated image view, xrefs and disassembly.  File offset = vaddr + 0xC0 (link base 0).
python tools/eb.py xref <vaddr> | dis <vaddr> [n] | func <vaddr>"""
import struct, sys, functools
from pathlib import Path
import capstone
ROOT = Path(__file__).resolve().parent.parent
D = (ROOT / 'work/source/eboot/EBOOT.dec.bin').read_bytes()
SEG = 0xC0; TEXT_END = 0x1C35C0
md = capstone.Cs(capstone.CS_ARCH_MIPS, capstone.CS_MODE_MIPS32 | capstone.CS_MODE_LITTLE_ENDIAN); md.skipdata = True
def u32(v): return struct.unpack_from('<I', D, v + SEG)[0]
def cstr(v):
    e = D.index(b'\0', v + SEG); return D[v + SEG:e].decode('cp932', 'replace')
@functools.lru_cache(None)
def relocs():
    """[(vaddr, type)] from every 0x700000A0 section (8-byte entries, single segment link)"""
    sh = struct.unpack_from('<I', D, 32)[0]; n = struct.unpack_from('<H', D, 48)[0]; out = []
    for i in range(n):
        t, _, _, o, z = struct.unpack_from('<5I', D, sh + 40 * i + 4)
        if t == 0x700000A0:
            out += [(a, b & 0xFF, b >> 8) for a, b in struct.iter_unpack('<2I', D[o:o + z // 8 * 8])]
    return sorted(out)
@functools.lru_cache(None)
def xrefs():
    """target vaddr -> [address]; pairs lui/lo16 linearly by register within a function"""
    r = {}; hi = {}
    for a, t, _ in relocs():
        w = u32(a)
        if t == 2: r.setdefault(w, []).append(a)
        elif t == 5: hi[w >> 16 & 31] = (w & 0xFFFF) << 16
        elif t == 6:
            b = w >> 21 & 31
            if b in hi: r.setdefault((hi[b] + ((w & 0xFFFF) ^ 0x8000) - 0x8000) & 0xFFFFFFFF, []).append(a)
        elif t == 4: r.setdefault((w & 0x3FFFFFF) << 2, []).append(a)
    return r
def dis(v, n=60):
    rel = {a: t for a, t, _ in relocs()}; hi = {}
    for i in md.disasm(D[v + SEG:v + SEG + 4 * n], v):
        w = u32(i.address); t = rel.get(i.address); c = ''
        if t == 5: hi[w >> 16 & 31] = (w & 0xFFFF) << 16
        elif t == 6 and (w >> 21 & 31) in hi:
            x = hi[w >> 21 & 31] + ((w & 0xFFFF) ^ 0x8000) - 0x8000; c = '  ; %x' % x
            if 0x1C4000 <= x < 0x214440:
                try: c += ' ' + repr(cstr(x)[:50])
                except Exception: pass
        print('%06x %-8s %s%s' % (i.address, i.mnemonic, i.op_str, c))
def func(v):
    while u32(v) >> 16 != 0x27BD or not u32(v) & 0x8000: v -= 4
    e = v
    while u32(e) != 0x03E00008: e += 4
    return v, e + 8
if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8'); c, v = sys.argv[1], int(sys.argv[2], 16)
    if c == 'xref': print([hex(a) for a in xrefs().get(v, [])])
    elif c == 'dis': dis(v, int(sys.argv[3]) if len(sys.argv) > 3 else 60)
    else: a, b = func(v); dis(a, (b - a) // 4)
