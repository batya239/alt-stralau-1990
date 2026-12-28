import cv2,glob,numpy as np,sys
o=[]
for p in sorted(glob.glob(sys.argv[1]+'/*.jpg')):
    a=cv2.imread(p)
    if a is None: continue
    s=min(480/a.shape[1],400/a.shape[0]); a=cv2.resize(a,None,fx=s,fy=s); c=np.zeros((400,480,3),np.uint8); c[:a.shape[0],:a.shape[1]]=a; cv2.putText(c,p[-7:-4],(5,390),0,.8,(0,255,255),2); o.append(c)
while len(o)%4: o.append(np.zeros((400,480,3),np.uint8))
cv2.imwrite(sys.argv[2],np.vstack([np.hstack(o[i:i+4]) for i in range(0,len(o),4)])); print(len(o))
