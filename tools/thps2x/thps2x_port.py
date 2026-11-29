"""Builds a THPS2X level as an Aggro Royale level mod: thps2x_port.py <disc dir> <stem> <mod dir> <folder>

Meshes, textures and placement come from the player's own .DDM, .DDX, .psx and
.trg; the file layouts on the game's side were read from Aggressive Inline's
own levels. Format facts for THPS2X from JayFoxRox/thps2-tools (MIT).
"""
import collections, io, json, os, re, struct, sys
sys.path.insert(0, r"F:\recomp\Aggressive Inline\aggro-royale\tools")
import zaxis_port as z
from PIL import Image

SCALE = 0.01                # THPS units to metres (a first guess)
# The game draws a mirrored skater under world height 0 (y is down), where a level
# of its own has only ground: every floor here is lifted above that.
LIFT = -60.0
MIRROR = os.environ.get("THPS_MIRROR") == "1"
TSET = struct.pack("<I", 0x08A7658E)    # the level's texture set (TGTD, TGIT): as the game's levels
NO_COLLIDE = re.compile(r"volume|light|flare|shadow(?<!Delta_Shadow)|tree|palm|sky|smoke|beam", re.I)   # Delta_Shadow01 is a section of back wall
# THPS's breakable panes become the game's own Glass objects: an instance named Glass_<pane><n>
# of a shape named GlassDef_<pane>, as Movie Lot's windows are. They keep their collision; the
# game breaks them when hit.
# The crashed Corsair (a THPS2X addition): THPS's flags leave its body, wings and wing ramps
# passable, and the skater rode through them. Not the propeller, the canopy, or fuselage05,
# a flat piece on the floor away from the plane.
WRECK = re.compile(r"^(fuselage(0[1-46-9]|1[0-3])?|dt_plane_coll0\d|dt_rampy\d*|dt_planeramp\d*|dt_innerspars)$" if os.environ.get("THPS_WRECK", "1") == "1" else r"^$^")
GLASS_CLASS = os.environ.get("THPS_GLASS", "0") == "1"   # experiment: the panes blocked the skater and did not break
GLASS = re.compile(r"^Han_Stockroom_Glass" if GLASS_CLASS else r"^$^", re.I)
if not GLASS_CLASS:                       # meanwhile the hangar's divider is passable, though still drawn
    NO_COLLIDE = re.compile(NO_COLLIDE.pattern + "|stockroom_glass", re.I)
glass_n = 0
glass_defs = 0     # the game finds a pane's shape by its name less the trailing digits: letters only here
LEAF = 12

src, stem, mod, folder = sys.argv[1:5]
read = lambda ext: open(os.path.join(src, stem + ext), "rb").read()
dst = os.path.join(mod, "media", "assets", "levels", folder)
os.makedirs(dst, exist_ok=True)
AI = os.path.dirname(z.AI_TEMPLATE)


def chunk(tag, body):
    return (tag, body)


def attr(tag, values, fmt):
    """TIxx: deduplicated values (TIDA) and one index per item, padded to 4."""
    table, index = {}, []
    for v in values:
        index.append(table.setdefault(v, len(table)))
    data = b"".join(struct.pack(fmt, *k) for k in table)
    if len(table) <= 256:
        idx = bytes(index) + b"\0" * (-len(index) % 4)
        return (tag, [(b"TIDA", data), (b"TII8", idx)])
    idx = struct.pack("<%dH" % len(index), *index)
    idx += b"\0" * (-len(idx) % 4)
    return (tag, [(b"TIDA", data), (b"TII6", idx)])


# ---- Textures -------------------------------------------------------------
FORMATS = {b"DXT1": (0x0C, 8), b"DXT3": (0x0E, 16), b"DXT5": (0x0F, 16)}


