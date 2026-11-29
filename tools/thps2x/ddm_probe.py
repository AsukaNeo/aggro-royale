"""Checks whether a .DDM holds render meshes and how they tie to a .psx: ddm_probe.py <psx> <ddm>"""
import collections, struct, sys
d = open(sys.argv[1], "rb").read()
u32 = lambda o: struct.unpack_from("<I", d, o)[0]
o = u32(4)
while u32(o) != 0xFFFFFFFF:
    o += 8 + u32(o + 4)
o += 4
nobj = u32(8); nmod = u32(12 + 36 * nobj)
mnames = struct.unpack_from("<%dI" % nmod, d, o)
objs = [struct.unpack_from("<IiiiIHH", d, 12 + 36 * i) for i in range(nobj)]
m = open(sys.argv[2], "rb").read()
_, _, g = struct.unpack_from("<III", m, 0)
print("psx models", nmod, "ddm groups", g)
hit = 0; rangesum = collections.Counter(); left = collections.Counter(); tv = ti = 0
samples = []
for i in range(g):
    go, gs = struct.unpack_from("<II", m, 12 + 8 * i)
    a, cs = struct.unpack_from("<II", m, go)
    nm = m[go + 28:go + 92].split(b"\0")[0].decode("latin-1")
    hdr = struct.unpack_from("<5I", m, go + 8)
    fl7 = struct.unpack_from("<7f", m, go + 92)
    c0, c1, c2, c3 = struct.unpack_from("<4I", m, go + 120)
    p = go + 136 + 152 * c0
    vs = [struct.unpack_from("<6fI2f", m, p + 36 * k) for k in range(c1)]; p += 36 * c1
    ix = struct.unpack_from("<%dH" % c2, m, p); p += 2 * c2
    rs = [struct.unpack_from("<IH", m, p + 6 * k) for k in range(c3)]; p += 6 * c3
    left[go + gs - p] += 1
    rangesum[sum(r[1] for r in rs) == c2] += 1
    hit += cs in mnames
    tv += c1; ti += c2
    if i < 5: samples.append((nm, "%08X" % cs, hdr, [round(x, 2) for x in fl7], (c0, c1, c2, c3), [tuple(round(x, 2) if isinstance(x, float) else hex(x) for x in v) for v in vs[:3]], ix[:14], rs[:4]))
for s in samples: print(s)
print("DDM checksums in psx model names:", hit, "of", g)
print("total vertices", tv, "indices", ti)
print("range counts add up to indices", rangesum.most_common())
print("bytes left after parse", left.most_common(6))
# Compare with psx placement for one model
for i in range(3):
    fl, x, y, z, _, _, mi = objs[i]
    print("psx obj", i, "model %08X" % mnames[mi], "pos", x / 4096, y / 4096, z / 4096)
