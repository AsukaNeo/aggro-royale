"""Traces what the odd pixels in the inside views hit, and checks meshes fit their .psx bounds: artifact_check.py <out dir> <disc dir> <stem>"""
import collections, json, os, pickle, struct, sys
import numpy as np
out, disc, stem = sys.argv[1:4]
world = pickle.load(open(os.path.join(out, stem + "-world.pkl"), "rb"))
P = np.array([w[1] for w in world], float)
segs = np.array(json.load(open(os.path.join(out, stem + "-rails.json"))))
rl, rh = np.percentile(segs.reshape(-1, 3), 5, axis=0), np.percentile(segs.reshape(-1, 3), 95, axis=0)
rc = (rl + rh) / 2
def cam(sx, sz):
    return (np.array([rc[0] + sx * (rh[0] - rl[0]) * .45, rc[1] + 250, rc[2] + sz * (rh[2] - rl[2]) * .45]),
            np.array([rc[0], rc[1] - 100, rc[2]]))
def trace(c, t, px, py, fov=1.3, W=1600, H=900):
    f = t - c; f /= np.linalg.norm(f)
    r = np.cross(f, [0, 1, 0]); r /= np.linalg.norm(r)
    u = np.cross(r, f)
    k = H / 2 / np.tan(fov / 2)
    d = f + r * (px - W / 2) / k - u * (py - H / 2) / k
    d /= np.linalg.norm(d)
    e1, e2 = P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]
    h = np.cross(d, e2); a = (e1 * h).sum(1)
    with np.errstate(divide="ignore", invalid="ignore"):
        s = c - P[:, 0]; uu = (s * h).sum(1) / a
        q = np.cross(s, e1); vv = (q @ d) / a; tt = (e2 * q).sum(1) / a
    hit = (np.abs(a) > 1e-9) & (uu >= 0) & (vv >= 0) & (uu + vv <= 1) & (tt > 1)
    res = sorted((round(float(tt[i])), world[i][4], world[i][0]) for i in np.nonzero(hit)[0])
    return res[:5]
ca, ta = cam(1, 1); cb, tb = cam(-1, -1)
print("camera a", ca.round(), "camera b", cb.round())
for n, c, t, pts in (("a slab", ca, ta, [(1000, 300), (900, 500), (1300, 250)]), ("b strip", cb, tb, [(300, 680), (150, 720), (500, 620)])):
    for p in pts:
        print(n, p, trace(c, t, *p))
d = open(os.path.join(disc, stem + ".psx"), "rb").read()
u32 = lambda o: struct.unpack_from("<I", d, o)[0]
o = u32(4)
while u32(o) != 0xFFFFFFFF:
    o += 8 + u32(o + 4)
o += 4
nobj = u32(8); nmod = u32(12 + 36 * nobj)
offs = struct.unpack_from("<%dI" % nmod, d, 16 + 36 * nobj)
names = struct.unpack_from("<%dI" % nmod, d, o)
box = {n: struct.unpack_from("<6h", d, off + 12) for off, n in zip(offs, names)}
m = open(os.path.join(disc, stem + ".DDM"), "rb").read()
g = struct.unpack_from("<I", m, 8)[0]
worst = []
for i in range(g):
    go = struct.unpack_from("<I", m, 12 + 8 * i)[0]
    cs = struct.unpack_from("<I", m, go + 4)[0]
    nm = m[go + 28:go + 92].split(b"\0")[0].decode("latin-1")
    c0, c1 = struct.unpack_from("<2I", m, go + 120)
    p = go + 136 + 152 * c0
    v = np.array([struct.unpack_from("<3f", m, p + 36 * k) for k in range(c1)])
    xM, xm, yM, ym, zM, zm = box[cs]
    over = max(v[:, 0].max() - xM, xm - v[:, 0].min(), v[:, 1].max() - yM, ym - v[:, 1].min(), v[:, 2].max() - zM, zm - v[:, 2].min())
    worst.append((round(float(over)), nm))
worst.sort(reverse=True)
print("mesh past its psx bounds, worst:", worst[:8])
print("models more than 20 units outside:", sum(1 for w in worst if w[0] > 20), "of", len(worst))
big = sorted(((np.linalg.norm(P[i, 0] - P[i, 1]), world[i][4]) for i in range(len(P))), reverse=True)[:5]
print("longest triangle edges", [(round(a), b) for a, b in big])
