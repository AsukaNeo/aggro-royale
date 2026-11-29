"""What are the .psx models that have no .DDM mesh? no_mesh_check.py <psx> <ddm>"""
import collections, struct, sys
d = open(sys.argv[1], "rb").read()
u32 = lambda o: struct.unpack_from("<I", d, o)[0]
o = u32(4)
while u32(o) != 0xFFFFFFFF:
    o += 8 + u32(o + 4)
o += 4
nobj = u32(8); nmod = u32(12 + 36 * nobj)
offs = struct.unpack_from("<%dI" % nmod, d, 16 + 36 * nobj)
names = struct.unpack_from("<%dI" % nmod, d, o)
m = open(sys.argv[2], "rb").read()
g = struct.unpack_from("<I", m, 8)[0]
have = {struct.unpack_from("<I", m, struct.unpack_from("<I", m, 12 + 8 * i)[0] + 4)[0] for i in range(g)}
def faces(off):
    mfl, vc, nc, fc = struct.unpack_from("<HHHH", d, off)
    p = off + 28 + 8 * vc + 8 * nc
    out = []
    for _ in range(fc):
        bf, ln = struct.unpack_from("<HH", d, p)
        out.append((bf, struct.unpack_from("<H", d, p + 14)[0]))
        p += ln
    return out
for label, pick in (("with mesh", lambda n: n in have), ("no mesh", lambda n: n not in have)):
    fs = [f for off, n in zip(offs, names) if pick(n) for f in faces(off)]
    hidden = sum(1 for f in fs if f[0] & 0x80)
    print(label, "models", sum(pick(n) for n in names), "faces", len(fs), "hidden", hidden)
    print("  surface flags", collections.Counter(hex(f[1]) for f in fs).most_common(8))
