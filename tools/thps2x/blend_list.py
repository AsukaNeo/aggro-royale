"""Which textures got the glass material, and do Hangar's floors use them?"""
import collections, glob, io, os, struct
from PIL import Image
D = r"F:\recomp\Aggressive Inline\thps2x-test\disc"
x = open(D + r"\skhan.DDX", "rb").read()
_, _, base, cnt = struct.unpack_from("<IIII", x, 0)
info = {}
for i in range(cnt):
    off, sz = struct.unpack_from("<II", x, 16 + 264 * i)
    nm = x[16 + 264 * i + 8:16 + 264 * i + 264].split(b"\0")[0].decode("latin-1").lower().rsplit(".", 1)[0]
    b = x[base + off:base + off + sz]
    im = Image.open(io.BytesIO(b)).convert("RGBA")
    h = im.getchannel("A").histogram(); t = sum(h)
    info[nm] = (b[84:88], im.size, round(sum(h[16:240]) / t, 2), round(h[255] / t, 2), round(sum(h[:16]) / t, 2))
blend = {k for k, v in info.items() if v[3] != 1 and v[2] > 0.05}
m = open(D + r"\skhan.DDM", "rb").read()
g = struct.unpack_from("<I", m, 8)[0]
use = collections.defaultdict(list); hp = {}
for i in range(g):
    go = struct.unpack_from("<I", m, 12 + 8 * i)[0]
    nm = m[go + 28:go + 92].split(b"\0")[0].decode("latin1")
    c0 = struct.unpack_from("<I", m, go + 120)[0]; p = go + 136
    mats = [m[p + 152 * j + 64:p + 152 * j + 128].split(b"\0")[0].decode("latin1").lower() for j in range(c0)]
    subs = [struct.unpack_from("<4f", m, p + 152 * j + 136) for j in range(c0)]
    for t_ in mats:
        use[t_].append(nm)
    if "halfpipe" in nm.lower() and len(hp) < 8:
        hp[nm] = mats
print("glass-material textures", len(blend))
for k in sorted(blend, key=lambda q: -len(use[q])):
    print(" ", k, info[k], "objects", len(use[k]), use[k][:3])
print("halfpipe objects", hp)
