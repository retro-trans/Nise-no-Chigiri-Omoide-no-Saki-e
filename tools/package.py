"""Make and verify the patch:  python tools/package.py VERSION [iso]   -> work/output/Nise no Chigiri EN vVERSION.xdelta
The patch is applied to the clean source and the result must equal the built image."""
import hashlib, subprocess, sys
from pathlib import Path
R = Path(__file__).resolve().parent.parent; OUT = R / 'work/output'; X = str(R / 'tools/xdelta3.exe')
sys.path.insert(0, str(R / 'tools')); import isobuild
def sha(p):
    h = hashlib.sha1()
    with open(p, 'rb') as f:
        while b := f.read(1 << 24): h.update(b)
    return h.hexdigest()
v = sys.argv[1]; iso = Path(sys.argv[2]) if len(sys.argv) > 2 else OUT / 'test.iso'; d = OUT / ('Nise no Chigiri EN v%s.xdelta' % v); t = OUT / '_verify.iso'
subprocess.run([X, '-e', '-f', '-1', '-A=', '-S', 'none', '-B', '268435456', '-s', str(isobuild.SRC), str(iso), str(d)], check=True)
subprocess.run([X, '-d', '-f', '-B', '268435456', '-s', str(isobuild.SRC), str(d), str(t)], check=True)
a, b = sha(iso), sha(t); t.unlink(); print('patch %d bytes, image SHA-1 %s, applied to clean source: %s' % (d.stat().st_size, a, 'identical' if a == b else 'DIFFERENT')); sys.exit(a != b)
