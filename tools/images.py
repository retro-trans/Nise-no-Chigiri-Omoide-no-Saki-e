"""English versions of every picture that contains Japanese lettering.   python tools/images.py [name ...] -> previews in work/ui/en/
build() yields (archive path, bytes).  Each function gets a paint.Sheet; coordinates are pixels of the sheet."""
import sys
from pathlib import Path
import cv2, numpy as np
from PIL import Image
sys.path.insert(0, str(Path(__file__).parent))
from paint import Sheet, style
import clsheet
R = Path(__file__).resolve().parent.parent; I = R / 'work/source/install'
NAMES = ['Akatsuki', 'Suien', 'Shuuya', 'Kojima Yatarou', 'Masato', 'Tougi Kanehisa', 'Yamamoto Kansuke', 'Rurimaru']
SHORT = ['Masatora', 'Akatsuki', 'Suien', 'Shuuya', 'Yatarou', 'Masato', 'Kanehisa', 'Kansuke', 'Rurimaru', '???']
TITLE = style((252, 236, 214), shadow=(20, 8, 0), weight=700)
INK = style((46, 30, 18), weight=700); BLACK = style((14, 12, 10), weight=700); FOOT = style((40, 34, 28), weight=800)
PAGES = {}


def page(*names):
    def f(fn):
        for n in names: PAGES[n] = fn
        return fn
    return f


def title(s, t, box=(6, 7, 114, 28), size=19, more=0):      # more: rows below the box that the original lettering also covers
    s.heal(box[:3] + (box[3] + more,), light=62, grow=3); s.text(box, t, TITLE, size)


def foot(s, *items, y=236, h=15):
    """footer words on the pale strip: (x, w, text)"""
    for x, w, t in items: s.heal((x, y, w, h), dark=170, grow=2); s.text((x, y - 1, w + 5, h), t, FOOT, 11.5, 'l')


@page('system/91', 'system/92')
def name_entry(s, n):
    title(s, 'Name Entry'); s.heal((146, 11, 274, 21), dark=150, grow=2)
    s.text((146, 11, 274, 20), 'Enter the heroine’s name.' if n.endswith('91') else 'What should I name this little one?', INK, 14)
    foot(s, (300, 30, 'Delete'), (367, 30, 'Select'), (442, 30, 'Done'))
    if n.endswith('91'):
        s.heal((131, 54, 26, 24), dark=120, grow=2); s.heal((172, 56, 42, 19), dark=120, grow=2); s.heal((238, 54, 26, 24), dark=120, grow=2)
        s.text((128, 55, 28, 22), 'Last', INK, 12); s.text((162, 55, 58, 22), 'Shiraha', INK, 14.5); s.text((234, 56, 40, 22), 'First', INK, 14.5)
        for x, w, t in ((212, 26, 'Delete'), (257, 26, 'Reset'), (302, 26, 'Back'), (352, 60, 'OK')): s.heal((x, 204, w, 13), dark=60, grow=1); s.text((x - 1, 203, w + 2, 14), t, BLACK, 10.5)
    else: s.heal((238, 54, 26, 24), dark=120, grow=2); s.text((232, 56, 46, 22), 'Name', INK, 14.5)


@page('system/90')
def name_buttons(s, n):
    for x, d in ((3, 100), (67, 40)):
        for y, t in ((103, 'Delete'), (151, 'Reset'), (199, 'Back')): s.heal((x + 6, y + 6, 46, 20), dark=d, grow=2); s.text((x + 5, y + 4, 47, 22), t, BLACK, 16)
    for y, d in ((7, 100), (55, 40)): s.heal((156, y + 6, 54, 21), dark=d, grow=2); s.text((136, y + 4, 95, 22), 'OK', BLACK, 18)


@page('system/30')
def music(s, n): title(s, 'Music')


@page('system/21')
def cg(s, n):
    title(s, 'CG Gallery', (6, 7, 114, 26), 19); s.heal((452, 10, 20, 20), light=74, grow=2); foot(s, (249, 72, 'Character'), (352, 62, 'View'), (445, 27, 'Back'))


