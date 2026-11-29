import sys, subprocess, time; sys.path.insert(0, r"F:\recomp\Aggressive Inline\thps2x-test\tools")
from mem import *
h = handle(); B = 0x10000; N = 64 << 20
def snap(): return np.frombuffer(read(h, B, N), dtype="<f4")
def press(*a): subprocess.run([sys.executable, T + r"\tools\play.py", "press", *a])
s0 = snap(); time.sleep(1); s1 = snap()
press("lup:3000"); time.sleep(3.2); s2 = snap(); time.sleep(.3); s3 = snap()
n = len(s0) - 2
def box(s): return (s[:n] > -151) & (s[:n] < 307) & (s[1:n+1] > -102) & (s[1:n+1] < -29) & (s[2:n+2] > -125) & (s[2:n+2] < 198)
m = box(s0) & box(s1) & box(s2) & box(s3)
print("in box everywhere", m.sum())
idx = np.nonzero(m)[0]
d01 = np.hypot(s1[idx]-s0[idx], s1[idx+2]-s0[idx+2]); d12 = np.hypot(s2[idx]-s1[idx], s2[idx+2]-s1[idx+2])
c = idx[(d01 < .2) & (d12 > 1)]
print("moved only with the stick", len(c))
for i in c[:30]:
    print(hex(B + 4*i), s0[i:i+3], s1[i:i+3], s2[i:i+3], s3[i:i+3])
