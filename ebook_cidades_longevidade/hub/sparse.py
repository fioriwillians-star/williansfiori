import pymupdf,sys
from PIL import Image
d=pymupdf.open(sys.argv[1])
for i,p in enumerate(d):
    pm=p.get_pixmap(dpi=30);g=Image.frombytes("RGB",(pm.width,pm.height),pm.samples).convert('L');w,h=g.size
    rows=[any(g.getpixel((x,y))<170 for x in range(0,w,2)) for y in range(int(h*.1),int(h*.9))]
    last=max([k for k,r in enumerate(rows) if r] or [0])/len(rows)
    dark=sum(g.getpixel((x,y))<60 for x in range(0,w,3) for y in range(0,h,3))/((w//3+1)*(h//3+1))
    if last<.7 and dark<.3: print(i+1,round(last,2),end=' | ')
print(len(d))