def dxt3_encode(im):
    w, h = im.size
    px = im.convert("RGBA").tobytes()
    out = bytearray()
    for by in range(0, h, 4):
        for bx in range(0, w, 4):
            b = [px[4 * (w * (by + j) + bx + i):4 * (w * (by + j) + bx + i) + 4] for j in range(4) for i in range(4)]
            alpha = 0
            for k, p in enumerate(b):
                alpha |= (p[3] >> 4) << (4 * k)
            lum = [p[0] * 3 + p[1] * 6 + p[2] for p in b]
            hi, lo = b[lum.index(max(lum))], b[lum.index(min(lum))]
            c565 = lambda p: ((p[0] >> 3) << 11) | ((p[1] >> 2) << 5) | (p[2] >> 3)
            c0, c1 = c565(hi), c565(lo)
            if c0 < c1:
                c0, c1, hi, lo = c1, c0, lo, hi
            pal = [hi[:3], lo[:3], bytes((2 * x + y) // 3 for x, y in zip(hi[:3], lo[:3])), bytes((x + 2 * y) // 3 for x, y in zip(hi[:3], lo[:3]))]
            bits = 0
            for k, p in enumerate(b):
                d = [sum((u - v) ** 2 for u, v in zip(p[:3], q)) for q in pal]
                bits |= d.index(min(d)) << (2 * k)
            out += struct.pack("<QHHI", alpha, c0, c1, bits)
    return bytes(out)


def is_pot(n):
    return n and not n & (n - 1)


def texture(name, dds):
    """(TXRC chunk, 'opaque' | 'cutout' | 'blend')"""
    im = Image.open(io.BytesIO(dds)).convert("RGBA")
    al = im.getchannel("A").histogram()
    total = sum(al)
    soft = sum(al[16:240])
    # Only real glass takes the glass material: on floor decals it brought the
    # game's planar reflection. Soft-edged decals take the game's shadow material.
    if al[255] == total:
        kind = "opaque"
    elif re.search(r"shad|stain|tire_marks", name):
        kind = "decal"                      # darkens what is under it: only for shadows and stains
    elif re.search(r"glass|pane|control_win|volume|graf|altank|transition", name) or soft > total * 0.3:
        kind = "blend"
    else:
        kind = "cutout"
    h, w = struct.unpack_from("<II", dds, 12)
    mips = max(struct.unpack_from("<I", dds, 28)[0], 1)
    four = dds[84:88]
    if four in FORMATS and is_pot(w) and is_pot(h):
        code, block = FORMATS[four]
        data = dds[128:]
        need = sum(max(1, (w >> i) + 3 >> 2) * max(1, (h >> i) + 3 >> 2) * block for i in range(mips))
        if len(data) < need:
            mips = 1
            need = max(1, w + 3 >> 2) * max(1, h + 3 >> 2) * block
        data = data[:need]
    else:
        tw = 1 << max(2, round(__import__("math").log2(max(im.width, 1))))
        th = 1 << max(2, round(__import__("math").log2(max(im.height, 1))))
        code, w, h, mips = 0x0E, tw, th, 0
        data = b""
        while True:
            lw, lh = max(tw >> mips, 4), max(th >> mips, 4)
            data += dxt3_encode(im.resize((lw, lh), Image.LANCZOS))
            mips += 1
            if lw == 4 and lh == 4:
                break
    logw, logh = w.bit_length() - 1, h.bit_length() - 1
    fmt = 0x29 | code << 8 | mips << 16 | logw << 20 | logh << 24
    head = struct.pack("<III", 0x30525058, 0, 2048) + struct.pack("<5I", 0x00040001, 0, 0, fmt, 0)
    head += b"\xff" * 4
    head += b"\xad" * (2048 - len(head))
    xpr = head + data
    xpr = struct.pack("<I", 0x30525058) + struct.pack("<II", len(xpr) - 4 + 4, 2048) + xpr[12:]
    txrh = struct.pack("<IHHIII", z.name_hash(name), w // 2, h // 2, 0, 0, 0)
    txrh += name.upper().encode("latin1")[:31].ljust(32, b"\0")
    return (b"TXRC", [(b"TXRH", txrh), (b"TXPR", b"\0\0\0\0" + xpr)]), kind


x = read(".DDX")
_, _, base, cnt = struct.unpack_from("<IIII", x, 0)
txr, kinds = [], {}
for i in range(cnt):
    off, sz = struct.unpack_from("<II", x, 16 + 264 * i)
    nm = x[16 + 264 * i + 8:16 + 264 * i + 264].split(b"\0")[0].decode("latin-1").lower().rsplit(".", 1)[0]
    if nm in kinds:
        continue
    c, kinds[nm] = texture(nm, x[base + off:base + off + sz])
    txr.append(c)
print("textures", len(txr), {k: list(kinds.values()).count(k) for k in ("opaque", "cutout", "decal", "blend")})
if os.environ.get("THPS_BLENDLIST"):
    print("BLEND", sorted(k_ for k_, v_ in kinds.items() if v_ == "blend"))


def material(tex):
    w = [0] * 40
    w[2:7] = [0xFFE5E5E5, 0xFF959595, 0xFF000000, 0x3DCCCCCD, 0x3F800000]
    w[18] = 1
    if tex in kinds:
        h = z.name_hash(tex)
        w[1], w[11], w[16], w[17] = h, 1, h, 1
        k = "add" if re.search(r"volume_light|glow", tex) and os.environ.get("THPS_LIGHTBLEND") != "1" else kinds[tex]
        if k == "opaque":
            w[12:16] = [1, 0x4000000C, 0x49F70000, 0x1C000101]
        elif k == "cutout":
            w[0] = 2                        # as the game's palm leaves: the alpha test
            w[12:16] = [1, 0x4000001C, 0x49F70000, 0x1C000101]
        elif k == "add":
            # Light shafts and glows brighten what is behind them, as the game's own
            # lights and fire do (its FIREA00, lights): alpha-blended they were dark wedges.
            w[12:16] = [0x30001, 0x40007C04, 0x11F70000, 0x1C400401]
        elif k == "decal":
            w[12:16] = [0x40001, 0x40000004, 0x05F70000, 0x1C400401]
        else:
            w[12:16] = [0x20001, 0x40007C04, 0x49F70000, 0x1C400501]
    return (b"MATI", struct.pack("<40I", *w))


# ---- Collision tree -------------------------------------------------------
def tree(verts, faces, solid=None):
    boxes = []
    for f in faces:
        p = [verts[i] for i in f]
        boxes.append(([min(q[a] for q in p) for a in range(3)], [max(q[a] for q in p) for a in range(3)]))

    def build(ids, depth):
        if len(ids) <= LEAF or depth >= 12:
            return list(ids)
        lo = [min(boxes[i][0][a] for i in ids) for a in range(3)]
        hi = [max(boxes[i][1][a] for i in ids) for a in range(3)]
        for ax in sorted(range(3), key=lambda a: lo[a] - hi[a]):
            cs = sorted((boxes[i][0][ax] + boxes[i][1][ax]) / 2 for i in ids)
            s = max(-327.0, min(327.0, cs[len(cs) // 2]))
            cm = int(round(s * 100))
            s = cm / 100
            a = [i for i in ids if boxes[i][1][ax] >= s]
            b = [i for i in ids if boxes[i][0][ax] <= s]
            if len(a) < len(ids) and len(b) < len(ids):
                return (ax + 1, cm, build(a, depth + 1), build(b, depth + 1))
        return list(ids)
    return z.ci_build_listed(build(range(len(faces)) if solid is None else solid, 0))


# ---- Geometry -------------------------------------------------------------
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
    fl, ox, oy, oz, _, _, mi = struct.unpack_from("<IiiiIHH", d, 12 + 36 * i)
    objs.append((mnames[mi], ox / 4096.0, oy / 4096.0, oz / 4096.0))

# The .psx's own faces carry the surface flags: 0x420/0x400 quarterpipe, 0x10 wallride.
place = {o_[0]: o_[1:] for o_ in objs}
offs_ = struct.unpack_from("<%dI" % nmod, d, 16 + 36 * nobj)
surf = {}
for off, cs in zip(offs_, mnames):
    mfl, vc, nc, fc = struct.unpack_from("<HHHH", d, off)
    p = off + 28
    vv = [struct.unpack_from("<3h", d, p + 8 * k) for k in range(vc)]
    p += 8 * vc + 8 * nc
    tris = []
    for _ in range(fc):
        bf, ln = struct.unpack_from("<HH", d, p)
        ix4 = struct.unpack_from("<4B", d, p + 4)
        sf = struct.unpack_from("<H", d, p + 14)[0]
        if not bf & 0x80:
            tris.append((vv[ix4[0]], vv[ix4[1]], vv[ix4[2]], sf))
            if not bf & 0x10:
                tris.append((vv[ix4[1]], vv[ix4[3]], vv[ix4[2]], sf))
        p += ln
    surf[cs] = tris


def dist_tri(q, a, b, c):
    """Distance from q to triangle abc."""
    ab, ac, aq = z.sub(b, a), z.sub(c, a), z.sub(q, a)
    d1 = dot(ab, aq); d2 = dot(ac, aq)
    if d1 <= 0 and d2 <= 0: return dot(aq, aq) ** .5
    bq = z.sub(q, b); d3 = dot(ab, bq); d4 = dot(ac, bq)
    if d3 >= 0 and d4 <= d3: return dot(bq, bq) ** .5
    vc = d1 * d4 - d3 * d2
    if vc <= 0 and d1 >= 0 and d3 <= 0: return seg_dist(q, a, b)
    cq = z.sub(q, c); d5 = dot(ab, cq); d6 = dot(ac, cq)
    if d6 >= 0 and d5 <= d6: return dot(cq, cq) ** .5
    vb = d5 * d2 - d1 * d6
    if vb <= 0 and d2 >= 0 and d6 <= 0: return seg_dist(q, a, c)
    va = d3 * d6 - d5 * d4
    if va <= 0 and d4 - d3 >= 0 and d5 - d6 >= 0: return seg_dist(q, b, c)
    n = z.cross(ab, ac); l = dot(n, n) ** .5
    return abs(dot(aq, n)) / l if l else 1e9


def dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def seg_dist(q, a, b):
    ab = z.sub(b, a); l2 = dot(ab, ab)
    t = max(0.0, min(1.0, dot(z.sub(q, a), ab) / l2)) if l2 else 0.0
    e = z.sub(q, (a[0] + ab[0] * t, a[1] + ab[1] * t, a[2] + ab[2] * t))
    return dot(e, e) ** .5


def along_rail(p, q, a, b, tol):
    """Edge p-q lies on rail a-b: both ends within tol of the rail's line, and at least half the
    edge over the rail itself. A coping edge can run past where THPS ended the rail node line."""
    ab = z.sub(b, a); l2 = dot(ab, ab)
    if not l2:
        return False
    def off(x):
        t = dot(z.sub(x, a), ab) / l2
        e = z.sub(x, (a[0] + ab[0] * t, a[1] + ab[1] * t, a[2] + ab[2] * t))
        return t, dot(e, e) ** .5
    (t0, d0), (t1, d1) = off(p), off(q)
    if d0 > tol or d1 > tol or t0 == t1:
        return False
    lo, hi = min(t0, t1), max(t0, t1)
    return (min(hi, 1.0) - max(lo, 0.0)) >= 0.5 * (hi - lo)


def table(values, width, pack):
    """TGFT/TGFE: one u16 per item naming its record, 0xFFFF for none."""
    # One record per item, as the game's own levels have: at load the game writes each edge's own
    # index into its record, and each vert face's nearest lip, so a shared record breaks grinds.
    recs, idx = [], []
    for v in values:
        if v is None:
            idx.append(0xFFFF)
        else:
            idx.append(len(recs)); recs.append(v)
    if not recs:
        return None
    head = 1 | width << 4 | len(recs) << 14
    out = struct.pack("<II", head, len(idx)) + struct.pack("<%dH" % len(idx), *idx)
    out += b"\0" * (8 + ((2 * len(idx) + 15) & ~15) - len(out))
    return out + b"".join(pack(r) for r in recs)


# Rails, in the game's world units.
tg = read("_t.trg")
nt = struct.unpack_from("<I", tg, 8)[0]
to = struct.unpack_from("<%dI" % nt, tg, 12)
rail = {}
for i_, q in enumerate(to):
    if struct.unpack_from("<H", tg, q)[0] != 10:
        continue
    c = struct.unpack_from("<H", tg, q + 2)[0]
    ls = struct.unpack_from("<%dH" % c, tg, q + 4)
    rail[i_] = (struct.unpack_from("<3i", tg, (q + 4 + 2 * c + 3) & ~3), ls)
RAILS = [(tuple(map(float, r[0])), tuple(map(float, rail[l][0]))) for r in rail.values() for l in r[1] if l in rail]
covered = [0.0] * len(RAILS)
RAILWHO = {}
WRECK_CLIP = []      # collision faces cut from level objects, emitted as one hidden object
GLASS_GAP = float(os.environ.get("THPS_GLASSGAP", "200"))     # THPS units clear under a raised pane
GLASS_LIFTED = []
def clip_poly(poly, planes):
    for ax_, sg_, c_ in planes:      # keep sg_ * q[ax_] >= c_
        out_ = []
        for k_ in range(len(poly)):
            p_, q_ = poly[k_], poly[(k_ + 1) % len(poly)]
            dp_, dq_ = sg_ * p_[ax_] - c_, sg_ * q_[ax_] - c_
            if dp_ >= 0:
                out_.append(p_)
            if (dp_ >= 0) != (dq_ >= 0):
                t_ = dp_ / (dp_ - dq_)
                out_.append(tuple(p_[j_] + t_ * (q_[j_] - p_[j_]) for j_ in range(3)))
        poly = out_
        if len(poly) < 3:
            return []
    return poly
RAMP_PART = re.compile(r"^(dt_plane_coll|dt_rampy|dt_planeramp)")
# The boarding ramp's footprint in THPS units: x across both its rails with room for a skater, z along it.
WRECK_GAP = tuple(map(float, os.environ.get("THPS_WRECKGAP", "1060,1360,-4010,-3545").split(","))) if os.environ.get("THPS_WRECKGAP") != "0" else None
COVER_SOLID = {}     # rail coverage by objects that have collision
RAIL_TOL = 14.0     # world units a mesh edge may lie from a rail
# Segments that found no edge last run look wider: thps2x_port.py is run twice.
GAPS_FILE = os.path.join(mod, "rail-gaps.json")
GAPS = set(json.load(open(GAPS_FILE))) if os.path.exists(GAPS_FILE) else set()
GAP_TOL = 45.0
print("rail segments", len(RAILS))

m = read(".DDM")
_, _, g = struct.unpack_from("<III", m, 0)
geo, models, used_names = [], {}, set()
vert_faces = wall_faces = rail_edges = lip_edges = soft_faces = 0
LIPFLAG = int(os.environ.get("THPS_LIPFLAG", "0x30109"), 16)   # test builds try the game's other lip flags
LIPSTRIP = os.environ.get("THPS_LIPSTRIP", "0") == "1"   # experiment: the game never grabbed these
LIPRAISE = float(os.environ.get("THPS_LIPRAISE", "0.02"))
LIPMAX = float(os.environ.get("THPS_LIPMAX", "10"))
LIPWIDTH = float(os.environ.get("THPS_LIPWIDTH", "1.0"))
LIPLOCAL = {}       # model checksum -> [(a, b, towards the ramp)] of vert lip edges, in model coordinates
SOFT_RAILS = {}     # rail edges on faces that aren't solid, which nothing can grind
SOLID_WV = []               # world points of collidable faces, for rails with no edge (below)
WALLS = []                  # (object checksum, face points, normal) of wallride faces
noci = dropped = 0
for i in range(g):
    go = struct.unpack_from("<I", m, 12 + 8 * i)[0]
    cs = struct.unpack_from("<I", m, go + 4)[0]
    nm = m[go + 28:go + 92].split(b"\0")[0].decode("latin-1")
    c0, c1, c2, c3 = struct.unpack_from("<4I", m, go + 120)
    p = go + 136
    mats = []
    for j in range(c0):
        mats.append(m[p + 64:p + 128].split(b"\0")[0].decode("latin-1").lower()); p += 152
    vs = [struct.unpack_from("<6fI2f", m, p + 36 * k) for k in range(c1)]; p += 36 * c1
    ix = struct.unpack_from("<%dH" % c2, m, p); p += 2 * c2
    sgn = -1.0 if MIRROR else 1.0
    pos = [(sgn * v[0] * SCALE, v[1] * SCALE, v[2] * SCALE) for v in vs]
    nor = [(sgn * v[3], v[4], v[5]) for v in vs]
    runs = {}
    for k in range(c3):
        mat, start, n = struct.unpack_from("<HHH", m, p + 6 * k)
        for t in range(start, start + n - 2):
            a, b, c = ix[t], ix[t + 1], ix[t + 2]
            if a == b or b == c or a == c:
                continue
            e = z.cross(z.sub(pos[b], pos[a]), z.sub(pos[c], pos[a]))
            if sum(q * q for q in e) < 1e-14:
                continue
            ref = [nor[a][q] + nor[b][q] + nor[c][q] for q in range(3)]
            if sum(q * r for q, r in zip(e, ref)) < 0:
                b, c = c, b
            runs.setdefault(mat, []).append((a, b, c))
    # A shadow that hangs in the air: the camo nets' shadows are 13 m tall see-through wedges from
    # the net to the floor, drawn dark here. Flat shadows (drums, the plane, chairs) stay.
    if runs and all(re.search(r"shad", mats[q_]) for q_ in runs if q_ < len(mats)) and max(p_[1] for p_ in pos) - min(p_[1] for p_ in pos) > 2.0 and os.environ.get("THPS_TALLSHADOWS") != "1":
        print("  tall shadow left out", nm)
        runs = {}
    if not runs:
        dropped += 1
        continue
    faces, fp, fn, fm = [], bytearray(), [], bytearray()
    # Collision faces name a vertex by its position: the mesh repeats one wherever its uv or normal
    # changes, and the game follows a grind from edge to edge by shared vertex index. Drawing uses
    # the strips (TGFM), which keep their own indices.
    first_, weld = {}, []
    for k_, q_ in enumerate(pos):
        weld.append(first_.setdefault(q_, k_))
    for mat in sorted(runs):
        strip = []
        for a, b, c in runs[mat]:
            faces.append((a, b, c))
            fp += struct.pack("<HHHH", 0x7300 | mat, weld[a], weld[b], weld[c])
            e = z.cross(z.sub(pos[b], pos[a]), z.sub(pos[c], pos[a]))
            l = sum(q * q for q in e) ** .5
            fn.append((e[0] / l, e[1] / l, e[2] / l))
            if strip:
                strip += [strip[-1], strip[-1], a]    # keeps each triangle on an even position
            strip += [a, b, c]
        strip[0] |= 0x8000; strip[1] |= 0x8000
        fm += struct.pack("<HH", mat, len(strip)) + struct.pack("<%dH" % len(strip), *strip)
        fm += b"\0" * (-len(fm) % 4)
    # What each face and edge is to the skater.
    tris = surf.get(cs, ())
    ftype = []
    solid = []      # THPS surface bit 0x1 means not solid; glass (0x8) stays solid for now
    wreck_only = set()     # faces THPS left passable that the wreck rule made solid
    for a, b, c in faces:
        q = tuple(sum(vs[w_][k_] for w_ in (a, b, c)) / 3 for k_ in range(3))
        best, sf = 40.0, 0
        near_ = []
        for t_ in tris:
            dd = dist_tri(q, t_[0], t_[1], t_[2])
            if dd < best:
                best, sf = dd, t_[3]
            if dd < 5.0:
                near_.append(t_)
        if len(near_) > 1:
            # Several THPS faces under this one's centre: a decal laid on a ramp is one, and its
            # "not solid" flag once punched holes in a quarterpipe. Take the face that also
            # covers this one's corners.
            sf = min(near_, key=lambda t_: max(dist_tri(vs[w_][:3], t_[0], t_[1], t_[2]) for w_ in (a, b, c)))[3]
        ftype.append(1 if sf & 0x420 else 8 if sf & 0x10 else None)
        if not sf & 1 or sf & 8 or (WRECK.search(nm) and fn[len(ftype) - 1][1] < 0.3):    # y is down: a wreck face facing the floor pushed the skater through it
            solid.append(len(ftype) - 1)
            if sf & 1 and not sf & 8:
                wreck_only.add(len(ftype) - 1)
    if os.environ.get("THPS_FLAGS") and re.search(os.environ["THPS_FLAGS"], nm):
        sfs_ = collections.Counter()
        for a, b, c in faces:
            q = tuple(sum(vs[w_][k_] for w_ in (a, b, c)) / 3 for k_ in range(3))
            d_ = min(((dist_tri(q, t_[0], t_[1], t_[2]), t_[3]) for t_ in tris), default=(None, None))
            sfs_[(hex(d_[1]) if d_[1] is not None else None, d_[0] is not None and d_[0] < 40)] += 1
        print("FLAGS", nm, "faces", len(faces), "solid", len(solid), dict(sfs_), "nocollide", bool(NO_COLLIDE.search(nm)), "box", [round(min(q[a_] for q in wv) * SCALE + (LIFT if a_ == 1 else 0), 1) for a_ in range(3)], [round(max(q[a_] for q in wv) * SCALE + (LIFT if a_ == 1 else 0), 1) for a_ in range(3)])
    if os.environ.get("THPS_GLASSLIST"):
        n_ = sum(1 for a, b, c in faces if any(t_[3] & 8 and dist_tri(tuple(sum(vs[w_][k_] for w_ in (a, b, c)) / 3 for k_ in range(3)), t_[0], t_[1], t_[2]) < 40 for t_ in tris))
        if n_: print("GLASS", nm, n_, "of", len(faces), "at", place.get(cs))
    vert_faces += sum(1 for f_ in ftype if f_ == 1)
    wall_faces += sum(1 for f_ in ftype if f_ == 8)
    px, py, pz = place.get(cs, (0, 0, 0))
    wv = [(v[0] + px, v[1] + py, v[2] + pz) for v in vs]
    near = []
    if wv:
        lo_ = [min(q[a_] for q in wv) - GAP_TOL for a_ in range(3)]
        hi_ = [max(q[a_] for q in wv) + GAP_TOL for a_ in range(3)]
        near = [k_ for k_, (ra, rb) in enumerate(RAILS) if all(min(ra[a_], rb[a_]) <= hi_[a_] and max(ra[a_], rb[a_]) >= lo_[a_] for a_ in range(3))]
    if os.environ.get("THPS_MATFIND") and any(re.search(os.environ["THPS_MATFIND"], m_) for m_ in mats):
        print("MAT", nm, [m_ for m_ in mats if re.search(os.environ["THPS_MATFIND"], m_)], "box", [round(min(q[a_] for q in wv) * SCALE + (LIFT if a_ == 1 else 0), 1) for a_ in range(3)], [round(max(q[a_] for q in wv) * SCALE + (LIFT if a_ == 1 else 0), 1) for a_ in range(3)])
    if os.environ.get("THPS_BOX"):
        b_ = list(map(float, os.environ["THPS_BOX"].split(",")))
        hit_ = [fi_ for fi_, f_ in enumerate(faces) if all(any(b_[a_] <= wv[w_][a_] <= b_[a_ + 3] for w_ in f_) for a_ in range(3))]
        if hit_:
            print("BOX", nm, "faces", len(hit_), "solid", sum(1 for f_ in hit_ if f_ in solid))
            for fi_ in hit_[:12]:
                print("   ", [tuple(round(v_) for v_ in wv[w_]) for w_ in faces[fi_]], "solid", fi_ in solid, "n", tuple(round(v_, 2) for v_ in fn[fi_]))
    if os.environ.get("THPS_NEARRAIL"):
        for k_ in map(int, os.environ["THPS_NEARRAIL"].split(",")):
            ra, rb = RAILS[k_]
            if wv and all(min(ra[a_], rb[a_]) - 300 <= max(q[a_] for q in wv) and max(ra[a_], rb[a_]) + 300 >= min(q[a_] for q in wv) for a_ in range(3)):
                best_ = min((max(seg_dist(wv[f_[e_]], ra, rb), seg_dist(wv[f_[(e_ + 1) % 3]], ra, rb)), fi_, e_) for fi_, f_ in enumerate(faces) for e_ in range(3))
                print("NEAR rail", k_, nm, "faces", len(faces), "solid", len(solid), "types", sorted(set(map(str, ftype))), "best edge dist", round(best_[0], 1), "face", best_[1], "type", ftype[best_[1]], "solid", best_[1] in solid, [tuple(round(v_) for v_ in wv[w_]) for w_ in faces[best_[1]]])
    # The boarding ramp's rails run up beside (and through) the wing's inner edge. With the wing
    # solid, a skater grinding up the right rail was held against it, grinding on the spot.
    # Wreck faces made solid here leave the ramp's footprint clear; the part outside it goes to
    # one separate collision object.
    if wreck_only and WRECK_GAP and not RAMP_PART.search(nm):
        X0, X1, Z0, Z1 = WRECK_GAP
        for fi in sorted(wreck_only):
            P = [wv[w_] for w_ in faces[fi]]
            if max(q[0] for q in P) <= X0 or min(q[0] for q in P) >= X1 or max(q[2] for q in P) <= Z0 or min(q[2] for q in P) >= Z1:
                continue
            solid.remove(fi)
            for planes in (((0, -1, -X0),), ((0, 1, X1),), ((0, 1, X0), (0, -1, -X1), (2, -1, -Z0)), ((0, 1, X0), (0, -1, -X1), (2, 1, Z1))):
                poly = clip_poly(P, planes)
                for k_ in range(1, len(poly) - 1):
                    WRECK_CLIP.append((poly[0], poly[k_], poly[k_ + 1]))
    # The stockroom glass stands down the middle of the middle wall's top, 0.3 m from each edge
    # THPS grinds. Its collision starts 2 m above its base, so a skater grinding either edge clears it.
    if GLASS_GAP and re.match(r"Han_Stockroom_Glass", nm) and solid:
        base_ = max(wv[w_][1] for f_ in faces for w_ in f_)          # y is down: the lowest point
        if base_ < -200:                                              # standing on something, not the floor
            for fi in list(solid):
                P = [wv[w_] for w_ in faces[fi]]
                solid.remove(fi)
                poly = clip_poly(P, ((1, -1, -(base_ - GLASS_GAP)),))   # keep -y >= -(base - gap)
                for k_ in range(1, len(poly) - 1):
                    WRECK_CLIP.append((poly[0], poly[k_], poly[k_ + 1]))
            GLASS_LIFTED.append(nm)
    if solid:
        SOLID_WV.extend(wv[w_] for f_ in solid for w_ in faces[f_])
    # Edges by position: the mesh repeats a vertex wherever its uv or normal differs.
    key = lambda n_: tuple(round(u_, 1) for u_ in wv[n_])
    owners = {}
    for fi, f_ in enumerate(faces):
        for e_ in range(3):
            owners.setdefault(frozenset((key(f_[e_]), key(f_[(e_ + 1) % 3]))), []).append(fi)
    edges = [None] * (3 * len(faces))
    for fi, f_ in enumerate(faces):
        for e_ in range(3):
            a, c = wv[f_[e_]], wv[f_[(e_ + 1) % 3]]
            L_ = dot(z.sub(a, c), z.sub(a, c)) ** .5
            on_rail = False
            for k_ in near:
                ra, rb = RAILS[k_]
                tol_ = GAP_TOL if k_ in GAPS else RAIL_TOL
                if (seg_dist(a, ra, rb) <= tol_ and seg_dist(c, ra, rb) <= tol_) or (os.environ.get("THPS_ALONG", "1") == "1" and along_rail(a, c, ra, rb, RAIL_TOL)):
                    on_rail = True
                    covered[k_] += L_ / 2       # each edge is seen from its two faces, or once
                    if not NO_COLLIDE.search(nm):
                        COVER_SOLID[k_] = COVER_SOLID.get(k_, 0) + L_ / 2
                    RAILWHO.setdefault(k_, collections.Counter())[(nm, fi in solid or fn[fi][1] < 0.3, bool(NO_COLLIDE.search(nm)), ftype[fi])] += 1
            own = owners[frozenset((key(f_[e_]), key(f_[(e_ + 1) % 3])))]
            # A ramp's top: level, on vert, the ramp dropping away beneath it and nothing rising above. Shape alone, because THPS tags the flat walkway behind a lip as vert too.
            lip = False
            if ftype[fi] == 1 and abs(a[1] - c[1]) < 0.3 * L_:
                ends_ = (key(f_[e_]), key(f_[(e_ + 1) % 3]))
                rise_ = [[wv[n_][1] - (a[1] + c[1]) / 2 for n_ in faces[o_] if key(n_) not in ends_] for o_ in own]
                rise_ = [q_ for r_ in rise_ for q_ in r_]
                lip = any(q_ > 10.0 for q_ in rise_) and not any(q_ < -10.0 for q_ in rise_)     # y is down; world units before SCALE
            if (on_rail or lip) and ftype[fi] == 1 and LIPSTRIP:
                # A vert lip goes to one long strip per straight run (below): the game ends a grind
                # at the end of an edge, so a lip built from many edges kept kicking the skater off.
                o_ = [n_ for n_ in f_ if key(n_) not in (key(f_[e_]), key(f_[(e_ + 1) % 3]))]
                tw_ = None
                if o_:
                    m_ = [(pos[f_[e_]][k_] + pos[f_[(e_ + 1) % 3]][k_]) / 2 for k_ in range(3)]
                    q_ = pos[o_[0]]
                    if q_[1] - m_[1] > 0.05:                        # lower: this face is the ramp
                        tw_ = (q_[0] - m_[0], q_[2] - m_[2])
                LIPLOCAL.setdefault(cs, []).append((pos[f_[e_]], pos[f_[(e_ + 1) % 3]], tw_))
                lip_edges += 1
            elif on_rail or lip:
                edges[3 * fi + e_] = LIPFLAG if ftype[fi] == 1 else 0x30100
                rail_edges += on_rail; lip_edges += lip and not on_rail
                if on_rail and fi not in solid and fn[fi][1] < 0.3:     # a grind needs the rail's top and sides, whatever THPS's mesh flag says; undersides push a skater through the floor
                    solid.append(fi)
                    SOFT_RAILS[nm] = SOFT_RAILS.get(nm, 0) + 1
    if os.environ.get("THPS_EDGEX"):
        ex_ = float(os.environ["THPS_EDGEX"])
        for k_, fl_ in enumerate(edges):
            if fl_ is not None:
                f_ = faces[k_ // 3]; a_, c_ = wv[f_[k_ % 3]], wv[f_[(k_ % 3 + 1) % 3]]
                if abs(a_[0] - ex_) < 3 and abs(c_[0] - ex_) < 3:
                    print("EDGEX", nm, hex(fl_), tuple(round(v_) for v_ in a_), tuple(round(v_) for v_ in c_))
    tft = table(ftype, 28, lambda r_: struct.pack("<7I", 0, 0, 0, r_, 0, 0, 0))
    tfe = table(edges, 24, lambda r_: struct.pack("<6I", 0, 0, r_, 0, 0, 0))
    gid, pid = 2 * i + 1, 2 * i + 2
    colour = []
    for v in vs:
        c = v[6]
        r = [min(255, ((c >> s) & 255) * 2) for s in (0, 8, 16)]
        colour.append((r[0] | r[1] << 8 | r[2] << 16 | 0xFF000000,))
    part = [
        (b"TGPH", struct.pack("<IHHIHHI", 1, len(vs), len(faces), len(mats), 0, len(mats), pid)),
        attr(b"TIVC", colour, "<I"),
        attr(b"TIVN", nor, "<3f"),
        attr(b"TIVU", [(v[7], v[8]) for v in vs], "<2f"),
        attr(b"TIFN", fn, "<3f"),
        (b"TGVP", b"".join(struct.pack("<3f", *q) for q in pos)),
        (b"TGFP", bytes(fp)),
        (b"TGFM", bytes(fm)),
    ]
    if tfe:
        part.append((b"TGFE", tfe))
    if tft:
        part.append((b"TGFT", tft))
    lo = [min(q[a] for q in pos) for a in range(3)]
    hi = [max(q[a] for q in pos) for a in range(3)]
    if GLASS.search(nm):
        glass_defs += 1
    gname = ("GlassDef_Stock" + "".join(chr(65 + (glass_defs - 1) // 26 ** k_ % 26) for k_ in (1, 0))) if GLASS.search(nm) else nm
    hsh = z.name_hash(gname if gname != nm else nm + "#%d" % i)
    head = struct.pack("<6fI", *lo, *hi, gid) + gname.encode("latin1")[:31].ljust(32, b"\0") + struct.pack("<I", hsh)
    body = [(b"TGHD", head), (b"TGTD", TSET), (b"TGFR", struct.pack("<I", 0x10000)), (b"TGPT", part),
            (b"TGLO", struct.pack("<ffI", 500.0, 0.0, pid)),
            (b"TMTB", [material(t) for t in mats])]
    soft_faces += len(faces) - len(solid)
    if NO_COLLIDE.search(nm) or not solid or all(mats[q] == "volume_light" for q in runs if q < len(mats)):
        noci += 1
    else:
        t = tree(pos, faces, solid)
        body.append((b"TGCI", struct.pack("<II", pid, len(t)) + t))
    geo.append((b"TGEO", body))
    models[cs] = (gname, hsh, lo, hi, gid)
    used_names.add(nm)
print("models", len(geo), "with no faces", dropped, "no collision", noci, "faces not solid", soft_faces)
print("faces kept solid for a rail", sum(SOFT_RAILS.values()), sorted(SOFT_RAILS.items(), key=lambda t_: -t_[1])[:25])
print("vert faces", vert_faces, "wallride faces", wall_faces, "rail edges", rail_edges, "lip edges", lip_edges)
lens = [dot(z.sub(a_, b_), z.sub(a_, b_)) ** .5 for a_, b_ in RAILS]
ok = sum(1 for c_, l_ in zip(covered, lens) if c_ >= 0.6 * l_)
print("rail segments with a mesh edge along most of them", ok, "of", len(RAILS), "| length", round(sum(l_ for c_, l_ in zip(covered, lens) if c_ >= 0.6 * l_)), "of", round(sum(lens)))
if not GAPS:
    json.dump([k_ for k_ in range(len(RAILS)) if covered[k_] < 0.6 * lens[k_]], open(GAPS_FILE, "w"))
if os.environ.get("THPS_RAILLIST"):
    for k_ in range(len(RAILS)):
        print("RAIL", k_, [round(v_ * SCALE + (LIFT if i_ == 1 else 0), 1) for i_, v_ in enumerate(RAILS[k_][0])], [round(v_ * SCALE + (LIFT if i_ == 1 else 0), 1) for i_, v_ in enumerate(RAILS[k_][1])], "len", round(lens[k_] * SCALE, 1), "cov", round(covered[k_] * SCALE, 1), dict(RAILWHO.get(k_, {})))
    for k_ in range(len(RAILS)):
        if covered[k_] < 0.6 * lens[k_]:
            print("UNCOVERED", k_, [round(v_ * SCALE + (LIFT if i_ == 1 else 0), 1) for i_, v_ in enumerate(RAILS[k_][0])], [round(v_ * SCALE + (LIFT if i_ == 1 else 0), 1) for i_, v_ in enumerate(RAILS[k_][1])], "len", round(lens[k_] * SCALE, 1), "covered", round(covered[k_] * SCALE, 1))
print("uncovered examples", [(tuple(round(v_) for v_ in RAILS[k_][0]), round(lens[k_]), round(covered[k_])) for k_ in range(len(RAILS)) if covered[k_] < 0.6 * lens[k_]][:10])

# ---- The level's separate objects (<stem>_o) ----------------------------------
# Sky, furniture and the ceiling pieces. No collision yet, and no scripts: what
# only appears in Hangar's helicopter sequence stays out.
EXTRA_SKIP = re.compile(r"chopper|rotor|heli_seq|shadow", re.I)
extra_ins = []
xd = read("_o.psx")
xu = lambda o_: struct.unpack_from("<I", xd, o_)[0]
xo = xu(4)
while xu(xo) != 0xFFFFFFFF:
    xo += 8 + xu(xo + 4)
xo += 4
xn = xu(8); xm = xu(12 + 36 * xn)
xnames = struct.unpack_from("<%dI" % xm, xd, xo)
xplace = {}
for k_ in range(xn):
    _, a_, b_, c_, _, _, mi_ = struct.unpack_from("<IiiiIHH", xd, 12 + 36 * k_)
    xplace[xnames[mi_]] = (a_ / 4096.0, b_ / 4096.0, c_ / 4096.0)
x2 = read("_o.DDX")
_, _, xbase, xcnt = struct.unpack_from("<IIII", x2, 0)
for k_ in range(xcnt):
    off, sz = struct.unpack_from("<II", x2, 16 + 264 * k_)
    nm = x2[16 + 264 * k_ + 8:16 + 264 * k_ + 264].split(b"\0")[0].decode("latin-1").lower().rsplit(".", 1)[0]
    if nm not in kinds:
        c_, kinds[nm] = texture(nm, x2[xbase + off:xbase + off + sz])
        txr.append(c_)
m2 = read("_o.DDM")
gc = struct.unpack_from("<I", m2, 8)[0]
for k_ in range(gc):
    go = struct.unpack_from("<I", m2, 12 + 8 * k_)[0]
    cs = struct.unpack_from("<I", m2, go + 4)[0]
    nm = m2[go + 28:go + 92].split(b"\0")[0].decode("latin-1")
    if EXTRA_SKIP.search(nm) or cs not in xplace:
        print("  left out", nm)
        continue
    c0, c1, c2, c3 = struct.unpack_from("<4I", m2, go + 120)
    p_ = go + 136
    mats = []
    for j in range(c0):
        mats.append(m2[p_ + 64:p_ + 128].split(b"\0")[0].decode("latin-1").lower()); p_ += 152
    vs = [struct.unpack_from("<6fI2f", m2, p_ + 36 * q) for q in range(c1)]; p_ += 36 * c1
    ix = struct.unpack_from("<%dH" % c2, m2, p_); p_ += 2 * c2
    grow = 2.0 if "sky" in nm.lower() else 1.0     # the dome follows the camera in THPS: here it surrounds the level
    pos = [(v[0] * SCALE * grow, v[1] * SCALE * grow, v[2] * SCALE * grow) for v in vs]
    nor = [(v[3], v[4], v[5]) for v in vs]
    runs = {}
    for q in range(c3):
        mat, start, n_ = struct.unpack_from("<HHH", m2, p_ + 6 * q)
        for t_ in range(start, start + n_ - 2):
            a, b, c = ix[t_], ix[t_ + 1], ix[t_ + 2]
            if a == b or b == c or a == c:
                continue
            e = z.cross(z.sub(pos[b], pos[a]), z.sub(pos[c], pos[a]))
            if dot(e, e) < 1e-14:
                continue
            if sum(e[w_] * (nor[a][w_] + nor[b][w_] + nor[c][w_]) for w_ in range(3)) < 0:
                b, c = c, b
            runs.setdefault(mat, []).append((a, b, c))
    if not runs:
        continue
    faces, fp, fn, fm = [], bytearray(), [], bytearray()
    # Collision faces name a vertex by its position: the mesh repeats one wherever its uv or normal
    # changes, and the game follows a grind from edge to edge by shared vertex index. Drawing uses
    # the strips (TGFM), which keep their own indices.
    first_, weld = {}, []
    for k_, q_ in enumerate(pos):
        weld.append(first_.setdefault(q_, k_))
    for mat in sorted(runs):
        strip = []
        for a, b, c in runs[mat]:
            faces.append((a, b, c))
            fp += struct.pack("<HHHH", 0x7300 | mat, weld[a], weld[b], weld[c])
            e = z.cross(z.sub(pos[b], pos[a]), z.sub(pos[c], pos[a]))
            l_ = dot(e, e) ** .5
            fn.append((e[0] / l_, e[1] / l_, e[2] / l_))
            if strip:
                strip += [strip[-1], strip[-1], a]
            strip += [a, b, c]
        strip[0] |= 0x8000; strip[1] |= 0x8000
        fm += struct.pack("<HH", mat, len(strip)) + struct.pack("<%dH" % len(strip), *strip)
        fm += b"\0" * (-len(fm) % 4)
    gid, pid = 2 * (g + 2 + k_) + 1, 2 * (g + 2 + k_) + 2
    colour = []
    for v in vs:
        r = [min(255, ((v[6] >> q) & 255) * 2) for q in (0, 8, 16)]
        colour.append((r[0] | r[1] << 8 | r[2] << 16 | 0xFF000000,))
    part = [(b"TGPH", struct.pack("<IHHIHHI", 1, len(vs), len(faces), len(mats), 0, len(mats), pid)),
            attr(b"TIVC", colour, "<I"), attr(b"TIVN", nor, "<3f"),
            attr(b"TIVU", [(v[7], v[8]) for v in vs], "<2f"), attr(b"TIFN", fn, "<3f"),
            (b"TGVP", b"".join(struct.pack("<3f", *q) for q in pos)), (b"TGFP", bytes(fp)), (b"TGFM", bytes(fm))]
    lo = [min(q[a_] for q in pos) for a_ in range(3)]
    hi = [max(q[a_] for q in pos) for a_ in range(3)]
    hsh = z.name_hash(nm + "#o%d" % k_)
    head = struct.pack("<6fI", *lo, *hi, gid) + nm.encode("latin1")[:31].ljust(32, b"\0") + struct.pack("<I", hsh)
    geo.append((b"TGEO", [(b"TGHD", head), (b"TGTD", TSET), (b"TGFR", struct.pack("<I", 0x10000)), (b"TGPT", part),
                          (b"TGLO", struct.pack("<ffI", 2000.0, 0.0, pid)), (b"TMTB", [material(t_) for t_ in mats])]))
    wp = (78.0, LIFT, 36.0) if grow > 1 else (xplace[cs][0] * SCALE, xplace[cs][1] * SCALE + LIFT, xplace[cs][2] * SCALE)
    box = [a_ + b_ for a_, b_ in zip(wp * 2, lo + hi)]
    extra_ins.append((nm, hsh, gid, wp, box))
    print("  object", nm, "at", [round(v_) for v_ in wp], "size", [round(h_ - l_) for l_, h_ in zip(lo, hi)], "mats", sorted(set(mats)) if os.environ.get("THPS_XMATS") else "")

# ---- Spawn points ---------------------------------------------------------
t = read("_t.trg")
n = struct.unpack_from("<I", t, 8)[0]
offs = struct.unpack_from("<%dI" % n, t, 12)
restarts = []
for q in offs:
    if struct.unpack_from("<H", t, q)[0] != 8:
        continue
    p = q + 2
    c = struct.unpack_from("<H", t, p)[0]
    p = (p + 2 + 2 * c + 3) & ~3
    rx, ry, rz = struct.unpack_from("<3i", t, p)
    p += 18
    name = t[p:p + 32].split(b"\0")[0].decode("latin1")
    restarts.append((name, (rx * (-SCALE if MIRROR else SCALE), ry * SCALE + LIFT, rz * SCALE)))
if os.environ.get("THPS_SPAWN"):   # test builds: start somewhere else
    restarts[0] = (restarts[0][0], tuple(map(float, os.environ["THPS_SPAWN"].split(","))))
print("restarts", [(r[0], tuple(round(v, 1) for v in r[1])) for r in restarts][:6], "... total", len(restarts))

# ---- Instances ------------------------------------------------------------
ins = []
gid = 2 * (g + 2 + gc) + 10
wl, wh = [1e9] * 3, [-1e9] * 3
for cs, ox, oy, oz in objs:
    if cs not in models:
        continue
    nm, hsh, lo, hi, mgid = models[cs]
    if nm.startswith("GlassDef_"):            # the game's Glass object: instance Glass_<pane><n>
        glass_n += 1
        nm = "Glass_" + nm[len("GlassDef_"):] + "%02d" % glass_n
        hsh = z.name_hash(nm)
    wp =((-ox if MIRROR else ox) * SCALE, oy * SCALE + LIFT, oz * SCALE)
    box = [a + b for a, b in zip(wp * 2, lo + hi)]
    for a in range(3):
        wl[a] = min(wl[a], box[a]); wh[a] = max(wh[a], box[a + 3])
    ih = struct.pack("<2I4f3f6fIIII", 0x63, 0, 0, 0, 0, -1.0, *wp, *box, hsh, mgid, 0, gid, ) + b"\0" * 0
    ih = ih[:76] + struct.pack("<I", 0) + nm.encode("latin1")[:31].ljust(32, b"\0")
    assert len(ih) == 112, len(ih)
    ins.append((b"TGIN", [(b"TGIH", ih), (b"TGIT", TSET)]))
    gid += 1
for nm, hsh, mgid, wp, box in extra_ins:
    ih = struct.pack("<2I4f3f6fIIII", 0x63, 0, 0, 0, 0, -1.0, *wp, *box, hsh, mgid, 0, gid)
    ih = ih[:76] + struct.pack("<I", 0) + nm.encode("latin1")[:31].ljust(32, b"\0")
    ins.append((b"TGIN", [(b"TGIH", ih), (b"TGIT", TSET)]))
    gid += 1
print("instances", len(ins), "world", [round(v) for v in wl], [round(v) for v in wh])

ground = z.Ground(geo, ins)
placed = []
for name, (rx, ry, rz) in restarts:
    h = None if (os.environ.get("THPS_SPAWN_RAW") and name == restarts[0][0] and not placed) else ground.under(rx, ry, rz)
    placed.append((name, (rx, ry if h is None else h, rz), h is not None))
print("restarts on a floor", sum(r[2] for r in placed), "of", len(placed), "first", placed[0])

# Under everything: a plain invisible floor, so a skater who leaves the level stops
# falling and can use the game's reset. After the spawn points, so none lands on it.
HIDDEN = "thps_none"
kinds[HIDDEN] = "blend"                  # blended at alpha 0: nothing can show
_fmt = 0x29 | 0x0E << 8 | 1 << 16 | 2 << 20 | 2 << 24
_head = struct.pack("<III", 0x30525058, 2048 + 16, 2048) + struct.pack("<5I", 0x00040001, 0, 0, _fmt, 0) + b"\xff" * 4
_head += b"\xad" * (2048 - len(_head))
txr.append((b"TXRC", [(b"TXRH", struct.pack("<IHHIII", z.name_hash(HIDDEN), 4, 4, 0, 0, 0) + HIDDEN.upper().encode().ljust(32, b"\0")),
                      (b"TXPR", b"\0\0\0\0" + _head + b"\0" * 16)]))
_y = wh[1] + 18.0                       # far below the lowest ground, inside the grid
_x0, _x1, _z0, _z1 = wl[0] - 150, wh[0] + 150, wl[2] - 150, wh[2] + 150
fv = [(_x0, _y, _z0), (_x1, _y, _z0), (_x1, _y, _z1), (_x0, _y, _z1)]
ff = [(0, 1, 2), (0, 2, 3)]
for a_, b_, c_ in ff:
    e_ = z.cross(z.sub(fv[b_], fv[a_]), z.sub(fv[c_], fv[a_]))
    assert e_[1] < 0                        # faces up, -y
fgid = 2 * (g + 2 + gc) + 1
fpid = fgid + 1
fstrip = [0x8000, 0x8001, 2, 2, 2, 0, 0, 2, 3]
ffm = struct.pack("<HH", 0, len(fstrip)) + struct.pack("<%dH" % len(fstrip), *fstrip)
ffm += b"\0" * (-len(ffm) % 4)
fpart = [(b"TGPH", struct.pack("<IHHIHHI", 1, 4, 2, 1, 0, 1, fpid)),
         attr(b"TIVC", [(0xFFFFFFFF,)] * 4, "<I"), attr(b"TIVN", [(0.0, -1.0, 0.0)] * 4, "<3f"),
         attr(b"TIVU", [(0.0, 0.0)] * 4, "<2f"), attr(b"TIFN", [(0.0, -1.0, 0.0)] * 2, "<3f"),
         (b"TGVP", b"".join(struct.pack("<3f", *q) for q in fv)),
         (b"TGFP", b"".join(struct.pack("<HHHH", 0x7300, *f_) for f_ in ff)), (b"TGFM", ffm)]
fhash = z.name_hash("thps_floor")
fhead = struct.pack("<6fI", _x0, _y, _z0, _x1, _y, _z1, fgid) + b"thps_floor".ljust(32, b"\0") + struct.pack("<I", fhash)
ftree = tree(fv, ff)
geo.append((b"TGEO", [(b"TGHD", fhead), (b"TGTD", TSET), (b"TGFR", struct.pack("<I", 0x10000)), (b"TGPT", fpart),
                      (b"TGLO", struct.pack("<ffI", 2000.0, 0.0, fpid)), (b"TMTB", [material(HIDDEN)]),
                      (b"TGCI", struct.pack("<II", fpid, len(ftree)) + ftree)]))
ih = struct.pack("<2I4f3f6fIIII", 0x63, 0, 0, 0, 0, -1.0, 0.0, 0.0, 0.0, _x0, _y, _z0, _x1, _y, _z1, fhash, fgid, 0, gid)
ih = ih[:76] + struct.pack("<I", 0) + b"thps_floor".ljust(32, b"\0")
ins.append((b"TGIN", [(b"TGIH", ih), (b"TGIT", TSET)]))
gid += 1
print("floor at y", round(_y, 1), "geometry id", fgid)

# Vert lips as long invisible strips: one edge per straight run, flush with the deck behind it.
def lip_strips():
    import math
    segs = []
    for cs_, ox_, oy_, oz_ in objs:
        for a_, b_, tw_ in LIPLOCAL.get(cs_, ()):
            o_ = ((-ox_ if MIRROR else ox_) * SCALE, oy_ * SCALE + LIFT, oz_ * SCALE)
            A = tuple(a_[k_] + o_[k_] for k_ in range(3)); B = tuple(b_[k_] + o_[k_] for k_ in range(3))
            if math.dist(A, B) > 0.05:
                segs.append((A, B, tw_))
    rk = lambda q: tuple(round(v, 2) for v in q)
    def unit(A, B):
        d = [B[k_] - A[k_] for k_ in range(3)]; l_ = math.sqrt(sum(v * v for v in d))
        return [v / l_ for v in d]
    parent = list(range(len(segs)))
    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]; i = parent[i]
        return i
    at = {}
    for i, (A, B, tw_) in enumerate(segs):
        at.setdefault(rk(A), []).append(i); at.setdefault(rk(B), []).append(i)
    for lst in at.values():
        for i in lst:
            for j in lst:
                if i < j and abs(sum(p * q for p, q in zip(unit(*segs[i][:2]), unit(*segs[j][:2])))) > math.cos(math.radians(3)):
                    parent[find(i)] = find(j)
    groups = {}
    for i in range(len(segs)):
        groups.setdefault(find(i), []).append(i)
    verts, faces, flags = [], [], []
    for g_ in groups.values():
        A0, B0, _ = segs[g_[0]]
        d = unit(A0, B0)
        ts = [sum((q[k_] - A0[k_]) * d[k_] for k_ in range(3)) for i in g_ for q in segs[i][:2]]
        A = tuple(A0[k_] + d[k_] * min(ts) for k_ in range(3)); B = tuple(A0[k_] + d[k_] * max(ts) for k_ in range(3))
        tw = [0.0, 0.0]
        for i in g_:
            if segs[i][2]:
                tw[0] += segs[i][2][0]; tw[1] += segs[i][2][1]
        side = (-d[2], d[0])
        sg = -1.0 if side[0] * tw[0] + side[1] * tw[1] > 0 else 1.0    # away from the ramp, onto the deck
        bx, bz = side[0] * sg * LIPWIDTH, side[1] * sg * LIPWIDTH
        A = (A[0], A[1] - LIPRAISE, A[2]); B = (B[0], B[1] - LIPRAISE, B[2])   # y is down: just proud of the deck
        n_ = max(1, math.ceil(math.dist(A, B) / LIPMAX))
        k = len(verts)
        dx, dz = -bx / LIPWIDTH * 0.08, -bz / LIPWIDTH * 0.08                 # 8 cm out over the ramp
        for t_ in range(n_ + 1):
            P = tuple(A[q] + (B[q] - A[q]) * t_ / n_ for q in range(3))
            # 3t on the lip, 3t+1 on the deck, 3t+2 down the ramp side (y is down)
            verts += [P, (P[0] + bx, P[1], P[2] + bz), (P[0] + dx, P[1] + 0.08, P[2] + dz)]
        def up(f_):
            return z.cross(z.sub(verts[f_[1]], verts[f_[0]]), z.sub(verts[f_[2]], verts[f_[0]]))[1] < 0
        for t_ in range(n_):
            a_, b_ = k + 3 * t_, k + 3 * t_ + 3
            for f_ in ((a_, b_, b_ + 1), (a_, b_ + 1, a_ + 1), (b_, a_, a_ + 2), (b_, a_ + 2, b_ + 2)):
                if not up(f_):
                    f_ = (f_[1], f_[0], f_[2])
                faces.append(f_)
                fl_ = [None, None, None]
                for e_ in range(3):
                    if {f_[e_], f_[(e_ + 1) % 3]} == {a_, b_}:
                        fl_[e_] = LIPFLAG                                     # the lip, on the deck face and the ramp face
                flags += fl_
    return verts, faces, flags, len(groups), len(segs)

if LIPSTRIP and LIPLOCAL:
    lv, lf, lfl, nruns, nsegs = lip_strips()
    lgid = fgid + 4
    lpid = lgid + 1
    lstrip = []
    for a_, b_, c_ in lf:
        if lstrip:
            lstrip += [lstrip[-1], lstrip[-1], a_]
        lstrip += [a_, b_, c_]
    lstrip[0] |= 0x8000; lstrip[1] |= 0x8000
    lfm = struct.pack("<HH", 0, len(lstrip)) + struct.pack("<%dH" % len(lstrip), *lstrip)
    lfm += b"\0" * (-len(lfm) % 4)
    lfn = []
    for a_, b_, c_ in lf:
        e_ = z.cross(z.sub(lv[b_], lv[a_]), z.sub(lv[c_], lv[a_])); l_ = sum(v * v for v in e_) ** .5 or 1.0
        lfn.append((e_[0] / l_, e_[1] / l_, e_[2] / l_))
    lpart = [(b"TGPH", struct.pack("<IHHIHHI", 1, len(lv), len(lf), 1, 0, 1, lpid)),
             attr(b"TIVC", [(0xFFFFFFFF,)] * len(lv), "<I"), attr(b"TIVN", [(0.0, -1.0, 0.0)] * len(lv), "<3f"),
             attr(b"TIVU", [(0.0, 0.0)] * len(lv), "<2f"), attr(b"TIFN", lfn, "<3f"),
             (b"TGVP", b"".join(struct.pack("<3f", *q) for q in lv)),
             (b"TGFP", b"".join(struct.pack("<HHHH", 0x7300, *f_) for f_ in lf)), (b"TGFM", lfm),
             (b"TGFE", table(lfl, 24, lambda r_: struct.pack("<6I", 0, 0, r_, 0, 0, 0))),
             (b"TGFT", table([1] * len(lf), 28, lambda r_: struct.pack("<7I", 0, 0, 0, r_, 0, 0, 0)))]
    llo = [min(q[a_] for q in lv) for a_ in range(3)]
    lhi = [max(q[a_] for q in lv) for a_ in range(3)]
    lhash = z.name_hash("thps_lips")
    lhead = struct.pack("<6fI", *llo, *lhi, lgid) + b"thps_lips".ljust(32, b"\0") + struct.pack("<I", lhash)
    ltree = tree(lv, lf)
    geo.append((b"TGEO", [(b"TGHD", lhead), (b"TGTD", TSET), (b"TGFR", struct.pack("<I", 0x10000)), (b"TGPT", lpart),
                          (b"TGLO", struct.pack("<ffI", 2000.0, 0.0, lpid)), (b"TMTB", [material(next(k_ for k_, v_ in kinds.items() if v_ == "opaque") if os.environ.get("THPS_LIPMAT") == "AUTO" else HIDDEN)]),
                          (b"TGCI", struct.pack("<II", lpid, len(ltree)) + ltree)]))
    ih = struct.pack("<2I4f3f6fIIII", 0x63, 0, 0, 0, 0, -1.0, 0.0, 0.0, 0.0, *llo, *lhi, lhash, lgid, 0, gid)
    ih = ih[:76] + struct.pack("<I", 0) + b"thps_lips".ljust(32, b"\0")
    ins.append((b"TGIN", [(b"TGIH", ih), (b"TGIT", TSET)]))
    gid += 1
    print("lip strips: runs", nruns, "from edges", nsegs, "geometry id", lgid)

# ---- Rails with no mesh edge -------------------------------------------------
# THPS grinds a rail node line; this game grinds a mesh edge. A bar the mesh draws away from its
# rail line (the one between the wind tunnel quarterpipes) gets an unseen solid ridge along the line.
# Only lines held by geometry at both ends: the helicopter's rotor rails float where the left-out
# helicopter was.
RAILBARS = os.environ.get("THPS_RAILBARS", "1") == "1"
def rail_bars():
    import math
    def held(q):
        return any(abs(q[0] - v_[0]) < 100 and abs(q[1] - v_[1]) < 100 and abs(q[2] - v_[2]) < 100 for v_ in SOLID_WV)
    picked = [k_ for k_ in range(len(RAILS)) if covered[k_] < 0.1 * lens[k_] and lens[k_] >= 200]
    ends = collections.Counter(q for k_ in picked for q in RAILS[k_])
    picked = [k_ for k_ in picked if all(ends[q] > 1 or held(q) for q in RAILS[k_])]
    # Rails drawn only by objects with no collision (the sign and light bars high on the walls,
    # named "...Light..."): the object is there to see, so the line needs no holding geometry.
    if os.environ.get("THPS_LIGHTBARS", "1") == "1":
        unheld = [k_ for k_ in range(len(RAILS)) if k_ not in picked and covered[k_] >= 0.6 * lens[k_] and COVER_SOLID.get(k_, 0) < 0.3 * lens[k_]]
        picked += unheld
        ends.update(q for k_ in unheld for q in RAILS[k_])
    if os.environ.get("THPS_TESTBAR"):      # test builds: one more bar, world metres x,y,z,x,y,z
        t_ = list(map(float, os.environ["THPS_TESTBAR"].split(",")))
        raw = lambda x_, y_, z_: ((-x_ if MIRROR else x_) / SCALE, (y_ - LIFT) / SCALE, z_ / SCALE)
        RAILS.append((raw(*t_[:3]), raw(*t_[3:])))
        picked.append(len(RAILS) - 1)
        ends.update(RAILS[-1])
    w = lambda q: ((-q[0] if MIRROR else q[0]) * SCALE, q[1] * SCALE + LIFT, q[2] * SCALE)
    verts, faces, flags, at = [], [], [], {}
    HALF, DROP = 0.05, 0.10
    def joint(q, d):
        if q not in at:
            P = w(q)
            sx, sz = -d[2], d[0]
            at[q] = len(verts)
            verts.extend([P, (P[0] + sx * HALF, P[1] + DROP, P[2] + sz * HALF), (P[0] - sx * HALF, P[1] + DROP, P[2] - sz * HALF)])
        return at[q]
    def out(f_, c_):
        n_ = z.cross(z.sub(verts[f_[1]], verts[f_[0]]), z.sub(verts[f_[2]], verts[f_[0]]))
        m_ = [sum(verts[v_][q] for v_ in f_) / 3 - c_[q] for q in range(3)]
        return f_ if sum(n_[q] * m_[q] for q in range(3)) > 0 else (f_[1], f_[0], f_[2])
    single = {q for q, n_ in ends.items() if n_ == 1}
    for k_ in picked:
        A, B = RAILS[k_]
        a_w, b_w = w(A), w(B)
        L = math.dist((a_w[0], a_w[2]), (b_w[0], b_w[2])) or 1.0
        d = ((b_w[0] - a_w[0]) / L, 0.0, (b_w[2] - a_w[2]) / L)
        i, j = joint(A, d), joint(B, d)
        c_ = [sum(verts[v_][q] for v_ in (i, i + 1, i + 2, j, j + 1, j + 2)) / 6 for q in range(3)]
        tris_ = [(i, j, j + 1), (i, j + 1, i + 1), (j, i, i + 2), (j, i + 2, j + 2), (i + 1, j + 1, j + 2), (i + 1, j + 2, i + 2)]
        tris_ += [(e, e + 1, e + 2) for q, e in ((A, i), (B, j)) if q in single]     # end caps
        for f_ in tris_:
            f_ = out(f_, c_)
            faces.append(f_)
            flags += [0x30100 if {f_[e_], f_[(e_ + 1) % 3]} == {i, j} else None for e_ in range(3)]
    return verts, faces, flags, picked

def hidden_object(name, lv, lf, lfl, lft, lgid):
    lpid = lgid + 1
    lstrip = []
    for a_, b_, c_ in lf:
        if lstrip:
            lstrip += [lstrip[-1], lstrip[-1], a_]
        lstrip += [a_, b_, c_]
    lstrip[0] |= 0x8000; lstrip[1] |= 0x8000
    lfm = struct.pack("<HH", 0, len(lstrip)) + struct.pack("<%dH" % len(lstrip), *lstrip)
    lfm += b"\0" * (-len(lfm) % 4)
    lfn = []
    for a_, b_, c_ in lf:
        e_ = z.cross(z.sub(lv[b_], lv[a_]), z.sub(lv[c_], lv[a_])); l_ = sum(v * v for v in e_) ** .5 or 1.0
        lfn.append((e_[0] / l_, e_[1] / l_, e_[2] / l_))
    lpart = [(b"TGPH", struct.pack("<IHHIHHI", 1, len(lv), len(lf), 1, 0, 1, lpid)),
             attr(b"TIVC", [(0xFFFFFFFF,)] * len(lv), "<I"), attr(b"TIVN", [(0.0, -1.0, 0.0)] * len(lv), "<3f"),
             attr(b"TIVU", [(0.0, 0.0)] * len(lv), "<2f"), attr(b"TIFN", lfn, "<3f"),
             (b"TGVP", b"".join(struct.pack("<3f", *q) for q in lv)),
             (b"TGFP", b"".join(struct.pack("<HHHH", 0x7300, *f_) for f_ in lf)), (b"TGFM", lfm)]
    tfe_ = table(lfl, 24, lambda r_: struct.pack("<6I", 0, 0, r_, 0, 0, 0))
    tft_ = table(lft, 28, lambda r_: struct.pack("<7I", 0, 0, 0, r_, 0, 0, 0))
    if tfe_:
        lpart.append((b"TGFE", tfe_))
    if tft_:
        lpart.append((b"TGFT", tft_))
    llo = [min(q[a_] for q in lv) for a_ in range(3)]
    lhi = [max(q[a_] for q in lv) for a_ in range(3)]
    lhash = z.name_hash(name)
    lhead = struct.pack("<6fI", *llo, *lhi, lgid) + name.encode().ljust(32, b"\0") + struct.pack("<I", lhash)
    ltree = tree(lv, lf)
    geo.append((b"TGEO", [(b"TGHD", lhead), (b"TGTD", TSET), (b"TGFR", struct.pack("<I", 0x10000)), (b"TGPT", lpart),
                          (b"TGLO", struct.pack("<ffI", 2000.0, 0.0, lpid)), (b"TMTB", [material(HIDDEN)]),
                          (b"TGCI", struct.pack("<II", lpid, len(ltree)) + ltree)]))
    ih = struct.pack("<2I4f3f6fIIII", 0x63, 0, 0, 0, 0, -1.0, 0.0, 0.0, 0.0, *llo, *lhi, lhash, lgid, 0, gid)
    ih = ih[:76] + struct.pack("<I", 0) + name.encode().ljust(32, b"\0")
    ins.append((b"TGIN", [(b"TGIH", ih), (b"TGIT", TSET)]))

if WRECK_CLIP:
    wm_ = lambda q: ((-q[0] if MIRROR else q[0]) * SCALE, q[1] * SCALE + LIFT, q[2] * SCALE)
    cv_, cf_ = [], []
    for tri_ in WRECK_CLIP:
        a_ = [wm_(q) for q in tri_]
        e_ = z.cross(z.sub(a_[1], a_[0]), z.sub(a_[2], a_[0]))
        if dot(e_, e_) < 1e-8:
            continue
        cf_.append((len(cv_), len(cv_) + 1, len(cv_) + 2) if not MIRROR else (len(cv_), len(cv_) + 2, len(cv_) + 1))
        cv_.extend(a_)
    hidden_object("thps_wreck", cv_, cf_, [None] * (3 * len(cf_)), [None] * len(cf_), fgid + 2)
    gid += 1
    print("cut collision (wreck outside the ramp, raised glass):", len(cf_), "faces; glass lifted", len(GLASS_LIFTED))
if RAILBARS:
    rv, rf, rfl, rpicked = rail_bars()
    if rf:
        hidden_object("thps_rails", rv, rf, rfl, [None] * len(rf), fgid + 6)
        gid += 1
        print("rail bars for", len(rpicked), "rail segments:", [tuple(round(v_, 1) for v_ in (RAILS[k_][0][0] * SCALE, RAILS[k_][0][1] * SCALE + LIFT, RAILS[k_][0][2] * SCALE)) for k_ in rpicked])

marker, sobj = z.start_template()
# The marker keeps the Movie Lot's ids, which could be one of ours: its own, past ours.
mgid, mpid = 2 * g + 1, 2 * g + 2
mk = []
for tg, b in marker[1]:
    # Its collision is a 1.5 m box, and it stands on the spawn: the skater began on top of it.
    # Movie Lot keeps its marker away from its spawn points.
    if tg == b"TGCI" and os.environ.get("THPS_MARKER_SOLID") != "1":
        continue
    if tg == b"TGHD":
        b = bytearray(b); struct.pack_into("<I", b, 24, mgid); b = bytes(b)
    elif tg == b"TGLO":
        b = bytearray(b); struct.pack_into("<I", b, 8, mpid); b = bytes(b)
    elif tg == b"TGCI":
        b = bytearray(b); struct.pack_into("<I", b, 0, mpid); b = bytes(b)
    elif tg == b"TGPT":
        b = [(t2, (lambda q: (struct.pack_into("<I", q, 16, mpid), bytes(q))[1])(bytearray(b2)) if t2 == b"TGPH" else b2) for t2, b2 in b]
    mk.append((tg, b))
marker = (marker[0], mk)
geo.append(marker)
st = z.place_start(sobj, marker, placed[0][1], (0.0, 0.0, 0.0, -1.0))
st = (st[0], [(tg, (lambda q: (struct.pack_into("<I", q, 64, mgid), bytes(q))[1])(bytearray(b)) if tg == b"TGIH" else b) for tg, b in st[1]])
ins.append(st)

# ---- Files ----------------------------------------------------------------
dat_t, _ = z.read_form(z.AI_TEMPLATE + ".DAT")
env = [b for tg, b in dat_t if tg == b"SDPT" and struct.unpack_from("<I", b, 4)[0] == z.SDPT_ENV]
sp = [b for tg, b in dat_t if tg == b"SDPT" and struct.unpack_from("<I", b, 4)[0] == z.SDPT_SPAWN]
print("templates env", len(env), "spawn", len(sp), sp[0].hex() if sp else "")
dat = [(b"SDPT", e) for e in env[:1]]
for i, (name, pos, _) in enumerate(placed):
    b = bytearray(sp[0])
    struct.pack_into("<I", b, 8, z.name_hash("PLAYERONE" if i == 0 else "RESTART%d" % i))
    struct.pack_into("<3f", b, 0x10, *pos)
    dat.append((b"SDPT", bytes(b)))
dat.append((b"ZLIT", b""))

z.write_form(os.path.join(dst, folder + ".GEO"), geo)
z.write_form(os.path.join(dst, folder + ".INS"), ins)
z.write_form(os.path.join(dst, folder + ".TXR"), txr)
z.write_form(os.path.join(dst, folder + ".DAT"), dat)

CELL = 50.0
lo_g = [(v // CELL) * CELL for v in wl]
hi_g = [(v // CELL + 1) * CELL for v in wh]
cnts = [int((b - a) / CELL) for a, b in zip(lo_g, hi_g)]
tehd = struct.pack("<9f3I", CELL, CELL, CELL, *lo_g, *hi_g, *cnts)
terr = b"TEHD" + struct.pack("<I", len(tehd)) + tehd
for tag, ext in ((b"ZFTX", "TXR"), (b"ZFGE", "GEO"), (b"ZFIS", "INS"), (b"ZFSD", "DAT")):
    nm = ("%s.%s" % (folder, ext)).encode() + b"\0"
    nm += b"\0" * (-len(nm) % 4)
    terr += tag + struct.pack("<I", len(nm)) + nm
zit = b"TERR" + struct.pack("<I", len(terr)) + terr
open(os.path.join(dst, folder + ".ZIT"), "wb").write(b"FSCN" + struct.pack("<I", len(zit)) + zit)
print("grid", cnts, "written to", dst)

# Its own level, as the BMX ports are: an empty challenge script, the tutorial's
# nearly empty motions, and a line in levels.txt for the Free Skate menu. Run in
# another level's slot it ran that level's scripts, whose NPC triggers overwrote memory.
import shutil
scene = folder.upper().replace("_", "")
levels_dir = os.path.dirname(os.path.dirname(os.path.abspath(z.AI_TEMPLATE)))
for bin_name in (scene + ".bin", scene + "T.bin"):
    shutil.copyfile(os.path.join(levels_dir, "ZOO", "ZOO.bin"), os.path.join(dst, bin_name))
shutil.copyfile(os.path.join(levels_dir, "TUT", "motions.zal"), os.path.join(dst, "motions.zal"))
stale = os.path.join(mod, "media", "Scene.txt")
if os.path.exists(stale):
    os.remove(stale)
with open(os.path.join(mod, "levels.txt"), "w", encoding="utf-8") as f:
    f.write("# Levels this mod adds: Free Skate name | scene | folder below assets/levels\n")
    f.write("Mullet Falls | %s | %s\n" % (scene, folder))
print("level", scene, "in", dst)
