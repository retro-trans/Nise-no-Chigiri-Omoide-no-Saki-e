"""ISO9660 file lookup and in-place CPK editing (same archive size, same file order)."""
import ctypes, hashlib, struct, sys, threading
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import unpack_cpk as U
_dll = None


def compress(data):
    """CRILAYLA file bytes, or the raw data when it does not shrink"""
    global _dll
    if len(data) <= 512: return data
    if _dll is None:
        _dll = ctypes.CDLL(str(Path(__file__).parent / 'crilayla.dll')); _dll.encode.restype = ctypes.c_int64
        _dll.encode.argtypes = [ctypes.c_char_p, ctypes.c_int64, ctypes.c_char_p, ctypes.c_int64]
    out = ctypes.create_string_buffer(len(data) * 2 + 1024); n = _dll.encode(data, len(data), out, len(out))
    return out.raw[:n] if 0 < n < len(data) else data


def cached(data):
    """compress() with a cache on disk keyed by content"""
    p = Path(__file__).resolve().parent.parent / 'work/cache' / hashlib.sha1(data).hexdigest()
    if p.exists(): return p.read_bytes()
    c = compress(data); p.parent.mkdir(parents=True, exist_ok=True); t = p.with_suffix('.tmp%d' % threading.get_ident()); t.write_bytes(c); t.replace(p); return c


