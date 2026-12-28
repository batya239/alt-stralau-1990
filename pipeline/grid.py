import cv2,numpy as np,sys
o=[cv2.resize(cv2.imread(p),(960,540),interpolation=cv2.INTER_AREA) for p in sys.argv[2:]]
if len(o)%2: o.append(o[-1]*0)
cv2.imwrite(sys.argv[1],np.vstack([np.hstack(o[i:i+2]) for i in range(0,len(o),2)]))
