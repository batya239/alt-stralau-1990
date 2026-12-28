# Ray-traced light bake: sky light + sun bounce (2 bounces) into a grid of light probes (SH L1 per colour)
import numpy as np,json,sys,time,cv2,os
from multiprocessing import get_context
from embreex import rtcore_scene as rs
from embreex.mesh_construction import TriangleMesh
R=sys.argv[1];B=R+'/data/work/bake/';M=json.load(open(B+'meta.json'))
P=np.fromfile(B+'pos.f32','f4').reshape(-1,3,3);C=np.fromfile(B+'col.f32','f4').reshape(-1,3)
rng=np.random.default_rng(1);T=[];K=[]
for t in M['trees']:   # leaf canopy as loose cards
    n=int(min(260,50+t['r']**2*7));u=rng.normal(size=(n,3));u/=np.linalg.norm(u,axis=1,keepdims=True);u*=rng.random((n,1))**.4;h=t['h'];c=np.array([t['x'],t['z']+h*.62,-t['y']]);q=c+u*[t['r'],h*.36,t['r']]
    T.append(q[:,None]+rng.normal(size=(n,3,3))*.55);K.append(np.tile([.10,.16,.045],(n,1)))
V=np.concatenate([P,*T]).astype('f4');C=np.concatenate([C,*K]).astype('f4');N=np.cross(V[:,1]-V[:,0],V[:,2]-V[:,0]);N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-9
sky=cv2.imread(R+'/web/public/ph/sky2.hdr',-1)[...,::-1]*np.array([1.03,.955,1.],'f4');sky=sky.clip(0,60);sky=cv2.resize(sky,(512,256),interpolation=cv2.INTER_AREA)*M['env'];phi=M['sky']['phi'];SD=np.array(M['sd'],'f4');SUN=np.array(M['sun'],'f4');hz=np.array(M['sky']['fog'])*.5
def Lsky(d):
    th=np.arctan2(d[:,2],d[:,0])+phi;u=((th/(2*np.pi)+.5)%1*512).astype(int)%512;v=((.5-np.arcsin(d[:,1].clip(-1,1))/np.pi)*256).astype(int).clip(0,255);L=sky[v,u];return np.where(d[:,1:2]<0,hz,L)
E0,N1,S,NX,NZ,NL=-170,1610,3.,392,352,7
ly=lambda l:1.6*1.62**l-1.9
X,Z=E0+S*(np.arange(NX)+.5),-N1+S*(np.arange(NZ)+.5);Q=np.stack(np.meshgrid(ly(np.arange(NL)),Z,X,indexing='ij'),-1)[...,::-1].reshape(-1,3).astype('f4')
NR=96;i=np.arange(NR)+.5;ph=np.pi*(1+5**.5)*i;y=1-2*i/NR;DD=np.stack([np.cos(ph)*np.sqrt(1-y*y),y,np.sin(ph)*np.sqrt(1-y*y)],1).astype('f4')
G=None;scene=None
def init(prev):
    global scene,G;scene=rs.EmbreeScene();TriangleMesh(scene,V);G=prev
def look(p,n):  # irradiance from the previous pass at p for normal n
    a=np.clip((p[:,0]-E0)/S-.5,0,NX-1.01);b=np.clip((p[:,2]+N1)/S-.5,0,NZ-1.01);l=np.clip(np.log(np.maximum(p[:,1]+1.9,.1)/1.6)/np.log(1.62),0,NL-1.01)
    c=G[l.round().astype(int),b.round().astype(int),a.round().astype(int)];return np.maximum(c[:,0]+(c[:,1:]*n[:,:,None]).sum(1),0)
