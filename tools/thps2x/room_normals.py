import collections
exec(open('tools/floor_at.py').read().split("for s in sys.argv")[0])
c=(-10.0,-84.0,40.0); st=collections.Counter()
for w,nm,col,n in tris:
    if not col or not (nm.startswith('tower') or nm.startswith('cntrl')): continue
    m=[sum(q[i] for q in w)/3 for i in range(3)]
    l=sum(v*v for v in n)**.5 or 1
    if abs(n[1])/l>.7: continue
    d=sum(n[i]*(c[i]-m[i]) for i in range(3))
    st[(nm.rstrip('0123456789b'),'in' if d>0 else 'OUT')]+=1
for k,v in sorted(st.items()): print(k,v)
