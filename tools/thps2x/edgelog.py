"""Reads the AR_EDGE_PROBE log against a position trace, on my own running test game.
edgelog.py EDGELOG TRACECSV T0 T1  : grind-edge lookups between T0 and T1 seconds of the trace,
named by object and edge (world coordinates), with the skater's position at that time."""
import bisect, collections, struct, sys
sys.path.insert(0, r"F:\recomp\Aggressive Inline\thps2x-test\tools")
from mem import *
src = open(r"F:\recomp\Aggressive Inline\thps2x-test\tools\chains.py").read().split('report(L + r"' + chr(92) + 'HANGER')[0]
ns = {}
exec(src, ns)
MOD = sys.argv[5] if len(sys.argv) > 5 else "mod-grind"
objs, place = ns["load"](ns["OURS"].replace("mod" + chr(92), MOD + chr(92)))

# Each object's index array, to recognise a table in guest memory.
cands = []
for nm, gid, d in objs:
    if b"TGFE" not in d:
        continue
    x = d[b"TGFE"]
    head, ent = struct.unpack_from("<II", x, 0)
    idx = struct.unpack_from("<%dH" % ent, x, 8)
    V = [struct.unpack_from("<3f", d[b"TGVP"], 12 * i) for i in range(len(d[b"TGVP"]) // 12)]
    F = [struct.unpack_from("<4H", d[b"TGFP"], 8 * i)[1:] for i in range(len(d[b"TGFP"]) // 8)]
    p = (place.get(gid) or [(0.0, 0.0, 0.0)])[0]
    cands.append((nm, idx, V, F, p))

h = handle()
trace = [tuple(map(float, l.split(","))) for l in open(sys.argv[2])]
t_start = float(open(sys.argv[2] + ".t0").read())
t0, t1 = float(sys.argv[3]), float(sys.argv[4])
names = {}


def name(tab):
    if tab in names:
        return names[tab]
    raw = read(h, tab, 0x14 + 2 * 4096)
    best = None
    for nm, idx, V, F, p in cands:
        n = len(idx)
        got = struct.unpack_from("<%dH" % min(n, (len(raw) - 0x14) // 2), raw, 0x14)
        if tuple(got[:n]) == idx[:len(got)]:
            best = (nm, V, F, p)
            break
    names[tab] = best
    return best


rows = []
for line in open(sys.argv[1]):
    t, ret, tab, i, fl = line.split()
    t = float(t) - t_start
    if t0 <= t <= t1:
        rows.append((t, ret, int(tab, 16), int(i), fl))
last = None
for t, ret, tab, i, fl in rows:
    k = bisect.bisect(trace, (t,))
    pos = trace[min(k, len(trace) - 1)][1:4]
    o = name(tab)
    if o:
        nm, V, F, p = o
        f = F[i // 3]
        a, b = V[f[i % 3]], V[f[(i % 3 + 1) % 3]]
        e = "%s f%d e%d (%.2f,%.2f,%.2f)->(%.2f,%.2f,%.2f)" % (nm, i // 3, i % 3, a[0] + p[0], a[1] + p[1], a[2] + p[2], b[0] + p[0], b[1] + p[1], b[2] + p[2])
    else:
        e = "table %08X edge %d" % (tab, i)
    key = (ret, e)
    if key != last:
        print("%.3f pos (%.2f %.2f %.2f) caller %s %s %s" % (t, *pos, ret, fl, e))
    last = key
