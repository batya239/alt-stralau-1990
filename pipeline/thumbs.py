import sys,cv2,os
from concurrent.futures import ThreadPoolExecutor
out=sys.argv[1]
def f(p):
    im=cv2.imread(p,0); h,w=im.shape; s=1400/max(h,w)
    n=os.path.basename(p)[:-4]; cv2.imwrite(f"{out}/thumb_{n}.jpg",cv2.resize(im,None,fx=s,fy=s,interpolation=cv2.INTER_AREA)); return n,w,h
with ThreadPoolExecutor(3) as e: print(*e.map(f,sys.argv[2:]),sep="\n")
