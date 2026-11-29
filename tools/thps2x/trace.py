"""trace.py NAME SECONDS [presses...] : position at ~60 Hz to live/NAME.csv"""
import sys, time, subprocess; sys.path.insert(0, r"F:\recomp\Aggressive Inline\thps2x-test\tools")
from mem import *
h = handle(); t0 = time.time(); rows = []
if sys.argv[3:]:
    subprocess.run([sys.executable, T + r"\tools\play.py", "press", *sys.argv[3:]])
while time.time() - t0 < float(sys.argv[2]):
    rows.append((time.time() - t0,) + struct.unpack("<3f", read(h, 0x20C530, 12))); time.sleep(.016)
open(T + r"\live\%s.csv.t0" % sys.argv[1], "w").write("%.3f" % t0)
with open(T + r"\live\%s.csv" % sys.argv[1], "w") as f:
    for r in rows: f.write("%.3f,%.3f,%.3f,%.3f\n" % r)
last = None
for r in rows[::15]:
    print("%.2f  x %.2f  y %.2f  z %.2f" % r)
