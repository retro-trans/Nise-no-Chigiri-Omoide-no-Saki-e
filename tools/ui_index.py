"""work/ui/labels.json: every repainted label with its archive file, position and size (taken from the painter itself)"""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import images, paint
L = []; cur = ['']; T = paint.Sheet.text
def text(self, box, s, st, size, *a, **k):
    x, y, w, h = box; r = a[1] if len(a) > 1 else k.get('rot', 0); L.append(dict(id='%s#%d' % (cur[0], sum(l['file'] == cur[0] for l in L)), file=cur[0], text=s, x=x, y=y, width=w, height=h, size=size, rotation=r)); return T(self, box, s, st, size, *a, **k)
paint.Sheet.text = text
for n in images.PAGES: cur[0] = n; images.make(n)
(images.R / 'work/ui/labels.json').write_text(json.dumps(L, ensure_ascii=False, indent=1), 'utf-8'); print(len(L), 'labels in', len({l['file'] for l in L}), 'files')
