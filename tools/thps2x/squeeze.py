import collections
exec(open('tools/floor_at.py').read().split("for s in sys.argv")[0])
CELL=4.0; grid={}
floors=[t for t in tris if t[2] and t[3][1]<0 and t[1]!='thps_floor']
for t in floors:
    w=t[0]; xs=[p[0] for p in w]; zs=[p[2] for p in w]
    for gx in range(int(min(xs)//CELL),int(max(xs)//CELL)+1):
        for gz in range(int(min(zs)//CELL),int(max(zs)//CELL)+1):
            grid.setdefault((gx,gz),[]).append(t)
def below(x,y,zz):
    best=None
    for w,nm,c,n in grid.get((int(x//CELL),int(zz//CELL)),()):
        a,b,cc=w
        dd=(b[0]-a[0])*(cc[2]-a[2])-(cc[0]-a[0])*(b[2]-a[2])
        if abs(dd)<1e-9: continue
        u=((x-a[0])*(cc[2]-a[2])-(cc[0]-a[0])*(zz-a[2]))/dd
        v=((b[0]-a[0])*(zz-a[2])-(x-a[0])*(b[2]-a[2]))/dd
        if u>=0 and v>=0 and u+v<=1:
            h=a[1]+u*(b[1]-a[1])+v*(cc[1]-a[1])
            if h>y and (best is None or h<best[0]): best=(h,nm)
    return best
st=collections.Counter(); bb={}
for w,nm,c,n in tris:
    if not c or n[1]<=0: continue
    l=sum(v*v for v in n)**.5 or 1
    if n[1]/l<.3: continue
    m=[sum(q[i] for q in w)/3 for i in range(3)]
    b=below(m[0],m[1]+.01,m[2])
    if b and 0.05<b[0]-m[1]<1.8:
        k=nm.rstrip('0123456789'); st[(k,b[1].rstrip('0123456789'))]+=1
        bb.setdefault(k,[]).append((round(m[0]),round(m[2])))
for k,v in st.most_common(30): print(k,v,bb[k[0]][:2])
