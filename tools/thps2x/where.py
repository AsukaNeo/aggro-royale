import sys; sys.path.insert(0, r"F:\recomp\Aggressive Inline\thps2x-test\tools")
from mem import *
h = handle()
for a in (0x20C530, 0x10321A0, 0x1036510, 0x198528):
    print(hex(a), struct.unpack("<3f", read(h, a, 12)))
