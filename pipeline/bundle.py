"""Joint adjustment of the 1990 pair with SIFT tie points + LoD2 roof matches; then tie 1994 frame to it."""
import sys,os,json,pickle
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); os.environ['OPENCV_IO_MAX_IMAGE_PIXELS']='2000000000'
import numpy as np,cv2
from scipy.optimize import least_squares
from camera import project,R
W=sys.argv[1]; raw=sys.argv[2]
J={n:json.load(open(f'{W}/cam_{n}.json')) for n in('14_90','13_206')}
c94=dict(f=9605.,p=[0]*10)
def ray(p,f,xy):
    v=xy[:,1]-p[7]; u=(xy[:,0]-p[6]-v*p[9])/(1+p[8]); return np.c_[u,-v,-np.full(len(u),f)]@R(*p[3:6]).T
def inter(p1,f1,a,p2,f2,b):
    d1,d2=ray(p1,f1,a),ray(p2,f2,b); w=p2[:3]-p1[:3]
    A=(d1*d1).sum(1);Bq=(d1*d2).sum(1);C=(d2*d2).sum(1);D=d1@w;E=d2@w
    s=(D*C-Bq*E)/(A*C-Bq**2); t=(Bq*D-A*E)/(A*C-Bq**2); return ((p1[:3]+s[:,None]*d1)+(p2[:3]+t[:,None]*d2))/2
def onz(p,f,a,z=35.):
    d=ray(p,f,a); return p[:3]+d*((z-p[2])/d[:,2])[:,None]
ims={n:cv2.imread(f'{raw}/{q}.jpg',0) for n,q in(('14_90','aerial1990/14_90'),('13_206','aerial1990/13_206'),('94','aerial1994/13_730'))}
S=.5; cl=cv2.createCLAHE(3,(16,16))
def feat(n,box=None):
    a=cl.apply(cv2.resize(ims[n],None,fx=S,fy=S,interpolation=cv2.INTER_AREA)); m=None
    if box is not None: m=np.zeros_like(a); x0,y0,x1,y1=(np.array(box)*S).astype(int); m[y0:y1,x0:x1]=255
    k,d=cv2.SIFT_create(25000).detectAndCompute(a,m); d=np.sqrt(d/d.sum(1,keepdims=True)); return np.array([q.pt for q in k])/S,d.astype(np.float32)
def mt(A,B,r=.75):
    m=cv2.FlannBasedMatcher(dict(algorithm=1,trees=4),dict(checks=64)).knnMatch(A[1],B[1],2)
    g=[(x.queryIdx,x.trainIdx) for x,y in m if x.distance<r*y.distance]; g=np.array(g); return A[0][g[:,0]],B[0][g[:,1]]
F1=feat('14_90',(100,100,5600,9000)); F2=feat('13_206',(4300,100,8900,8900))
a,b=mt(F1,F2); _,k=cv2.findFundamentalMat(a,b,cv2.USAC_MAGSAC,2.,.999,20000); k=k.ravel()>0; a,b=a[k],b[k]; print('ties 1990',len(a))
B=pickle.load(open(f'{W}/lod2.pkl','rb')); sel=[x for x in B if sum(len(r) for r in x['roofs'])>4]
def smp(b):
    o=[]
    for r in b['roofs']:
        for p,q in zip(r[:-1],r[1:]):
            L=np.hypot(*(q-p)[:2])
            if L>3: n=int(L); t=(np.arange(n)+.5)/n; o.append(np.c_[p+t[:,None]*(q-p),np.repeat([(q-p)/L],n,0)])
    return np.vstack(o) if o else np.zeros((0,6))
D=[s for s in map(smp,sel) if len(s)>=45]; rng=np.random.default_rng(3)
def gr(im):
    g=cv2.GaussianBlur(cv2.resize(im,None,fx=S,fy=S,interpolation=cv2.INTER_AREA).astype(np.float32),(0,0),1)
    x=cv2.Sobel(g,5,1,0);y=cv2.Sobel(g,5,0,1);m=np.hypot(x,y);n=m+np.median(m)+1;return x/n,y/n
