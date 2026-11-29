"""Compares a .psx level's texture lists with its .DDX: tex_check.py <psx> <ddx>"""
import struct, sys
d = open(sys.argv[1], "rb").read()
u32 = lambda o: struct.unpack_from("<I", d, o)[0]
tag = u32(4); o = tag
while u32(o) != 0xFFFFFFFF:
    o += 8 + u32(o + 4)
o += 4
nobj = u32(8); nmod = u32(12 + 36 * nobj)
o += 4 * nmod
n = u32(o); o += 4; print("texture names", n); names = struct.unpack_from("<%dI" % n, d, o); o += 4 * n
for size in (32, 512):
    c = u32(o); o += 4; print("palettes", c); o += c * (4 + size)
tc = u32(o); o += 4; print("texture count field", hex(tc))
refs = []
if tc == 0xFFFFFFFF:
    c = u32(o); o += 4; print("texture references", c)
    for i in range(c):
        refs.append(d[o:o + 32].split(b"\0")[0].decode("latin-1")); o += 36
    c = u32(o); o += 4; print("cubemap references", c); o += 36 * c
    tc = u32(o); o += 4; print("embedded textures", tc)
print("first refs", refs[:8])
x = open(sys.argv[2], "rb").read()
_, _, base, cnt = struct.unpack_from("<IIII", x, 0)
dn = []
p = 16
for i in range(cnt):
    dn.append(x[p + 8:p + 264].split(b"\0")[0].decode("latin-1")); p += 264
print("DDX files", cnt, "first", dn[:8])
strip = lambda s: s.lower().rsplit(".", 1)[0]
a, b = {strip(s) for s in refs}, {strip(s) for s in dn}
print("refs found in DDX", len(a & b), "of", len(a), "| same order", [strip(s) for s in refs[:cnt]] == [strip(s) for s in dn[:len(refs)]])
print("len(names) vs refs vs ddx", n, len(refs), cnt)
