import sys
rows=[tuple(map(float,l.split(','))) for l in open(r'F:\recomp\Aggressive Inline\thps2x-test\live\%s.csv'%sys.argv[1])]
prev=None;lastx=None
for r in rows:
    lock = abs(r[3]+70)<.005 and abs(r[2]+66)<.005
    if lock!=prev or (lastx is not None and abs(r[1]-lastx)>2.5):
        print("%.2f x %.2f y %.3f z %.3f"%r, "LOCK" if lock else "off")
    prev=lock;lastx=r[1]
