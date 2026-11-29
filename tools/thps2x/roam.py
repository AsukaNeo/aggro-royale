"""Background play test: skates at random, restarts after an escape, notes crashes and escapes.
roam.py MINUTES TAG"""
import sys, time, subprocess, random, json; sys.path.insert(0, r"F:\recomp\Aggressive Inline\thps2x-test\tools")
from mem import *
PY = sys.executable; TL = T + r"\tools"
minutes, tag = float(sys.argv[1]), sys.argv[2]
out = open(T + r"\live\%s.txt" % tag, "a", buffering=1)
def say(*a):
    print(*a, file=out)
def inside(p):
    x, y, z_ = p
    if -71 <= x <= 73 and -74 <= z_ <= 7 and -95 <= y <= -56: return True      # the hangar
    if -21 <= x <= 2 and 3 <= z_ <= 50 and -95 <= y <= -56: return True        # tower and pipe
    if 73 <= x <= 116 and -52 <= z_ <= -12 and -95 <= y <= -56: return True    # the heli side and its control room (THPS restart nodes there)
    return False
def alive(pid):
    return subprocess.run(["tasklist", "/FI", "PID eq %d" % pid], capture_output=True, text=True).stdout.count("aggro_royale") > 0
ACT = ["lup:1500", "lup+lleft:600", "lup+lright:600", "lup+a:1200", "lup:900", "a:500", "lup+a:500", "lup+x:800", "lup+lleft+a:700", "lup+lright+a:700", "lup+b:700", "lup+rt:900", "lup+lt:900", "lup+y:1500", "lup+a:400", "lup+y:2500"]
t_end = time.time() + minutes * 60; run = 0; random.seed(tag)
while time.time() < t_end:
    run += 1; name = "%s-%d" % (tag, run)
    r = subprocess.run([PY, TL + r"\goto.py", name], capture_output=True, text=True)
    pid = int(open(T + r"\live\state.txt").read().split()[0])
    y0 = None
    h = handle(); t0 = time.time(); pad = open(T + r"\live\%s.pad" % name, "a"); hist = []; nxt = 0; last_move = t0; anchor = None; seen = set(); ev = None
    start_pos = struct.unpack("<3f", read(h, 0x20C530, 12))
    say("run", run, "start", [round(v, 1) for v in start_pos], "at", time.strftime("%H:%M:%S"))
    if not -90 < start_pos[1] < -75:
        say("  not in the level, menu walk failed"); subprocess.run([PY, TL + r"\play.py", "stop"]); continue
    while time.time() < t_end:
        t = time.time() - t0
        if not alive(pid):
            ev = "CRASH or exit"; break
        b = read(h, 0x20C530, 12)
        p = struct.unpack("<3f", b); hist.append((round(t, 2),) + tuple(round(v, 2) for v in p)); hist = hist[-240:]
        seen.add((int(p[0] // 4), int(p[2] // 4)))
        if anchor is None or (p[0]-anchor[0])**2 + (p[2]-anchor[2])**2 + (p[1]-anchor[1])**2 > 1:
            anchor = p; last_move = time.time()
        if not inside(p):
            ev = "ESCAPE"; break
        if time.time() - last_move > 6:
            say("  stuck at", [round(v, 1) for v in p], "t", round(t)); pad.write("ldown:700\n"); pad.write("lup+a:900\n"); pad.flush(); last_move = time.time()
            subprocess.run([PY, TL + r"\play.py", "shot", "%s-stuck%d" % (name, int(t))], capture_output=True)
        if t > nxt:
            a = random.choice(ACT); pad.write(a + "\n"); pad.flush(); nxt = t + int(a.split(":")[1]) / 1000 + .25
        time.sleep(.033)
    say("  ", ev or "time up", "after", round(time.time() - t0), "s, cells seen", len(seen), "last", hist[-1] if hist else None)
    if ev == "ESCAPE":
        json.dump(hist, open(T + r"\live\%s-escape.json" % name, "w"))
        subprocess.run([PY, TL + r"\play.py", "shot", "%s-escape" % name], capture_output=True)
    if ev and ev.startswith("CRASH"):
        say("  log tail:", "".join(open(T + "\\" + name + ".log", errors="replace").readlines()[-12:])[-1500:])
    subprocess.run([PY, TL + r"\play.py", "stop"], capture_output=True); time.sleep(3)
say("done")
