"""Solid faces around a point, and whether each back-lip section's faces are in its collision tree."""
import struct, sys, collections
sys.path.insert(0, r"F:\recomp\Aggressive Inline\aggro-royale\tools")
import zaxis_port as z
P = r"F:\recomp\Aggressive Inline\thps2x-test\mod-grind\media\assets\levels\hangar2x\hangar2x"
g, _ = z.read_form(P + ".GEO"); ins, _ = z.read_form(P + ".INS")
place = {}
for t, b in ins:
    ih = dict(b)[b"TGIH"]
    place.setdefault(struct.unpack_from("<I", ih, 60)[0], []).append(struct.unpack_from("<3f", ih, 24))
def leaves(tr, i=0, out=None):
    out = set() if out is None else out
    kind = tr[4 * i]
    if kind == 0:
        n, off = struct.unpack_from("<HI", tr, 4 * i + 2)
        out.update(struct.unpack_from("<%dH" % n, tr, 2 * off))
    else:
        s, a, b = struct.unpack_from("<hHH", tr, 4 * i + 2)
        leaves(tr, a, out); leaves(tr, b, out)
    return out
for t, b in g:
    if t != b"TGEO": continue
    h = [v for k, v in b if k == b"TGHD"][0]
    nm = h[28:60].split(b"\0")[0].decode("latin1")
    ps = place.get(struct.unpack_from("<I", h, 60)[0])
    if not ps: continue
    d = dict([v for k, v in b if k == b"TGPT"][0])
    ci = [v for k, v in b if k == b"TGCI"]
    V = [struct.unpack_from("<3f", d[b"TGVP"], 12 * i) for i in range(len(d[b"TGVP"]) // 12)]
    F = [struct.unpack_from("<4H", d[b"TGFP"], 8 * i)[1:] for i in range(len(d[b"TGFP"]) // 8)]
    sol = leaves(ci[0][8:]) if ci else set()
    p = ps[0]
    W = [[(V[v][0] + p[0], V[v][1] + p[1], V[v][2] + p[2]) for v in f] for f in F]
    hits = []
    lip = []
    for fi, w in enumerate(W):
        xs, ys, zs = zip(*w)
        if min(xs) < 28 and max(xs) > 24 and min(ys) < -65.5 and max(ys) > -68.5 and min(zs) < -69 and max(zs) > -72.5 and fi in sol:
            hits.append("%d x %.1f..%.1f y %.1f..%.1f z %.1f..%.1f" % (fi, min(xs), max(xs), min(ys), max(ys), min(zs), max(zs)))
        on = sum(1 for q in w if abs(q[2] + 70) < .05 and abs(q[1] + 66) < .05)
        if on >= 2 and "Wall_Quarterpipe" in nm:
            lip.append("%s%s" % ("solid" if fi in sol else "SOFT", " x %.1f..%.1f" % (min(q[0] for q in w if abs(q[2]+70)<.05), max(q[0] for q in w if abs(q[2]+70)<.05))))
    if hits: print("AT x 26:", nm, hits[:6])
    if lip: print("LIP", nm, "faces", len(F), "tree", len(sol), lip)
