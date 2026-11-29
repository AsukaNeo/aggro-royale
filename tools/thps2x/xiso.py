"""Read-only XDVDFS reader: xiso.py <iso> list | xiso.py <iso> get <regex> <outdir>"""
import os, re, struct, sys
SECTOR = 2048
def walk(f, base, sector, size, prefix=""):
    f.seek(base + sector * SECTOR)
    data = f.read(size)
    seen, stack = set(), [0]
    while stack:
        o = stack.pop()
        if o in seen or o + 14 > len(data):
            continue
        seen.add(o)
        left, right, sec, sz, attr, nl = struct.unpack_from("<HHIIBB", data, o)
        if left == 0xFFFF and right == 0xFFFF:
            continue
        name = data[o + 14:o + 14 + nl].decode("latin-1")
        path = prefix + name
        if attr & 0x10:
            if sz:
                yield from walk(f, base, sec, sz, path + "/")
        else:
            yield path, base + sec * SECTOR, sz
        if left and left != 0xFFFF: stack.append(left * 4)
        if right and right != 0xFFFF: stack.append(right * 4)
def files(f):
    for base in (0, 0x18300000, 0xFD90000, 0x30600000):
        f.seek(base + 0x10000)
        h = f.read(0x20)
        if h[:20] == b"MICROSOFT*XBOX*MEDIA":
            sec, sz = struct.unpack_from("<II", h, 20)
            return sorted(walk(f, base, sec, sz))
    sys.exit("no XDVDFS header")
with open(sys.argv[1], "rb") as f:
    fl = files(f)
    if sys.argv[2] == "list":
        for p, o, s in fl:
            print(s, p)
    else:
        rx = re.compile(sys.argv[3], re.I)
        for p, o, s in fl:
            if rx.search(p):
                out = os.path.join(sys.argv[4], *p.split("/"))
                os.makedirs(os.path.dirname(out), exist_ok=True)
                f.seek(o)
                open(out, "wb").write(f.read(s))
                print("got", s, p)
