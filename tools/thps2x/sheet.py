import sys
from PIL import Image
names=sys.argv[1:]; n=len(names); cols=min(n,4); rows=(n+cols-1)//cols
s=Image.new('RGB',(426*cols,240*rows))
for i,x in enumerate(names): s.paste(Image.open('live/%s.png'%x).resize((426,240)),(426*(i%cols),240*(i//cols)))
s.save('live/sheet.png')
