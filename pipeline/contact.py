import sys,glob,os
from PIL import Image,ImageDraw
o,n,W,H=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]);fs=sys.argv[5:]
im=Image.new("RGB",(W*n,H*((len(fs)+n-1)//n)))
for i,f in enumerate(fs):
    try:a=Image.open(f).convert("RGB")
    except Exception as e:print(f,e);continue
    a.thumbnail((W,H));im.paste(a,(i%n*W,i//n*H));ImageDraw.Draw(im).text((i%n*W+4,i//n*H+4),os.path.basename(f)[:8],fill=(255,0,0))
im.save(o)
