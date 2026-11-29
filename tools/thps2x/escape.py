"""Skates the control room hard, position at 60 Hz, until the skater leaves its floor."""
import sys, time, subprocess, random; sys.path.insert(0, r"F:\recomp\Aggressive Inline\thps2x-test\tools")
from mem import *
h = handle(); t0 = time.time(); rows = []; nxt = 0; random.seed(int(sys.argv[2]) if len(sys.argv) > 2 else 1)
pad = open(T + r"\live\%s.pad" % open(T + r"\live\state.txt").read().split()[1], "a")
limit = float(sys.argv[1])
while time.time() - t0 < limit:
    t = time.time() - t0
    p = struct.unpack("<3f", read(h, 0x20C530, 12)); rows.append((t,) + p)
    if t > nxt:
        a = random.choice(["lup:1500", "lup+lleft:700", "lup+lright:700", "lup+a:1200", "lup:900", "a:500"])
        pad.write(a + "\n"); pad.flush(); nxt = t + int(a.split(":")[1]) / 1000 + .25
        rows.append((t, a))
    if p[1] > -75 or abs(p[0]+10) > 11 or abs(p[2]-40) > 11:
        break
    time.sleep(.016)
pos = [r for r in rows if len(r) == 4]
print("ran %.1fs" % (time.time() - t0), "last", pos[-1])
for r in rows[-90::6]:
    print(r)
end = time.time() + 2.5
while time.time() < end:
    p = struct.unpack("<3f", read(h, 0x20C530, 12)); time.sleep(.25); print("after", [round(v, 2) for v in p])
subprocess.run([sys.executable, T + r"\tools\play.py", "shot", "escape"])