def job(r):
    a,b=r;p=Q[a:b];k=len(p);rot=rng.random(k)*0;o=np.repeat(p,NR,0);d=np.tile(DD,(k,1));j=np.repeat(np.random.default_rng(a).random(k)*2*np.pi,NR);c,s=np.cos(j),np.sin(j);d=np.stack([d[:,0]*c-d[:,2]*s,d[:,1],d[:,0]*s+d[:,2]*c],1).astype('f4')
    q=scene.run(o,d,query='INTERSECT',output=1);h=q['primID'];t=q['tfar'];hit=h>=0;L=np.zeros((k*NR,3),'f4');L[~hit]=Lsky(d[~hit])
    f=h[hit];dd=d[hit];n=N[f];back=(n*dd).sum(1)>0;n=np.where(back[:,None],-n,n);x=o[hit]+dd*t[hit][:,None]+n*.04;ndl=(n@SD).clip(0);E=np.zeros((len(f),3),'f4');w=ndl>0;occ=scene.run(x[w].astype('f4'),np.tile(SD,(w.sum(),1)).astype('f4'),query='OCCLUDED');E[w]=(SUN*ndl[w][:,None])*(occ<0)[:,None]
    if G is not None:E+=look(x+n*1.2,n)
    L[hit]=E*C[f]/np.pi
    L=np.minimum(L,30).reshape(k,NR,3);D=d.reshape(k,NR,3);inside=((t.reshape(k,NR)<60)&hit.reshape(k,NR)&(np.where(hit,((N[h]*d).sum(1)>0),False)).reshape(k,NR)).mean(1)
    # irradiance SH L1: E(n)=pi*mean(L) + 2pi*mean(L d).n  (uniform sphere sampling, cosine convolved)
    a0=np.pi*L.mean(1);a1=2*np.pi*np.einsum('kri,krc->kic',D,L)/NR
    dn=(hit.reshape(k,NR)&(t.reshape(k,NR)<.35)).mean(1);return a,np.concatenate([a0[:,None],a1],1).astype('f4'),dn.astype('f4')
if __name__=='__main__':
    t=time.time();prev=None;n=len(Q);print('tris',len(V),'probes',n,flush=True);ctx=get_context('fork')
    for it in range(2):
        with ctx.Pool(12,init,(prev,)) as pool:res=pool.map(job,[(a,min(n,a+4000)) for a in range(0,n,4000)],1)
        g=np.concatenate([r[1] for r in res]).reshape(NL,NZ,NX,4,3);prev=g;print('pass',it,round(time.time()-t),'s mean',g[2,:,:,0].mean((0,1)).round(3),flush=True)
    # probes inside buildings: borrow from open neighbours
    lum=g[...,0,:].sum(-1);bad=lum<np.percentile(lum,40)*.12
    for _ in range(4):
        w=(~bad).astype('f4');num=np.zeros_like(g);den=np.zeros_like(w)
        for dz in(-1,0,1):
            for dx in(-1,0,1):num+=np.roll(g*w[...,None,None],(dz,dx),(1,2));den+=np.roll(w,(dz,dx),(1,2))
        f=bad&(den>0);g[f]=num[f]/den[f][:,None,None];bad&=~f
    out=np.ones((3,NL,NZ,NX,4),'f2')
    for c in range(3):out[c]=g[...,:,c]
    out.tofile(R+'/web/public/gi.bin');op=np.einsum('i,ic->c',np.ones(1),np.zeros((1,3)))
    D=DD.astype('f4');L=Lsky(D);a0=np.pi*L.mean(0);a1=2*np.pi*np.einsum('ri,rc->ic',D,L)/NR
    json.dump(dict(e0=E0,n1=N1,s=S,nx=NX,nz=NZ,nl=NL,open=np.vstack([a0,a1]).round(4).tolist()),open(R+'/web/public/gi.json','w'));print('open sky',a0,a1.round(2).tolist())
    v=np.clip(g[1][...,0,:]/np.percentile(g[1][...,0,:],99),0,1)**(1/2.2)*255;cv2.imwrite(R+'/data/work/gi.jpg',cv2.resize(v[...,::-1].astype('u1'),None,fx=3,fy=3))
