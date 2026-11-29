"""Long straight runs of grind edges, world coordinates, and how many objects each crosses."""
import collections, math, struct, sys
sys.path.insert(0, r"F:\recomp\Aggressive Inline\thps2x-test\tools")
sys.argv = ["x"]
import importlib.util
spec = importlib.util.spec_from_file_location("chains_lib", r"F:\recomp\Aggressive Inline\thps2x-test\tools\chains.py")
src = open(spec.origin).read().split('report(L + r"\\HANGER')[0]
ns = {}
exec(src, ns)
objs, place = ns["load"](ns["OURS"])
inst = collections.Counter()
E = []
for n, (nm, gid, d) in enumerate(objs):
    ps = place.get(gid) or []
    inst[nm] = len(ps)
    seen = set()
    for a, b, V, r in ns["edges_of"](d):
        for p in ps:
            A = tuple(round(V[a][k] + p[k], 2) for k in range(3))
            B = tuple(round(V[b][k] + p[k], 2) for k in range(3))
            key = frozenset((A, B))
            if key in seen:
                continue
            seen.add(key)
            E.append((nm, n, A, B, r[2]))
# Chain by position, straight on within 30 degrees.
at = collections.defaultdict(list)
for i, e in enumerate(E):
    at[tuple(round(q, 1) for q in e[2])].append(i)
    at[tuple(round(q, 1) for q in e[3])].append(i)
parent = list(range(len(E)))


def find(i):
    while parent[i] != i:
        parent[i] = parent[parent[i]]
        i = parent[i]
    return i


def direction(e):
    d = [e[3][k] - e[2][k] for k in range(3)]
    l_ = math.sqrt(sum(q * q for q in d)) or 1
    return [q / l_ for q in d], l_


for lst in at.values():
    for i in lst:
        for j in lst:
            if i < j:
                di, _ = direction(E[i])
                dj, _ = direction(E[j])
                if abs(sum(p * q for p, q in zip(di, dj))) > math.cos(math.radians(30)):
                    parent[find(i)] = find(j)
groups = collections.defaultdict(list)
for i in range(len(E)):
    groups[find(i)].append(i)
rows = []
for g in groups.values():
    pts = [p for i in g for p in (E[i][2], E[i][3])]
    span = max(math.dist(p, q) for p in pts[:60] for q in pts[:60])
    lo = [min(p[k] for p in pts) for k in range(3)]
    hi = [max(p[k] for p in pts) for k in range(3)]
    names = collections.Counter(E[i][0] for i in g)
    rows.append((span, len(g), len(names), lo, hi, names.most_common(8), collections.Counter(hex(E[i][4]) for i in g).most_common(2)))
rows.sort(key=lambda r: -r[0])
print("edges", len(E), "chains", len(rows))
for r in rows[:22]:
    print("span %.0f m edges %d objects %d x %.0f..%.0f y %.1f..%.1f z %.0f..%.0f %s %s" % (r[0], r[1], r[2], r[3][0], r[4][0], r[3][1], r[4][1], r[3][2], r[4][2], r[6], r[5]))
print("instanced more than once among edge objects:", [(k, v) for k, v in inst.items() if v > 1][:20])
