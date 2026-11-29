"""Textured software render of the exported world: render_tex.py <out dir> <stem>"""
import os, pickle, sys
import numpy as np
from PIL import Image
out, stem = sys.argv[1:3]
world = pickle.load(open(os.path.join(out, stem + "-world.pkl"), "rb"))
texs = {}
def tex(t):
    if t not in texs:
        p = os.path.join(out, "textures", t + ".png")
        texs[t] = np.asarray(Image.open(p).convert("RGBA")) if os.path.exists(p) else None
    return texs[t]
P = np.array([w[1] for w in world], float)
UV = np.array([w[2] for w in world], float)
C = np.array([[[(c >> 16) & 255, (c >> 8) & 255, c & 255] for c in w[3]] for w in world], float) / 255
def render(name, cam, target, fov=1.0, W=1600, H=900, mirror=False):
    cam, target = np.array(cam, float), np.array(target, float)
    f = target - cam; f /= np.linalg.norm(f)
    r = np.cross(f, [0, 1, 0]); r /= np.linalg.norm(r)
    u = np.cross(r, f)
    if mirror: r = -r
    k = H / 2 / np.tan(fov / 2)
    img = np.zeros((H, W, 3), np.uint8); img[:] = (38, 44, 58)
    zb = np.full((H, W), 1e18)
    near = 10.0
    for i, w in enumerate(world):
        if w[0] == "volume_light": continue  # translucent in the game; this renderer has no blending
        q = P[i] - cam
        z = q @ f
        if (z < near).all(): continue
        poly = [(q[j] @ r, q[j] @ u, z[j], UV[i, j, 0], UV[i, j, 1], *C[i, j]) for j in range(3)]
        if (z < near).any():
            cl = []
            for a, b in zip(poly, poly[1:] + poly[:1]):
                if a[2] >= near: cl.append(a)
                if (a[2] >= near) != (b[2] >= near):
                    s = (near - a[2]) / (b[2] - a[2])
                    cl.append(tuple(np.array(a) + (np.array(b) - np.array(a)) * s))
            poly = cl
        T = tex(w[0])
        for n in range(1, len(poly) - 1):
            v = np.array([poly[0], poly[n], poly[n + 1]])
            iz = 1 / v[:, 2]
            sx = v[:, 0] * iz * k + W / 2; sy = -v[:, 1] * iz * k + H / 2
            x0, x1 = max(int(sx.min()), 0), min(int(sx.max()) + 1, W - 1)
            y0, y1 = max(int(sy.min()), 0), min(int(sy.max()) + 1, H - 1)
            if x0 > x1 or y0 > y1: continue
            den = (sy[1] - sy[2]) * (sx[0] - sx[2]) + (sx[2] - sx[1]) * (sy[0] - sy[2])
            if abs(den) < 1e-9: continue
            X, Y = np.meshgrid(np.arange(x0, x1 + 1) + .5, np.arange(y0, y1 + 1) + .5)
            a = ((sy[1] - sy[2]) * (X - sx[2]) + (sx[2] - sx[1]) * (Y - sy[2])) / den
            b = ((sy[2] - sy[0]) * (X - sx[2]) + (sx[0] - sx[2]) * (Y - sy[2])) / den
            c = 1 - a - b
            m = (a >= 0) & (b >= 0) & (c >= 0)
            if not m.any(): continue
            ww = a * iz[0] + b * iz[1] + c * iz[2]
            zz = 1 / ww
            yy, xx = np.nonzero(m)
            yy2, xx2 = yy + y0, xx + x0
            zv = zz[yy, xx]
            keep = zv < zb[yy2, xx2]
            if not keep.any(): continue
            yy, xx, yy2, xx2, zv = yy[keep], xx[keep], yy2[keep], xx2[keep], zv[keep]
            A, B, G = a[yy, xx] * iz[0] * zv, b[yy, xx] * iz[1] * zv, c[yy, xx] * iz[2] * zv
            col = A[:, None] * v[0, 5:8] + B[:, None] * v[1, 5:8] + G[:, None] * v[2, 5:8]
            if T is not None:
                uu = A * v[0, 3] + B * v[1, 3] + G * v[2, 3]
                vv = A * v[0, 4] + B * v[1, 4] + G * v[2, 4]
                tx = T[(vv * T.shape[0]).astype(int) % T.shape[0], (uu * T.shape[1]).astype(int) % T.shape[1]]
                o = tx[:, 3] >= 128
                yy2, xx2, zv = yy2[o], xx2[o], zv[o]
                rgb = np.clip(tx[o, :3] * col[o] * 2, 0, 255)
            else:
                rgb = np.clip(col * 255 * 2, 0, 255)
            zb[yy2, xx2] = zv; img[yy2, xx2] = rgb
    Image.fromarray(img).save(os.path.join(out, name)); print(name)

c=np.array([-1001.,2139+200,-3366.])
for tag,d in (("xp",(1,0,0)),("xm",(-1,0,0)),("zp",(0,0,1)),("zm",(0,0,-1))):
    render(stem+"-spawn-"+tag+".png",c,c+np.array(d,float)*100+[0,-30,0],fov=1.2,W=800,H=450)
