import sys
sys.path.insert(0,'/Users/dmitry.batkovich/alt-stralau-1990/pipeline')
from ortho import *
W='data/work'; a=cv2.imread('data/raw/aerial1990/14_90.jpg',0);b=cv2.imread('data/raw/aerial1994/13_730.jpg',0)
g=(396000,5817750,1.3,1300,1250)
o=ortho(a,*cam(W+'/camb_14_90.json'),*g);q=ortho(b,*cam(W+'/camb_94.json'),*g)
cv2.imwrite(W+'/c2.jpg',np.dstack([q,o,o]))
