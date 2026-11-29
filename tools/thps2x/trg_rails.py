"""Reads node types, rails and restarts from a THPS2X .trg: trg_rails.py <trg> <out.json>"""
import collections, json, struct, sys
d = open(sys.argv[1], "rb").read()
magic, ver, n = struct.unpack_from("<III", d, 0)
print("magic %08X version %d nodes %d" % (magic, ver, n))
offs = struct.unpack_from("<%dI" % n, d, 12)
types = collections.Counter(struct.unpack_from("<H", d, o)[0] for o in offs)
print("node types", sorted(types.items()))
rails = {}
gaps = collections.Counter()
for i, o in enumerate(offs):
    t = struct.unpack_from("<H", d, o)[0]
    if t not in (10, 11): continue
    p = o + 2
    c = struct.unpack_from("<H", d, p)[0]; p += 2
    links = list(struct.unpack_from("<%dH" % c, d, p)); p += 2 * c
    p = (p + 3) & ~3
    x, y, z = struct.unpack_from("<iii", d, p); p += 12
    fl = struct.unpack_from("<H", d, p)[0]
    nxt = offs[i + 1] if i + 1 < n else len(d)
    gaps[(t, nxt - p - 2)] += 1
    rails[i] = dict(type=t, pos=[x, -y, -z], links=links, flags=fl)
print("gaps after rail nodes", gaps.most_common(8))
badl = sum(1 for r in rails.values() for l in r["links"] if l not in rails)
print("rail nodes", len(rails), "links to non-rail nodes", badl)
print("link counts", collections.Counter(len(r["links"]) for r in rails.values()).most_common())
print("flags", collections.Counter(hex(r["flags"]) for r in rails.values()).most_common(10))
segs = [(r["pos"], rails[l]["pos"]) for r in rails.values() for l in r["links"] if l in rails]
L = sum(sum((a - b) ** 2 for a, b in zip(*s)) ** .5 for s in segs)
print("segments", len(segs), "total length", round(L))
json.dump(segs, open(sys.argv[2], "w"))
for i in list(rails)[:6]: print(i, rails[i])
