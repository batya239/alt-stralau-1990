"""Terrain, streets and planting of the whole peninsula. x east, y north, z = height above 34 m (as in the house files)."""
import bpy,math,random,json,numpy as np
from mathutils import Matrix,Vector
from geo import G
import mats,street
from street import U,VV,VC,U0,U1,WF,EF
uv=lambda x,y:(x*U[0]+y*U[1],x*VV[0]+y*VV[1])
SM=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
# ---------------------------------------------------------------- numbers
def vnoise(x,y,seed=0):
    """smooth value noise 0..1"""
    x=np.asarray(x,float)+seed*17.31;y=np.asarray(y,float)-seed*9.7;i=np.floor(x).astype(np.int64);j=np.floor(y).astype(np.int64);a=x-i;b=y-j;a=a*a*(3-2*a);b=b*b*(3-2*b)
    def h(i,j):
        n=(i*374761393+j*668265263+seed*1274126177)&0xffffffff;n=((n^(n>>13))*1274126177)&0xffffffff;return((n^(n>>16))&0xffff)/65535.
    return(h(i,j)*(1-a)+h(i+1,j)*a)*(1-b)+(h(i,j+1)*(1-a)+h(i+1,j+1)*a)*b
def bank(z,lim,lvl,keep=None):
    """main.js: turn the staircase shoreline into a sloping bank, except next to buildings"""
    q=(z<lim).astype(float)
    for _ in range(3):
        o=q.copy();q[1:-1,1:-1]=(o[1:-1,1:-1]*4+(o[1:-1,:-2]+o[1:-1,2:]+o[:-2,1:-1]+o[2:,1:-1])*2+o[:-2,:-2]+o[:-2,2:]+o[2:,:-2]+o[2:,2:])/16
    t=lvl+(.5-q)*3.6;low=z<lim;r=np.where(low,t,np.minimum(z,t));k=(q<.02)|(q>.98);r=np.where(k,np.where(low,np.minimum(z,lvl-1.7),z),r)
    if keep is not None:r=np.where(~k&~low&keep,z,r)
    return r
class Grid:
    """raster over the map square; row 0 is the north edge"""
    def __init__(s,e0,n1,h,a):s.e0=e0;s.n1=n1;s.h=h;s.a=a
    def at(s,x,y):
        H,W=s.a.shape;u=np.clip((np.asarray(x,float)-s.e0)/s.h,0,W-1.001);v=np.clip((s.n1-np.asarray(y,float))/s.h,0,H-1.001);i=u.astype(int);j=v.astype(int);a=u-i;b=v-j;z=s.a
        return(z[j,i]*(1-a)+z[j,i+1]*a)*(1-b)+(z[j+1,i]*(1-a)+z[j+1,i+1]*a)*b
    def near(s,x,y):
        H,W=s.a.shape;i=np.clip(np.round((np.asarray(x,float)-s.e0)/s.h).astype(int),0,W-1);j=np.clip(np.round((s.n1-np.asarray(y,float))/s.h).astype(int),0,H-1);return s.a[j,i]
def inring(x,y,r):
    c=np.zeros(np.shape(x),bool);n=len(r)
    for i in range(n):
        a,b=r[i],r[i-1]
        if a[1]!=b[1]:c^=((a[1]>y)!=(b[1]>y))&(x<(b[0]-a[0])*(y-a[1])/(b[1]-a[1])+a[0])
    return c
def dring(x,y,r):
    d=np.full(np.shape(x),1e9)
    for i in range(len(r)):
        a,b=r[i],r[i-1];vx,vy=b[0]-a[0],b[1]-a[1];l=vx*vx+vy*vy or 1e-9;t=np.clip(((x-a[0])*vx+(y-a[1])*vy)/l,0,1);d=np.minimum(d,np.hypot(x-a[0]-t*vx,y-a[1]-t*vy))
    return d
def strip(L,gz):
    """main.js strips(): centre line every 2.5 m, smoothed, with left normal n, length d, height zc"""
    P=[]
    for a,b in zip(L,L[1:]):n=math.ceil(math.dist(a,b)/2.5);P+=[(a[0]+(b[0]-a[0])*k/n,a[1]+(b[1]-a[1])*k/n) for k in range(n)]
    P=np.array(P+[tuple(L[-1])],float)
    for _ in range(6):P[1:-1]=(P[:-2]+2*P[1:-1]+P[2:])/4
    T=np.empty_like(P);T[1:-1]=P[2:]-P[:-2];T[0]=P[1]-P[0];T[-1]=P[-1]-P[-2];T/=np.linalg.norm(T,axis=1)[:,None];N=np.stack([-T[:,1],T[:,0]],1);d=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))])
    z=np.max([gz(*(P+N*o).T) for o in(0,4,-4)],axis=0)
    for _ in range(30):z[1:-1]=(z[:-2]+2*z[1:-1]+z[2:])/4
    return dict(p=P,n=N,d=d,z=z)
