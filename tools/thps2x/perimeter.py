import sys,math,collections
exec(open('tools/floor_at.py').read().split("for s in sys.argv")[0])
exec(open('tools/rays.py').read().split("def hit")[1].join(["def hit",""]).split("near=")[0])
col=[t for t in tris if t[2] and t[1] not in('thps_floor',)]
print('faces',len(col))
# Rays from the back-deck spot, and straight out of the hangar along every wall at several heights.
def cast(o,d,lim=12):
    hs=[]
    for w,nm,c,n in col:
        r=hit(o,d,w)
        if r is not None and r<lim:
            l=sum(v*v for v in n)**.5 or 1
            fac=sum(n[i]*d[i] for i in range(3))/l
            hs.append((round(r,2),nm,'front' if fac<0 else 'back'))
    return sorted(set(hs))[:2]
print('back wall, going -z from z=-71')
for x in (-40,-30,-20,-10,-5,-3,-1,1,3,5,10,20,30,40,50,60,68):
    print(x,[ (y,cast((x,y,-71.0),(0.0,0.0,-1.0))) for y in (-66.5,-68,-72)])
print('front wall, +z from z=-1')
for x in (-40,-30,-20,-8,10,20,30,40,50,60,68):
    print(x,[ (y,cast((x,y,0.0),(0.0,0.0,1.0))) for y in (-62,-64,-68)])
print('left wall, -x from x=-40')
for zz in (-65,-50,-40,-30,-20,-10,-3):
    print(zz,[ (y,cast((-40.0,y,zz),(-1.0,0.0,0.0),40)) for y in (-62,-68)])
print('right wall, +x from x=66')
for zz in (-65,-50,-40,-30,-20,-10,0):
    print(zz,[ (y,cast((66.0,y,zz),(1.0,0.0,0.0))) for y in (-62,-68)])
