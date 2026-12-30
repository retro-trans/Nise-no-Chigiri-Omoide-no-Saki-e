"""Write copies of the translation without any Japanese for version control:  python tools/strip_jp.py
work/translation/en/script/*.txt -> translation/en/*.en.json {row: English}; tables and movie captions -> translation/en/tables.en.json (back again: setup_source.py).  Rows with Japanese stop the run."""
import json, re, sys
from pathlib import Path
R = Path(__file__).resolve().parent.parent; T = R / 'work/translation/en'; O = R / 'translation/en'; JA = re.compile('[\u3040-\u30ff\u4e00-\u9fff]')
O.mkdir(parents=True, exist_ok=True); n = 0; bad = []
for p in sorted((T / 'script').glob('*.txt')):
    d = dict(l.split('\t', 1) for l in p.read_text('utf-8').splitlines() if '\t' in l); bad += ['%s:%s' % (p.stem, k) for k, v in d.items() if JA.search(v)]; n += len(d)
    (O / (p.stem + '.en.json')).write_text(json.dumps(d, ensure_ascii=False, indent=0), 'utf-8', newline='\n')
t = {}
for p in sorted(T.glob('*.txt')) + sorted((T / 'movies').glob('*.txt')):                     # names.txt and labels.txt pair Japanese names and labels with English: allowed
    t[p.relative_to(T).with_suffix('').as_posix()] = L = p.read_text('utf-8').splitlines()
    if p.stem not in ('names', 'labels'): bad += [p.stem + ': ' + x for x in L if JA.search(x)]
(O / 'tables.en.json').write_text(json.dumps(t, ensure_ascii=False, indent=0), 'utf-8', newline='\n')
print(n, 'rows written,', len(bad), 'with Japanese', bad[:10]); sys.exit(bool(bad))