def dline(E,x,y):
    x,y=np.atleast_1d(x),np.atleast_1d(y);out=np.empty(len(x));P=E['p']
    for i in range(0,len(x),20000):out[i:i+20000]=np.sqrt(((x[i:i+20000,None]-P[None,:,0])**2+(y[i:i+20000,None]-P[None,:,1])**2).min(1))
    return out
def contour(A,g,level,mask=None):
    """iso lines of raster A as lists of points, smaller values on the right"""
    a=A-level;a=np.where(a==0,1e-6,a);s=a>0;H,W=a.shape;c=s[:-1,:-1]*1+s[:-1,1:]*2+s[1:,1:]*4+s[1:,:-1]*8;ok=(c>0)&(c<15)
    if mask is not None:ok&=mask[:-1,:-1]
    J,I=np.nonzero(ok);C=c[J,I];e=[2*(J*W+I),2*(J*W+I+1)+1,2*((J+1)*W+I),2*(J*W+I)+1]   # top, right, bottom, left
    T={1:[(3,0)],2:[(0,1)],3:[(3,1)],4:[(1,2)],5:[(3,2),(1,0)],6:[(0,2)],7:[(3,2)],8:[(2,3)],9:[(2,0)],10:[(0,3),(2,1)],11:[(2,1)],12:[(1,3)],13:[(1,0)],14:[(0,3)]};nx={}
    for k,L in T.items():
        m=C==k
        for p,q in L:nx.update(zip(e[p][m].tolist(),e[q][m].tolist()))
    def pt(k):
        j,i=divmod(k>>1,W)
        if k&1:t=a[j,i]/(a[j,i]-a[j+1,i]);return(g.e0+i*g.h,g.n1-(j+t)*g.h)
        t=a[j,i]/(a[j,i]-a[j,i+1]);return(g.e0+(i+t)*g.h,g.n1-j*g.h)
    starts=set(nx)-set(nx.values());out=[]
    for closed in(0,1):
        for k in(list(starts) if not closed else list(nx)):
            if k not in nx:continue
            L=[k]
            while L[-1] in nx:L.append(nx.pop(L[-1]))
            if len(L)>4:out.append(np.array([pt(q) for q in L]))
    return out
def walk(P,step,q=None,var=0):
    """points along a polyline: centre x, y, direction, length of the piece"""
    d=np.concatenate([[0],np.cumsum(np.hypot(*np.diff(P,axis=0).T))]);L=d[-1]
    if L<step*.6:return np.zeros((0,4))
    if var:
        l=q.uniform(1-var,1+var,int(L/step*1.5)+4)*step;c=np.cumsum(l);n=max(1,int(np.searchsorted(c,L)));l=l[:n]*L/c[n-1]
    else:n=max(1,round(L/step));l=np.full(n,L/n)
    c=np.concatenate([[0],np.cumsum(l)]);f=lambda s:np.stack([np.interp(s,d,P[:,0]),np.interp(s,d,P[:,1])],1);a,b=f(c[:-1]),f(c[1:]);m=(a+b)/2;return np.column_stack([m,np.arctan2(b[:,1]-a[:,1],b[:,0]-a[:,0]),l])
