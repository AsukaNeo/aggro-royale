"""What floors stand at given x,z in the built level: height, object, collision or not."""
import collections, struct, sys
sys.path.insert(0, r"F:\recomp\Aggressive Inline\aggro-royale\tools")
import zaxis_port as z
OURS = r"F:\recomp\Aggressive Inline\thps2x-test\mod\media\assets\levels\hangar2x\hangar2x"
g, _ = z.read_form(OURS + ".GEO"); ins, _ = z.read_form(OURS + ".INS")
geo = {}
for t, b in g:
    if t != b"TGEO": continue
    h = [v for k, v in b if k == b"TGHD"][0]
    geo[struct.unpack_from("<I", h, 60)[0]] = (h[28:60].split(b"\0")[0].decode("latin1"), any(k == b"TGCI" for k, _ in b), dict([v for k, v in b if k == b"TGPT"][0]))
tris = []
for t, b in ins:
    ih = dict(b)[b"TGIH"]; px, py, pz = struct.unpack_from("<3f", ih, 24)
    e = geo.get(struct.unpack_from("<I", ih, 60)[0])
    if not e: continue
    d = e[2]
    V = [struct.unpack_from("<3f", d[b"TGVP"], 12 * i) for i in range(len(d[b"TGVP"]) // 12)]
    for i in range(len(d[b"TGFP"]) // 8):
        f = struct.unpack_from("<4H", d[b"TGFP"], 8 * i)[1:]
        w = [(V[v][0] + px, V[v][1] + py, V[v][2] + pz) for v in f]
        n = z.cross(z.sub(w[1], w[0]), z.sub(w[2], w[0]))
        tris.append((w, e[0], e[1], n))
def at(x, zz):
    out = []
    for w, nm, col, n in tris:
        a, b, c = w
        dd = (b[0]-a[0])*(c[2]-a[2]) - (c[0]-a[0])*(b[2]-a[2])
        if abs(dd) < 1e-9: continue
        u = ((x-a[0])*(c[2]-a[2]) - (c[0]-a[0])*(zz-a[2])) / dd
        v = ((b[0]-a[0])*(zz-a[2]) - (x-a[0])*(b[2]-a[2])) / dd
        if u >= 0 and v >= 0 and u+v <= 1:
            out.append((round(a[1]+u*(b[1]-a[1])+v*(c[1]-a[1]), 2), nm, "col" if col else "nocol", "up" if n[1] < 0 else "down"))
    return sorted(set(out))
for s in sys.argv[1:]:
    x, zz = map(float, s.split(","))
    print(s)
    for r in at(x, zz): print("   ", r)