@page('system/26')
def movies(s, n):
    title(s, 'Movies'); s.heal((450, 12, 20, 20), light=74, grow=2); foot(s, (302, 32, 'Play'), (383, 32, 'Stop'), (445, 27, 'Back'))


@page('system/40', 'system/44')
def voices(s, n): title(s, 'Voices')


@page('system/50')
def events(s, n): title(s, 'Events', (6, 7, 150, 30)); s.heal((450, 12, 20, 20), light=74, grow=2); foot(s, (373, 31, 'OK'), (445, 27, 'Back'))


@page('system/62')
def glossary(s, n): title(s, 'Glossary', more=4); foot(s, (445, 27, 'Back'))


@page('system/70')
def record(s, n): title(s, 'War Record', size=18); foot(s, (445, 27, 'Back'))


@page('system/100', 'system/3001')
def affection(s, n):
    title(s, 'Affection', more=4); s.heal((352, 108, 52, 18), dark=110, grow=2); s.text((340, 108, 76, 17), 'Affection', INK, 13)
    s.clear if False else None
    s.heal((302, 149, 18, 16), dark=175, grow=1); s.heal((436, 149, 18, 16), dark=200, grow=1)
    s.text((298, 149, 26, 15), 'Low', style((30, 110, 130), (255, 255, 250), 1, weight=800), 10.5); s.text((431, 149, 28, 15), 'High', style((200, 30, 20), (255, 255, 250), 1, weight=800), 10.5)


@page('system/130', 'system/132')
def fortunes(s, n): title(s, 'Fortunes')


@page('system/7')
def quick_menu(s, n):
    red = style((206, 0, 8), (255, 255, 255), 1.4, weight=800); grey = style((132, 122, 112), weight=700); T = ['Save', 'Load', 'Log', 'Memo', 'Config', 'Title', 'Back']; C = [34, 104, 170, 237, 310, 379, 449]
    s.clear((0, 38, 481, 24))
    for c, t in zip(C, T): s.heal((c - 25, 2, 50, 20), dark=196, grow=2); s.text((c - 26, 2, 52, 21), t, grey, 15); s.text((c - 26, 39, 52, 22), t, red, 15)
    s.clear((29, 91, 78, 19), (135, 92, 36, 18)); s.text((29, 91, 80, 18), 'Glossary', BLACK, 14.5, 'l'); s.text((136, 91, 40, 18), 'Back', BLACK, 14.5, 'l')


@page('system/6')
def ribbons(s, n):
    for (x, y, w), t, c, f in (((40, 0, 42), 'Auto', (60, 40, 0), None), ((22, 24, 90), 'Skip All', (110, 0, 0), None), ((22, 48, 90), 'Skip Read', (0, 40, 110), None)):
        s.heal((x, y + 1, w, 18), full=True, r=5); s.text((22, y + 1, 84, 18), t, style(c, (255, 255, 255), 1.5, weight=800), 15)
    s.clear((131, 37, 68, 19), (131, 90, 68, 19)); s.text((132, 37, 64, 18), 'Voice', style((214, 20, 24), (255, 255, 255), 1.4, weight=800), 15); s.text((132, 90, 64, 18), 'Rewind', style((82, 44, 170), (255, 255, 255), 1.4, weight=800), 15)


@page('system/9')
def shot(s, n):
    w = style((255, 255, 255), (24, 20, 14), 1.3, weight=700)
    s.heal((34, 24, 78, 16), full=True); s.heal((64, 41, 78, 16), full=True); s.heal((268, 24, 98, 16), full=True); s.heal((284, 41, 30, 16), full=True); s.heal((333, 41, 92, 16), full=True)
    s.text((36, 23, 100, 16), 'Aspect Ratio', w, 12, 'l'); s.text((66, 40, 70, 16), 'Change', w, 12, 'l'); s.text((270, 23, 120, 16), 'Screenshot', w, 12, 'l'); s.text((286, 40, 30, 16), 'Save', w, 12, 'l'); s.text((335, 40, 88, 16), 'Save with Text', w, 12, 'l')


