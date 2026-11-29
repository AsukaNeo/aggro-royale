"""Does skhan_o cover the gap seen in the inside view, and what is it? trace_o.py <out dir>"""
import collections, json, os, pickle, sys
import numpy as np
out = sys.argv[1]
w = pickle.load(open(os.path.join(out, "skhan_o-world.pkl"), "rb"))
P = np.array([t[1] for t in w], float)
print("skhan_o triangles", len(w), "bounds", P.reshape(-1, 3).min(0).round(), P.reshape(-1, 3).max(0).round())
print("objects", collections.Counter(t[4] for t in w).most_common(14))
s = np.array(json.load(open(os.path.join(out, "skhan-rails.json"))))
rl, rh = np.percentile(s.reshape(-1, 3), 5, axis=0), np.percentile(s.reshape(-1, 3), 95, axis=0); rc = (rl + rh) / 2
c = np.array([rc[0] - (rh[0] - rl[0]) * .45, rc[1] + 250, rc[2] - (rh[2] - rl[2]) * .45]); t = np.array([rc[0], rc[1] - 100, rc[2]])
f = t - c; f /= np.linalg.norm(f); r = np.cross(f, [0, 1, 0]); r /= np.linalg.norm(r); u = np.cross(r, f)
k = 450 / np.tan(.65)
for px, py in ((300, 680), (150, 720), (500, 620)):
    d = f + r * (px - 800) / k - u * (py - 450) / k; d /= np.linalg.norm(d)
    print("ray", (px, py), "direction", d.round(2))
    e1, e2 = P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]; h = np.cross(d, e2); a = (e1 * h).sum(1)
    with np.errstate(all="ignore"):
        q0 = c - P[:, 0]; uu = (q0 * h).sum(1) / a; q = np.cross(q0, e1); vv = (q @ d) / a; tt = (e2 * q).sum(1) / a
    hit = (np.abs(a) > 1e-9) & (uu >= 0) & (vv >= 0) & (uu + vv <= 1) & (tt > 1)
    print("  hits", sorted((round(float(tt[i])), w[i][4]) for i in np.nonzero(hit)[0])[:4])
