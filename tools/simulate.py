"""Screen-size preview of game text from the converted glyphs (reads the patched font, not the TTF).
render(lines) -> 480-wide image strip with the same scale (0.75), outline and overlap as the game."""
import sys, functools
from pathlib import Path
import numpy as np
from PIL import Image
sys.path.insert(0, str(Path(__file__).parent))
import font, patch_eboot
@functools.lru_cache(None)
def eboot():
    return patch_eboot.patch((font.ROOT / 'work/source/eboot/EBOOT.dec.bin').read_bytes())
def width(text, scale=1.0):
    """units (0.75 screen px) of a tag-free line"""
    b, adv = eboot(); w = i = 0; s = font.enc(text)
    while i < len(s):
        if s[i] in adv: w += round(adv[s[i]] * scale); i += 1
        else: w += int(23 * scale); i += 2
    return w
def render(lines, scale=1.0, bg=(28, 22, 44), pitch=32.4, W=640, x0=60):
    b, adv = eboot(); S = 2; H = int(len(lines) * pitch + 12); im = np.zeros((H, W, 3)) + np.array(bg)
    for n, l in enumerate(lines):
        x = x0; y = int(4 + n * pitch); s = font.enc(l); i = 0
        while i < len(s):
            c = s[i]
            if c not in adv: c = s[i] << 8 | s[i + 1]; i += 1
            i += 1; g = np.array(font.LEVEL)[font.glyph(b, c)]; h, w = g.shape
            al = np.select([g == 0, g == 3], [0, .5], 1.0)[..., None]; col = (np.clip(g - 4, 0, 11) / 11 * 255)[..., None]
            if x + w <= W: im[y:y + h, x:x + w] = im[y:y + h, x:x + w] * (1 - al) + col * al
            x += adv[c] if c in adv else 23
    return Image.fromarray(im.astype(np.uint8)).resize((W * 3 // 4, H * 3 // 4), Image.BILINEAR)
if __name__ == '__main__':
    render(sys.argv[2:]).save(sys.argv[1])
