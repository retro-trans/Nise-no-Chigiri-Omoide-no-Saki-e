"""Start an output ISO: full copy the first time, afterwards only EBOOT.BIN and INSTALL.cpk are restored from the original."""
import os, shutil, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import isocpk
ROOT = Path(__file__).resolve().parent.parent
SRC = next(p for p in ROOT.glob('*.iso'))
FILES = ('PSP_GAME/SYSDIR/EBOOT.BIN', 'PSP_GAME/USRDIR/INSTALL.cpk', 'PSP_GAME/PARAM.SFO', 'PSP_GAME/USRDIR/data/jis2ucs.bin')


def fresh(out):
    out = Path(out)
    if not out.exists() or out.stat().st_size != SRC.stat().st_size: shutil.copyfile(SRC, out)
    f = open(out, 'r+b')
    with open(SRC, 'rb') as s:
        for p in FILES:
            o, n, rec = isocpk.iso_find(s, p); s.seek(o); f.seek(o)
            while n > 0: b = s.read(min(n, 1 << 24)); f.write(b); n -= len(b)
            s.seek(rec); r = s.read(64); f.seek(rec); f.write(r[:r[0]])
    return f


def put_eboot(f, data):
    o, n, _ = isocpk.iso_find(f, FILES[0]); assert len(data) <= n; f.seek(o); f.write(bytes(data) + b'\0' * (n - len(data)))


def ucs_table():
    """character table for the system's save and load dialogs (u16 per Shift-JIS code): the font's punctuation codes get their real characters"""
    import struct, font
    with open(SRC, 'rb') as s: o, n, _ = isocpk.iso_find(s, FILES[3]); s.seek(o); t = bytearray(s.read(n))
    for ch, c in font.CHARMAP.items(): struct.pack_into('<H', t, 2 * c, ord(ch))
    return bytes(t)


def put_table(f):
    t = ucs_table(); f.seek(isocpk.iso_find(f, FILES[3])[0]); f.write(t)


def cpk(f): return isocpk.Cpk(f, isocpk.iso_find(f, FILES[1])[0])
