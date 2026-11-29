"""For each grind edge: does the face on its other side exist, and is that twin flagged too?
Also: does the next edge along continue by shared vertex index."""
import collections, struct, sys
src=open(r'F:\recomp\Aggressive Inline\thps2x-test\tools\chains.py').read().split('report(L + r"'+chr(92)+'HANGER')[0]
ns={}; exec(src,ns)
def tab(d,tag):
    x=d.get(tag)
    if not x: return None
    head,ent=struct.unpack_from("<II",x,0); w,c=(head>>4)&1023,head>>14
    s=8+((2*ent+15)&~15)
    return struct.unpack_from("<%dH"%ent,x,8),[struct.unpack_from("<%dI"%(w//4),x,s+w*i) for i in range(c)]
def run(path,label):
    objs,place=ns["load"](path)
    c=collections.Counter()
    for nm,gid,d in objs:
        t=tab(d,b"TGFE")
        if not t: continue
        idx,recs=t
        V=[struct.unpack_from("<3f",d[b"TGVP"],12*i) for i in range(len(d[b"TGVP"])//12)]
        F=[struct.unpack_from("<4H",d[b"TGFP"],8*i)[1:] for i in range(len(d[b"TGFP"])//8)]
        key=lambda v: tuple(round(q,2) for q in V[v])
        if any(max(f)>=len(V) for f in F): c["part skipped"]+=1; continue
        edges={}
        for fi,f in enumerate(F):
            for e in range(3):
                edges.setdefault(frozenset((key(f[e]),key(f[(e+1)%3]))),[]).append((fi,e,(f[e],f[(e+1)%3])))
        for fi,f in enumerate(F):
            for e in range(3):
                u=idx[3*fi+e] if 3*fi+e<len(idx) else 0xFFFF
                if u==0xFFFF: continue
                fl=recs[u][2]
                if not fl & 0x100: continue
                tw=[x for x in edges[frozenset((key(f[e]),key(f[(e+1)%3])))] if x[0]!=fi]
                if not tw: c["no twin face"]+=1
                else:
                    tf=[idx[3*x[0]+x[1]]!=0xFFFF and recs[idx[3*x[0]+x[1]]][2]&0x100 for x in tw]
                    c["twin flagged" if any(tf) else "twin NOT flagged"]+=1
                    same=[x for x in tw if set(x[2])=={f[e],f[(e+1)%3]}]
                    c["twin shares both indexes" if same else "twin by position only"]+=1
    print(label,dict(c))
L=ns["L"]
run(L+r"\HANGER\Hanger","game HANGER")
run(L+r"\MOVIE\Movie","game MOVIE ")
run(ns["OURS"].replace("mod"+chr(92),"mod-grind"+chr(92)),"ours       ")
