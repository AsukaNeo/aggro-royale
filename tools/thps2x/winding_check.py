"""Does the DDM's strip order agree with its normals? winding_check.py <ddm>"""
import struct, sys, collections
m=open(sys.argv[1],'rb').read(); g=struct.unpack_from('<I',m,8)[0]
agree=dis=zero=0; rows=[]
cr=lambda a,b:(a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
for i in range(g):
    go=struct.unpack_from('<I',m,12+8*i)[0]; nm=m[go+28:go+92].split(b'\0')[0].decode('latin1')
    c0,c1,c2,c3=struct.unpack_from('<4I',m,go+120); p=go+136+152*c0
    vs=[struct.unpack_from('<6f',m,p+36*k) for k in range(c1)]; p+=36*c1
    ix=struct.unpack_from('<%dH'%c2,m,p); p+=2*c2
    a_=d_=z_=0
    for k in range(c3):
        _,st,n=struct.unpack_from('<HHH',m,p+6*k)
        for t in range(st,st+n-2):
            a,b,c=ix[t],ix[t+1],ix[t+2]
            if a==b or b==c or a==c: continue
            if (t-st)%2: a,b=b,a
            A,B,C=vs[a],vs[b],vs[c]
            e=cr([B[q]-A[q] for q in range(3)],[C[q]-A[q] for q in range(3)])
            nn=[A[3+q]+B[3+q]+C[3+q] for q in range(3)]
            s=sum(x*y for x,y in zip(e,nn))
            l=sum(x*x for x in nn)
            if l<1e-3 or abs(s)<1e-6: z_+=1
            elif s>0: a_+=1
            else: d_+=1
    agree+=a_;dis+=d_;zero+=z_
    rows.append((nm,a_,d_,z_))
print("strip order vs normals: positive",agree,"negative",dis,"no normal",zero)
print("mostly positive",[r[0] for r in rows if r[1]>r[2]][:12])
print("counts obj mostly pos",sum(r[1]>r[2] for r in rows),"mostly neg",sum(r[2]>r[1] for r in rows),"mixed >10%",sum(min(r[1],r[2])>0.1*(r[1]+r[2]) for r in rows))
print("mixed",[r for r in rows if min(r[1],r[2])>0.1*(r[1]+r[2])][:12])
