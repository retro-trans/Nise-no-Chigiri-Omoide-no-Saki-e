"""Archive several captures in the current playtest gallery: python tools/shots_add.py STAGE BUILD "name|screen|route[|note]" ...   (name = work/ui/shots/<name>.png or a path)"""
import subprocess, sys
from pathlib import Path
R = Path(__file__).resolve().parent.parent; run = R / (R / 'work/playtests/CURRENT').read_text().strip()
G = Path.home() / '.claude/skills/playtest-retro-trans-game/scripts/gallery.py'
def path(n):
    p = run / 'raw' / n if '/' in n and not Path(n).is_absolute() or n.startswith(('B', 'x_')) else Path(n) if '/' in n else R / 'work/ui/shots' / (n + '.png')
    if '/' in n and not p.exists(): p = next(iter(p.parent.glob(p.name[:3] + '*.png')), p)       # 043 finds 043_map.png
    if not p.exists(): sys.exit('missing: %s (nothing added)' % p)
    return p


T = [x.split('|') for x in sys.argv[3:]]; P = [path(t[0]) for t in T]
for (n, s, r, *o), p in zip(T, P):
    subprocess.run([sys.executable, str(G), str(run), 'add', str(p), '--stage', sys.argv[1], '--screen', s, '--build', sys.argv[2], '--route', r] + (['--note', o[0]] if o else []) + (['--bug', o[1], '--result', o[2]] if len(o) > 2 else []), check=True, stdout=subprocess.DEVNULL)
