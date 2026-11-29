"""Dumps texture tables from a .psx, .DDX and .DDM to see how they relate: tex_probe.py <psx> <ddx> <ddm>"""
import collections, struct, sys
d = open(sys.argv[1], "rb").read()
u32 = lambda o: struct.unpack_from("<I", d, o)[0]
o = u32(4)
while u32(o) != 0xFFFFFFFF:
    o += 8 + u32(o + 4)
o += 4
nobj = u32(8); nmod = u32(12 + 36 * nobj)
o += 4 * nmod
n = u32(o); o += 4; names = struct.unpack_from("<%dI" % n, d, o); o += 4 * n
o += 8  # empty palette tables
o += 4  # -1 marker
c = u32(o); o += 4 + 36 * c
c = u32(o); o += 4 + 36 * c
tc = u32(o); o += 4
offs = struct.unpack_from("<%dI" % tc, d, o); o += 4 * tc
print("names", n, "textures", tc, "first offsets", offs[:3], "at", o)
tex = []
for i, t in enumerate(offs):
    fl, cc, pal, ni, w, h = struct.unpack_from("<IIIIHH", d, t)
    p = t + 20
    extra = b""
    if fl & (512 | 1024 | 2048): extra = d[p:p + 8]; p += 8
    if fl & 4096: extra += d[p:p + 4]; p += 4
    mode, ln = struct.unpack_from("<II", d, p)
    tex.append(dict(fl=fl, cc=cc, ni=ni, w=w, h=h, mode=mode, ln=ln, extra=extra.hex()))
for i, t in enumerate(tex[:12]):
    print(i, hex(t["fl"]), t["cc"], "name#", t["ni"], "%08X" % names[t["ni"]], "%dx%d" % (t["w"], t["h"]), "mode", hex(t["mode"]), "len", t["ln"], t["extra"])
print("flags", collections.Counter(hex(t["fl"]) for t in tex).most_common(10))
print("modes", collections.Counter(hex(t["mode"]) for t in tex).most_common())
print("name index == position:", sum(t["ni"] == i for i, t in enumerate(tex)), "of", tc)
x = open(sys.argv[2], "rb").read()
_, _, base, cnt = struct.unpack_from("<IIII", x, 0)
print("\nDDX header", struct.unpack_from("<IIII", x, 0))
dn = []; p = 16
for i in range(cnt):
    off, sz = struct.unpack_from("<II", x, p)
    nm = x[p + 8:p + 264].split(b"\0")[0].decode("latin-1"); p += 264
    b = x[base + off:base + off + 128]
    h, wd = struct.unpack_from("<II", b, 12) if b[:4] == b"DDS " else (0, 0)
    fcc = b[84:88] if b[:4] == b"DDS " else b[:4]
    dn.append((nm, sz, wd, h, fcc, struct.unpack_from("<I", b, 88)[0]))
for i in range(12): print(i, dn[i])
print("fourcc", collections.Counter(e[4] for e in dn).most_common())
print("same size as psx entry in order:", sum((dn[i][2], dn[i][3]) == (tex[i]["w"], tex[i]["h"]) for i in range(min(cnt, tc))))
m = open(sys.argv[3], "rb").read()
one, flen, gcount = struct.unpack_from("<III", m, 0)
print("\nDDM", one, flen, "groups", gcount, "names set", len(names))
rows = []
q = 12
ns = set(names)
hit = 0
for i in range(gcount):
    go, gs = struct.unpack_from("<II", m, q); q += 8
    a, cs = struct.unpack_from("<II", m, go)
    nm = m[go + 28:go + 92].split(b"\0")[0].decode("latin-1")
    c0 = struct.unpack_from("<I", m, go + 92 + 28)[0]
    subs = []
    s = go + 92 + 28 + 16
    for j in range(c0):
        n1 = m[s:s + 64].split(b"\0")[0].decode("latin-1"); n2 = m[s + 64:s + 128].split(b"\0")[0].decode("latin-1")
        idx = struct.unpack_from("<I", m, s + 128)[0]
        subs.append((n1, n2, idx)); s += 128 + 24
    rows.append((nm, cs, subs)); hit += cs in ns
for r in rows[:14]: print("%-24s %08X %s" % (r[0], r[1], r[2][:3]))
print("DDM checksums found in psx names:", hit, "of", gcount)
print("unique material names", len({r[0] for r in rows}))
