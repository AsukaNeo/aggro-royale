import sys,math,collections
exec(open('tools/floor_at.py').read().split("for s in sys.argv")[0])
def hit(o,d,t):
    a,b,c=t
    e1=z.sub(b,a);e2=z.sub(c,a);p=z.cross(d,e2);det=sum(p[i]*e1[i] for i in range(3))
    if abs(det)<1e-9:return None
    s=z.sub(o,a);u=sum(s[i]*p[i] for i in range(3))/det
    if u<0 or u>1:return None
    q=z.cross(s,e1);v=sum(d[i]*q[i] for i in range(3))/det
    if v<0 or u+v>1:return None
    r=sum(e2[i]*q[i] for i in range(3))/det
    return r if r>0.01 else None
near=[t for t in tris if t[1]!='Obj_Han_Sky' and t[1]!='thps_floor' and min(q[0] for q in t[0])<15 and max(q[0] for q in t[0])>-35 and min(q[2] for q in t[0])<65 and max(q[2] for q in t[0])>15 and min(q[1] for q in t[0])<-78 and max(q[1] for q in t[0])>-95]
print(len(near))
for yy in (-83.0,-85.0,-87.5,-90.0):
    print('height y',yy)
    for k in range(0,360,20):
        d=(math.cos(math.radians(k)),0.0,math.sin(math.radians(k)))
        o=(-10.0,yy,40.0)
        hs=[]
        for w,nm,col,n in near:
            r=hit(o,d,w)
            if r is not None and r<25: hs.append((round(r,1),nm,'C' if col else '-'))
        hs=sorted(set(hs))[:3]
        print('  %3d'%k,hs)
