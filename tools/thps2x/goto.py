"""Launches and walks the menus to Mullet Falls by watching the screen. goto.py TAG [ENV=VAL...]"""
import subprocess, sys, time, numpy as np
from PIL import Image
sys.path.insert(0, r"F:\recomp\Aggressive Inline\thps2x-test\tools")
T = r"F:\recomp\Aggressive Inline\thps2x-test"
def play(*a): return subprocess.run([sys.executable, T + r"\tools\play.py", *a], capture_output=True, text=True).stdout
def shot(n="now"):
    play("shot", n); return np.asarray(Image.open(T + r"\live\%s.png" % n).convert("L"), dtype=float)
def strip(img): return img[300:440, 150:700]
print(play("start", sys.argv[1], *sys.argv[2:]))
time.sleep(18)
ref = strip(np.asarray(Image.open(T + r"\live\m7.png").convert("L"), dtype=float))
for i in range(30):
    play("press", "start"); time.sleep(3.5)
    d = abs(strip(shot()) - ref).mean()
    print("menu?", i, round(d, 1))
    if d < 18: break
else:
    sys.exit("never reached the main menu")
time.sleep(2)
play("press", "right"); time.sleep(2)
play("press", "a"); time.sleep(3)
play("press", "a"); time.sleep(3)
play("press", "a"); time.sleep(3)
import os
for i in range(int(os.environ.get("GOTO_RIGHTS", "9"))):
    play("press", "right:200"); time.sleep(1)
time.sleep(1); shot("goto-list")
if os.environ.get("GOTO_LISTONLY"): sys.exit("stopped at the list")
play("press", "a"); time.sleep(22); shot("goto-in")
print(open(T + "\\" + sys.argv[1] + ".log", errors="replace").read().count("HANGAR2XT.bin"), "script loads")