GR={n:gr(ims[n]) for n in J}
def bm(n,p,f,Rr,sub):
    gx,gy=GR[n]; h,w=gx.shape; o=[]
    for i in sub:
        s=D[i]; s=s[rng.permutation(len(s))[:160]]; q=project(p,f,s[:,:3]); d=project(p,f,s[:,:3]+s[:,3:])-q; nn=np.c_[-d[:,1],d[:,0]]/np.hypot(*d.T)[:,None]
        if (np.hypot(*(q.mean(0)-p[6:8]))>4300): continue
        k=np.round(q*S).astype(int)
        if k.min()<Rr+2 or k[:,0].max()>w-Rr-2 or k[:,1].max()>h-Rr-2: continue
        off=np.arange(-Rr,Rr+1); Y=k[:,1][:,None,None]+off[None,:,None];X=k[:,0][:,None,None]+off[None,None,:]
        m=np.abs(gx[Y,X]*nn[:,0][:,None,None]+gy[Y,X]*nn[:,1][:,None,None]).mean(0); y,x=np.unravel_index(m.argmax(),m.shape)
        if min(x,y)<1 or max(x,y)>2*Rr-1: continue
        z=m.copy(); z[max(0,y-3):y+4,max(0,x-3):x+4]=0
        o.append([i,(x-Rr)/S,(y-Rr)/S,m.max(),z.max()/m.max()])
    o=np.array(o); return o[(o[:,4]<.9)&(o[:,3]>np.median(o[:,3]))]
hold=rng.random(len(D))<.2; P={n:np.array(J[n]['p']) for n in J}; f=J['14_90']['f']
sg=np.array([20,20,20,.005,.005,.005,15,15,1e-3,1e-3]); ti=rng.permutation(len(a))[:1500]
for it,Rr in enumerate((8,6,5)):
    T={}
    for n in P:
        M=bm(n,P[n],f,Rr,np.where(~hold)[0]); C=np.array([D[int(i)][:,:3].mean(0) for i in M[:,0]]); T[n]=(C,project(P[n],f,C)+M[:,1:3])
    base={n:P[n].copy() for n in P}
    def un(q): return {n:base[n]+q[10*i:10*i+10]*sg for i,n in enumerate(P)}
    def res(q):
        p=un(q); X=inter(p['14_90'],f,a[ti],p['13_206'],f,b[ti])
        return np.r_[(project(p['14_90'],f,X)-a[ti]).ravel()/.7,(project(p['13_206'],f,X)-b[ti]).ravel()/.7,*[(project(p[n],f,T[n][0])-T[n][1]).ravel()/2 for n in p],*[(p[n]-np.array(J[n]['p']))[6:]/sg[6:]*.5 for n in p]]
    P=un(least_squares(res,np.zeros(20),loss='cauchy').x); X=inter(P['14_90'],f,a,P['13_206'],f,b); e=np.hypot(*(project(P['14_90'],f,X)-a).T)
    print('it',it,{n:len(T[n][0]) for n in T},'tie resid px',np.median(e).round(2),'Z pct',np.percentile(X[:,2],[5,25,50,75,95]).round(1))
for n in P:
    M=bm(n,P[n],f,12,np.where(hold)[0]); g=P[n][2]/f; e=np.hypot(M[:,1],M[:,2])*g; C=np.array([D[int(i)][:,:2].mean(0) for i in M[:,0]])
    l=(C[:,0]>395800)&(C[:,0]<397900)&(C[:,1]>5816000)&(C[:,1]<5818000)
    st=dict(n=len(e),median=np.median(e),p68=np.percentile(e,68),p90=np.percentile(e,90),under2=(e<2).mean(),n_local=int(l.sum()),local_median=np.median(e[l])); st={k:round(float(v),2) for k,v in st.items()}; print('HOLDOUT',n,st)
    json.dump(dict(p=P[n].tolist(),f=f,holdout=st),open(f'{W}/camb_{n}.json','w'))
# 1994
F3=feat('94'); F1b=feat('14_90'); a4,b4=mt(F1b,F3,.8); _,k=cv2.findHomography(a4,b4,cv2.USAC_MAGSAC,12,maxIters=20000,confidence=.999); k=k.ravel()>0; a4,b4=a4[k],b4[k]; print('ties 94',len(a4))
X=onz(P['14_90'],f,a4,36.); p0=np.array([397146,5816726,3000,0,0,.03,4280,3626,0,0.]); s4=np.array([300,300,200,.05,.05,.05,15,15,1e-3,1e-3])
r=least_squares(lambda q:np.r_[(project(p0+q*s4,9605.,X)-b4).ravel()/3,q[6:]*.5],np.zeros(10),loss='soft_l1'); p=p0+r.x*s4; e=np.hypot(*(project(p,9605.,X)-b4).T)
print('94 resid px median',np.median(e),'gsd',p[2]/9605,p.round(3)); json.dump(dict(p=p.tolist(),f=9605.,resid_px=float(np.median(e)),ties=len(a4)),open(f'{W}/camb_94.json','w'))
