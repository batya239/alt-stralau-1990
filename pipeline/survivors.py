"""Classify current LoD2 buildings as present/absent in 1990; test per-roof stereo heights; draw checkpoint overlay."""
import sys,pickle
sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from ortho import *
from bundle_geom import ray
from shapely.geometry import Polygon,Point
from shapely.ops import unary_union
W,raw=sys.argv[1:3]; p1,f1=cam(W+'/camb_14_90.json');p2,f2=cam(W+'/camb_13_206.json')
i1=cv2.GaussianBlur(cv2.imread(raw+'/aerial1990/14_90.jpg',0),(0,0),1.0);i2=cv2.GaussianBlur(cv2.imread(raw+'/aerial1990/13_206.jpg',0),(0,0),1.0)
px=[(-170,-60),(60,60),(90,110),(180,165),(300,240),(395,310),(412,360),(400,420),(440,500),(590,600),(640,680),(740,760),(790,880),(785,960),(730,1000),(640,930),(500,750),(370,690),(230,620),(100,550),(0,490),(-60,440)]
PEN=Polygon([(396000+1.3*x,5817750-1.3*y) for x,y in px])
B=[b for b in pickle.load(open(W+'/lod2.pkl','rb')) if b['ground'] and PEN.contains(Point(b['ground'][0][:,:2].mean(0)))]
def grad(i):
    g=i.astype(np.float32);x=cv2.Sobel(g,5,1,0)/8;y=cv2.Sobel(g,5,0,1)/8;m=np.hypot(x,y);n=m+4;return x/n,y/n
G=[(p1,f1,*grad(i1)),(p2,f2,*grad(i2))]
def edges(b):
    o=[]
    for r in b['roofs']:
        for a,c in zip(r[:-1],r[1:]):
            L=np.hypot(*(c-a)[:2])
            if L>1.5: n=max(2,int(L*2)); t=(np.arange(n)+.5)/n; o.append(np.c_[a+t[:,None]*(c-a),np.repeat([(c-a)/L],n,0)])
    return np.vstack(o) if o else None
def edgescore(b):
    s=edges(b)
    if s is None: return 0
    z=[]
    for p,f,gx,gy in G:
        q=project(p,f,s[:,:3]);d=project(p,f,s[:,:3]+s[:,3:])-q;n=np.c_[-d[:,1],d[:,0]]/np.hypot(*d.T)[:,None]; o=np.arange(-24,25); k=np.round(q).astype(int)
        Y=k[:,1][:,None,None]+o[None,:,None];X=k[:,0][:,None,None]+o[None,None,:]
        if X.min()<0 or Y.min()<0 or X.max()>=gx.shape[1] or Y.max()>=gx.shape[0]: continue
        m=np.abs(gx[Y,X]*n[:,0][:,None,None]+gy[Y,X]*n[:,1][:,None,None]).mean(0); r=np.hypot(*np.meshgrid(o,o)); z.append((m[r<=6].max()-m[r>9].mean())/m[r>9].std())
    return float(np.mean(z)) if z else np.nan
def sweep(poly,z0):
    """height of a roof whose outline is seen in frame 90 at (poly, z0); returns z,score,ratio"""
    x0,y0,x1,y1=poly.bounds; g=np.arange(0,1,1/np.clip(max(x1-x0,y1-y0)/.35,12,90)); xx,yy=np.meshgrid(x0+g*(x1-x0),y0+g*(y1-y0)); import shapely
    pts=np.c_[xx.ravel(),yy.ravel()]; pts=pts[shapely.contains_xy(poly.buffer(.8),*pts.T)]
    if len(pts)<60: return np.nan,0,1
    q=project(p1,f1,np.c_[pts,np.full(len(pts),z0)]); d=ray(p1,f1,q); smp=lambda im,q:cv2.remap(im,q[:,0].astype(np.float32),q[:,1].astype(np.float32),1).ravel()
    F=lambda k,q:np.r_[smp(G[k][2],q),smp(G[k][3],q)]
    a=F(0,q);a=a-a.mean(); Z=np.arange(33,85,.25); S=[]
    for z in Z:
        X=p1[:3]+d*((z-p1[2])/d[:,2])[:,None]; q2=project(p2,f2,X); best=-1
        for dy in(-1.5,0,1.5): v=F(1,q2+[0,dy]); v=v-v.mean(); best=max(best,(a@v)/np.sqrt((a@a)*(v@v)+1e-9))
        S.append(best)
    S=np.array(S);i=S.argmax();o=S[np.abs(Z-Z[i])>2].max();return Z[i],S[i],o/S[i]
if __name__=='__main__':
    from concurrent.futures import ThreadPoolExecutor
    def job(b):
        b['poly']=unary_union([Polygon(g[:,:2]).buffer(0) for g in b['ground']]); b['score']=edgescore(b); b['zr']=float(np.median(np.vstack(b['roofs'])[:,2])); b['zg']=float(b['ground'][0][:,2].min())
        b['sw']=sweep(b['poly'],b['zr']) if b['poly'].area>40 else (np.nan,0,1)
    with ThreadPoolExecutor(6) as e: list(e.map(job,B))
    S=np.array([b['score'] for b in B]); print(len(B),'buildings; score pct',np.nanpercentile(S,[5,25,50,75,95]).round(1), 'hist',np.histogram(S,np.arange(-2,16))[0])
    for th in(3.5,4.5,6):
        T=[b for b in B if b['score']>th and b['sw'][1]>.3 and b['sw'][2]<.85 and b['poly'].area>60]; e=np.array([b['sw'][0]-b['zr'] for b in T])
        if len(e): print('heights score>',th,'n',len(e),'bias %.2f med|e| %.2f p80 %.2f <2m %.0f%%'%(np.median(e),np.median(abs(e)),np.percentile(abs(e),80),100*(abs(e)<2).mean()))
    pickle.dump(B,open(W+'/pen.pkl','wb')); pickle.dump(PEN,open(W+'/penpoly.pkl','wb'))
    E0,N1,res,w,h=395780,5817850,.45,2850,2950; o=cv2.cvtColor(ortho(i1,p1,f1,E0,N1,res,w,h),cv2.COLOR_GRAY2BGR); o=cv2.convertScaleAbs(o,alpha=.85)
    for b in B:
        c=(80,220,60) if b['score']>4.5 else (0,200,255) if b['score']>3 else (60,60,255)
        for r in b['roofs']:
            q=project(p1,f1,r);d=ray(p1,f1,q);X=p1[:3]+d*((34.5-p1[2])/d[:,2])[:,None]; cv2.polylines(o,[np.round(np.c_[(X[:,0]-E0),(N1-X[:,1])]/res*8).astype(int)],True,c,1,cv2.LINE_AA,3)
    cv2.imwrite(W+'/checkpoint_1990.jpg',o,[1,88]); cv2.imwrite(W+'/ck_small.jpg',cv2.resize(o,None,fx=.52,fy=.52,interpolation=cv2.INTER_AREA))
