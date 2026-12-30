"""Painting helpers for 8-bit ART2 sheets: erase Japanese lettering (clear / inpaint) and draw English text.
Work is done in RGBA with alpha 0-255; save() maps only the changed pixels to the nearest colour of the sheet's own palette."""
import sys
from pathlib import Path
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0, str(Path(__file__).parent))
import art2
TTF = str(Path(__file__).parent / 'fonts/NotoSerifJP-VF.ttf')
_f = {}


def font(px, weight):
    k = (round(px, 2), weight)
    if k not in _f: f = ImageFont.truetype(TTF, k[0]); f.set_variation_by_axes([weight]); _f[k] = f
    return _f[k]


def style(fill, line=None, lw=0, glow=None, gr=0, weight=700, track=0, shadow=None, fill2=None, gain=1.0):
    return dict(fill=fill, line=line, lw=lw, glow=glow, gr=gr, weight=weight, track=track, shadow=shadow, fill2=fill2, gain=gain)


def render(s, size, st, rot=0, xs=1.0):
    """RGBA picture of one line, tight around the advance box (height = 1.36 em), drawn at 4x"""
    S = 4; f = font(size * S, st['weight']); tr = st['track'] * S; W = sum(f.getlength(c) for c in s) + tr * (len(s) - 1); pad = int((st['lw'] + st['gr'] + 2) * S)
    kern = f.getlength(s) - sum(f.getlength(c) for c in s); H = int(size * 1.36 * S); m = Image.new('L', (int(W + kern) + 2 * pad, H + 2 * pad), 0); d = ImageDraw.Draw(m); x = pad
    if st['track']:
        for c in s: d.text((x, pad + H * .80), c, 255, font=f, anchor='ls'); x += f.getlength(c) + tr
    else: d.text((x, pad + H * .80), s, 255, font=f, anchor='ls')
    w, h = max(1, round(m.width / S * xs)), max(1, round(m.height / S)); a = np.array(m)
    def layer(mask, rgb): return np.dstack([np.full(mask.shape, c, float) for c in rgb] + [mask.astype(float)])
    out = np.zeros(a.shape + (4,)); mul = lambda k: np.clip(k * st['gain'], 0, 255)
    def over(bot, top):
        ta = top[..., 3:] / 255; ba = bot[..., 3:] / 255; oa = ta + ba * (1 - ta); rgb = (top[..., :3] * ta + bot[..., :3] * ba * (1 - ta)) / np.maximum(oa, 1e-6); return np.concatenate([rgb, oa * 255], 2)
    k = lambda r: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))
    if st['glow']: g = cv2.dilate(a, k(int(st['gr'] * S * .55))); g = cv2.GaussianBlur(g, (0, 0), st['gr'] * S * .3); out = over(out, layer(g, st['glow']))
    if st['shadow']: g = np.roll(a, (S, S), (0, 1)); out = over(out, layer(cv2.GaussianBlur(g, (0, 0), S * .35), st['shadow']))
    if st['line']: g = cv2.dilate(a, k(max(1, int(st['lw'] * S)))); out = over(out, layer(g, st['line']))
    t = layer(a, st['fill'])
    if st['fill2']:
        v = np.clip((np.arange(a.shape[0]) - pad - H * .2) / (H * .62), 0, 1)[:, None, None]; t[..., :3] = np.array(st['fill']) * (1 - v) + np.array(st['fill2']) * v
    out = over(out, t); p = out.copy(); p[..., :3] *= p[..., 3:] / 255
    p = np.dstack([cv2.resize(p[..., i], (w, h), interpolation=cv2.INTER_AREA) for i in range(4)]); al = p[..., 3:]; p[..., :3] /= np.maximum(al / 255, 1e-6); p[..., 3] = mul(p[..., 3])
    q = Image.fromarray(np.clip(p + .5, 0, 255).astype(np.uint8), 'RGBA')
    return q.rotate(-rot, expand=True) if rot else q


def size_for(s, w, size, st, floor=.80):
    """(size, x scale): first squeeze to `floor`, then shrink"""
    L = render(s, size, st).width - 2 * (st['lw'] + st['gr'] + 2)
    if L <= w: return size, 1.0
    if L * floor <= w: return size, w / L
    return size * w / (L * floor), floor


