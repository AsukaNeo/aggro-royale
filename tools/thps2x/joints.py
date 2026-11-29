"""Everything that touches each joint on the back lip: flagged edges and exact coordinates."""
import sys
src=open(r'F:\recomp\Aggressive Inline\thps2x-test\tools\long_lips.py').read().split('# Chain by position')[0]
src=src.replace('objs, place = ns["load"](ns["OURS"])','objs, place = ns["load"](ns["OURS"].replace("mod"+chr(92),"mod-grind"+chr(92)))')
src=src.replace('A = tuple(round(V[a][k] + p[k], 2) for k in range(3))','A = tuple(V[a][k] + p[k] for k in range(3))').replace('B = tuple(round(V[b][k] + p[k], 2) for k in range(3))','B = tuple(V[b][k] + p[k] for k in range(3))')
exec(src)
for jx in (49.99,39.99,25.37,14.99,4.99,-5,-15,-25,-35):
    print("JOINT",jx)
    for nm,n,A,B,fl in E:
        for P,Q in ((A,B),(B,A)):
            if abs(P[0]-jx)<.6 and abs(P[1]+66)<.6 and abs(P[2]+70)<.6:
                print("  %-26s %s (%.3f %.3f %.3f) -> (%.3f %.3f %.3f)"%(nm,hex(fl),*P,*Q))
