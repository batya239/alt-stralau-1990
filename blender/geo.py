"""Mesh builder in a local house frame: x along the wall (to the right for a viewer in front), y into the house, z up."""
import bpy,math,random,numpy as np
from mathutils import Matrix,Vector
LITE=False
class G:
    def __init__(s):s.m={}
    def add(s,mat,V,F):
        q=s.m.setdefault(mat,[[],[]]);n=len(q[0]);q[0]+=[tuple(v) for v in V];q[1]+=[tuple(i+n for i in f) for f in F]
    def poly(s,mat,V):s.add(mat,V,[range(len(V))])
    def box(s,mat,x0,x1,y0,y1,z0,z1,rot=0,c=None):
        V=[(x,y,z) for z in(z0,z1) for x,y in((x0,y0),(x1,y0),(x1,y1),(x0,y1))]
        if rot:
            cx,cy=c or((x0+x1)/2,(y0+y1)/2);C,S=math.cos(rot),math.sin(rot);V=[(cx+(x-cx)*C-(y-cy)*S,cy+(x-cx)*S+(y-cy)*C,z) for x,y,z in V]
        s.add(mat,V,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
    def sweep(s,mat,prof,path,close=True):
        """profile [(out,z)] carried along a ground path [(x,y)]; out is to the right-hand (street) side; corners mitred"""
        n=len(path);k=len(prof);V=[];d=[]
        for i in range(n-1):
            a,b=path[i],path[i+1];l=math.dist(a,b) or 1e-9;d.append(((b[0]-a[0])/l,(b[1]-a[1])/l))
        for i,p in enumerate(path):
            u=d[max(0,i-1)];v=d[min(n-2,i)];nu=(u[1],-u[0]);nv=(v[1],-v[0]);m=(nu[0]+nv[0],nu[1]+nv[1]);l2=m[0]**2+m[1]**2;f=2/l2 if l2>.2 else 1
            for o,z in prof:V.append((p[0]+m[0]*f*o,p[1]+m[1]*f*o,z))
        F=[(i*k+j,(i+1)*k+j,(i+1)*k+(j+1)%k,i*k+(j+1)%k) for i in range(n-1) for j in range(k)]
        if close:F+=[tuple(range(k)),tuple((n-1)*k+j for j in reversed(range(k)))]
        s.add(mat,V,F)
    def tube(s,mat,pts,r,n=10):
        P=[Vector(p) for p in pts];V=[];R=r if isinstance(r,(list,tuple)) else [r]*len(P);up=None
        for i,p in enumerate(P):
            t=(P[min(i+1,len(P)-1)]-P[max(i-1,0)]).normalized()
            if up is None:up=t.orthogonal().normalized()
            a=(up-t*up.dot(t)).normalized();up=a;b=t.cross(a)
            for j in range(n):V.append(p+(a*math.cos(j/n*6.28319)+b*math.sin(j/n*6.28319))*R[i])
        F=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(len(P)-1) for j in range(n)]+[tuple(reversed(range(n))),tuple((len(P)-1)*n+j for j in range(n))]
        s.add(mat,V,F)
    def ball(s,mat,c,rx,ry,rz,n=10,m=6):
        V=[(c[0],c[1],c[2]-rz)]+[(c[0]+rx*math.cos(a)*math.cos(e),c[1]+ry*math.sin(a)*math.cos(e),c[2]+rz*math.sin(e)) for e in[(-.5+(i+1)/(m+1))*math.pi for i in range(m)] for a in[j/n*2*math.pi for j in range(n)]]+[(c[0],c[1],c[2]+rz)]
        F=[(0,1+(j+1)%n,1+j) for j in range(n)]+[(1+i*n+j,1+i*n+(j+1)%n,1+(i+1)*n+(j+1)%n,1+(i+1)*n+j) for i in range(m-1) for j in range(n)]+[(len(V)-1,1+(m-1)*n+j,1+(m-1)*n+(j+1)%n) for j in range(n)]
        s.add(mat,V,F)
    def wall(s,x0,x1,z0,z1,holes,mat,y=0,rev=.2,revmat=None,frame=None):
        """flat wall with rectangular openings (x centre, z bottom, w, h, arch rise) and their reveals; mat may be a function of z"""
        T=frame or(lambda x,yy,z:(x,yy,z));H=[(a-w/2,a+w/2,z,z+h,r) for a,z,w,h,r in holes]
        X=sorted({round(v,4) for v in[x0,x1]+[q for h in H for q in h[:2]] if x0<=v<=x1});Z=sorted({round(v,4) for v in[z0,z1]+[q for h in H for q in h[2:4]]+(s.zcut if hasattr(s,'zcut') else []) if z0<=v<=z1})
        for a,b in zip(X,X[1:]):
            for c,d in zip(Z,Z[1:]):
                p,q=(a+b)/2,(c+d)/2
                if any(h[0]<p<h[1] and h[2]<q<h[3] for h in H):continue
                m=mat(q) if callable(mat) else mat;s.poly(m,[T(a,y,c),T(b,y,c),T(b,y,d),T(a,y,d)])
        for a,b,c,d,r in H:
            m=revmat or(mat((c+d)/2) if callable(mat) else mat);e=y+rev;k=d-r
            for P in([(a,c),(b,c)],[(b,c),(b,k)],[(a,k),(a,c)]):s.poly(m,[T(P[0][0],y,P[0][1]),T(P[0][0],e,P[0][1]),T(P[1][0],e,P[1][1]),T(P[1][0],y,P[1][1])])
            if r<=0:s.poly(m,[T(b,y,d),T(b,e,d),T(a,e,d),T(a,y,d)]);continue
            w=(b-a)/2;R=(w*w+r*r)/(2*r);cz=d-R;A=math.asin(min(1,w/R)) if r<=w else math.pi-math.asin(w/R);C=[((a+b)/2+R*math.sin(t),cz+R*math.cos(t)) for t in[-A+2*A*i/16 for i in range(17)]]
            m2=mat(d) if callable(mat) else mat
            for i in range(16):
                p,q=C[i],C[i+1];s.poly(m2,[T(p[0],y,p[1]),T(q[0],y,q[1]),T(q[0],y,d),T(p[0],y,d)]);s.poly(m,[T(p[0],y,p[1]),T(p[0],e,p[1]),T(q[0],e,q[1]),T(q[0],y,q[1])])
    def tiles(s,mat,a,b,c,d,rng,w=.18,ex=.165,ov=.40,tk=.014):
        """beaver-tail tiles on the plane a-b (eaves, left to right) to d-c (top); trapezoids allowed"""
        a,b,c,d=map(Vector,(a,b,c,d));up=((d+c)/2-(a+b)/2);L=up.length;n=(b-a).cross(d-a if (d-a).length>.01 else c-a).normalized();rows=max(1,int(L/ex));ex=L/rows
        for i in range(rows+1):
            f=i/rows*.995;p,q=a.lerp(d,f),b.lerp(c,f);l=(q-p).length
            if l<w*.6:continue
            x=(q-p)/l;y=(up-x*up.dot(x)).normalized();N=max(1,round(l/w));ww=l/N
            for j in range(N+(i%2)):
                x0=max(0,(j-(.5 if i%2 else 0))*ww);x1=min(l,(j+(.5 if i%2 else 1))*ww)
                if x1-x0<.03:continue
                g=.003;cw=x1-x0-g;o=p+x*(x0+g/2)+y*rng.uniform(-.006,.006);h=min(ov,(1-f)*L+.03);li=.026+rng.uniform(-.003,.004);t0=n*(li);t1=n*.006;sk=rng.uniform(-.004,.004)
                B=[(0,.05),(.12,.018),(.32,.002),(.5,0),(.68,.002),(.88,.018),(1,.05)] if cw>.12 else[(0,.02),(1,.02)]
                f2=min(1,f+h/L);P2,Q2=a.lerp(d,f2),b.lerp(c,f2);lo_,hi_=(P2-p).dot(x),(Q2-p).dot(x);cl=lambda v:min(max(v,lo_),hi_);top=[o+x*(u*cw)+y*(v+sk*u)+t0+n*tk for u,v in B]+[o+x*(cl(x0+cw)-x0)+y*h+t1+n*tk,o+x*(cl(x0)-x0)+y*h+t1+n*tk];bot=[v-n*tk for v in top[:len(B)]];k=len(top);m=len(B)
                s.add(mat,top+bot,[tuple(range(k))]+[(i_,k+i_,k+i_+1,i_+1) for i_ in range(m-1)]+[(0,k-1,k),(m-1,k+m-1,m)])
    def make(s,name,M,mats,bevel=0,coll=None,smooth=()):
        out=[]
        for k,(V,F) in s.m.items():
            me=bpy.data.meshes.new(name+' '+k);me.from_pydata(V,[],F);me.materials.append(mats[k]);o=bpy.data.objects.new(name+' '+k,me);o.matrix_world=M;(coll or bpy.context.scene.collection).objects.link(o)
            if LITE:
                w=o.modifiers.new('w','WELD');w.merge_threshold=.0008;out.append(o)
                if k=='sculpt':r=o.modifiers.new('r','REMESH');r.mode='VOXEL';r.voxel_size=.022;r.use_smooth_shade=True;t=o.modifiers.new('s','SMOOTH');t.iterations=2;d=o.modifiers.new('d','DECIMATE');d.ratio=.3
                continue
            if k=='sculpt':
                r=o.modifiers.new('r','REMESH');r.mode='VOXEL';r.voxel_size=.011;r.use_smooth_shade=True;t=o.modifiers.new('s','SMOOTH');t.iterations=3;t.factor=.5
            if k in smooth:me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
            bw=bevel.get(k,0) if isinstance(bevel,dict) else bevel
            if bw:
                w=o.modifiers.new('w','WELD');w.merge_threshold=.0005;b=o.modifiers.new('b','BEVEL');b.width=bw;b.segments=2;b.limit_method='ANGLE';b.angle_limit=math.radians(40);b.use_clamp_overlap=True;b.harden_normals=False
            out.append(o)
        return out
