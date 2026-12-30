"""STCM2L script reader/writer (Idea Factory / Otomate engine, PSP little-endian).

File:  "STCM2L <date>" | 0x20 export_offset, export_count, ... | 0x50 "GLOBAL_DATA" + raw data
       | "CODE_START_\\0" | instructions | "EXPORT_DATA\\0" | exports (type, name[32], address)
Instruction: is_call, opcode-or-target, param_count, byte_length | params (3 u32 each) | data blocks
Data block:  type, len/4, 1, byte_len | bytes (NUL terminated and padded to 4)
Address operands (relocated on save): plain value < 0xFF000000 in a param's first word = pointer to data
(own instruction or global area); first word 0xFFFFFF41 = second word is a code address; call targets; exports.
Self test:  python tools/stcm2l.py --test <dir>
"""
import struct, sys
from pathlib import Path

LIT = 0xFF000000
CODEPTR = 0xFFFFFF41


class Ins:
    __slots__ = ('addr', 'call', 'op', 'params', 'data', 'prefix')

    def blocks(self):
        """[(relative offset, type, unit, payload)] or None when the data is not a clean block chain."""
        out, q, d = [], 0, self.data
        while q < len(d):
            if q + 16 > len(d): return None
            t, c, o, l = struct.unpack_from('<4I', d, q)
            if q + 16 + l > len(d) or c * 4 != l and t == 0: return None
            out.append((q, t, o, d[q + 16:q + 16 + l])); q += 16 + l
        return out


class Script:
    def __init__(self, raw):
        self.raw = raw
        if raw[:6] != b'STCM2L': raise ValueError('not STCM2L')
        self.eo, self.ec = struct.unpack_from('<2I', raw, 0x20)
        self.code = raw.index(b'CODE_START_\0') + 12
        self.head = raw[:self.code]
        end = self.eo - 12
        if raw[end:self.eo] != b'EXPORT_DATA\0': raise ValueError('no EXPORT_DATA marker')
        self.ins, p = [], self.code
        while p < end:
            i = Ins(); i.addr = p
            i.call, i.op, n, ln = struct.unpack_from('<4I', raw, p)
            if i.call > 1 or ln < 16 + 12 * n or p + ln > end: raise ValueError('bad instruction at %x' % p)
            i.params = [list(struct.unpack_from('<3I', raw, p + 16 + 12 * k)) for k in range(n)]
            i.data = raw[p + 16 + 12 * n:p + ln]; self.ins.append(i); p += ln
        self.exports = [struct.unpack_from('<I32sI', raw, self.eo + 40 * k) for k in range(self.ec)]
        self.tail = raw[self.eo + 40 * self.ec:]

    def save(self):
        """Serialise; every address operand is recomputed from the (possibly resized) instructions."""
        new, p = {}, self.code
        for i in self.ins:
            new[i.addr] = p; p += 16 + 12 * len(i.params) + len(i.data)
        end = p; new[self.eo - 12] = end

        def code(a, i):
            if a not in new: raise ValueError('code address %x (from %x) is not an instruction' % (a, i.addr))
            return new[a]
        out = bytearray(self.head)
        for i in self.ins:
            hd = 16 + 12 * len(i.params); base = new[i.addr]
            out += struct.pack('<4I', i.call, code(i.op, i) if i.call else i.op, len(i.params), hd + len(i.data))
            for a, b, c in i.params:
                if a == CODEPTR: b = code(b, i)
                elif a < LIT and (a >= self.code or i.addr < 0):
                    r = a - i.addr
                    if not hd <= r < hd + max(1, len(i.data)): raise ValueError('foreign data pointer %x at %x' % (a, i.addr))
                    a = base + r
                out += struct.pack('<3I', a, b, c)
            out += i.data
        out += b'EXPORT_DATA\0'
        eo = len(out)
        for t, name, a in self.exports: out += struct.pack('<I32sI', t, name, code(a, self.ins[0]) if a >= self.code else a)
        out += self.tail
        struct.pack_into('<I', out, 0x20, eo)
        return bytes(out)

    def set_data(self, i, payloads):
        """Replace the payloads of an instruction's blocks ({block index: bytes}) and move its data pointers."""
        bl = i.blocks(); hd = 16 + 12 * len(i.params); shift, out = {}, b''
        for k, (q, t, o, s) in enumerate(bl):
            shift[q] = len(out)
            if k in payloads:
                s = payloads[k]; s += b'\0' * (4 - len(s) % 4)
            out += struct.pack('<4I', t, len(s) // 4, o, len(s)) + s
        for pr in i.params:
            if self.code <= pr[0] < LIT: pr[0] = i.addr + hd + shift[pr[0] - i.addr - hd]
        i.data = out


def text(b): return b.rstrip(b'\0').decode('cp932')


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8'); ok = bad = 0
    for f in sorted(Path(sys.argv[2]).iterdir()):
        raw = f.read_bytes()
        try:
            r = Script(raw).save() == raw; ok += r; bad += not r
            if not r: print('DIFF', f.name)
        except Exception as e: bad += 1; print('FAIL', f.name, len(raw), raw[:16], e)
    print('identical', ok, 'failed', bad)