@page('system/15')
def main_menu(s, n):
    T = ['Start', 'Continue', 'Config', 'Extras', 'Glossary', 'War Record', 'Install']
    v = np.stack([s.a[32 * i:32 * i + 32, 0:160] for i in range(7)]); L = v[..., :3].sum(3) * v[..., 3] / 255; b = np.take_along_axis(v, L.argmax(0)[None, ..., None], 0)[0]; q = b.copy(); q[..., :3] *= q[..., 3:] / 255
    q = cv2.GaussianBlur(cv2.morphologyEx(q, cv2.MORPH_CLOSE, np.ones((5, 9))), (0, 0), 2.2); q[..., :3] /= np.maximum(q[..., 3:] / 255, 1e-3); b = np.clip(q, 0, 255)     # smooth brush
    for i, t in enumerate(T):
        s.a[32 * i:32 * i + 32, 0:160] = b
        s.text((14, 32 * i, 132, 32), t, style((14, 24, 62), (214, 250, 232), 1.2, weight=800), 19.5)
    s.clear((164, 0, 160, 224), (0, 225, 256, 30))
    for i, t in enumerate(T): s.text((176, 32 * i, 128, 32), t, style((190, 240, 236), glow=(0, 70, 130), gr=4, weight=700, shadow=None), 19.5)
    s.text((0, 226, 246, 28), 'Press the START button', style((244, 246, 250), glow=(24, 50, 90), gr=2.5, weight=600), 17)


@page('system/19')
def extras(s, n):
    G = [['CG Gallery', 'Movies', 'Music', 'Back'], ['Voices', 'Events', 'Fortunes', 'Custom Themes']]; on = style((255, 226, 246), (150, 40, 130), 1, glow=(90, 10, 80), gr=2.5, weight=700); off = style((84, 72, 92), weight=700)
    for c, x in ((0, 44), (1, 284)):
        s.heal((x + 38, 154, 110, 28), light=95, grow=3, r=6)                                     # the shortest label gives the bare brush
    s.copy((40, 146, 220, 46), (40, 4), (40, 52), (40, 99)); s.copy((40, 146, 217, 46), (280, 2), (280, 50), (280, 98), (280, 144))
    s.clear((60, 196, 420, 180))
    for c in (0, 1):
        for i, t in enumerate(G[c]): s.text(((66, 306)[c], (12, 60, 108, 155)[i], 142, 28), t, on, 19); s.text(((66, 306)[c], (202, 250, 298, 346)[i], 142, 28), t, off, 19)


@page('system/20')
def cg_parts(s, n):
    for i, t in enumerate(NAMES + ['Others']): s.heal((3, 32 * i + 3, 119, 25), dark=178, grow=2); s.text((6, 32 * i + 4, 113, 23), t, INK, 16)
    s.heal((34, 291, 102, 22), full=True) if s.a[300, 200, 3] > 0 else s.clear((34, 291, 104, 24)); s.text((36, 292, 100, 21), 'Replay Scene', BLACK, 14.5, 'l')


def brush_rows(s, T, size=16):
    """25 / 41 / 131: ten rows of a red (x 0) and a grey (x 192) brush; the '???' row gives the bare brush"""
    for x in (0, 192): s.heal((x + 76, 290, 44, 28), light=(150 if x else 175), grow=3, r=6)
    for x in (0, 192):
        s.copy((x, 288, 192, 32), *[(x, 32 * i) for i in range(9)])
        for i, t in enumerate(T): s.text((x + 36, 32 * i, 130, 31), t, style((255, 252, 244), (150, 14, 10), 1.6, weight=700) if x == 0 else style((250, 250, 250), (28, 28, 28), 1.3, weight=700), size)


@page('system/25')
def movie_parts(s, n): brush_rows(s, ['Opening'] + [x.split()[-1] + ' Ending' for x in NAMES] + ['???'])


@page('system/41', 'system/131')
def name_rows(s, n): brush_rows(s, SHORT, 17)


