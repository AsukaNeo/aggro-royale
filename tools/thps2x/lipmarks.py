"""lipmarks.py MODDIR axis-filter: flagged edges on the back lip of a build"""
import sys; MODN = sys.argv[1]
src=open(r'F:\recomp\Aggressive Inline\thps2x-test\tools\long_lips.py').read().split('# Chain by position')[0]
src=src.replace('objs, place = ns["load"](ns["OURS"])','objs, place = ns["load"](ns["OURS"].replace("mod"+chr(92),MODN+chr(92)))')
exec(src)
for e in sorted(E,key=lambda e:e[2][0]):
    if abs(e[2][2]+70)<.1 and abs(e[3][2]+70)<.1 and abs(e[2][1]+66)<.1:
        print(e[0],e[2],e[3],hex(e[4]))
