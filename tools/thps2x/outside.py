import sys,collections,pickle,struct
sys.path.insert(0,'tools')
import sys as _s
_s.argv=['x']
exec(open('tools/floor_at.py').read().split("for s in sys.argv")[0])
cnt=collections.Counter(); box={}
for w,nm,col,n in tris:
    k=nm.rstrip('0123456789')
    cnt[(k,col)]+=1
    for q in w:
        b=box.setdefault(k,[q[0],q[1],q[2],q[0],q[1],q[2]])
        for i in range(3):
            b[i]=min(b[i],q[i]); b[i+3]=max(b[i+3],q[i])
for (k,col),c in sorted(cnt.items(), key=lambda t:-t[1])[:70]:
    print(k[:26].ljust(27),'col' if col else '---',str(c).rjust(5),[round(v) for v in box[k]])
# hole check on the path of the fall
print('around the fall')
for x,zz in ((2.3,7.8),(-3,9),(-8,10),(-13.4,10.4)):
    print((x,zz),[r for r in at(x,zz) if r[2]=='col' and r[3]=='up'])
