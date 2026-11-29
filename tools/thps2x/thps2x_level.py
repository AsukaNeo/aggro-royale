"""Exports a THPS2X level's Xbox render meshes with textures: thps2x_level.py <disc dir> <stem> <out dir>

.psx gives each object's position and model checksum; .DDM gives per-model meshes
(vertices, strips, material ranges); .DDX holds the DDS textures. Format facts from
JayFoxRox/thps2-tools (MIT); the mesh layout was worked out from the files.
"""
import collections, io, os, pickle, struct, sys
from PIL import Image

src, stem, out = sys.argv[1:4]
read = lambda ext: open(os.path.join(src, stem + ext), "rb").read()

d = read(".psx")
u32 = lambda o: struct.unpack_from("<I", d, o)[0]
o = u32(4)
while u32(o) != 0xFFFFFFFF:
    o += 8 + u32(o + 4)
o += 4
nobj = u32(8); nmod = u32(12 + 36 * nobj)
mnames = struct.unpack_from("<%dI" % nmod, d, o)
objs = []
for i in range(nobj):
    fl, x, y, z, _, _, mi, rx, ry = struct.unpack_from("<IiiiIHHhh", d, 12 + 36 * i)
    objs.append((mnames[mi], x / 4096.0, y / 4096.0, z / 4096.0, fl, rx, ry))

m = read(".DDM")
_, _, g = struct.unpack_from("<III", m, 0)
meshes = {}
for i in range(g):
    go, gs = struct.unpack_from("<II", m, 12 + 8 * i)
    cs = struct.unpack_from("<I", m, go + 4)[0]
    nm = m[go + 28:go + 92].split(b"\0")[0].decode("latin-1")
    c0, c1, c2, c3 = struct.unpack_from("<4I", m, go + 120)
    p = go + 136
    mats = []
    for j in range(c0):
        mats.append(m[p + 64:p + 128].split(b"\0")[0].decode("latin-1")); p += 152
    vs = [struct.unpack_from("<6fI2f", m, p + 36 * k) for k in range(c1)]; p += 36 * c1
    ix = struct.unpack_from("<%dH" % c2, m, p); p += 2 * c2
    tris = []
    for k in range(c3):
        mat, start, cnt = struct.unpack_from("<HHH", m, p + 6 * k)
        for t in range(start, start + cnt - 2):
            a, b, c = ix[t], ix[t + 1], ix[t + 2]
            if a == b or b == c or a == c:
                continue
            tris.append((mat, (a, b, c) if (t - start) % 2 == 0 else (b, a, c)))
    meshes[cs] = (nm, mats, vs, tris)

x = read(".DDX")
_, _, base, cnt = struct.unpack_from("<IIII", x, 0)
os.makedirs(os.path.join(out, "textures"), exist_ok=True)
tex = {}; failed = []
for i in range(cnt):
    off, sz = struct.unpack_from("<II", x, 16 + 264 * i)
    nm = x[16 + 264 * i + 8:16 + 264 * i + 264].split(b"\0")[0].decode("latin-1")
    key = nm.lower().rsplit(".", 1)[0]
    try:
        Image.open(io.BytesIO(x[base + off:base + off + sz])).convert("RGBA").save(os.path.join(out, "textures", key + ".png"))
        tex[key] = key + ".png"
    except Exception as e:
        failed.append((nm, str(e)[:70]))
print("textures decoded", len(tex), "failed", failed)

obj = open(os.path.join(out, stem + "-textured.obj"), "w")
obj.write("mtllib %s-textured.mtl\n" % stem)
used = set(); missing = collections.Counter(); world = []
vn = 1; placed = skipped = 0
for cs, ox, oy, oz, fl, rx, ry in objs:
    if cs not in meshes:
        skipped += 1; continue
    placed += 1
    nm, mats, vs, tris = meshes[cs]
    obj.write("o %s\n" % nm)
    # The game's y points down: turn the level over, negating z as well so it isn't mirrored.
    wv = [(ox + v[0], -(oy + v[1]), -(oz + v[2])) for v in vs]
    for w, v in zip(wv, vs):
        obj.write("v %.2f %.2f %.2f\nvt %.5f %.5f\n" % (w[0], w[1], w[2], v[7], 1 - v[8]))
    cur = None
    for mat, (a, b, c) in tris:
        t = mats[mat].lower() if mat < len(mats) else ""
        if t not in tex:
            missing[t] += 1
        if t != cur:
            obj.write("usemtl %s\n" % (t or "none")); cur = t; used.add(t)
        obj.write("f %d/%d %d/%d %d/%d\n" % (vn + a, vn + a, vn + b, vn + b, vn + c, vn + c))
        world.append((t, [wv[a], wv[b], wv[c]], [vs[a][7:9], vs[b][7:9], vs[c][7:9]], [vs[a][6], vs[b][6], vs[c][6]], nm))
    vn += len(vs)
obj.close()
with open(os.path.join(out, stem + "-textured.mtl"), "w") as f:
    for t in sorted(used):
        f.write("newmtl %s\n" % (t or "none"))
        if t in tex:
            f.write("map_Kd textures/%s\nmap_d textures/%s\n" % (tex[t], tex[t]))
print("objects placed", placed, "without a mesh", skipped, "triangles", len(world))
print("textures used", len(used & set(tex)), "of", len(tex), "| triangles with a missing texture", sum(missing.values()), missing.most_common(8))
print("objects with rotation fields set", sum(1 for q in objs if q[5] or q[6]), "flags", collections.Counter(hex(q[4]) for q in objs).most_common(6))
pickle.dump(world, open(os.path.join(out, stem + "-world.pkl"), "wb"))
