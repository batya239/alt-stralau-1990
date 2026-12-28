"""Roof heights from shadows (both 1990 frames) + roof stereo. Calibrate sun on half the survivors, test on the other half."""
import sys,pickle,json,itertools
sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from ortho import *; from bundle_geom import ray; import trace_1990 as t, shapely
from shapely.geometry import Polygon
W,raw=sys.argv[1:3]; C=[cam(W+'/camb_14_90.json'),cam(W+'/camb_13_206.json')]
I=[]
for q in('14_90','13_206'):
    a=cv2.GaussianBlur(cv2.imread(f'{raw}/aerial1990/{q}.jpg',0),(0,0),1.2).astype(np.float32); I.append(a)
def norm(v): return v
G=[]
for a in I:
    x=cv2.Sobel(a,5,1,0)/8;y=cv2.Sobel(a,5,0,1)/8;m=np.hypot(x,y)+4; G.append((x/m,y/m))
smp=lambda im,q:cv2.remap(im,q[:,0].astype(np.float32).reshape(-1,1),q[:,1].astype(np.float32).reshape(-1,1),1).ravel()
def dem():
    d=np.load(W+'/dem2.npz'); return d['z'],d['e0'],d['n1'],d['r']
DZ,de,dn,dr=dem()
def gz(x,y): return DZ[np.clip(((dn-y)/dr).astype(int),0,DZ.shape[0]-1),np.clip(((x-de)/dr).astype(int),0,DZ.shape[1]-1)]
def rayz(P,z,z0): q=project(*C[0],np.c_[P,np.full(len(P),z0)]);d=ray(*C[0],q); o=C[0][0][:3]; return (o+d*((z-o[2])/d[:,2])[:,None])[:,:2]
def edges(P):
    P=np.asarray(P); 
    if Polygon(P).exterior.is_ccw: P=P[::-1]
    E=[]
    for a,b in zip(P,np.roll(P,-1,0)):
        L=np.hypot(*(b-a)); 
        if L<3: continue
        k=max(3,int(L/1.0)); tt=np.linspace(.12,.88,k); n=np.array([-(b-a)[1],(b-a)[0]])/L
        E.append(np.c_[a+tt[:,None]*(b-a),np.repeat([n],k,0)])
    return np.vstack(E)
def shadow(P,z0,g,H,s,c):
    """contrast curve over heights H"""
    E=edges(P); u=s/np.hypot(*s); k=(E[:,2:]@u)>.35; E=E[k]; out=[]
    if len(E)<4: return None
    for h in H:
        X=rayz(E[:,:2],g+h,z0)+s*h
        f=lambda d:smp(I[c],project(*C[c],np.c_[X+u*d,np.full(len(X),g)]))
        i=(f(-.7)+f(-1.4)+f(-2.1))/3; o=(f(.7)+f(1.4)+f(2.1))/3
        out.append(np.mean(np.clip(o-i,-50,70)))
    return np.array(out)/50
def stereo(P,z0,g,H):
    p=Polygon(P).buffer(.8); x0,y0,x1,y1=p.bounds; st=np.clip(np.sqrt(p.area)/45,.3,1.2); xx,yy=np.meshgrid(np.arange(x0,x1,st),np.arange(y0,y1,st)); q=np.c_[xx.ravel(),yy.ravel()]; q=q[shapely.contains_xy(p,q[:,0],q[:,1])]
    q1=project(*C[0],np.c_[q,np.full(len(q),z0)]); a=np.r_[smp(G[0][0],q1),smp(G[0][1],q1)];a=a-a.mean();o=[]
    for h in H:
        X=rayz(q,g+h,z0); b2=project(*C[1],np.c_[X,np.full(len(X),g+h)]); best=-1
        for dy in(-2,0,2): v=np.r_[smp(G[1][0],b2+[0,dy]),smp(G[1][1],b2+[0,dy])]; v=v-v.mean(); best=max(best,a@v/np.sqrt((a@a)*(v@v)+1e-9))
        o.append(best)
    return np.array(o)
H=np.arange(2.5,30,.5)
O=np.array([396000,5816000.])
def curves(P,z0,g,S):
    c=[shadow(P,z0,g,H,S[k],k) for k in(0,1)]; c.append(stereo(P,z0,g,H)); return c
def combine(c,w=(1,1,2.5)): return sum(w[k]*x for k,x in enumerate(c) if x is not None)
if __name__=='__main__':
    B=pickle.load(open(W+'/pen.pkl','rb')); V=[]
    use=[i for i in t.SURV if t.SURV[i][0]]+[i for i,b in enumerate(B) if i not in t.SURV and b['score']>3.3 and b['poly'].area>150]
    for i in use:
        b=B[i]; P=b['poly']; 
        if P.area<80 or P.geom_type!='Polygon': continue
        P=np.array(P.simplify(.8).exterior.coords)[:-1]; z=np.vstack(b['roofs'])[:,2]; g=float(np.median(gz(P[:,0],P[:,1]))); e=np.percentile(z,20); V.append((P,g,e-g,i))
    rng=np.random.default_rng(0); idx=rng.permutation(len(V)); cal,test=idx[::2],idx[1::2]; S=[]
    for k in(0,1):
        best=(-9,)
        for az in range(0,360,6):
            for L in np.arange(.4,2.3,.12):
                s=L*np.array([np.sin(np.radians(az)),np.cos(np.radians(az))]); v=[shadow(V[j][0],V[j][1]+V[j][2],V[j][1],[V[j][2]],s,k) for j in cal]; v=np.median([x[0] for x in v if x is not None])
                if v>best[0]: best=(v,az,L,s)
        print('frame',k,'shadow dir',best[1],'length per m %.2f'%best[2],'sun elev %.0f'%np.degrees(np.arctan(1/best[2])),'contrast %.2f'%best[0]); S.append(best[3])
    for w in[(1,0,0),(0,1,0),(0,0,1),(1,1,2.5)]:
        for nm,ids in(('cal',cal),('TEST',test)):
            e=[];
            for j in ids:
                P,g,h,i=V[j]; c=curves(P,g+h,g,S); m=combine(c,w)
                e.append(H[np.argmax(m)]-h)
            e=np.array(e);print(w,nm,'n',len(e),'med|e| %.2f'%np.median(abs(e)),'p75 %.2f'%np.percentile(abs(e),75),'<2m %.0f%%'%(100*(abs(e)<2).mean()),'<3m %.0f%%'%(100*(abs(e)<3).mean()))
    json.dump([list(s) for s in S],open(W+'/sun.json','w'))
    res=[]
    for k,P,h0,ty,nm in t.R:
        P=np.array(t.loc(k,P))+O; g=float(np.median(gz(P[:,0],P[:,1]))); c=curves(P,34.5,g,S); m=combine(c); pri=-((H-h0)/6)**2*.35; mm=m+pri; j=mm.argmax(); far=mm[abs(H-H[j])>2].max(); res.append(dict(h=float(H[j]),guess=h0,margin=float(mm[j]-far),raw=float(H[m.argmax()]),g=g))
    json.dump(res,open(W+'/heights.json','w')); d=np.array([r['h']-r['guess'] for r in res]); print('traced: median diff to guess %.1f, |d|>4: %d of %d'%(np.median(d),(abs(d)>4).sum(),len(d)),'margin med',np.median([r['margin'] for r in res]))
