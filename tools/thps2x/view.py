"""view.py NAME cx,cy,cz tx,ty,tz : textured render from world metres (game frame) to live/NAME.png"""
import sys, os
src = open(r"F:\recomp\Aggressive Inline\thps2x-test\tools\render_tex.py").read().split("lo, hi = P.reshape")[0]
sys.argv = ["x", r"F:\recomp\Aggressive Inline\thps2x-test", "skhan"] + sys.argv[1:]
ns = {"__name__": "view"}
exec(src, ns)
name = sys.argv[3]
g = lambda s: (lambda x, y, z: [x * 100, -(y + 60) * 100, -z * 100])(*map(float, s.split(",")))
ns["render"]("live/" + name + ".png", g(sys.argv[4]), g(sys.argv[5]), fov=1.1, W=640, H=480)