def iso_find(f, path):
    """(byte offset, size, directory record offset) of a file"""
    f.seek(16 * 2048 + 156); r = f.read(34); lba, _, size = struct.unpack_from('<IIi', r, 2)[0], 0, struct.unpack_from('<I', r, 10)[0]
    parts = path.upper().split('/')
    for depth, name in enumerate(parts):
        f.seek(lba * 2048); d = f.read(size); p = 0; hit = None
        while p < len(d):
            n = d[p]
            if n == 0: p = (p // 2048 + 1) * 2048; continue
            nm = d[p + 33:p + 33 + d[p + 32]].decode('ascii', 'replace').split(';')[0].upper()
            if nm == name: hit = p
            p += n
        if hit is None: raise FileNotFoundError(path)
        rec = lba * 2048 + hit; lba, size = struct.unpack_from('<I', d, hit + 2)[0], struct.unpack_from('<I', d, hit + 10)[0]
    return lba * 2048, size, rec


class Cpk:
    """CPK inside an open r+b file at a byte offset; replace() keeps the archive the same size."""
    def __init__(self, f, base=0):
        self.f, self.base = f, base
        f.seek(base); h = f.read(16); hs = struct.unpack_from('<Q', h, 8)[0]; _, rows = U.utf(f.read(hs)); self.h = rows[0]
        self.toc = base + self.h['TocOffset']; f.seek(self.toc); t = f.read(16); self.tsize = struct.unpack_from('<Q', t, 8)[0]
        self.tab = bytearray(f.read(self.tsize)); assert self.tab[:4] == b'@UTF', 'masked TOC'
        _, self.rows = U.utf(bytes(self.tab)); self.origin = base + min(self.h['TocOffset'], self.h['ContentOffset'])
        self._cols(); self.index = {'/'.join(x for x in (r.get('DirName'), r['FileName']) if x): i for i, r in enumerate(self.rows)}
        self.align = self.h['Align']; self.free = []
        end = sorted(r['FileOffset'] for r in self.rows); nxt = dict(zip(end, end[1:] + [self.h['ContentOffset'] + self.h['ContentSize'] - min(self.h['TocOffset'], self.h['ContentOffset'])]))
        self.slot = [nxt[r['FileOffset']] - r['FileOffset'] for r in self.rows]

    def _cols(self):
        t = self.tab; self.roff, self.width = struct.unpack_from('>I', t, 8)[0] + 8, struct.unpack_from('>H', t, 26)[0]
        n = struct.unpack_from('>H', t, 24)[0]; sb = struct.unpack_from('>I', t, 12)[0] + 8; p, q, self.col = 32, 0, {}
        w = {0: 1, 1: 1, 2: 2, 3: 2, 4: 4, 5: 4, 6: 8, 7: 8, 8: 4, 9: 8, 10: 4, 11: 8}
        for _ in range(n):
            fl, so = struct.unpack_from('>BI', t, p); p += 5; k = fl & 15; name = t[sb + so:t.index(0, sb + so)].decode()
            if fl & 0xF0 == 0x30: p += w[k]
            elif fl & 0xF0 == 0x50: self.col[name] = (q, {2: '>H', 4: '>I', 6: '>Q'}.get(k)); q += w[k]

    def read(self, name):
        r = self.rows[self.index[name]]; self.f.seek(self.origin + r['FileOffset']); d = self.f.read(r['FileSize'])
        return U.native_decoder()(d, r['ExtractSize']) if d[:8] == b'CRILAYLA' else d

    def _set(self, i, **kw):
        for k, v in kw.items():
            o, fm = self.col[k]; struct.pack_into(fm, self.tab, self.roff + i * self.width + o, v); self.rows[i][k] = v

    def drop(self, name, stub):
        """replace an unused file by a small stub and hand its space to other files"""
        i = self.index[name]; self._write(i, stub); a = self.align; keep = -(-len(stub) // a) * a
        if self.slot[i] > keep: self.free.append([self.rows[i]['FileOffset'] + keep, self.slot[i] - keep]); self.slot[i] = keep

    def _write(self, i, data):
        c = compress(data); self.f.seek(self.origin + self.rows[i]['FileOffset']); pad = -(-len(c) // self.align) * self.align - len(c)
        self.f.write(c + b'\0' * min(pad, max(0, self.slot[i] - len(c)))); self._set(i, FileSize=len(c), ExtractSize=len(data)); return len(c)

    def replace(self, name, data):
        i = self.index[name]; c = compress(data); need = -(-len(c) // self.align) * self.align; moved = False
        if need > self.slot[i]:
            s = min((s for s in self.free if s[1] >= need), key=lambda s: s[1], default=None)
            if s is None: raise ValueError('no room in the CPK for %s (%d bytes)' % (name, need))
            self.free.append([self.rows[i]['FileOffset'], self.slot[i]]); self._set(i, FileOffset=s[0]); self.slot[i] = need; s[0] += need; s[1] -= need; moved = True
        self.f.seek(self.origin + self.rows[i]['FileOffset']); self.f.write(c + b'\0' * (need - len(c)))
        self._set(i, FileSize=len(c), ExtractSize=len(data)); return len(c), moved

    def pool(self, items, raw=()):
        """replace many files at once: {name: data}.  Their slots and the freed space are merged, then filled largest first,
        so files may change places inside the archive; names in raw stay uncompressed.  Returns (bytes needed, bytes available)."""
        compress(bytes(1024))                                   # load the DLL once, then compress on several threads
        with ThreadPoolExecutor(6) as ex: c = dict(zip(items, ex.map(lambda n: items[n] if n in raw else cached(items[n]), items)))
        a = self.align; up = lambda n: -(-n // a) * a
        self.free += [[self.rows[self.index[n]]['FileOffset'], self.slot[self.index[n]]] for n in items]; self.free.sort(); m = []
        for o, z in self.free:
            if m and m[-1][0] + m[-1][1] == o: m[-1][1] += z
            else: m.append([o, z])
        need = sum(up(len(x)) for x in c.values()); have = sum(z for _, z in m)
        for n in sorted(c, key=lambda n: -len(c[n])):
            i = self.index[n]; k = up(len(c[n])); s = min((s for s in m if s[1] >= k), key=lambda s: s[1], default=None)
            if s is None: raise ValueError('no room in the CPK for %s (%d bytes; %d needed, %d available)' % (n, k, need, have))
            self._set(i, FileOffset=s[0], FileSize=len(c[n]), ExtractSize=len(items[n])); self.slot[i] = k
            self.f.seek(self.origin + s[0]); self.f.write(c[n] + b'\0' * (k - len(c[n]))); s[0] += k; s[1] -= k
        self.free = [s for s in m if s[1]]; return need, have

    def finish(self):
        self.f.seek(self.toc + 16); self.f.write(self.tab)
