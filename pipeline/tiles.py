import sys,pickle
sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from ortho import *
from bundle_geom import ray
# tiles.py W raw outdir size_m px list e,n (local top-left; origin 396000,5816000) ; optional overlay geojson
W,raw,out,S,PX=sys.argv[1:6]; S=float(S);PX=int(PX); p,f=cam(W+'/camb_14_90.json'); im=cv2.imread(raw+'/aerial1990/14_90.jpg',0)
im=cv2.GaussianBlur(im,(0,0),.8); os.makedirs(out,exist_ok=True); B=pickle.load(open(W+'/pen.pkl','rb')); r=S/PX
for t in sys.argv[6:]:
    e,n=map(float,t.split(',')); o=ortho(im,p,f,396000+e,5816000+n,r,PX,PX); o=cv2.createCLAHE(2,(4,4)).apply(o); o=cv2.cvtColor(o,cv2.COLOR_GRAY2BGR)
    L=o.copy()
    for k in range(0,int(S)+1,20):
        q=int(k/r); cv2.line(L,(q,0),(q,PX),(255,255,0),1);cv2.line(L,(0,q),(PX,q),(255,255,0),1)
    o=cv2.addWeighted(L,.35,o,.65,0)
    for k in range(0,int(S),20):
        q=int(k/r)
        for P,s in(((q+2,11),str(int(e+k))),((2,q+22),str(int(n-k)))): cv2.putText(o,s,P,0,.42,(0,0,0),3,16);cv2.putText(o,s,P,0,.42,(0,255,255),1,16)
    for i,b in enumerate(B):
        if b['score']<2.4: continue
        c=(80,255,80) if b['score']>3 else (80,160,255)
        for g in b['roofs']:
            q=project(p,f,g);d=ray(p,f,q);X=p[:3]+d*((34.5-p[2])/d[:,2])[:,None]; u=np.c_[X[:,0]-396000-e,n-X[:,1]+5816000]/r
            cv2.polylines(o,[np.round(u*8).astype(int)],True,c,1,16,3)
        if (u.min()>0) and u.max()<PX and b['poly'].area>30: cv2.putText(o,str(i),tuple(u.mean(0).astype(int)),0,.42,c,1,16)
    cv2.imwrite(f'{out}/t_{int(e)}_{int(n)}.jpg',o,[1,90])
