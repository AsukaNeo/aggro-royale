"""Where TGFT/TGFE records start, the real types, and what each grind flag marks."""
import collections, struct, sys
sys.path.insert(0, r"F:\recomp\Aggressive Inline\aggro-royale\tools")
import zaxis_port as z
L = r"F:\recomp\Aggressive Inline\aggro-royale\game\media\assets\levels"
rule = collections.Counter(); ty = collections.Counter(); tynames = collections.defaultdict(collections.Counter); fl = collections.Counter(); flnames = collections.defaultdict(collections.Counter); flny = collections.defaultdict(collections.Counter); extra = collections.Counter()
for lv in (r"\MOVIE\Movie", r"\HANGER\hanger", r"\CIVIC\civic"):
    try: g, _ = z.read_form(L + lv + ".GEO")
    except Exception as e: print(lv, e); continue
    for t, b in g:
        if t != b"TGEO": continue
        nm = [v for k, v in b if k == b"TGHD"][0][28:60].split(b"\0")[0].decode("latin1")
        for k, p in b:
            if k != b"TGPT": continue
            d = dict(p)
            V = [struct.unpack_from("<3f", d[b"TGVP"], 12 * i) for i in range(len(d[b"TGVP"]) // 12)]
            F = [struct.unpack_from("<4H", d[b"TGFP"], 8 * i)[1:] for i in range(len(d[b"TGFP"]) // 8)]
            for tag in (b"TGFT", b"TGFE"):
                if tag not in d: continue
                x = d[tag]; head, ent = struct.unpack_from("<II", x, 0)
                w, c = (head >> 4) & 1023, head >> 14
                s = len(x) - w * c
                rule[(s == 8 + ((2 * ent + 15) & ~15), s == ((8 + 2 * ent + 15) & ~15), s - 8 - 2 * ent)] += 1
                idx = struct.unpack_from("<%dH" % ent, x, 8)
                r = [struct.unpack_from("<%dI" % (w // 4), x, s + w * i) for i in range(c)]
                for i, u in enumerate(idx):
                    if u == 0xFFFF: continue
                    if tag == b"TGFT":
                        ty[r[u][3]] += 1; tynames[r[u][3]][nm.rstrip("0123456789")[:18]] += 1
                        extra[tuple(hex(q) for q in r[u][4:])] += 1
                    else:
                        f = r[u][2]; fl[hex(f)] += 1; flnames[hex(f)][nm.rstrip("0123456789")[:18]] += 1
                        a, c_ = F[i // 3][i % 3], F[i // 3][(i % 3 + 1) % 3]
print("start rules (bmx-rule, aligned-rule, gap)", rule.most_common(10))
for k, v in ty.most_common(10): print("type", k, v, tynames[k].most_common(5))
print("extras", extra.most_common(6))
for k, v in fl.most_common(14): print("edge", k, v, flnames[k].most_common(5))