@page('system/31')
def music_help(s, n):
    s.clear((22, 1, 44, 23), (86, 1, 44, 23), (151, 1, 42, 23), (42, 26, 69, 21), (153, 26, 69, 21), (21, 49, 92, 22), (133, 49, 98, 22), (21, 73, 100, 22))
    for b, t in (((24, 2, 42, 20), 'Play'), ((88, 2, 42, 20), 'Stop'), ((153, 2, 42, 20), 'Back'), ((44, 26, 66, 20), 'CG On'), ((156, 26, 66, 20), 'CG Off'), ((23, 50, 90, 20), 'No Loop'), ((135, 50, 96, 20), 'Repeat One'), ((23, 74, 98, 20), 'Repeat All')): s.text(b, t, BLACK, 16, 'l')


@page('system/32')
def now_playing(s, n): s.copy((140, 0, 64, 27), (206, 0)); s.text((330, 5, 84, 19), 'Now Playing', style((168, 180, 188), weight=700), 14)      # faint, clear of the track name


@page('system/43')
def voice_help(s, n):
    s.clear((16, 23, 31, 19), (62, 23, 30, 19), (109, 23, 30, 19), (0, 44, 240, 80))
    for b, t in (((18, 24, 30, 16), 'OK'), ((64, 24, 29, 16), 'Back'), ((111, 24, 31, 16), 'Delete'), ((5, 45, 200, 17), 'Choose a character.'), ((5, 65, 200, 17), 'Choose a pose.'), ((5, 85, 200, 17), 'Choose an expression.'), ((5, 105, 200, 17), 'Choose a voice line.')): s.text(b, t, BLACK, 13.5, 'l')


def tabs(s, cx, T, bare, end, y=14, h=134, size=17):
    """vertical ink tabs: take the tab at x = bare (its lettering ends at y = end) as the clean brush, then write downwards"""
    b = s.a[0:232, bare - 18:bare + 18].copy(); L = b[..., :3] @ np.array([.3, .59, .11]); m = (L[8:end] > 48).astype(np.uint8); m = cv2.dilate(m, np.ones((5, 5), np.uint8)) > 0
    v = b[8:end]; ref = b[end + 2:end + 10].mean(0); v[m] = np.broadcast_to(ref, v.shape)[m]; v[..., 3] = np.where(m, np.minimum(255, ref[:, 3] * 1.08), v[..., 3]); b[8:end] = cv2.GaussianBlur(v, (0, 0), 1.2)
    for x in cx: s.a[0:232, x - 18:x + 18] = b
    for x, t in zip(cx, T): s.text((x - 12, y, 25, h), t, style((250, 250, 250), (18, 18, 18), .8, weight=700), size, 'l', rot=90)


@page('system/51')
def event_parts(s, n):
    tabs(s, [434, 397, 360, 322, 284, 246, 210, 171], ['Day %d' % i for i in range(1, 8)] + ['Extra'], 434, 82); v = style((34, 22, 12), weight=700); s.clear((0, 268, 345, 100), (0, 378, 345, 100), (345, 268, 160, 60))
    for x, t in zip((317, 289, 261, 233, 205, 177, 149, 121, 93, 65, 37, 13), ['Akatsuki', 'Suien', 'Shuuya', 'Yatarou', 'Masato', 'Kanehisa', 'Kansuke', 'Rurimaru', 'Ninja', 'Extra 1', 'Extra 2', '???']): s.text((x - 2, 274, 24, 53), t, v, 14, 'l', rot=90)      # the place begins 57 pixels further down
    for x, t in zip((317, 289, 261, 233, 205, 177, 149, 121, 93, 65, 37), ['Training', 'Spring', 'Range', 'Shuuya’s', 'Kojima’s', 'Castle Rd.', 'Suien’s', 'Tougi’s', 'Keep', 'Forest', 'River']): s.text((x - 2, 383, 24, 92), t, v, 16, 'l', rot=90)
    m, e, g = (style(c, weight=800) for c in ((62, 48, 190), (170, 16, 20), (28, 20, 110)))
    s.text((351, 274, 27, 22), 'Morn', m, 11.5); s.text((381, 274, 26, 22), 'Eve', e, 12.5); s.text((411, 274, 27, 22), 'Night', g, 11.5)
    s.text((441, 274, 27, 22), 'Morn', m, 11.5); s.text((441, 298, 27, 22), 'Eve', e, 12.5); s.text((471, 274, 27, 22), 'Eve', e, 12.5); s.text((471, 298, 27, 22), 'Night', g, 11.5)