class Sheet:
    def __init__(self, data, off=0):
        self.d, self.o = data, off; self.px, self.pal = art2.decode(data, off); self.half = self.pal[:, 3].max() <= 0x80
        p = self.pal.astype(np.float32); 
        if self.half: p[:, 3] = np.minimum(255, p[:, 3] * 2)
        self.p = p; self.a = p[self.px].copy(); self.src = self.a.copy()

    def clear(self, *boxes):
        for x, y, w, h in boxes: self.a[y:y + h, x:x + w] = 0

    def heal(self, box, dark=None, light=None, grow=1, full=False, r=3, only=None):
        """inpaint lettering inside box: pixels darker than `dark` / lighter than `light` (luma), or everything when full"""
        x, y, w, h = box; m = np.zeros(self.a.shape[:2], np.uint8); v = self.a[y:y + h, x:x + w]; L = v[..., :3] @ np.array([.3, .59, .11], np.float32)
        k = np.ones((h, w), bool) if full else (L < dark if dark is not None else L > light)
        if only is not None: k &= only(v)
        k = k.astype(np.uint8)
        if grow and not full: k = cv2.dilate(k, np.ones((2 * grow + 1,) * 2, np.uint8))
        m[y:y + h, x:x + w] = k; q = self.a.copy(); q[..., :3] *= q[..., 3:] / 255; c = np.clip(q, 0, 255).astype(np.uint8)
        rgb = cv2.inpaint(np.ascontiguousarray(c[..., :3]), m, r, cv2.INPAINT_TELEA); al = cv2.inpaint(np.ascontiguousarray(c[..., 3]), m, r, cv2.INPAINT_TELEA).astype(np.float32)
        z = m > 0; self.a[z, 3] = al[z]; self.a[z, :3] = np.minimum(255, rgb[z] / np.maximum(al[z][:, None] / 255, 1e-3))

    def copy(self, box, *to):
        x, y, w, h = box; v = self.a[y:y + h, x:x + w].copy()
        for X, Y in to: self.a[Y:Y + h, X:X + w] = v

    def put(self, im, x, y, clip=None):
        t = np.array(im).astype(np.float32); H, W = self.a.shape[:2]; cx, cy, cw, ch = clip or (0, 0, W, H)
        x0, y0, x1, y1 = max(x, cx, 0), max(y, cy, 0), min(x + im.width, cx + cw, W), min(y + im.height, cy + ch, H)
        if x1 <= x0 or y1 <= y0: return
        t = t[y0 - y:y1 - y, x0 - x:x1 - x]; b = self.a[y0:y1, x0:x1]; ta, ba = t[..., 3:] / 255, b[..., 3:] / 255; oa = ta + ba * (1 - ta)
        b[..., :3] = (t[..., :3] * ta + b[..., :3] * ba * (1 - ta)) / np.maximum(oa, 1e-6); b[..., 3:] = oa * 255

    def text(self, box, s, st, size, align='c', rot=0, floor=.80, dy=0, valign='c'):
        """text inside box (x, y, w, h); rot=90 reads downwards; '\\n' for several lines"""
        x, y, w, h = box; L = s.split('\n'); along, across = (h, w) if rot else (w, h); fit = [size_for(l, along, size, st, floor) for l in L]; z = min(f[0] for f in fit)
        step = z * 1.18
        for i, l in enumerate(L):
            im = render(l, z, st, rot, min(1.0, size_for(l, along, z, st, floor)[1])); off = (i - (len(L) - 1) / 2) * step
            if rot: px = x + (w - im.width) / 2 - off - dy; py = y + ((h - im.height) / 2 if align == 'c' else -(st['lw'] + st['gr'] + 2)); self.put(im, round(px), round(py), box if im.height > h + 12 else None)
            else:
                pad = st['lw'] + st['gr'] + 2; px = x + (w - im.width) / 2 if align == 'c' else x - pad if align == 'l' else x + w - im.width + pad
                self.put(im, round(px), round(y + (h - im.height) / 2 + off + dy))

    def save(self):
        """ART2 bytes; unchanged pixels keep their index"""
        ch = np.abs(self.a - self.src).max(2) > .5; px = self.px.copy(); v = self.a[ch]
        if len(v):
            w = np.array([.8, 1.1, .7]); f = lambda q: np.concatenate([q[:, :3] * w * (q[:, 3:] / 255), q[:, 3:] * 1.2], 1); P = f(self.p); u, inv = np.unique(np.round(v).astype(np.uint8), axis=0, return_inverse=True); U = f(u.astype(np.float32))
            best = np.concatenate([np.argmin(((U[i:i + 4096, None] - P[None]) ** 2).sum(2), 1) for i in range(0, len(U), 4096)]); px[ch] = best[inv.ravel()]
        self.px = px; return art2.encode(self.d, px, None, self.o)

    def view(self, bg=(90, 90, 110)):
        im = Image.fromarray(np.clip(self.p[self.px], 0, 255).astype(np.uint8), 'RGBA'); b = Image.new('RGB', im.size, bg); b.paste(im, (0, 0), im); return b
