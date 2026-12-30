"""Summarise a CPK by directory: file count, bytes, magics, examples. Read-only."""
import sys, collections
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from unpack_cpk import inventory
sys.stdout.reconfigure(encoding='utf-8')
for a in sys.argv[1:]:
    h, es = inventory(Path(a))
    print('==', a, len(es), {k: h[k] for k in ('Align', 'ContentOffset', 'TocOffset', 'ItocOffset', 'EtocOffset') if k in h})
    g = collections.OrderedDict()
    for e in es: g.setdefault(e['path'].rpartition('/')[0], []).append(e)
    for d, l in g.items():
        m = collections.Counter(e['magic_hex'][:8] for e in l).most_common(3)
        c = collections.Counter(e['compression'] for e in l)
        print('%-40s n=%-6d %10d  %s %s | %s' % (d or '.', len(l), sum(e['stored_size'] for e in l), dict(c), m, ', '.join(e['path'].rpartition('/')[2] for e in l[:3])))