@page('system/71')
def record_parts(s, n):
    tabs(s, [18, 56, 94, 132, 170, 209, 246, 284, 322], NAMES + ['???'], 18, 66, h=150)
    s.clear((31, 280, 44, 24), (122, 280, 212, 24), (296, 336, 48, 24), (418, 336, 62, 24)); s.text((33, 281, 40, 21), 'OK', BLACK, 17, 'l'); s.text((124, 281, 206, 21), 'Start the story from here', BLACK, 17, 'l')
    s.text((290, 338, 58, 20), 'Yes', BLACK, 17); s.text((420, 338, 58, 20), 'No', BLACK, 17); s.heal((84, 384, 238, 52), dark=140, grow=2); s.text((70, 386, 266, 48), 'Start the story with\nthis affection level?', INK, 17)


@page('system/72')
def chapters(s, n):
    s.clear((0, 6, 62, 220), (80, 14, 64, 210), (164, 6, 60, 26), (240, 14, 64, 20), (320, 6, 180, 160)); T = ['Prologue'] + ['Ch. %d' % i for i in range(1, 6)]; y = style((168, 156, 140), weight=700)
    for i, t in enumerate(T): Y = (9, 46, 84, 122, 160, 198)[i]; s.text((2, Y, 58, 22), t, INK, 16, 'l'); s.text((83, Y + 5, 60, 18), 'Synopsis', y, 13, 'l')
    s.text((167, 9, 50, 22), 'Ch. 6', INK, 16, 'l'); s.text((243, 14, 60, 18), 'Synopsis', y, 13, 'l')
    for i, t in enumerate(T): s.text((323 + 30 * i, 8, 24, 54), t, INK, 15, 'l', rot=90)
    s.text((323, 80, 24, 54), 'Ch. 6', INK, 15, 'l', rot=90); s.text((353, 80, 24, 60), '???', INK, 15, 'l', rot=90)


@page('system/57')
def themes(s, n):
    on = style((255, 226, 246), (150, 40, 130), 1, glow=(90, 10, 80), gr=2.5, weight=700); off = style((74, 62, 84), weight=700); s.heal((94, 152, 72, 30), light=95, grow=3, r=6); s.copy((24, 146, 224, 46), (24, 2), (24, 52), (24, 100)); s.clear((40, 200, 200, 180))
    for i, t in enumerate(['Custom Theme 1', 'Custom Theme 2', 'Custom Theme 3', 'Back']): s.text((50, (12, 61, 109, 155)[i], 172, 28), t, on, 19); s.text((50, (203, 253, 301, 346)[i], 172, 28), t, off, 19)


@page('system/60')
def glossary_parts(s, n):
    on = style((255, 236, 214), (170, 80, 40), 1, glow=(120, 50, 20), gr=2.5, weight=700); off = style((66, 84, 62), weight=700); s.heal((106, 106, 66, 32), light=105, grow=3, r=6); s.copy((40, 100, 222, 44), (40, 5), (40, 53)); s.clear((90, 150, 95, 135))
    for i, t in enumerate(['Glossary', 'Affection', 'Back']): s.text((66, (11, 59, 107)[i], 142, 28), t, on, 20); s.text((66, (155, 203, 251)[i], 142, 28), t, off, 20)
    s.clear((298, 0, 48, 320), (362, 0, 50, 320))
    for i, t in enumerate(['A', 'Ka', 'Sa', 'Ta', 'Na', 'Ha', 'Ma', 'Ya', 'Ra', 'Wa']):
        for x, c in ((301, (30, 24, 18)), (366, (176, 20, 24))): s.text((x, 32 * i + 3, 40, 24), t, style(c, weight=700), 18)
    s.clear((27, 298, 94, 22), (163, 298, 108, 22), (28, 329, 34, 18)); s.text((29, 299, 90, 18), 'Next row', BLACK, 13.5, 'l'); s.text((165, 299, 104, 18), 'Next word', BLACK, 13.5, 'l'); s.text((30, 329, 30, 18), 'OK', BLACK, 13.5, 'l')


