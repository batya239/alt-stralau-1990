import sys
sys.path.insert(0,'/Users/dmitry.batkovich/alt-stralau-1990/pipeline')
from ortho import *
W='data/work'; A=cv2.imread(W+'/rect90.png',0);C=cv2.imread(W+'/rect206.png',0); print(A.shape)
y,x=2300,1500; a=A[y:y+650,x:x+650];c=C[y:y+650,x:x+650]; cv2.imwrite(W+'/c1.jpg',np.hstack([a,c]))
# patch disparity
for T in((1500,2000),(1700,2600),(2300,2600),(2600,3000),(3000,3300),(2000,1500)):
    t=A[T[1]:T[1]+150,T[0]:T[0]+150]; s=C[T[1]-40:T[1]+190,T[0]-120:T[0]+270]
    m=cv2.matchTemplate(s,t,cv2.TM_CCOEFF_NORMED);_,v,_,l=cv2.minMaxLoc(m);print(T,'dx',l[0]-120,'dy',l[1]-40,round(v,2))
