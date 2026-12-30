"""Original credits visible while no caption covers them: python tools/caption_gaps.py   (endings; frames where lettering stands in the caption area outside every cue)"""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import cv2, numpy as np, movie_subs as M
S = M.R / 'work/movies/src'

def ink(f, wide):
    g = f.min(2); d = cv2.erode(f.max(2), np.ones((5, 5), np.uint8)) < 100; m = (g > 200) & d            # white letters with a dark rim
    if not wide: m[:, 220:] = False
    return int(m.sum())

def one(n):
    v = cv2.VideoCapture(str(S / ('ed%d.pmf' % n))); C = [(a, b) for a, b, _ in M.cues('ed.txt')]; k = 0; out = []
    while v.grab():
        if k > 20 and k < C[-1][1] + 60 and not any(a <= k < b for a, b in C):
            _, f = v.retrieve(); f = f if f.shape[1] == 480 else cv2.resize(f, (480, 272)); out.append((k, ink(f, n == 9 or k < 18 * M.FPS)))
        k += 1
    return n, C, out

if __name__ == '__main__':
    with ProcessPoolExecutor(6) as ex:
        for n, C, o in ex.map(one, range(1, 10)):
            bad = [(k, z) for k, z in o if z > 25]; run = []
            for k, z in bad:
                if run and k - run[-1][1] <= 2: run[-1][1] = k; run[-1][2] = max(run[-1][2], z)
                else: run.append([k, k, z])
            print('ed%d' % n, ' '.join('%d-%d(%d; next cue %s)' % (a, b, z, next((c[0] for c in C if c[0] > b), '-')) for a, b, z in run))