@page('system/63')
def link_help(s, n):
    w = style((255, 255, 255), (10, 10, 10), 1.6, weight=800); s.clear((2, 40, 131, 24), (157, 40, 36, 24), (219, 40, 37, 24), (2, 65, 104, 23), (131, 65, 34, 23), (192, 65, 62, 23))
    for b, t in (((5, 42, 124, 20), '+: Scroll'), ((160, 42, 32, 20), 'Back'), ((221, 42, 33, 20), 'Show'), ((5, 67, 98, 20), '+: Pick Link'), ((133, 67, 32, 20), 'Back'), ((194, 67, 58, 20), 'Jump')): s.text(b, t, w, 14.5, 'l')


@page('system/112')
def affection_names(s, n):
    s.clear((174, 0, 160, 280))
    for i, t in enumerate(NAMES[:7]):
        for k, d in ((0, 130), (7, 95)): s.heal((12, 32 * (i + k) + 5, 104, 22), dark=d, grow=2); s.text((11, 32 * (i + k) + 4, 106, 23), t, INK, 16)
        s.text((179, (5, 46, 86, 126, 165, 205, 245)[i], 140, 27), t, INK, 23, 'l')


@page('system/133')
def fortune_help(s, n):
    for i, t in enumerate(['OK', 'Back', 'Shake', 'Draw']): s.clear((33, 24 + 16 * i, 32, 16)); s.text((35, 24 + 16 * i, 40, 15), t, BLACK, 13, 'l')


@page('system/59')
def horses(s, n):
    G = {(0, 0): 0, (1, 0): 0, (2, 0): 1, (3, 0): 2, (0, 1): 0, (1, 1): 1, (2, 1): 1, (3, 1): 2, (0, 2): 0, (1, 2): 1, (2, 2): 2, (3, 2): 2, (0, 3): 0, (1, 3): 1, (2, 3): 2}
    S = [style((255, 244, 150), (92, 74, 0), 1.8, weight=800), style((255, 150, 116), (92, 24, 6), 1.8, weight=800), style((156, 214, 255), (8, 24, 92), 1.8, weight=800)]
    for (c, r), k in G.items():
        x, y = 112 * c, 64 * r
        if k == 0: s.heal((x + 30, y + 36, 38, 20), full=True, r=5); s.text((x + 27, y + 36, 42, 20), 'Auto', S[0], 15)
        else: s.heal((x + 23, y + 36, 44, 20), full=True, r=5); s.clear((x + 66, y + 34, 46, 26)); s.text((x + 25, y + 36, 76, 20), ('', 'Skip All', 'Skip Read')[k], S[k], 15)


@page('system/205')
def map_parts(s, n):
    L = style((255, 246, 240), (96, 40, 34), 1.3, weight=700); s.clear((10, 4, 63, 138), (73, 4, 66, 115), (24, 148, 32, 18), (24, 171, 32, 18), (24, 194, 32, 18), (116, 148, 32, 18))
    for i, t in enumerate(['Tougi House', 'Kojima House', 'Castle Road', 'Inner Keep', 'Archery Range', 'Shuuya’s House']): s.text((15, (9, 32, 55, 78, 100, 123)[i] - 1, 57, 16), t, L, 12, 'l', floor=.72)
    for i, t in enumerate(['Training Ground', 'Foothill Forest', 'Suien’s House', 'Kenshin’s Spring', 'Foothill River']): s.text((78, (9, 32, 55, 78, 100)[i] - 1, 57, 16), t, L, 12, 'l', floor=.72)
    for b, t in (((26, 149, 28, 16), 'OK'), ((26, 172, 28, 16), 'Zoom'), ((26, 195, 28, 16), 'Zoom'), ((118, 149, 28, 16), 'Move')): s.text(b, t, BLACK, 12, 'l')
    for x in (333, 383, 433): s.heal((x + 2, 7, 24, 22), full=True, r=6)
    for x, t, c in ((333, 'Morn', (62, 48, 190)), (383, 'Eve', (170, 16, 20)), (433, 'Night', (28, 20, 110))): s.text((x - 1, 9, 30, 18), t, style(c, (255, 255, 255), 1.6, weight=800), 12)
    s.copy((213, 105, 27, 20), (240, 105), (250, 105)); s.clear((316, 103, 124, 22)); s.text((215, 106, 36, 17), 'Day', style((50, 34, 20), weight=800), 16, 'l')
    for x, t in ((319, '1'), (341, '2'), (361, '3'), (382, '5'), (399, '6'), (420, '7')): s.text((x, 105, 18, 18), t, style((172, 84, 40), weight=800), 17)


