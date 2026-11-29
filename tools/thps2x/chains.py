"""How grind edges continue from one to the next, in the game's levels and in ours.
For each flagged edge end with a straight-on continuation (under 30 degrees), how is the
next edge joined: same vertex index, same position in the object, or in another object?"""
import collections, math, struct, sys
sys.path.insert(0, r"F:\recomp\Aggressive Inline\aggro-royale\tools")
import zaxis_port as z
L = r"F:\recomp\Aggressive Inline\aggro-royale\game\media\assets\levels"
OURS = r"F:\recomp\Aggressive Inline\thps2x-test\mod\media\assets\levels\hangar2x\hangar2x"


def load(path):
    g, _ = z.read_form(path + ".GEO")
    ins, _ = z.read_form(path + ".INS")
    place = collections.defaultdict(list)
    for t, b in ins:
        ih = dict(b)[b"TGIH"]
        place[struct.unpack_from("<I", ih, 60)[0]].append(struct.unpack_from("<3f", ih, 24))
    objs = []
    for t, b in g:
        if t != b"TGEO":
            continue
        h = [v for k, v in b if k == b"TGHD"][0]
        nm = h[28:60].split(b"\0")[0].decode("latin1")
        gid = struct.unpack_from("<I", h, 60)[0]   # the name hash, which TGIH +60 also holds
        for k, v in b:
            if k == b"TGPT":
                objs.append((nm, gid, dict(v)))
                break
    return objs, place


def edges_of(d):
    if b"TGFE" not in d:
        return []
    x = d[b"TGFE"]
    head, ent = struct.unpack_from("<II", x, 0)
    w, c = (head >> 4) & 1023, head >> 14
    s = 8 + ((2 * ent + 15) & ~15)
    recs = [struct.unpack_from("<%dI" % (w // 4), x, s + w * i) for i in range(c)]
    idx = struct.unpack_from("<%dH" % ent, x, 8)
    V = [struct.unpack_from("<3f", d[b"TGVP"], 12 * i) for i in range(len(d[b"TGVP"]) // 12)]
    F = [struct.unpack_from("<4H", d[b"TGFP"], 8 * i)[1:] for i in range(len(d[b"TGFP"]) // 8)]
    out = []
    for i, u in enumerate(idx):
        if u == 0xFFFF or i // 3 >= len(F):
            continue
        f = F[i // 3]
        out.append((f[i % 3], f[(i % 3 + 1) % 3], V, recs[u]))
    return out


def report(path, label):
    objs, place = load(path)
    allrec = collections.Counter()
    world = collections.defaultdict(list)   # rounded world point -> (object number, vertex, direction)
    ee = []
    for n, (nm, gid, d) in enumerate(objs):
        ps = place.get(gid) or []
        for a, b, V, r in edges_of(d):
            allrec[r] += 1
            for p in ps:
                A = tuple(V[a][k] + p[k] for k in range(3))
                B = tuple(V[b][k] + p[k] for k in range(3))
                dv = tuple(B[k] - A[k] for k in range(3))
                l_ = math.sqrt(sum(q * q for q in dv)) or 1.0
                dv = tuple(q / l_ for q in dv)
                e = (n, a, b, A, B, dv, l_)
                ee.append(e)
                for v, P, sg in ((a, A, 1), (b, B, -1)):
                    world[tuple(round(q, 1) for q in P)].append((n, v, tuple(q * sg for q in dv), e))
    kinds = collections.Counter()
    for pk, lst in world.items():
        for n, v, dv, e in lst:
            best = None
            for n2, v2, dv2, e2 in lst:
                if e2[:3] == e[:3] or {e2[1], e2[2]} == {e[1], e[2]} and n2 == n:
                    continue
                if -(dv[0] * dv2[0] + dv[1] * dv2[1] + dv[2] * dv2[2]) < math.cos(math.radians(30)):
                    continue
                k = "index" if n2 == n and v2 == v else "position in object" if n2 == n else "other object"
                best = k if best is None or (k == "index") or (k == "position in object" and best == "other object") else best
            kinds[best or "no straight continuation"] += 1
    lens = sorted(e[6] for e in ee)
    print(label, "edges", len(ee), "median %.2f" % lens[len(lens) // 2], dict(kinds))
    print("  records:", [(tuple(hex(q) for q in r), c) for r, c in allrec.most_common(8)])


report(L + r"\HANGER\Hanger", "game HANGER")
report(L + r"\MOVIE\Movie", "game MOVIE ")
report(OURS, "ours       ")
