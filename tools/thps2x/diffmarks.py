"""Grind marks that differ between the old build (mod) and the test build (mod-grind)."""
import sys, collections
src=open(r'F:\recomp\Aggressive Inline\thps2x-test\tools\chains.py').read().split('report(L + r"\HANGER')[0]
ns={}; exec(src,ns)
def marks(folder):
    objs,place=ns["load"](ns["OURS"].replace("mod"+chr(92),folder+chr(92)))
    out=collections.Counter(); per={}
    for nm,gid,d in objs:
        p=(place.get(gid) or [(0,0,0)])[0]
        for a,b,V,r in ns["edges_of"](d):
            A=tuple(round(V[a][k]+p[k],2) for k in range(3)); B=tuple(round(V[b][k]+p[k],2) for k in range(3))
            out[(nm,A,B,r[2])]+=1
    return out
o=marks("mod"); n=marks("mod-grind")
add=[k for k in n if k not in o]; gone=[k for k in o if k not in n]
print("old",sum(o.values()),"new",sum(n.values()),"added",len(add),"gone",len(gone))
print("gone:",gone[:30])
c=collections.Counter(k[0].rstrip("0123456789") for k in add)
print("added by object:",c.most_common(30))
for k in sorted(add+gone):
    if "Quarterpipe18" in k[0] or "Quarterpipe5" in k[0]: print(("ADD " if k in n else "GONE"),k)
for k in sorted(o):
    if k[0] in("Han_Wall_Quarterpipe18","Han_Wall_Quarterpipe5"): print("old",k)
for k in sorted(n):
    if k[0] in("Han_Wall_Quarterpipe18","Han_Wall_Quarterpipe5"): print("new",k)