def cl(path, k=0): d = (I / path).read_bytes(); return Sheet(d, clsheet.embedded(d)[k])
RED = style((176, 24, 28), weight=800)


@page(*['system/%d' % n for n in range(135, 142)])
def slips(s, n):
    s.heal((8, 18, 94, 60), only=lambda v: (v[..., 0] - v[..., 1]) > 30, dark=255, grow=2, r=4)
    s.text((9, 16, 92, 64), dict(zip('135 136 137 138 139 140 141'.split(), ['Great\nBlessing', 'Middle\nBlessing', 'Small\nBlessing', 'Future\nBlessing', 'Blessing', 'Curse', 'Great\nCurse']))[n.split('/')[1]], RED, 23)


@page('system/134')
def omikuji(s, n): s.heal((52, 70, 38, 102), dark=125, grow=3, r=4); s.text((49, 68, 44, 106), 'Fortunes', style((30, 20, 16), weight=800), 23, rot=90)


@page('back/94')
def fiction(s, n):
    s.heal((14, 92, 462, 80), dark=165, grow=3, r=4); s.text((20, 90, 440, 84), 'This story is a work of fiction and has no connection to any real\npeople or organizations. To suit the age in which it is set, it also\nuses some of the words and writing of that time.', style((16, 14, 14), (255, 255, 255), 1, weight=600), 15.5)


@page('back/226')
def banner(s, n): s.heal((192, 48, 126, 24), only=lambda v: v[..., 1] < 165, light=0, grow=2, r=5); s.text((190, 48, 130, 24), 'Spring Thank-You Sale', style((168, 52, 84), weight=700), 13.5)


@page('back/139')
def the_end(s, n): s.heal((210, 106, 60, 60), light=112, grow=3, r=6); s.heal((210, 106, 60, 60), only=lambda v: (v[..., 0] - v[..., 1]) > 25, light=0, grow=2, r=6); s.text((150, 108, 178, 56), 'The End', style((255, 255, 255), (150, 0, 10), 2.2, weight=700), 38)


@page('effect/416', 'effect/417', 'effect/419')
def lesson(s, n):
    k = n[-1]; s.clear((0, 0, s.a.shape[1], s.a.shape[0])); s.text((2, 0, 250, 36), {'6': 'Tutorial', '7': 'Times of Day', '9': 'Counting the Days'}[k], style((206, 170, 240) if k == '6' else (255, 214, 220), None, fill2=(250, 250, 255) if k == '6' else (232, 100, 110), weight=700), 30)


CAPTION = {('501', 0): 'Fourth Year of Eiroku, Fifth Month', ('501', 1): 'Kasugayama Castle, Kojima House', ('502', 0): 'Archery Dojo', ('502', 1): 'Present Day, Tamon Kasugayama High', ('503', 0): 'A Spring near Kasugayama', ('503', 1): 'Fourth Year of Eiroku'}
CARDS = ['effect/%d' % n for n in range(600, 608)]


