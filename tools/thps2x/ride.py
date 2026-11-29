"""Rides the bot through waypoints on my own test process, then holds a button set.
ride.py NAME x,z x,z ... [--at R] [--hold PRESS] [--secs S]
Steers to each waypoint in turn (within R metres), then at the last presses HOLD (e.g. lup+y:3000)
and keeps logging. Turning sense from grindtest.py."""
import math, subprocess, sys, time
sys.path.insert(0, r"F:\recomp\Aggressive Inline\thps2x-test\tools")
from mem import *
PLAY = T + r"\tools\play.py"
args = sys.argv[2:]
opt = {"--at": "1.0", "--hold": "lup+y:3000", "--secs": "14"}
pts = []
i = 0
while i < len(args):
    if args[i] in opt:
        opt[args[i]] = args[i + 1]; i += 2
    else:
        pts.append(tuple(map(float, args[i].split(",")))); i += 1
press = lambda *a: subprocess.run([sys.executable, PLAY, "press", *a], capture_output=True)
h = handle()
pos = lambda: struct.unpack("<3f", read(h, 0x20C530, 12))
t0 = time.time(); rows = []; prev = pos(); last = 0; k = 0; held = None
while time.time() - t0 < float(opt["--secs"]):
    p = pos(); now = time.time() - t0
    rows.append((now,) + p)
    if now - last > .15:
        last = now
        v = (p[0] - prev[0], p[2] - prev[2]); prev = p
        sp = math.hypot(*v)
        if k < len(pts):
            tx, tz = pts[k]
            if math.hypot(tx - p[0], tz - p[2]) < float(opt["--at"]):
                print("waypoint %d at t %.2f pos %s" % (k, now, [round(c, 2) for c in p]))
                k += 1
                if k == len(pts):
                    press(opt["--hold"]); held = now
                continue
            want = math.atan2(tz - p[2], tx - p[0])
            have = math.atan2(v[1], v[0]) if sp > .02 else want
            e = (want - have + math.pi) % (2 * math.pi) - math.pi
            press("lup" + ("+lleft" if e > .08 else "+lright" if e < -.08 else "") + ":160")
    time.sleep(.016)
with open(T + r"\live\%s.csv" % sys.argv[1], "w") as f:
    for r in rows: f.write("%.3f,%.3f,%.3f,%.3f\n" % r)
for r in rows[::12]:
    print("t %.2f  x %.2f y %.2f z %.2f" % r)
subprocess.run([sys.executable, PLAY, "shot", sys.argv[1] + "-end"], capture_output=True)
