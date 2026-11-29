"""Reads a THPS2X .psx level (format facts credited to JayFoxRox/thps2-tools, MIT): psx_level.py <psx> <out.obj>"""
import collections, json, struct, sys
d = open(sys.argv[1], "rb").read()
u16 = lambda o: struct.unpack_from("<H", d, o)[0]
u32 = lambda o: struct.unpack_from("<I", d, o)[0]
ver, unk, tag_start, nobj = struct.unpack_from("<HHII", d, 0)
print("size", len(d), "version", ver, "unk", unk, "tag_start", tag_start, "objects", nobj)
o = 12
objs = []
for i in range(nobj):
    fl, x, y, z, _, _, m = struct.unpack_from("<IiiiIHH", d, o)
    objs.append((fl, x, y, z, m))
    o += 36
nmod = u32(o); o += 4
print("models", nmod)
offs = struct.unpack_from("<%dI" % nmod, d, o)
models = []
base = collections.Counter(); surf = collections.Counter(); bad = 0
for off in offs:
    mfl, vc, nc, fc = struct.unpack_from("<HHHH", d, off)
    p = off + 8 + 4 + 12 + 4
    verts = [struct.unpack_from("<hhh", d, p + 8 * i) for i in range(vc)]
    p += 8 * vc + 8 * nc
    faces = []
    for _ in range(fc):
        bf, ln = struct.unpack_from("<HH", d, p)
        idx = struct.unpack_from("<BBBB", d, p + 4)
        sf = u16(p + 14)
        tex = u32(p + 16) if (bf & 2) and not (mfl & 1) else None
        if ln < 16 or max(idx[:3 if bf & 0x10 else 4]) >= vc:
            bad += 1
        faces.append((bf, sf, idx, tex))
        base[bf] += 1; surf[sf] += 1
        p += ln
    models.append((mfl, verts, faces))
print("faces", sum(len(m[2]) for m in models), "bad faces", bad)
print("surface flags", surf.most_common(12))
print("base flags", base.most_common(12))
bad_obj = sum(1 for x in objs if x[4] >= nmod)
print("objects pointing past the model table", bad_obj)
out = open(sys.argv[2], "w")
vn = 1; drawn = hidden = 0; world = []
for fl, x, y, z, mi in objs:
    if mi >= nmod: continue
    mfl, verts, faces = models[mi]
    wv = [((x / 4096.0 + v[0]), -(y / 4096.0 + v[1]), (z / 4096.0 + v[2])) for v in verts]
    out.write("o obj_%d\n" % mi)
    for v in wv: out.write("v %.2f %.2f %.2f\n" % v)
    for bf, sf, idx, tex in faces:
        if bf & 0x80:
            hidden += 1; continue
        order = (idx[2], idx[1], idx[0]) if bf & 0x10 else (idx[0], idx[2], idx[3], idx[1])
        out.write("f " + " ".join(str(vn + i) for i in order) + "\n")
        world.append(([wv[i] for i in order], sf, tex))
        drawn += 1
    vn += len(wv)
out.close()
print("exported faces", drawn, "hidden", hidden, "vertices", vn - 1)
xs = [p for f in world for p in f[0]]
for a, n in enumerate("xyz"):
    vals = [p[a] for p in xs]
    print(n, "range", round(min(vals)), round(max(vals)))
print("distinct texture indices", len({f[2] for f in world if f[2] is not None}), "max", max((f[2] for f in world if f[2] is not None), default=None))
json.dump([[f[0], f[1]] for f in world], open(sys.argv[2] + ".json", "w"))