@page(*CARDS)
def card(s, n, k=1):
    """chapter title cards: eight vertical labels, one of which is drawn over the ink stroke"""
    s.clear((124, 0, 388, 126))
    for i, t in enumerate(['Prologue'] + ['Chapter %d' % c for c in range(1, 8)]):
        s.text((130 + 48 * i, 6, 46, 110), t, style((255, 255, 255), (16, 44, 110), 1.6, shadow=(10, 30, 90), weight=700), 21, rot=90)


@page('effect/501', 'effect/502', 'effect/503')
def caption(s, n, k=0): s.clear((0, 0, 64, 256)); s.text((0, 2, 22, 246), CAPTION[n.split('/')[1], k], style((255, 255, 255), (20, 20, 20), .9, shadow=(0, 0, 0), weight=600), 18, 'l', rot=90)


@page(*['effect/80%d' % k for k in range(1, 8)])
def day_card(s, n): s.clear((0, 56, 256, 72)); s.text((64, 78, 128, 28), 'Day ' + n[-1], style((255, 255, 255), weight=600, track=1), 21)


# embedded picture numbers: (container, index)
HEAD = PAGES['effect/417']
MAP = R / 'work/translation/en/ui/map_day1.png'          # 480 x 272 capture of the first map in English; a game picture, so it is not in the repository


@page('effect/417', 'effect/418', 'effect/419')
def tutorial(s, n, k=0):
    """map tutorial: heading, squeezed map picture and framed detail, taken from a capture of the English map (translation/en/ui)"""
    n = n[-3:]
    if (n, k) in (('417', 0), ('419', 3)): return HEAD(s, 'effect/' + n)
    if not MAP.exists(): return                                             # no capture: these small pictures stay as they are
    m = np.array(Image.open(MAP).convert('RGB')).astype(np.float32)
    if (n, k) in (('417', 2), ('418', 1), ('419', 1)): s.a[0:256, 0:480, :3] = cv2.resize(m, (480, 256), interpolation=cv2.INTER_AREA)
    if (n, k) == ('417', 3): s.a[30:91, 30:95, :3] = m[210:271, 1:66]
    if (n, k) == ('419', 2): s.a[35:84, 3:119, :3] = m[3:52, 2:118]


EXTRA = {**{c: [1] for c in CARDS}, 'effect/417': [0, 2, 3], 'effect/418': [1], 'effect/419': [1, 2, 3], 'effect/501': [0, 1], 'effect/502': [0, 1], 'effect/503': [0, 1]}


def make(name):
    """(new file bytes, [sheets])"""
    d = (I / name).read_bytes(); out = []
    if d[:4] == b'ART2': s = Sheet(d); PAGES[name](s, name); d = s.save(); out.append(s)
    else:
        for k in EXTRA.get(name, [0]):
            s = Sheet(d, clsheet.embedded(d)[k]); PAGES[name](s, name, k) if PAGES[name] in (caption, tutorial) else PAGES[name](s, name); d = s.save(); out.append(s)
    return d, out


def one(n):
    """painted file, cached under the hash of the painter and the source file"""
    import hashlib
    h = hashlib.sha1((I / n).read_bytes() + n.encode())
    for p in ('images.py', 'paint.py', 'art2.py', 'clsheet.py'): h.update((R / 'tools' / p).read_bytes())
    for p in sorted((R / 'work/translation/en/ui').glob('*')): h.update(p.read_bytes())
    c = R / 'work/cache' / ('art_' + h.hexdigest())
    if c.exists(): return n, c.read_bytes()
    d = make(n)[0]; t = c.with_suffix('.%d' % __import__('os').getpid()); t.write_bytes(d); t.replace(c); return n, d


def build(ex=None):
    """[(archive path, bytes)]; ex = a process pool"""
    return list((ex.map if ex else map)(one, PAGES))


if __name__ == '__main__':
    o = R / 'work/ui/en'; o.mkdir(parents=True, exist_ok=True)
    for n in (sys.argv[1:] or PAGES):
        for k, s in enumerate(make(n)[1]): s.view().save(o / (n.replace('/', '_') + ('' if not k else '_%d' % k) + '.png'))
    print('ok')