def isomesh(A,g):
    """polygons of the area A<0, cut exactly along the zero line -> xy, faces (list of index arrays)"""
    a=np.where(A==0,1e-6,A);s=a<0;H,W=a.shape;n=s[:-1,:-1]*1+s[:-1,1:]+s[1:,1:]+s[1:,:-1];id=np.arange(H*W).reshape(H,W);J,I=np.nonzero(n==4);F=[np.stack([id[J+1,I],id[J+1,I+1],id[J,I+1],id[J,I]],1)];X=[];ex={};poly={}
    J,I=np.nonzero((n>0)&(n<4))
    for j,i in zip(J.tolist(),I.tolist()):
        c=[(j+1,i),(j+1,i+1),(j,i+1),(j,i)];o=[]
        for k in range(4):
            p,q=c[k],c[(k+1)%4]
            if a[p]<0:o.append(p[0]*W+p[1])
            if (a[p]<0)!=(a[q]<0):
                e=(min(p,q),max(p,q))
                if e not in ex:t=a[e[0]]/(a[e[0]]-a[e[1]]);ex[e]=H*W+len(X);X.append((g.e0+(e[0][1]+(e[1][1]-e[0][1])*t)*g.h,g.n1-(e[0][0]+(e[1][0]-e[0][0])*t)*g.h))
                o.append(ex[e])
        if len(o)>2:poly.setdefault(len(o),[]).append(o)
    F+=[np.array(v) for v in poly.values()];F=[f for f in F if len(f)];used=np.unique(np.concatenate([f.ravel() for f in F]));re=np.full(H*W+len(X)+1,-1);re[used]=np.arange(len(used));k=used[used<H*W];xy=np.stack([g.e0+(k%W)*g.h,g.n1-(k//W)*g.h],1);b=used[used>=H*W]-H*W
    return np.concatenate([xy,np.array(X).reshape(-1,2)[b]]),[re[f] for f in F]
# ---------------------------------------------------------------- Blender objects
def fastmesh(name,V,F,mat,smooth=True,midx=None):
    me=bpy.data.meshes.new(name);V=np.asarray(V,np.float32);F=[np.asarray(f) for f in(F if isinstance(F,list) else [F]) if len(f)];L=np.concatenate([f.ravel() for f in F]).astype(np.int32);n=np.concatenate([np.full(len(f),f.shape[1]) for f in F]);st=np.concatenate([[0],np.cumsum(n)[:-1]]).astype(np.int32)
    me.vertices.add(len(V));me.vertices.foreach_set('co',V.ravel());me.loops.add(len(L));me.loops.foreach_set('vertex_index',L);me.polygons.add(len(n));me.polygons.foreach_set('loop_start',st)
    for m in(mat if isinstance(mat,(list,tuple)) else [mat]):me.materials.append(m)
    if midx is not None:me.polygons.foreach_set('material_index',np.asarray(midx,np.int32))
    me.update(calc_edges=True);me.polygons.foreach_set('use_smooth',np.full(len(n),smooth));return me
def link(C,name,me,loc=(0,0,0),rot=(0,0,0)):o=bpy.data.objects.new(name,me);o.location=loc;o.rotation_euler=rot;C.objects.link(o);return o
def libcoll(name,meshes):
    """hidden collection of source shapes; order = index used by scatter()"""
    c=bpy.data.collections.new('lib '+name)
    for i,m in enumerate(meshes):c.objects.link(bpy.data.objects.new(f'lib {name} {i:02d}',m))
    return c
def nodes(coll):
    t=bpy.data.node_groups.new('scatter '+coll.name,'GeometryNodeTree');t.interface.new_socket('Geometry',in_out='INPUT',socket_type='NodeSocketGeometry');t.interface.new_socket('Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry');N=t.nodes.new;L=t.links.new
    a,z=N('NodeGroupInput'),N('NodeGroupOutput');p=N('GeometryNodeMeshToPoints');i=N('GeometryNodeInstanceOnPoints');c=N('GeometryNodeCollectionInfo');c.inputs['Collection'].default_value=coll;c.inputs['Separate Children'].default_value=True;c.inputs['Reset Children'].default_value=True
    def at(nm,ty):x=N('GeometryNodeInputNamedAttribute');x.data_type=ty;x.inputs['Name'].default_value=nm;return x.outputs['Attribute']
    e=N('FunctionNodeEulerToRotation');L(at('r','FLOAT_VECTOR'),e.inputs[0]);L(a.outputs[0],p.inputs['Mesh']);L(p.outputs[0],i.inputs['Points']);L(c.outputs[0],i.inputs['Instance']);i.inputs['Pick Instance'].default_value=True;L(at('k','INT'),i.inputs['Instance Index']);L(e.outputs[0],i.inputs['Rotation']);L(at('s','FLOAT_VECTOR'),i.inputs['Scale']);L(i.outputs[0],z.inputs[0]);return t
def scatter(C,name,coll,P,R,S,K):
    """instances of coll's objects: position, euler angles, scale (n or n x 3), index"""
    n=len(P)
    if not n:return None
    S=np.asarray(S,np.float32);S=np.repeat(S[:,None],3,1) if S.ndim==1 else S;me=bpy.data.meshes.new(name);me.vertices.add(n);me.vertices.foreach_set('co',np.asarray(P,np.float32).ravel())
    for k,ty,f,v in(('r','FLOAT_VECTOR','vector',R),('s','FLOAT_VECTOR','vector',S),('k','INT','value',K)):me.attributes.new(k,ty,'POINT').data.foreach_set(f,np.asarray(v,np.int32 if ty=='INT' else np.float32).ravel())
    o=link(C,name,me);o['scatter']=n;m=o.modifiers.new('scatter','NODES');m.node_group=nodes(coll);print(f'  {name}: {n} instances',flush=True);return o
def keep_points(o,k):
    """drop instances where k is False"""
    m=o.data;n=len(m.vertices);g={}
    for nm,f,t,w in(('position','vector',np.float32,3),('r','vector',np.float32,3),('s','vector',np.float32,3),('k','value',np.int32,1)):v=np.empty(n*w,t);m.attributes[nm].data.foreach_get(f,v);g[nm]=v.reshape(n,w)[k]
    me=bpy.data.meshes.new(m.name);me.vertices.add(int(k.sum()));me.vertices.foreach_set('co',g['position'].ravel());ty={'r':'FLOAT_VECTOR','s':'FLOAT_VECTOR','k':'INT'}
    for nm in ty:me.attributes.new(nm,ty[nm],'POINT').data.foreach_set('value' if nm=='k' else 'vector',g[nm].ravel())
    o.data=me;bpy.data.meshes.remove(m)
class Boxes:
    """collects boxes, cylinders and tubes by material; one mesh per material"""
    def __init__(s):s.g=G()
    def box(s,x,y,z,sx,sy,sz,rot,mat):s.g.box(mat,x-sx/2,x+sx/2,y-sy/2,y+sy/2,z-sz/2,z+sz/2,rot)
    def cyl(s,x,y,z,d,h,mat,n=10):s.g.tube(mat,[(x,y,z-h/2),(x,y,z+h/2)],d/2,n)
    def done(s,name,C,M,bevel=0):
        for k,(V,F) in s.g.m.items():
            by={}
            for f in F:by.setdefault(len(f),[]).append(f)
            o=link(C,f'{name} {k}',fastmesh(f'{name} {k}',V,[np.array(v) for v in by.values()],M[k],False))
            if bevel:b=o.modifiers.new('b','BEVEL');b.width=bevel;b.segments=2;b.limit_method='ANGLE';b.use_clamp_overlap=True
def gmesh(g,name,M):
    """one mesh with several materials from a geo.G"""
    V=[];F=[];mi=[]
    for i,(k,(v,f)) in enumerate(g.m.items()):n=len(V);V+=v;F+=[tuple(a+n for a in q) for q in f];mi+=[i]*len(f)
    me=bpy.data.meshes.new(name);me.from_pydata(V,[],F);[me.materials.append(M[k]) for k in g.m];me.polygons.foreach_set('material_index',mi);return me
def bevelled(me,w,seg=2):
    import bmesh;b=bmesh.new();b.from_mesh(me);bmesh.ops.remove_doubles(b,verts=b.verts,dist=1e-5);bmesh.ops.bevel(b,geom=b.edges[:],offset=w,segments=seg,profile=.6,affect='EDGES',clamp_overlap=True);b.to_mesh(me);b.free();return me
def joined(name,objs):
    """several meshes (each one material) as one"""
    V=[];F={};mi={};mt=[];n=0
    for me in objs:
        c=np.empty(len(me.vertices)*3,np.float32);me.vertices.foreach_get('co',c);V.append(c.reshape(-1,3));lt=np.empty(len(me.polygons),np.int32);me.polygons.foreach_get('loop_total',lt);ls=np.empty(len(me.polygons),np.int32);me.polygons.foreach_get('loop_start',ls);vi=np.empty(len(me.loops),np.int32);me.loops.foreach_get('vertex_index',vi);k=len(mt);mt.append(me.materials[0])
        for t in np.unique(lt):s=ls[lt==t];F.setdefault(int(t),[]).append(vi[s[:,None]+np.arange(t)]+n);mi.setdefault(int(t),[]).append(np.full(len(s),k))
        n+=len(me.vertices)
    return fastmesh(name,np.concatenate(V),[np.concatenate(v) for v in F.values()],mt,True,np.concatenate([np.concatenate(mi[t]) for t in F]))
def turf(name,seed,mat,dry,n=430,R=.72,h=.16,w=.0032):
    """a round patch of grass blades, thinner at the rim"""
    q=np.random.default_rng(seed);r=R*q.random(n)**.62;a=q.random(n)*6.283;c=np.stack([np.cos(a)*r,np.sin(a)*r,np.zeros(n)],1);l=q.random(n)*6.283;H=h*(.35+.75*q.random(n))*(1.1-.5*r/R);b=H*(.15+.7*q.random(n));f=q.random(n)*6.283;W=w*(.7+.7*q.random(n));d=np.stack([np.cos(l),np.sin(l),0*l],1);x=np.stack([np.cos(f),np.sin(f),0*f],1);V=[]
    for t,s,k in((0,-1,1),(0,1,1),(.45,-1,.85),(.45,1,.85),(.8,-1,.5),(.8,1,.5),(1,0,0)):V.append(c+d*(b*t*t)[:,None]+x*(s*W*k)[:,None]+np.stack([0*H,0*H,H*(t-.15*t*t)-.01],1))
    i=np.arange(n)[:,None];F4=np.concatenate([i+n*np.array([[0,1,3,2]]),i+n*np.array([[2,3,5,4]])]);F3=i+n*np.array([[4,5,6]]);m=(q.random(n)<.12).astype(int);return fastmesh(name,np.concatenate(V),[F4,F3],[mat,dry],True,np.concatenate([m,m,m]))
