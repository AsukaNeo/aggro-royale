"""Skates onto a lip and logs how far along the grind holds, on my own test process.
grindtest.py NAME ax,ay,az bx,by,bz side  : lip from a to b; start 'side' metres off it (world x/z offset sign picks the walkway)"""
import math, os, subprocess, sys, time
sys.path.insert(0, r"F:\recomp\Aggressive Inline\thps2x-test\tools")
from mem import *
k.WriteProcessMemory.argtypes = [W.HANDLE, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_size_t, ctypes.POINTER(ctypes.c_size_t)]
POS = [0x20C530, 0x10321A0]
PLAY = T + r"\tools\play.py"


def press(*a):
    subprocess.run([sys.executable, PLAY, "press", *a], capture_output=True)


def shot(n):
    subprocess.run([sys.executable, PLAY, "shot", n], capture_output=True)


name = sys.argv[1]
A = list(map(float, sys.argv[2].split(",")))
B = list(map(float, sys.argv[3].split(",")))
side = float(sys.argv[4])
rd = k.OpenProcess(0x0438, False, pid())
pos = lambda: struct.unpack("<3f", read(rd, POS[0], 12))


def put(q):
    b = struct.pack("<3f", *q)
    got = ctypes.c_size_t()
    for a in POS:
        k.WriteProcessMemory(rd, ctypes.c_void_p(a), b, 12, ctypes.byref(got))


L = math.dist(A, B)
d = [(B[i] - A[i]) / L for i in range(3)]
n = (-d[2], d[0])                                # sideways on the ground
start = (A[0] + d[0] * 1 + n[0] * side, A[1] - 0.3, A[2] + d[2] * 1 + n[1] * side)
for _ in range(0 if os.environ.get("GT_NOPUT") else 40):
    put(start); time.sleep(.016)
print("put at", [round(v, 2) for v in start], "now", [round(v, 2) for v in pos()])
time.sleep(.5)
rows = []
t0 = time.time()
prev = pos()
ground_hit = None
state = "approach"
last = 0
while time.time() - t0 < 22:
    p = pos()
    now = time.time() - t0
    along = (p[0] - A[0]) * d[0] + (p[2] - A[2]) * d[2]
    off = (p[0] - A[0]) * n[0] + (p[2] - A[2]) * n[1]
    rows.append((now, p[0], p[1], p[2], along, off))
    if now - last > .15:
        last = now
        v = (p[0] - prev[0], p[2] - prev[2])
        prev = p
        sp = math.hypot(*v)
        if state == "approach":
            # Aim a few metres further along the lip, on the lip itself.
            tx, tz = A[0] + d[0] * (along + 6), A[2] + d[2] * (along + 6)
            want = math.atan2(tz - p[2], tx - p[0])
            have = math.atan2(v[1], v[0]) if sp > .02 else want
            e = (want - have + math.pi) % (2 * math.pi) - math.pi
            # World x right, z forward with y down: turning sense found by test, printed below.
            stick = "lup" + ("+lright" if e > .08 else "+lleft" if e < -.08 else "")
            press(stick + ":160")
            if abs(off) < 1.0 and sp > .05:
                state = "grind"
                print("at the lip: t %.1f along %.1f off %.2f speed %.2f" % (now, along, off, sp))
                press("lup+x:6000")
                shot(name + "-g0")
        elif state == "grind" and now - float(rows[0][0]) > 0:
            pass
    if state == "grind" and along > L + 2:
        break
    time.sleep(.016)
with open(T + r"\live\%s.csv" % name, "w") as f:
    for r in rows:
        f.write("%.3f,%.3f,%.3f,%.3f,%.3f,%.3f\n" % r)
for r in rows[::20]:
    print("t %.2f  x %.2f y %.2f z %.2f  along %.1f off %.2f" % r)
shot(name + "-end")
