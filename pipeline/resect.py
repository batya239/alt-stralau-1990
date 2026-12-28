"""usage: resect.py lod2.pkl image.jpg out.json X0 Y0 f_px cx cy rot0_deg"""
import sys,os,json,pickle,time
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
os.environ['OPENCV_IO_MAX_IMAGE_PIXELS']='2000000000'
import numpy as np,cv2
from scipy.optimize import least_squares
from camera import project
pk,imgp,out=sys.argv[1:4]; X0,Y0,f,cx,cy,rot0=map(float,sys.argv[4:10])
im=cv2.imread(imgp,0); H,W=im.shape
B=pickle.load(open(pk,'rb'))
def samples(b,step):
    S=[]
    for r in b['roofs']:
        for a,c in zip(r[:-1],r[1:]):
            L=np.hypot(*(c-a)[:2])
            if L<3: continue
            t=(np.arange(int(L/step))+.5)/max(int(L/step),1)
            S.append(np.c_[a+t[:,None]*(c-a), np.repeat([[c[0]-a[0],c[1]-a[1],c[2]-a[2]]],len(t),0)/L])
    return np.vstack(S) if S else np.zeros((0,6))
D=[]
for b in B:
    s=samples(b,1.0)
    if len(s)>=45: D.append(s)
print(len(D),'buildings'); 
Hgt=np.median([x[:,2].mean() for x in D])
def grads(sc):
    a=cv2.resize(im,None,fx=sc,fy=sc,interpolation=cv2.INTER_AREA).astype(np.float32); a=cv2.GaussianBlur(a,(0,0),1.0)
    gx=cv2.Sobel(a,cv2.CV_32F,1,0);gy=cv2.Sobel(a,cv2.CV_32F,0,1);m=np.hypot(gx,gy)
    n=m+np.median(m)+1; return gx/n,gy/n
def score(G,sc,p,S,Rr):
    """score map over offsets [-Rr,Rr]^2 at scale sc"""
    gx,gy=G; a=project(p,f,S[:,:3]);b=project(p,f,S[:,:3]+S[:,3:]);d=b-a; n=np.c_[-d[:,1],d[:,0]]/np.hypot(*d.T)[:,None]
    q=np.round(a*sc).astype(int); h,w=gx.shape
    ok=(q[:,0]>Rr+1)&(q[:,0]<w-Rr-2)&(q[:,1]>Rr+1)&(q[:,1]<h-Rr-2)
    if ok.sum()<.95*len(q): return None,a
    q=q[ok];n=n[ok]; o=np.arange(-Rr,Rr+1); acc=0
    acc=np.zeros((2*Rr+1,)*2,np.float32)
    for (x,y),(nx,ny) in zip(q,n):
        sl=np.s_[y-Rr:y+Rr+1,x-Rr:x+Rr+1]; acc+=np.abs(gx[sl]*nx+gy[sl]*ny)
    return acc/len(q),a
# --- coarse: rotation/scale search with FFT correlation of edge energy
sc=1/8; gx,gy=grads(sc); E=np.hypot(gx,gy).astype(np.float32); h,w=E.shape
yy,xx=np.mgrid[:h,:w]; mask=(np.hypot(xx-cx*sc,yy-cy*sc)<.42*w); E=np.where(mask,E-E[mask].mean(),0).astype(np.float32)
P=np.vstack(D); FE=np.fft.rfft2(E); best=(-1,)
def pose(rot,s): return np.array([X0,Y0,35+f*s,0,0,np.deg2rad(rot),cx,cy,0,0.])
for rot in rot0+np.arange(-6,6.1,.5):
    for s in .30*np.linspace(.92,1.1,10):
        q=np.round(project(pose(rot,s),f,P[::2,:3])*sc).astype(int); k=(q>=0).all(1)&(q[:,0]<w)&(q[:,1]<h)
        M=np.zeros((h,w),np.float32);M[q[k,1],q[k,0]]=1; M=cv2.GaussianBlur(M,(0,0),1.2);M-=M.mean()
        c=np.fft.irfft2(FE*np.conj(np.fft.rfft2(M)),s=(h,w)); c/=np.sqrt((M**2).sum())
        for dy in (0,): 
            i=np.unravel_index(c.argmax(),c.shape); 
            if c[i]>best[0]: best=(c[i],rot,s,i,c.std())
