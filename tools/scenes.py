"""Scene text: extract page records from the STCM2L scripts and put English pages back.

A page = consecutive D2 lines shown together; it ends at D3 (page end) or at any other instruction that is not a
voice/speaker/sprite call.  Record ids: "<script>:<n>" in file order (kinds: page, choice).  Every script carries the same
"thank you for playing" block (kind boiler), stored once as BOILER.
python tools/scenes.py extract   -> work/source/pages/<script>.json + work/source/sheets/<script>.txt + coverage numbers
"""
import sys, json, re, hashlib
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from stcm2l import Script
ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / 'work/source/install/script'; PAGES = ROOT / 'work/source/pages'; SHEETS = ROOT / 'work/source/sheets'
EN = ROOT / 'work/translation/en/script'


def retail(): 
    r = json.loads((ROOT / 'work/source/reachable.json').read_text('utf-8')); return sorted((str(x) for x in r), key=lambda x: (int(x), x))


def sj(i):
    return [b[3].rstrip(b'\0').decode('cp932', 'replace') for b in (i.blocks() or []) if b[1] == 0]


def pages(s):
    """[{kind, spk, ins:[instruction indexes of the lines], ja:[lines]}]"""
    out, cur, spk = [], None, ''
    for k, i in enumerate(s.ins):
        if i.call: cur = None if cur is None else cur; continue
        if i.op == 0xD4: spk = (sj(i) or [''])[0]; cur = None
        elif i.op == 0xD2:
            t = sj(i)
            if not t: continue
            if cur is None: cur = {'kind': 'page', 'spk': spk, 'ins': [], 'ja': []}; out.append(cur)
            cur['ins'].append(k); cur['ja'].append(t[0])
        elif i.op == 0xE7: out.append({'kind': 'choice', 'spk': '', 'ins': [k], 'ja': sj(i)}); cur = None
        elif i.op == 0xD3: cur = None; spk = ''
        elif i.op in (0, 1, 5, 0x67): cur = None
    return out


def join(lines):
    t = ''.join(l.strip('\u3000 ') if n else l.rstrip('\u3000 ') for n, l in enumerate(lines)); t = t.lstrip('\u3000')
    t = re.sub(r'#Kana\[\d+,[^\]]*\]', '', t)
    return t.replace('#Color[1]', '{').replace('#Color[0]', '}').replace('#Name[1]', '@M').replace('#Name[2]', '@S')


BOILER_HEAD = '\u3053\u3053\u307e\u3067\u300e\u4e8c\u4e16'


def records(name):
    s = Script((SRC / name).read_bytes()); P = pages(s); n = 0; out = []
    for p in P:
        p['text'] = join(p['ja'])
        if p['kind'] == 'page' and p['ins'][0] < len(s.ins) and in_boiler(s, p, P): p['kind'] = 'boiler'; p['id'] = 'boiler:%d' % sum(1 for q in out if q['kind'] == 'boiler')
        else: n += 1; p['id'] = '%s:%d' % (name, n)
        p['hash'] = hashlib.sha1(''.join(p['ja']).encode('utf-8')).hexdigest()[:10]; out.append(p)
    return s, out


BRACE = re.compile(r'\{([^}]*)\}')


def variants(P):
    """{id: (id of the fullest variant, [kept flag per brace of that variant])} for neighbouring pages that differ only in
    which linked words are still highlighted (the game shows a word in red until its glossary entry is unlocked)"""
    out, k = {}, 0
    while k < len(P):
        bare = BRACE.sub(r'\1', P[k]['text']); j = k + 1
        while j < len(P) and P[k]['kind'] == P[j]['kind'] == 'page' and P[j]['spk'] == P[k]['spk'] and '{' in ''.join(q['text'] for q in P[k:j]) and BRACE.sub(r'\1', P[j]['text']) == bare: j += 1
        if j - k > 1:
            G = P[k:j]; full = max(G, key=lambda q: q['text'].count('{')); w = BRACE.findall(full['text'])
            for q in G:
                if q is full: continue
                rest = BRACE.findall(q['text']); keep = []
                for x in w:
                    if rest and rest[0] == x: keep.append(True); rest.pop(0)
                    else: keep.append(False)
                if not rest: out[q['id']] = (full['id'], keep)
        k = j
    return out


def strip_braces(en, keep):
    it = iter(keep); return BRACE.sub(lambda m: m[0] if next(it, False) else m[1], en)


def in_boiler(s, p, P):
    a = next((q['ins'][0] for q in P if q['ja'][0].startswith(BOILER_HEAD)), None)
    return a is not None and a <= p['ins'][0] <= a + 60


if __name__ == '__main__' and sys.argv[1:2] == ['extract']:
    from collections import Counter
    sys.stdout.reconfigure(encoding='utf-8'); PAGES.mkdir(exist_ok=True); SHEETS.mkdir(exist_ok=True); c = Counter(); L = Counter(); B = Counter(); big = []
    for r in retail():
        s, P = records(r); PAGES.joinpath(r + '.json').write_text(json.dumps(P, ensure_ascii=False), 'utf-8'); o = []; hide = variants(P)
        for p in P:
            c[p['kind']] += 1; c[p['kind'] + ' chars'] += len(p['text'])
            if p['kind'] == 'boiler': B[p['id'], p['text']] += 1; continue
            if p['kind'] == 'page': L[len(p['ja'])] += 1
            if p['id'] in hide or not p['text'].strip('\u3000 '): c['auto'] += 1; continue
            if len(p['ja']) > 3: big.append((p['id'], p['ja']))
            o.append('%s\t%s\t%s' % (p['id'].split(':')[1], p['spk'].replace('#Name[1]', '@M').replace('#Name[2]', '@S').replace('\u3000', '') if p['kind'] == 'page' else '<choice>', p['text']))
        SHEETS.joinpath(r + '.txt').write_text('\n'.join(o) + '\n', 'utf-8')
    print(c, L); print(len(big), big[:12]); print(B)


