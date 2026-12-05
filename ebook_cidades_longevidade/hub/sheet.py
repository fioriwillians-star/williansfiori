import pymupdf,sys
from PIL import Image
f=sys.argv[1];a=int(sys.argv[2]);b=int(sys.argv[3]);out=sys.argv[4]
d=pymupdf.open(f);ims=[]
for i in range(a-1,min(b,len(d))):
    pm=d[i].get_pixmap(dpi=42);ims.append(Image.frombytes("RGB",(pm.width,pm.height),pm.samples))
w,h=ims[0].size;c=10;rows=(len(ims)+c-1)//c
S=Image.new("RGB",(w*c,h*rows),"#888")
for i,im in enumerate(ims):S.paste(im,((i%c)*w,(i//c)*h))
S.save(out)
