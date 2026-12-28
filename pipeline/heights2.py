import sys,pickle,json
sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from heights import *
from concurrent.futures import ProcessPoolExecutor
lat=np.radians(52.495)
def elev(az_sun,dec):
    e=np.radians(np.arange(3,62,.1)); a=np.radians(az_sun); r=np.sin(lat)*np.sin(e)+np.cos(lat)*np.cos(e)*np.cos(a)-np.sin(np.radians(dec)); j=np.where(np.diff(np.sign(r)))[0]
    return e[j[-1]] if len(j) else None
def sv(sd,dec):
    e=elev((sd+180)%360,dec)
    if e is None: return None
    return np.array([np.sin(np.radians(sd)),np.cos(np.radians(sd))])/np.tan(e)
B=pickle.load(open(W+'/pen.pkl','rb')); V=[]
for i in [i for i in t.SURV if t.SURV[i][0]]+[i for i,b in enumerate(B) if i not in t.SURV and b['score']>3.3 and b['poly'].area>150]:
    b=B[i]; P=b['poly']
    if P.area<80 or P.geom_type!='Polygon': continue
    P=np.array(P.simplify(.8).exterior.coords)[:-1]; z=np.vstack(b['roofs'])[:,2]; g=float(np.median(gz(P[:,0],P[:,1]))); V.append((P,g,np.percentile(z,20)-g,i))
rng=np.random.default_rng(0); idx=rng.permutation(len(V)); cal,test=idx[::2],idx[1::2]
def sc(a):
    k,sd,dec=a; s=sv(sd,dec)
    if s is None: return -9
    v=[shadow(V[j][0],V[j][1]+V[j][2],V[j][1],[V[j][2]],s,k) for j in cal]; return float(np.mean([np.clip(x[0],-.3,.8) for x in v if x is not None]))
def ev(a):
    P,z0,g,S=a; return curves(P,z0,g,S)
if __name__=='__main__':
    D=np.arange(5,24,2.); J=[(0,a,d) for a in range(276,322,4) for d in D]+[(1,a,d) for a in range(36,90,4) for d in D]
    with ProcessPoolExecutor(6) as ex:
        r=dict(zip(J,ex.map(sc,J,chunksize=8)))
        for k in(0,1): print('frame',k,'best contrast by declination',{float(d):round(max(v for (kk,a,dd),v in r.items() if kk==k and dd==d),3) for d in D})
        tot={d:sum(max(v for (kk,a,dd),v in r.items() if kk==k and dd==d) for k in(0,1)) for d in D}; d=max(tot,key=tot.get); az=[max((v,a) for (kk,a,dd),v in r.items() if kk==k and dd==d)[1] for k in(0,1)]
        S=[sv(a,d) for a in az]; print('declination',d,'shadow dirs',az,'sun elev',[round(float(np.degrees(np.arctan(1/np.hypot(*s)))),1) for s in S])
        cv=list(ex.map(ev,[(V[j][0],V[j][1]+V[j][2],V[j][1],S) for j in idx]))
        hs=np.array([V[j][2] for j in idx]); half=np.arange(len(idx))%1==0; ist=np.arange(len(idx))>=len(cal)
        def dec_(c,w): m=combine(c,w); j=m.argmax(); return H[j],m[j]-m[abs(H-H[j])>2].max()
        best=max(((np.median(abs(np.array([dec_(c,w)[0] for c,q in zip(cv,ist) if not q])-hs[~ist])) *-1,w) for w in[(1,1,1),(1,1,2.5),(1,1,4),(.5,1,2),(1,.5,2),(0,1,2),(1,0,2)])); w=best[1]
        q=np.array([dec_(c,w) for c in cv]); e=abs(q[:,0]-hs); print('weights',w)
        for nm,m in(('cal',~ist),('TEST',ist)):
            for th in(0,.1,.2,.3): 
                x=e[m&(q[:,1]>=th)]; print(nm,'margin>=',th,'n',len(x),'med %.2f'%np.median(x) if len(x) else '','<2m %.0f%%'%(100*(x<2).mean()) if len(x) else '')
        TP=[np.array(t.loc(k,P))+O for k,P,*_ in t.R]; gs=[float(np.median(gz(P[:,0],P[:,1]))) for P in TP]
        tc=list(ex.map(ev,[(P,34.5,g,S) for P,g in zip(TP,gs)]))
    out=[]
    for c,g,(k,P,h0,ty,nm) in zip(tc,gs,t.R):
        h,m=dec_(c,w); out.append(dict(h=float(h),margin=float(m),guess=h0,g=g))
    json.dump(dict(sun=[list(map(float,s)) for s in S],dec=float(d),b=out),open(W+'/heights.json','w'))
    m=np.array([o['margin'] for o in out]);dd=np.array([o['h']-o['guess'] for o in out]); 
    for th in(.1,.2,.3): print('traced margin>=',th,(m>=th).sum(),'of',len(m),'median |measured-guess| %.1f'%np.median(abs(dd[m>=th])))
