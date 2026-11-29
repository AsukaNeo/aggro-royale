"""What do the game's TGFT and TGFE tables mark, and what do Hangar's surface flags mark?"""
import collections, struct, sys
sys.path.insert(0, r"F:\recomp\Aggressive Inline\aggro-royale\tools")
import zaxis_port as z
L = r"F:\recomp\Aggressive Inline\aggro-royale\game\media\assets\levels"
g, _ = z.read_form(L + r"\MOVIE\Movie.GEO")
rec = {b"TGFT": collections.Counter(), b"TGFE": collections.Counter()}
ny = collections.defaultdict(collections.Counter); names = collections.defaultdict(collections.Counter)
edgedir = collections.Counter(); edgelen = collections.Counter(); samples = []; ename = collections.Counter(); both = collections.Counter(); hed = collections.Counter()
for t, b in g:
    if t != b"TGEO": continue
    hd = [v for k, v in b if k == b"TGHD"][0]
    nm = hd[28:60].split(b"\0")[0].decode("latin1")
    for k, p in b:
        if k != b"TGPT": continue
        d = dict(p)
        V = [struct.unpack_from("<3f", d[b"TGVP"], 12 * i) for i in range(len(d[b"TGVP"]) // 12)]
        F = [struct.unpack_from("<4H", d[b"TGFP"], 8 * i)[1:] for i in range(len(d[b"TGFP"]) // 8)]
        for tag in (b"TGFT", b"TGFE"):
            if tag not in d: continue
            x = d[tag]
            head, ent = struct.unpack_from("<II", x, 0)
            kind, width, count = head & 15, (head >> 4) & 1023, head >> 14
            hed[(tag, kind, width)] += 1
            idx = struct.unpack_from("<%dH" % ent, x, 8)
            start = 8 + ((2 * ent + 15) & ~15)
            rs = [struct.unpack_from("<%dI" % (width // 4), x, start + width * r) for r in range(count)]
            for r in rs: rec[tag][tuple(hex(q) for q in r)] += 1
            top = [u for u in idx if u != 0xFFFF]
            if top: hed[("idx max==count-1", tag, max(top) == count - 1, 0 in top)] += 1
            if tag == b"TGFT":
                for i, u in enumerate(idx):
                    if u == 0xFFFF or i >= len(F): continue
                    ty = rs[u][3]; a, b2, c = F[i]
                    e = z.cross(z.sub(V[b2], V[a]), z.sub(V[c], V[a])); l = sum(q * q for q in e) ** .5 or 1
                    ny[ty][round(-e[1] / l, 1)] += 1; names[ty][nm.split("0")[0][:22]] += 1
            else:
                both[len(idx) == 3 * len(F)] += 1
                marked = collections.defaultdict(list)
                for i, u in enumerate(idx):
                    if u == 0xFFFF: continue
                    f = F[i // 3]; a, c = f[i % 3], f[(i % 3 + 1) % 3]
                    A, C = V[a], V[c]
                    L_ = sum((A[q] - C[q]) ** 2 for q in range(3)) ** .5
                    edgelen[min(round(L_), 10)] += 1
                    edgedir[round(abs(A[1] - C[1]) / (L_ or 1), 1)] += 1
                    ename[nm.split("0")[0][:22]] += 1
                    marked[tuple(sorted((round(A[q], 2) for q in range(3))))].append(i)
                    if len(samples) < 6: samples.append((nm, hex(rs[u][2]), round(L_, 2), [round(q, 1) for q in A], [round(q, 1) for q in C]))
print("headers", hed)
for t_, c in rec.items():
    print(t_, len(c), c.most_common(14))
for ty in sorted(ny): print("type", ty, "up-ness", sorted(ny[ty].items()), names[ty].most_common(6))
print("edge idx == 3*faces", both, "\nlens", sorted(edgelen.items()), "\nslope", sorted(edgedir.items()), "\nnames", ename.most_common(14), "\n", samples)

d = open(r"F:\recomp\Aggressive Inline\thps2x-test\disc\skhan.psx", "rb").read()
u32 = lambda o: struct.unpack_from("<I", d, o)[0]
nobj = u32(8); nmod = u32(12 + 36 * nobj); offs = struct.unpack_from("<%dI" % nmod, d, 16 + 36 * nobj)
o = u32(4)
while u32(o) != 0xFFFFFFFF: o += 8 + u32(o + 4)
o += 4; mn = struct.unpack_from("<%dI" % nmod, d, o)
m = open(r"F:\recomp\Aggressive Inline\thps2x-test\disc\skhan.DDM", "rb").read()
names2 = {}
for i in range(struct.unpack_from("<I", m, 8)[0]):
    go = struct.unpack_from("<I", m, 12 + 8 * i)[0]
    names2[struct.unpack_from("<I", m, go + 4)[0]] = m[go + 28:go + 92].split(b"\0")[0].decode("latin1")
fl = collections.defaultdict(collections.Counter); fn = collections.defaultdict(collections.Counter); hid = collections.Counter()
for off, cs in zip(offs, mn):
    mfl, vc, nc, fc = struct.unpack_from("<HHHH", d, off)
    p = off + 28; nb = p + 8 * vc; p = nb + 8 * nc
    for _ in range(fc):
        bf, ln = struct.unpack_from("<HH", d, p)
        ni = struct.unpack_from("<H", d, p + 12)[0]; sf = struct.unpack_from("<H", d, p + 14)[0]
        ny_ = struct.unpack_from("<h", d, nb + 8 * ni + 2)[0] / 4096
        fl[sf][round(-ny_, 1)] += 1
        fn[sf][names2.get(cs, "(no mesh)").rstrip("0123456789")[:20]] += 1
        hid[(sf, bool(bf & 0x80))] += 1
        p += ln
print("psx")
for sf in sorted(fl, key=lambda k: -sum(fl[k].values()))[:14]:
    print(hex(sf), sum(fl[sf].values()), "hidden", hid[(sf, True)], "up", sorted(fl[sf].items()), fn[sf].most_common(5))
