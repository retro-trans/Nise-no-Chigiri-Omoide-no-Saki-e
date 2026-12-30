"""Run input steps against this project's headless PPSSPP (muted: no audio device).
python tools/play.py [--boot ISO] step...   steps: cross circle start up ... | x5:cross | w1.5 (seconds) | s:name (work/ui/shots/name.png)
| save:name / load:name (state) | hold:button:frames | settle (wait for a still picture) | m:N (title cursor on entry N, 0 Start .. 6 Install) | @title @new (routes) | sheet:name (contact sheet of all shots of this call)"""
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import emu, ppsspp_ctl as P
from PIL import Image
SH = os.path.join(emu.ROOT, 'work', 'ui', 'shots')
def menu(ws, want):
    """from the title, the opening movie or a page above them: put the title cursor on entry want (0 Start ... 6 Install), by looking at the picture"""
    p = os.path.join(SH, '_menu_%s.png' % emu.INST); wait = 0
    for _ in range(40):
        P.headless_shot(ws, p); a = Image.open(p).convert('RGB')
        red = a.split()[0]; bar = [red.crop((192, 60 + round(24.4 * i), 288, 75 + round(24.4 * i))).resize((1, 1), Image.BOX).getpixel((0, 0)) for i in range(7)]; b = a.crop((5, 150, 120, 260)).resize((1, 1), Image.BOX).getpixel((0, 0))
        blue = b[2] > 100 and b[0] < 40; on = max(range(7), key=bar.__getitem__)
        if blue and bar[on] > 110 and sorted(bar)[-2] < 75:
            if on == want: return
            P.press(ws, ['down' if want > on else 'up'], 4); time.sleep(.12); wait = 0; continue
        wait += 1
        if wait % 4 == 1: P.press(ws, ['start' if blue or wait > 12 else 'cross'], 5)
        time.sleep(.45)
    raise SystemExit('title menu not found')
def run(ws, steps):
    shots = []
    for s in steps:
        if s[0] == 'w' and s[1:].replace('.', '').isdigit(): time.sleep(float(s[1:]))
        elif s.startswith('s:'):
            p = os.path.join(SH, s[2:] + '.png'); P.headless_shot(ws, p); shots.append(p)
        elif s.startswith('save:') or s.startswith('load:'):
            f = os.path.join(emu.ROOT, 'work', 'emulator', 'states', s[5:] + '.ppst'); print(s, {k: v for k, v in ws.call('game.state.' + s[:4], path=f).items() if k != 'ticket'})
        elif s == 'settle':                                     # wait until the picture is lit and stands still (fades, loading)
            p = os.path.join(SH, '_settle_%s.png' % emu.INST); last = None; ok = 0; t = time.time()
            while ok < 2 and time.time() - t < 12:
                P.headless_shot(ws, p); im = Image.open(p).convert('L').resize((60, 34)); b = im.tobytes()
                ok = ok + 1 if last and max(b) > 60 and sum(abs(x - y) for x, y in zip(b, last)) < 1.5 * len(b) else 0; last = b; time.sleep(.12)
        elif s.startswith('m:'): menu(ws, int(s[2:]))
        elif s.startswith('hold:'):
            _, b, f = s.split(':'); P.press(ws, [b], int(f))
        elif s.startswith('sheet:'):
            im = [Image.open(p).convert('RGB').crop((0, 0, 480, 272)) for p in shots]; c = min(3, len(im)); r = -(-len(im) // c)
            o = Image.new('RGB', (c * 484, r * 276), (255, 0, 255))
            for k, i in enumerate(im): o.paste(i, (k % c * 484, k // c * 276))
            o.save(os.path.join(SH, s[6:] + '.png'))
        else:
            n, b = (int(s[1:s.index(':')]), s[s.index(':') + 1:]) if s[0] == 'x' and ':' in s else (1, s)
            for _ in range(n): P.press(ws, [b], 5); time.sleep(.12)
if __name__ == '__main__':
    a = sys.argv[1:]
    if a[:1] == ['--boot']: emu.start(a[1]); a = a[2:]; time.sleep(2)
    M = {'@title': 'w2 start w1 start w1 start w1 cross w1 start w1 up w.3',                     # boot -> title menu, cursor on Start
         '@new': 'circle w2.2 settle start w.8 circle w.8 left w.2 circle w2 settle start w.8 circle w.8 left w.2 circle w2 settle'}  # title menu -> default names -> fiction notice
    a = [y for x in a for y in M.get(x, x).split()]
    ws = P.connect(20); run(ws, a); ws.close()
