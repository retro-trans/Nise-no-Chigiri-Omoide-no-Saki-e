"""Playtest cheat: read or set hero affection in the running game (PPSSPP debugger, isolated test profile only).
NC_EMU=headless python tools/cheat.py show | set <hero 0-6> <value> [others]
Heroes: 0 Akatsuki 1 Suien 2 Shuuya 3 Yatarou 4 Masato 5 Kanehisa 6 Kansuke"""
import struct, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import ppsspp_ctl as P
HERO = ['Akatsuki', 'Suien', 'Shuuya', 'Yatarou', 'Masato', 'Kanehisa', 'Kansuke']
D = (Path(__file__).resolve().parent.parent / 'work/source/eboot/EBOOT.dec.bin').read_bytes()
SEG2 = struct.unpack_from('<I', D, struct.unpack_from('<I', D, 28)[0] + 32 + 8)[0]      # vaddr of the data segment
BASE = 0x08804000

def rd(ws, a, n): return ws.call('memory.read_u%d' % n, address=a)['value']

def slots(ws):
    """address of every hero's affection value"""
    d = BASE + SEG2; idx = rd(ws, d + 0x514F8, 32); mode = rd(ws, d + 0x120D458 + 4, 8)
    tab = rd(ws, d + (0x4D4AC if mode else 0x4D4B0), 32)
    return [tab + 22 * rd(ws, idx + 12 * i, 16) + 2 for i in range(7)]

if __name__ == '__main__':
    ws = P.connect(3)
    try:
        s = slots(ws)
        if sys.argv[1] == 'set':
            h, v = int(sys.argv[2]), int(sys.argv[3]); o = int(sys.argv[4]) if len(sys.argv) > 4 else 0
            for i, a in enumerate(s): ws.call('memory.write_u16', address=a, value=v if i == h else o)
        print(' '.join('%s=%d' % (n, rd(ws, a, 16)) for n, a in zip(HERO, s)), ['%x' % a for a in s[:2]])
    finally: ws.close()
