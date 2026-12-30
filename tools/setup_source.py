"""Prepare a fresh clone for building (needs your own copy of the game, v1.02, ULJM05915):
  python tools/setup_source.py GAME.iso DECRYPTED_EBOOT.BIN [--movies]
1. checks both files, 2. unpacks INSTALL.cpk to work/source/install, 3. writes the English working files work/translation/en from translation/en
(existing ones are kept), 4. compiles tools/crilayla.dll with gcc.  --movies also copies the movies (only for previews and caption_gaps.py).
The image must lie in the project folder.  Decrypted EBOOT: PPSSPP with DumpDecryptedEboots = True writes PSP/SYSTEM/DUMP/ULJM05915_EBOOT.BIN."""
import hashlib, json, shutil, subprocess, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import isocpk, unpack_cpk
R = Path(__file__).resolve().parent.parent; W = R / 'work'; T = W / 'translation/en'; E = R / 'translation/en'
ISO, EBOOT = 'a7a660f4b5258d565c216dedfaeb85f5223b915b', 'edca179d2cc21a9b66d1f657206887637b361f8a'
MOVIES = ['crilogo', 'if', 'mate', 'op'] + ['ed%d' % n for n in range(1, 10)]


def sha(p):
    h = hashlib.sha1()
    with open(p, 'rb') as f:
        while b := f.read(1 << 24): h.update(b)
    return h.hexdigest()


def english():
    """translation/en/*.en.json -> work/translation/en; files that exist are left alone"""
    new = 0; out = {'script/%s.txt' % p.name[:-8]: ['%s\t%s' % x for x in json.loads(p.read_text('utf-8')).items()] for p in E.glob('*.en.json') if p.name != 'tables.en.json'}
    out.update((k + '.txt', v) for k, v in json.loads((E / 'tables.en.json').read_text('utf-8')).items())
    for n, L in out.items():
        p = T / n; p.parent.mkdir(parents=True, exist_ok=True)
        if not p.exists(): p.write_text('\n'.join(L) + '\n', 'utf-8', newline='\n'); new += 1
    ids = sorted({n[7:-4] for n in out if n.startswith('script/')} - {'0'} | {'3000'}, key=int)          # 3000 has no text
    (W / 'source/reachable.json').write_text(json.dumps(ids)); print('English working files: %d new, %d kept' % (new, len(out) - new))


def main(a):
    f = [Path(x).resolve() for x in a if not x.startswith('--')]
    if len(f) != 2: sys.exit(__doc__)
    iso, eboot = f
    if iso.parent != R: sys.exit('put the image in ' + str(R))
    for p, want in ((iso, ISO), (eboot, EBOOT)):
        if sha(p) != want: sys.exit('%s: SHA-1 is not %s (wrong version?)' % (p.name, want))
    for d in ('source/eboot', 'source/install', 'translation/en', 'cache', 'review', 'output', 'movies/src', 'ui'): (W / d).mkdir(parents=True, exist_ok=True)
    if eboot != W / 'source/eboot/EBOOT.dec.bin': shutil.copyfile(eboot, W / 'source/eboot/EBOOT.dec.bin')
    english()
    if not shutil.which('gcc'): sys.exit('gcc (64 bit) is needed on PATH')
    dll = R / 'tools/crilayla.dll'
    if not dll.exists(): subprocess.run(['gcc', '-shared', '-O3', str(R / 'tools/crilayla.c'), '-o', str(dll)], check=True)
    with open(iso, 'rb') as s:
        if '--movies' in a:
            for m in MOVIES:
                o, n, _ = isocpk.iso_find(s, 'PSP_GAME/USRDIR/movie/%s.pmf' % m); s.seek(o); (W / 'movies/src' / (m + '.pmf')).write_bytes(s.read(n))
        c = isocpk.Cpk(s, isocpk.iso_find(s, 'PSP_GAME/USRDIR/INSTALL.cpk')[0]); dec = unpack_cpk.native_decoder(); raw = isocpk.U.native_decoder; isocpk.U.native_decoder = lambda: dec
        for n in c.index:
            p = W / 'source/install' / n; p.parent.mkdir(parents=True, exist_ok=True); p.write_bytes(c.read(n))
        isocpk.U.native_decoder = raw; print('unpacked %d files' % len(c.index))
    print('ready: python tools/build.py')


if __name__ == '__main__': main(sys.argv[1:])
