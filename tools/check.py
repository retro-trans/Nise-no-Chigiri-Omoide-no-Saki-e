"""English scene text: read, smarten, wrap and check.   python tools/check.py [-v] <script> ...   (default: every script)
Files: work/translation/en/script/<script>.txt, one "<number>TAB<English>" per page, plain keyboard quotes allowed."""
import sys, re, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import scenes, simulate, font
LINE, LINES, CHOICE = 520, 3, 430         # text units; the box holds 527
NAME = {'@M': 'Mana', '@S': 'Shiro'}      # width of the default names; players may enter up to 5 characters
WIDE = {'@M': 'MMMMM', '@S': 'MMMMM'}


def smart(t):
    t = t.replace('...', '\u2026').replace('--', '\u2014').replace('\u2015', '\u2014')
    t = re.sub(r'(^|[\s(\[{\u2018])"(?=\S)', '\\1\u201c', t); t = re.sub(r'([\u2014\u2026])"(?=[\w{@\u2026\'(])', '\\1\u201c', t); t = t.replace('"', '\u201d')
    t = re.sub(r"(?i)(^|[\s(\[{\u2014\u201c])'(?=(?:tis|twas|em|til|round|cause|bout|n)\b)", '\\1\u2019', t)
    t = re.sub(r"(^|[\s(\[{\u201c])'(?=\S)", '\\1\u2018', t); t = re.sub(r"([\u2014\u2026])'(?=[\w{@(])", '\\1\u2018', t); return t.replace("'", '\u2019')


def width(t):
    for k, v in NAME.items(): t = t.replace(k, v)
    return simulate.width(re.sub('[{}]', '', t))


def wrap(t, limit=LINE):
    """Fewest lines that fit, then evened out so that no line is left with a single word."""
    best = greedy(t, limit); n = len(best); lim = limit
    while n > 1 and lim > limit * .55:
        lim -= 8; w = greedy(t, lim)
        if len(w) > n or max(map(width, w)) > limit: break
        best = w
    return best


def greedy(t, limit):
    out = []
    for part in t.split('|'):
        cur = ''
        for w in re.findall(r'\S+?\u2014(?=\w)|\S+', part):
            glue = '' if cur.endswith('\u2014') and not joined(part, cur, w) else ' '
            n = cur + (glue if cur else '') + w
            if cur and width(n) > limit: out.append(cur); cur = w
            else: cur = n
        out.append(cur)
    return out


def joined(part, cur, w): return (cur.split(' ')[-1] + ' ' + w) in part


def load(name):
    f = scenes.EN / (name + '.txt'); d = {}
    if not f.exists(): return None
    for l in f.read_text('utf-8-sig').splitlines():
        if l.strip():
            a, _, b = l.partition('\t'); d[a.strip()] = b.strip()
    return d


SPOKEN = {('434', '93'), ('437', '86')}      # speech whose brackets the Japanese forgot


def check(name, P=None):
    P = P or json.loads((scenes.PAGES / (name + '.json')).read_text('utf-8')); d = load(name); bad = []
    if d is None: return ['no file'], 0
    hide = scenes.variants(P); want = {p['id'].split(':')[1]: p for p in P if p['kind'] != 'boiler' and p['id'] not in hide and p['text'].strip('\u3000 ')}
    for k in want:
        if not d.get(k): bad.append('%s missing' % k)
    for k, v in d.items():
        if k not in want: bad.append('%s not in the sheet' % k); continue
        p = want[k]; ja = p['text']; t = smart(v)
        for g in '@M', '@S':
            if ja.count(g) and not t.count(g): bad.append('%s lost %s' % (k, g))
        if ja.count('{') != t.count('{') or t.count('{') != t.count('}'): bad.append('%s linked words {} %d, expected %d' % (k, t.count('{'), ja.count('{')))
        if re.search('[\u3040-\u30ff\u4e00-\u9fff\uff01-\uff5e]', t): bad.append('%s Japanese left: %s' % (k, v))
        else:
            try: font.enc(t)
            except UnicodeEncodeError as e: bad.append('%s character not in the font: %r' % (k, e.object[e.start]))
            odd = [c for c in t if ord(c) > 0x7e and c not in font.CHARMAP]
            if odd: bad.append('%s character not in the font: %s' % (k, ''.join(odd))); continue
        if '#' in t: bad.append('%s contains #' % k)
        if ja[:1] in '\u300c' and ja[-1:] == '\u300d' and not (t[:1] == '\u201c' and t[-1:] == '\u201d'): bad.append('%s speech needs opening and closing quotes: %s' % (k, v))
        if ja[:1] not in '\u300c\u300e\uff08{' and p['kind'] == 'page' and t[:1] == '\u201c' and t[-1:] == '\u201d' and '\u300c' not in ja and (name, k) not in SPOKEN: bad.append('%s narration must not be quoted: %s' % (k, v))
        try:
            if p['kind'] == 'choice':
                if width(t) > CHOICE: bad.append('%s choice too wide (%d/%d)' % (k, width(t), CHOICE))
            else:
                w = wrap(t)
                if len(w) > LINES: bad.append('%s too long: %d lines, cut about %d characters: %s' % (k, len(w), sum(width(x) for x in w[LINES:]) // 10 + 1, v))
        except KeyError as e: bad.append('%s cannot measure %s' % (k, e))
    return bad, len(want)


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8'); a = [x for x in sys.argv[1:] if x != '-v']; names = a or scenes.retail(); n = e = 0; miss = []
    for x in names:
        b, c = check(x); n += c; 
        if b == ['no file']: miss.append(x); continue
        e += len(b)
        for l in b: print(x, l)
    print('scripts %d (no file: %d %s), pages %d, problems %d' % (len(names), len(miss), ' '.join(miss[:12]), n, e))
