"""Compares the built Hangar with the game's own levels: rail continuity, attribute tables, tree reach and floor holes."""
import collections, struct, sys
sys.path.insert(0, r"F:\recomp\Aggressive Inline\aggro-royale\tools")
import zaxis_port as z
L = r"F:\recomp\Aggressive Inline\aggro-royale\game\media\assets\levels"
OUT = r"F:\recomp\Aggressive Inline\thps2x-test"
OURS = OUT + r"\mod\media\assets\levels\hangar2x\hangar2x"


def parts(path):
    g, _ = z.read_form(path)
    for t, b in g:
        if t != b"TGEO":
            continue
        nm = [v for k, v in b if k == b"TGHD"][0][28:60].split(b"\0")[0].decode("latin1")
        ps = [dict(v) for k, v in b if k == b"TGPT"]
        ci = [v for k, v in b if k == b"TGCI"]
        yield nm, ps, ci, [k for k, _ in b]


def edge_table(d, nf):
    if b"TGFE" not in d:
        return None
    x = d[b"TGFE"]
    head, ent = struct.unpack_from("<II", x, 0)
    w, c = (head >> 4) & 1023, head >> 14
    s = 8 + ((2 * ent + 15) & ~15)
    recs = [struct.unpack_from("<%dI" % (w // 4), x, s + w * i) for i in range(c)]
    return struct.unpack_from("<%dH" % ent, x, 8), recs


def continuity(path, label):
    ends = collections.Counter(); multi = 0; lens = []; flagged_pairs = 0; dupv = tot = 0; onbound = collections.Counter(); lod = collections.Counter()
    for nm, ps, ci, order in parts(path):
        lod[(len(ps), len(ci))] += 1
        for d in ps:
            V = [struct.unpack_from("<3f", d[b"TGVP"], 12 * i) for i in range(len(d[b"TGVP"]) // 12)]
            F = [struct.unpack_from("<4H", d[b"TGFP"], 8 * i)[1:] for i in range(len(d[b"TGFP"]) // 8)]
            tot += len(V); dupv += len(V) - len({tuple(round(q, 3) for q in v) for v in V})
            e = edge_table(d, len(F))
            if not e:
                continue
            idx, recs = e
            by_index = collections.Counter(); by_pos = collections.Counter(); edges = []
            for i, u in enumerate(idx):
                if u == 0xFFFF or i // 3 >= len(F):
                    continue
                f = F[i // 3]; a, b = f[i % 3], f[(i % 3 + 1) % 3]
                edges.append((a, b))
                by_index[a] += 1; by_index[b] += 1
                by_pos[tuple(round(q, 2) for q in V[a])] += 1; by_pos[tuple(round(q, 2) for q in V[b])] += 1
                lens.append(sum((V[a][q] - V[b][q]) ** 2 for q in range(3)) ** .5)
            # An end whose position continues but whose index does not is a seam.
            for a, b in edges:
                for v in (a, b):
                    pk = tuple(round(q, 2) for q in V[v])
                    if by_pos[pk] > 1 and by_index[v] > 1: ends["joined by index"] += 1
                    elif by_pos[pk] > 1: ends["joined by position only"] += 1
                    else: ends["open end"] += 1
    lens.sort()
    print(label, "| edge ends", dict(ends), "| vertices repeated", dupv, "of", tot, "| edge median %.2f m" % (lens[len(lens) // 2] if lens else 0), "| parts,trees", lod.most_common(5))


continuity(L + r"\HANGER\Hanger.GEO", "game HANGER")
continuity(L + r"\MOVIE\Movie.GEO", "game MOVIE ")
continuity(OURS + ".GEO", "ours       ")

# Attribute table forms by size, in the game's level.
forms = collections.Counter()
for nm, ps, ci, order in parts(L + r"\MOVIE\Movie.GEO"):
    for d in ps:
        nv = len(d[b"TGVP"]) // 12; nf = len(d[b"TGFP"]) // 8
        for t, n in ((b"TIFN", nf), (b"TIVN", nv)):
            if t in d:
                k = dict(d[t]); idx = b"TII8" if b"TII8" in k else b"TII6"
                forms[(t.decode(), idx.decode(), "bytes==%d*n(+pad)" % (1 if idx == b"TII8" else 2), len(k[idx]) in (((n if idx == b"TII8" else 2 * n) + 3) & ~3, n if idx == b"TII8" else 2 * n))] += 1
        for t in (b"TGFN", b"TGVN"):
            if t in d:
                forms[(t.decode(), "direct", len(d[t]) // 12 == (nf if t == b"TGFN" else nv))] += 1
print("attribute forms", forms.most_common())
ours = collections.Counter()
for nm, ps, ci, order in parts(OURS + ".GEO"):
    for d in ps:
        for t in (b"TIFN", b"TIVN", b"TIVU", b"TIVC"):
            if t in d: ours[(t.decode(), "TII8" if b"TII8" in dict(d[t]) else "TII6")] += 1
print("ours forms", ours.most_common())

# Every face must be reachable through its own tree, at a point on the face.
bad = tot = 0; worst = []
for nm, ps, ci, order in parts(OURS + ".GEO"):
    if not ci:
        continue
    d = ps[0]
    V = [struct.unpack_from("<3f", d[b"TGVP"], 12 * i) for i in range(len(d[b"TGVP"]) // 12)]
    F = [struct.unpack_from("<4H", d[b"TGFP"], 8 * i)[1:] for i in range(len(d[b"TGFP"]) // 8)]
    tr = ci[0][8:]

    def find(i, q, out):
        kind = tr[4 * i]
        if kind == 0:
            n, off = struct.unpack_from("<HI", tr, 4 * i + 2)
            out.update(struct.unpack_from("<%dH" % n, tr, 2 * off))
            return
        split, a, b = struct.unpack_from("<hHH", tr, 4 * i + 2)
        s = split / 100
        if q[kind - 1] >= s: find(a, q, out)
        if q[kind - 1] <= s: find(b, q, out)
    for fi, f in enumerate(F):
        q = [sum(V[v][a] for v in f) / 3 for a in range(3)]
        out = set(); find(0, q, out); tot += 1
        if fi not in out:
            bad += 1; worst.append(nm)
print("tree reach: faces", tot, "not found", bad, collections.Counter(worst).most_common(5))

# Floors THPS has that our collision lacks.
g, _ = z.read_form(OURS + ".GEO"); ins, _ = z.read_form(OURS + ".INS")
hasci = {}
for t, b in g:
    if t != b"TGEO": continue
    h = [v for k, v in b if k == b"TGHD"][0]
    d = dict([v for k, v in b if k == b"TGPT"][0])
    hasci[struct.unpack_from("<I", h, 60)[0]] = (h[28:60].split(b"\0")[0].decode("latin1"), any(k == b"TGCI" for k, _ in b), d)
tris_c, tris_n = {}, {}
CELL = 2.0
for t, b in ins:
    ih = dict(b)[b"TGIH"]; px, py, pz = struct.unpack_from("<3f", ih, 24)
    e = hasci.get(struct.unpack_from("<I", ih, 60)[0])
    if not e: continue
    d = e[2]
    V = [struct.unpack_from("<3f", d[b"TGVP"], 12 * i) for i in range(len(d[b"TGVP"]) // 12)]
    for i in range(len(d[b"TGFP"]) // 8):
        f = struct.unpack_from("<4H", d[b"TGFP"], 8 * i)[1:]
        w = [(V[v][0] + px, V[v][1] + py, V[v][2] + pz) for v in f]
        n = z.cross(z.sub(w[1], w[0]), z.sub(w[2], w[0]))
        ln = sum(q * q for q in n) ** .5
        if not ln or n[1] > -0.2 * ln: continue      # floors face up, -y
        store = tris_c if e[1] else tris_n
        xs = [p[0] for p in w]; zs = [p[2] for p in w]
        for gx in range(int(min(xs) // CELL), int(max(xs) // CELL) + 1):
            for gz in range(int(min(zs) // CELL), int(max(zs) // CELL) + 1):
                store.setdefault((gx, gz), []).append((w, e[0]))


def heights(store, x, zz):
    out = []
    for w, nm in store.get((int(x // CELL), int(zz // CELL)), ()):
        a, b, c = w
        dd = (b[0] - a[0]) * (c[2] - a[2]) - (c[0] - a[0]) * (b[2] - a[2])
        if abs(dd) < 1e-12: continue
        u = ((x - a[0]) * (c[2] - a[2]) - (c[0] - a[0]) * (zz - a[2])) / dd
        v = ((b[0] - a[0]) * (zz - a[2]) - (x - a[0]) * (b[2] - a[2])) / dd
        if u >= 0 and v >= 0 and u + v <= 1:
            out.append((a[1] + u * (b[1] - a[1]) + v * (c[1] - a[1]), nm))
    return out


xs = sorted(k[0] for k in tris_c); zs = sorted(k[1] for k in tris_c)
open_cols = collections.Counter(); over = collections.Counter(); samples = 0; holes = []
for gx in range(-76, 154):
    for gz in range(-63, 100):
        x, zz = gx * CELL + .73, gz * CELL + .41
        samples += 1
        hc = heights(tris_c, x, zz)
        hn = heights(tris_n, x, zz)
        if not hc:
            holes.append((x, zz))
            for h, nm in hn: open_cols[nm.rstrip("0123456789")[:24]] += 1
print("columns", samples, "with no collision floor at all", len(holes))
print("visible floors over those holes with no collision:", open_cols.most_common(14))
if holes:
    xs_ = [p[0] for p in holes]; zs_ = [p[1] for p in holes]
    grid = [["#" if (gx * CELL + .73, gz * CELL + .41) in set() else "." for gx in range(0)] for gz in range(0)]
    hs = set((round((p[0] - .73) / 8), round((p[1] - .41) / 8)) for p in holes)
    for gz in range(-16, 26):
        print("".join("#" if (gx, gz) in hs else "." for gx in range(-20, 40)))
names = collections.Counter(e[0].rstrip("0123456789")[:24] for e in hasci.values() if not e[1])
print("no collision objects", names.most_common(30))
