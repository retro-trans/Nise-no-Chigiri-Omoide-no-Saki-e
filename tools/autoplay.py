"""Play on its own from a running game: skip through scenes, take the N-th choice, visit people on the map; saves a picture whenever the screen is new.
python tools/autoplay.py OUTDIR SECONDS [choice moves, e.g. 0102] [map moves, e.g. 1]    (start the emulator and the game first)"""
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import emu, ppsspp_ctl as P
import numpy as np
from PIL import Image
out, sec = sys.argv[1], float(sys.argv[2]); pick = sys.argv[3] if len(sys.argv) > 3 else '0'; go = int(sys.argv[4]) if len(sys.argv) > 4 else 1; os.makedirs(out, exist_ok=True)
ws = P.connect(20); t0 = time.time(); n = 0; seen = []; tmp = os.path.join(out, '_t.png'); still = c = 0; last = None; boards = []
def press(b, w=.25): P.press(ws, [b], 5); time.sleep(w)
def shot():
    P.headless_shot(ws, tmp); return Image.open(tmp).convert('RGB').crop((0, 0, 480, 272))
def near(a, b): return sum(abs(x - y) for x, y in zip(a, b)) / len(a)
def skip_on(a): r = a[4:60, 385:478]; return ((r[..., 0] > 120) & (r[..., 1] < 95) & (r[..., 2] < 90)).sum() > 250
def on_map(a):                                          # the "Day N" board: dark letters on cream
    r = a[11:30, 20:62]; cream = ((r[..., 0] > 190) & (r[..., 1] > 170) & (r[..., 2] > 120)).mean(); ink = (r.sum(2) < 260).mean(); return .66 < cream < .78 and .14 < ink < .21
def cursor(a): r = a[254:271, 402:442]; return ((r[..., 0] > 150) & (r[..., 1] < 70)).sum() > 40
def popup(a): r = a[100:119, 145:330]; return ((r[..., 0] > 190) & (r[..., 1] > 180) & (r[..., 2] > 150)).mean() > .5
tries = 0; hero = os.environ.get('NC_HERO'); nxt = 0                 # NC_HERO=3: keep this hero's affection high (tools/cheat.py), the others at 0
if hero: import cheat
def title(im): a = np.asarray(im).astype(int); return a[150:260, 5:120, 2].mean() > 110 and a[150:260, 5:120, 0].mean() < 25 and a[60:100, 240:300].std() > 40
while time.time() - t0 < sec:
    if hero and time.time() > nxt:
        nxt = time.time() + 6
        for i, x in enumerate(cheat.slots(ws)): ws.call('memory.write_u16', address=x, value=int(os.environ.get('NC_LOVE', 20)) if i == int(hero) else 0)
    im = shot(); a = np.asarray(im).astype(int)
    if on_map(a):
        b = im.convert('L').crop((20, 10, 90, 36)).tobytes() + im.convert('L').crop((0, 220, 60, 250)).tobytes()
        if all(near(b, x) > 9 for x in boards): boards.append(b); im.save(os.path.join(out, '%03d_map.png' % n)); n += 1
        if not cursor(a): press('square', 1); continue
        if popup(a): press('cross', .5); continue
        for _ in range(go): press('right', .3)
        press('circle', .9)
        if popup(np.asarray(shot()).astype(int)): press('left', .4); press('circle', 1.2)        # "Go to ...?" starts on No
    if not skip_on(a) and max(im.convert('L').resize((40, 23)).tobytes()) > 60:
        press('square', .35)
        if not skip_on(np.asarray(shot()).astype(int)):       # it was "Skip Read", or the skip was just switched off
            press('select', .35)
            if not skip_on(np.asarray(shot()).astype(int)): press('square', .2)
    if title(im): im.save(os.path.join(out, '%03d_title.png' % n)); print('back at the title'); break
    s = im.convert('L').crop((40, 180, 418, 262)).point(lambda v: 255 if v > 225 else 0).resize((63, 14)).tobytes(); top = im.convert('L').crop((0, 0, 380, 150)).resize((24, 8)).tobytes()
    if max(top) > 50 and all(near(top, u) > 14 for u in seen): seen.append(top); im.save(os.path.join(out, '%03d.png' % n)); n += 1
    still = still + 1 if last and near(s, last) < 1.2 else 0; last = s
    if still == 0: tries = 0
    if still >= 3:                                      # nothing moves: a page the skip does not pass (circle), then a choice (nothing is selected at first)
        if tries % 3 == 0: press('circle', .4)
        elif tries % 3 == 1:
            im.save(os.path.join(out, '%03d_stop.png' % n)); n += 1
            for _ in range(int(pick[c % len(pick)]) + 1): press('down', .15)
            press('circle', .4); c += 1
        else: press('cross', .4)
        tries += 1; still = 1
    time.sleep(.2)
print(n, 'pictures'); ws.close()
