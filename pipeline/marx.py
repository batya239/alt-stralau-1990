# relief textures of the Karl Marx memorial from Commons photos by Assenmacher (CC BY-SA 4.0). Usage: <root>
import cv2,numpy as np,sys
R=sys.argv[1]
for n,i,q in(('marx_a',161,[(.165,.225),(.815,.22),(.83,.955),(.16,.925)]),('marx_b',163,[(.09,.12),(.82,.10),(.835,.82),(.09,.85)]),('marx_c',162,[(.17,.2),(.86,.19),(.86,.93),(.15,.93)]),('marx_d',160,[(.125,.17),(.77,.165),(.79,.8),(.12,.79)])):
    a=cv2.imread(f'{R}/data/raw/commons/car/{i}.jpg');h,w=a.shape[:2];p=np.float32([(x*w,y*h) for x,y in q]);W,H=864,600;b=cv2.warpPerspective(a,cv2.getPerspectiveTransform(p,np.float32([(0,0),(W,0),(W,H),(0,H)])),(W,H)).astype('f4')
    b*=np.array([62,78,118])/b.mean((0,1))*.92;cv2.imwrite(f'{R}/web/public/fac/{n}.jpg',np.clip(b,0,255),[1,90])
