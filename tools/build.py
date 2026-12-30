"""Build the English ISO:  python tools/build.py [--partial] [--warp SCRIPT|map|tutorial|ending:N] [--unlock] [out.iso]
--partial keeps going when scenes are untranslated; --warp makes "New game" jump straight to a script ; --unlock switches every
unlock flag on at the prologue card (both for testing only)."""
import json, sys, time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import isobuild, patch_eboot, eboot_text, name_entry, movie_subs, system_text, images, scenes, tables
ROOT = Path(__file__).resolve().parent.parent
STUB = b'\0' * 16


def main(a):
    t = time.time(); partial = '--partial' in a; warp = a[a.index('--warp') + 1] if '--warp' in a else None
    rest = [x for x in a if x.endswith('.iso')]; out = Path(rest[0]) if rest else ROOT / 'work/output/test.iso'
    raw = (ROOT / 'work/source/eboot/EBOOT.dec.bin').read_bytes(); b, _ = patch_eboot.patch(raw); bad = eboot_text.apply(b); name_entry.apply(b); bad += system_text.apply(b)
    f = isobuild.fresh(out); c = isobuild.cpk(f); done = tot = 0
    keep = set(scenes.retail()) | set(tables.NAMES)
    dead = [n for n in c.index if n.startswith('script/') and n[7:] in DEAD]
    for n in dead: c.drop(n, STUB)
    items = {}
    for n in tables.NAMES:
        d, x = tables.build(n); bad += x; items['script/' + n] = d
    names = ['0'] + scenes.retail()
    with ProcessPoolExecutor(6) as ex:
        art = images.build(ex); built = list(ex.map(scenes.build, names, chunksize=8))
    items.update(art)
    for n, (d, (x, y)) in zip(names, built):
        done += x; tot += y
        if x < y: print('incomplete: %s %d of %d' % (n, x, y))
        if '--unlock' in a and n == '100': d = unlock_script(d)
        if warp and n == '100': d = warp_script(d, warp)
        items['script/' + n] = d
    items[movie_subs.SLOT] = b''.join(map(movie_subs.block, range(3)))
    (ROOT / 'work/review/owned.json').write_text(json.dumps(sorted(items) + dead))
    need, have = c.pool(items, {movie_subs.SLOT}); print('archive space: %d of %d bytes used' % (need, have)); c.finish()
    movie_subs.apply(b, c.origin - c.base + c.rows[c.index[movie_subs.SLOT]]['FileOffset']); isobuild.put_eboot(f, b); isobuild.put_table(f); system_text.sfo(f); f.close()
    for x in bad: print('PROBLEM', x)
    print('%s: pages %d / %d, problems %d, %.1f s' % (out.name, done, tot, len(bad), time.time() - t))
    return 1 if bad or (done < tot and not partial) else 0


DEAD = set('202 300 400 500 560 600 602 626 700 70 71 72 73 74 75 80 81 82 83 84 85 86 87 998 999 101 201 301 401 501 601 0000 0321 3245 00701 00901 10338'.split())


def unlock_script(d):
    """script 100: before the prologue card, run one copy of every flag-setting instruction (0x3d, 0x3e) of the whole game"""
    from stcm2l import Script, Ins
    F = {}
    for r in scenes.retail():
        for i in Script((scenes.SRC / r).read_bytes()).ins:
            if not i.call and i.op in (0x3D, 0x3E) and i.data: F.setdefault((i.op, bytes(i.data)), i)
    s = Script(d); k = next(n for n, i in enumerate(s.ins) if i.call and i.data and b'syou_0' in i.data); L = []
    F = sorted(F.values(), key=lambda i: i.data[16:19] not in (b'end', b'com'))       # the flag table is limited: endings first
    for n, i in enumerate(F):
        j = Ins(); j.addr = -0x600000 - 0x100 * n; j.call, j.op, j.data = 0, i.op, i.data; e = i.addr + 0x400
        j.params = [[q[0] - i.addr + j.addr if i.addr < q[0] < e else q[0], *q[1:]] for q in i.params]; L.append(j)
    s.ins[k:k] = L; print('unlock: %d flags' % len(L)); return s.save()


def warp_script(d, to):
    """script 100: in place of the prologue card, jump to another script (0x67)"""
    import struct
    from stcm2l import Script, Ins
    s = Script(d); k = next(n for n, i in enumerate(s.ins) if i.call and i.data and b'syou_0' in i.data)
    if to == 'tutorial':                                                    # cut everything up to the map tutorial
        m = next(n for n, i in enumerate(s.ins) if i.call and i.data and b'bg53' in i.data); L = {i.addr for i in s.ins[k:m]}
        for i in s.ins[k:m]: i.call, i.op, i.params, i.data = 0, 0xF5, [[0xFF000000, 0xFF000000, 0xFF000000]], b''
        return s.save()
    if to == 'map':                                                         # 0x1C2 = open the map
        m = next(n for n, i in enumerate(s.ins) if not i.call and i.op == 0x1C2); L = []
        for i in s.ins[m:m + 3]:
            j = Ins(); j.addr = i.addr - 0x700000; j.call, j.op, j.data = i.call, i.op, i.data
            j.params = [[q[0] - 0x700000 if i.addr < q[0] < i.addr + 0x100 else q[0], *q[1:]] for q in i.params]; L.append(j)
        s.ins[k:k] = L; return s.save()
    if to.startswith('ending:'):                                            # 0x63 = play an ending movie, e.g. ending:1 (order of the routes)
        E = [i for r in scenes.retail() for i in Script((scenes.SRC / r).read_bytes()).ins if not i.call and i.op == 0x63]
        i = E[int(to[7:]) - 1]; j = Ins(); j.addr = i.addr - 0x700000; j.call, j.op, j.data = 0, 0x63, i.data
        j.params = [[q[0] - 0x700000 if i.addr < q[0] < i.addr + 0x100 else q[0], *q[1:]] for q in i.params]; print('movie', i.data); s.ins[k:k] = [j]; return s.save()
    src = next(i for i in s.ins if not i.call and i.op == 0x67 and i.data); j = Ins(); j.addr = -0x500000; j.call, j.op, j.data = 0, 0x67, src.data
    j.params = [[0xFF000000 | int(to), 0xFF000000, 0xFF000000], [j.addr + (src.params[1][0] - src.addr), 0xFF000000, 0xFF000000]]
    e = Ins(); e.addr = -0x500100; e.call, e.op, e.params, e.data = 0, 0, [], b''                         # end of script
    s.ins[k:k] = [j, e]; return s.save()


if __name__ == '__main__': sys.exit(main(sys.argv[1:]))
