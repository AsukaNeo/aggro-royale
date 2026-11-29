import json, sys
import numpy as np
from PIL import Image, ImageDraw
faces = json.load(open(sys.argv[1]))
def shade(t, sf):
    a, b, c = np.array(t[0]), np.array(t[1]), np.array(t[-1])
    n = np.cross(b - a, c - a); l = np.linalg.norm(n) or 1
    s = 0.35 + 0.65 * abs(np.dot(n / l, np.array([0.4, 0.8, 0.45])))
    base = np.array([190, 190, 185])
    if sf & 0x10: base = np.array([90, 170, 240])   # wallride
    if sf & 0x100: base = np.array([225, 150, 90])  # not skateable
    return tuple(int(v) for v in base * s)
def draw(name, cam, target, fov=1.0, W=1600, H=900):
    cam, target = np.array(cam, float), np.array(target, float)
    f = target - cam; f /= np.linalg.norm(f)
    r = np.cross(f, [0, 1, 0]); r /= np.linalg.norm(r)
    u = np.cross(r, f)
    items = []
    for pts, sf in faces:
        p = np.array(pts) - cam
        z = p @ f
        if (z < 50).any(): continue
        x = p @ r / z / np.tan(fov / 2) * H / 2 + W / 2
        y = -(p @ u) / z / np.tan(fov / 2) * H / 2 + H / 2
        items.append((z.mean(), list(zip(x, y)), shade(pts, sf)))
    items.sort(key=lambda i: -i[0])
    im = Image.new("RGB", (W, H), (28, 30, 38)); d = ImageDraw.Draw(im)
    for _, poly, col in items:
        d.polygon(poly, fill=col, outline=tuple(int(c * 0.75) for c in col))
    im.save(name); print(name, len(items))
c = np.array([p for f, _ in faces for p in f])
mid = (c.min(0) + c.max(0)) / 2; span = c.max(0) - c.min(0)
print("mid", mid, "span", span)
draw(sys.argv[2] + "-overview.png", mid + [span[0] * .55, span[0] * .55, span[2] * .9], mid)
draw(sys.argv[2] + "-top.png", mid + [1, span[0] * .85, 1], mid)
draw(sys.argv[2] + "-inside.png", mid + [-span[0] * .25, -span[1] * .1, -span[2] * .25], mid + [span[0] * .2, -span[1] * .25, span[2] * .2], fov=1.4)
segs = json.load(open(sys.argv[3]))
v = c[::1]
# how far each rail point is from the nearest level vertex
pts = np.array([p for s in segs for p in s])
dist = [np.min(np.linalg.norm(v - p, axis=1)) for p in pts]
print("rail point to nearest vertex: median %.0f  90%% %.0f  max %.0f" % (np.median(dist), np.percentile(dist, 90), np.max(dist)))
def overlay(name, cam, target, fov=1.0, W=1600, H=900):
    im = Image.open(name); d = ImageDraw.Draw(im)
    cam, target = np.array(cam, float), np.array(target, float)
    f = target - cam; f /= np.linalg.norm(f)
    r = np.cross(f, [0, 1, 0]); r /= np.linalg.norm(r)
    u = np.cross(r, f)
    for s in segs:
        p = np.array(s) - cam; z = p @ f
        if (z < 50).any(): continue
        x = p @ r / z / np.tan(fov / 2) * H / 2 + W / 2
        y = -(p @ u) / z / np.tan(fov / 2) * H / 2 + H / 2
        d.line(list(zip(x, y)), fill=(255, 40, 200), width=3)
    im.save(name.replace(".png", "-rails.png"))
overlay(sys.argv[2] + "-overview.png", mid + [span[0] * .55, span[0] * .55, span[2] * .9], mid)
overlay(sys.argv[2] + "-top.png", mid + [1, span[0] * .85, 1], mid)
