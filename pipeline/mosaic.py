import sys
from PIL import Image
o,c,*f=sys.argv[1:];c=int(c);W=960;im=Image.new('RGB',(c*W,-(-len(f)//c)*540))
for k,p in enumerate(f): im.paste(Image.open(p).resize((W,540)),(k%c*W,k//c*540))
im.save(o,quality=88)