# ---- English import -------------------------------------------------------------------------------------------------
CHAP = {'\u5e8f\u7ae0': 'Prologue', '\u7d42\u7ae0': 'Final Chapter'}
NUM = {c: n for n, c in enumerate('\u4e00\u4e8c\u4e09\u56db\u4e94\u516d\u4e03\u516b\u4e5d', 1)}
HERO = {'\u5c0f\u5cf6\u5f25\u592a\u90ce': 'Yatarou', '\u5200\u5100\u517c\u4e45': 'Kanehisa', '\u5c71\u672c\u52d8\u52a9': 'Kansuke'}
BOILER = 'Thank you so much for playing\n\u201cNise no Chigiri: Omoide no Saki e\u201d to the very end!'


def names():
    return dict(l.split('|') for l in (ROOT / 'work/translation/en/names.txt').read_text('utf-8').splitlines() if l)


def chapter(t, nm):
    if t in CHAP: return CHAP[t]
    m = re.fullmatch('\u7b2c(.)\u7ae0', t)
    if m: return 'Chapter %d' % NUM[m[1]]
    who, _, n = t.partition('\u3000'); return '%s: Chapter %d' % (HERO.get(who) or nm[who], NUM[n[0]])


def codes(t): return t.replace('{', '#Color[1]').replace('}', '#Color[0]').replace('@M', '#Name[1]').replace('@S', '#Name[2]')


def english(name, P):
    """{page id: [lines]} for every translated page of a script (highlight variants are derived)"""
    import check
    d = check.load(name) or {}; hide = variants(P); out = {}
    for p in P:
        i = p['id']
        if p['kind'] == 'boiler': out[i] = BOILER.split('\n'); continue
        if i in hide: t = d.get(hide[i][0].split(':')[1]); t = t and strip_braces(t, hide[i][1])
        else: t = d.get(i.split(':')[1])
        if t: t = check.smart(t); out[i] = [t] if p['kind'] == 'choice' else check.wrap(t)
        elif not p['text'].strip('\u3000 '): out[i] = None
    return out


def carry(lines):
    """close and reopen a highlighted word that wraps to the next line"""
    out, on = [], False
    for l in lines:
        l = ('{' if on else '') + l; on = l.rfind('{') > l.rfind('}'); out.append(l + ('}' if on else ''))
    return out


def build(name):
    """English script bytes, (pages done, pages total)"""
    import font
    from stcm2l import Ins
    s, P = records(name); E = english(name, P); nm = names(); voice = {k.replace('\u3000', ''): v for k, v in nm.items()} | {'\u305d\u306e\u4ed6': 'Others'}; extra, drop, done, tot, uid = {}, set(), 0, 0, -1
    target = {i.op for i in s.ins if i.call} | {p[1] for i in s.ins for p in i.params if p[0] == 0xFFFFFF41} | {a for _, _, a in s.exports}
    for p in P:
        e = E.get(p['id'], 0)
        if e is None: continue
        tot += 1
        if e == 0: continue
        done += 1; e = carry(e); k = p['ins']
        for n, l in enumerate(e):
            b = font.enc(codes(l))
            if n < len(k): s.set_data(s.ins[k[n]], {0: b})
            else:
                src = s.ins[k[-1]]; c = Ins(); c.addr = uid * 0x100000; uid -= 1; c.call, c.op, c.prefix = 0, src.op, None
                c.params = [[c.addr + (q[0] - src.addr), q[1], q[2]] if s.code <= q[0] < 0xFF000000 else list(q) for q in src.params]; c.data = src.data
                extra.setdefault(k[-1], []).append((c, b))
        for x in k[len(e):]:
            if s.ins[x].addr in target: s.set_data(s.ins[x], {0: b''})
            else: drop.add(x)
    for i in s.ins:
        if i.call: continue
        if i.op == 0xD4 and sj(i): s.set_data(i, {0: font.enc(nm[sj(i)[0]])})
        elif i.op == 0x1D7:                                    # default names of the heroine and the ermine
            b = [k for k, x in enumerate(i.blocks()) if x[1] == 0]; s.set_data(i, {b[0]: (b'Mana', b'Shiro')[i.params[0][0] & 0xFF]})
        elif i.op == 0x1AE and sj(i): s.set_data(i, {0: font.enc(voice[sj(i)[0]])})        # Config > Sound: names of the voices (32-byte cells)
        elif i.op == 0xD8 and sj(i): s.set_data(i, {0: font.enc(chapter(sj(i)[0], nm))})
    new = []
    for k, i in enumerate(s.ins):
        if k not in drop: new.append(i)
        for c, b in extra.get(k, []):
            q = c.data; import struct; t = struct.unpack_from('<4I', q); b += b'\0' * (4 - len(b) % 4); c.data = struct.pack('<4I', t[0], len(b) // 4, t[2], len(b)) + b; new.append(c)
    s.ins = new; return s.save(), (done, tot)