v,rot,s,(iy,ix),sd=best; iy=iy-h if iy>h/2 else iy; ix=ix-w if ix>w/2 else ix
print('coarse rot %.1f gsd %.3f shift(px full) %d %d  peak/sd %.1f'%(rot,s,ix/sc,iy/sc,v/sd))
p=pose(rot,s); 
r=np.deg2rad(rot); dx,dy=ix/sc*s,-iy/sc*s
p[0]-=np.cos(r)*dx-np.sin(r)*dy; p[1]-=np.sin(r)*dx+np.cos(r)*dy
# --- refine
rng=np.random.default_rng(1); hold=rng.random(len(D))<.2
def match(p,sc,Rr,sub,group=None):
    G=grads(sc); o=[]
    for i in sub:
        S=D[i]; S=S[rng.permutation(len(S))[:160]]
        m,a=score(G,sc,p,S,Rr)
        if m is None: continue
        y,x=np.unravel_index(m.argmax(),m.shape)
        if min(x,y)<1 or max(x,y)>2*Rr-1: continue
        z=(m.max()-m.mean())/m.std(); 
        far=m.copy(); far[max(0,y-3):y+4,max(0,x-3):x+4]=0; ratio=far.max()/m.max()
        fx=.5*(m[y,x-1]-m[y,x+1])/(m[y,x-1]-2*m[y,x]+m[y,x+1]+1e-9); fy=.5*(m[y-1,x]-m[y+1,x])/(m[y-1,x]-2*m[y,x]+m[y+1,x]+1e-9)
        o.append([i,(x+fx-Rr)/sc,(y+fy-Rr)/sc,m.max(),ratio])
    return np.array(o)
def fit(p,M,loss):
    C=np.array([D[int(i)][:,:3].mean(0) for i in M[:,0]]); T=project(p,f,C)+M[:,1:3]
    sg=np.array([50,50,50,.01,.01,.01,15,15,1e-3,1e-3])
    def res(q): return np.r_[(project(p+q*sg,f,C)-T).ravel()/loss, q[6:]*.5]
    r=least_squares(res,np.zeros(10),loss='soft_l1' if loss>5 else 'cauchy'); return p+r.x*sg, np.hypot(*(project(p+r.x*sg,f,C)-T).T)
tr=np.where(~hold)[0]
for sc,Rr,n,rmax,ls in [(1/8,14,700,.93,30),(1/4,14,700,.93,12),(1/4,10,900,.93,5),(1/2,10,1200,.92,2.5),(1/2,8,1500,.92,2)]:
    M=match(p,sc,Rr,rng.permutation(tr)[:n]); 
    if len(M)<20: print('few',len(M)); break
    G=M[(M[:,4]<rmax)&(M[:,3]>np.median(M[:,3]))]
    if len(G)<25: G=M[np.argsort(M[:,4])[:60]]
    p,e=fit(p,G,ls); print('scale',sc,'matches',len(G),'/',len(M),'median res px %.2f'%np.median(e),'inl<4px %.2f'%(e<4).mean())
M=match(p,1/2,12,np.where(hold)[0]); G=M[(M[:,4]<.92)&(M[:,3]>np.median(M[:,3]))]; e=np.hypot(G[:,1],G[:,2]); gsd=(p[2]-35)/f
print('HOLDOUT n=%d median %.2f m, 68%% %.2f m, 90%% %.2f m, <2m %.0f%%'%(len(e),*(np.percentile(e,q)*gsd for q in(50,68,90)),100*(e*gsd<2).mean()))
print('pose',p.round(5),'gsd',gsd)
json.dump(dict(p=p.tolist(),f=f,W=W,H=H,holdout_n=len(e),holdout_median_m=float(np.median(e)*gsd),holdout_p90_m=float(np.percentile(e,90)*gsd)),open(out,'w'))
