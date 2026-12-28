import sys
from PIL import Image,ImageDraw
f,o,W=sys.argv[1],sys.argv[2],int(sys.argv[3]);im=Image.open(f).convert("RGB");s=im.width/W;a=im.resize((W,int(im.height/s)));d=ImageDraw.Draw(a)
for k in range(0,im.width,200):d.line([(k/s,0),(k/s,a.height)],fill=(0,255,255) if k%1000 else (255,0,255));d.text((k/s+1,1),str(k),fill=(255,255,0))
for k in range(0,im.height,200):d.line([(0,k/s),(W,k/s)],fill=(0,255,255) if k%1000 else (255,0,255));d.text((1,k/s+1),str(k),fill=(255,255,0))
a.save(o)
