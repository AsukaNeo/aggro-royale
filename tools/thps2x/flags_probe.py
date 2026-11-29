import struct, collections, re
d=open('disc/skhan.psx','rb').read(); m2=open('disc/skhan.DDM','rb').read()
u32=lambda o:struct.unpack_from('<I',d,o)[0]
o=u32(4)
while u32(o)!=0xFFFFFFFF: o+=8+u32(o+4)
o+=4
nobj=u32(8); nmod=u32(12+36*nobj)
mn=struct.unpack_from('<%dI'%nmod,d,o)
names={}
gc=struct.unpack_from('<I',m2,8)[0]
for k in range(gc):
    go=struct.unpack_from('<I',m2,12+8*k)[0]
    names[struct.unpack_from('<I',m2,go+4)[0]]=m2[go+28:go+92].split(b'\0')[0].decode('latin-1')
offs=struct.unpack_from('<%dI'%nmod,d,16+36*nobj)
rows={}
for i in range(nobj):
    fl,x,y,z,_,_,mi=struct.unpack_from('<IiiiIHH',d,12+36*i)
    rows.setdefault(mi,[]).append(fl)
out=[]
for mi,(off,cs) in enumerate(zip(offs,mn)):
    mfl,vc,nc,fc=struct.unpack_from('<HHHH',d,off)
    p=off+28+8*vc+8*nc; bc=collections.Counter(); sc=collections.Counter()
    for _ in range(fc):
        bf,ln=struct.unpack_from('<HH',d,p); sf=struct.unpack_from('<H',d,p+14)[0]
        bc[hex(bf)]+=1; sc[hex(sf)]+=1; p+=ln
    out.append((names.get(cs,'?%08x'%cs),hex(mfl),fc,sorted({hex(f) for f in rows.get(mi,[])}),bc.most_common(4),sc.most_common(4)))
pat=re.compile(r'^(fuselage0?[15]?$|fuselage12|dt_plane_coll0|dt_planeramp|dt_planeshad|dt_rampy$|tower_glass0|tower_walls|tower09b$|Delta_Shadow|SkHan_Floor0|SkHan_Wall1|Han_Sign_Light0|goodtree0|Pipe|Han_Rollin|cntrl_v_mull0|Han_Wind_Tunnel_Entry|Han_Stockroom|guardpost|Fueltruck|DeltaSign$|AASign|Object0?1?$|Han_Heli_Seq_Ramp0|Han_Wall_Quarterpipe15)')
for r in sorted(out):
    if pat.search(r[0]): print(r)
print('--- summary mfl',collections.Counter(r[1] for r in out))
print('--- obj flags',collections.Counter(tuple(r[3]) for r in out).most_common(10))
