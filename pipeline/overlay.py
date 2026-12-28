import sys
sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from ortho import *; import trace_1990 as t
W,raw=sys.argv[1:3]; p,f=cam(W+'/camb_14_90.json'); im=cv2.GaussianBlur(cv2.imread(raw+'/aerial1990/14_90.jpg',0),(0,0),1)
def win(e,n,s,px,out):
    r=s/px;o=cv2.cvtColor(ortho(im,p,f,396000+e,5816000+n,r,px,px),8)
    q=lambda P:[np.round((np.array(P)-[e,n])*[1,-1]/r*8).astype(int)]
    for i,(k,P,h,ty,_) in enumerate(t.R): P=t.loc(k,P); cv2.polylines(o,q(P),True,(0,230,255),2,16,3); c=(np.array(P).mean(0)-[e,n])*[1,-1]/r; cv2.putText(o,str(i),tuple(c.astype(int)-6),0,.45,(80,80,255),2,16)
    for L in(t.STREET,t.STREET2,*t.SIDE.values()): cv2.polylines(o,q([t.loc(k,[c])[0] for k,c in L]),False,(255,120,0),2,16,3)
    cv2.imwrite(out,o)
win(-150,1600,480,1450,W+'/o1.jpg');win(200,1250,480,1450,W+'/o2.jpg');win(520,1050,480,1450,W+'/o3.jpg'); print(len(t.R))
