"""Points where new parts (ramps, vestry, stairs) stand outside the building outlines at walking height.
Usage: Blender -b --factory-startup -P solids.py -- <project>; writes web/public/solids.json [[x,y],...] on a 0.8 m grid"""
import bpy,sys,json,numpy as np
from mathutils import Vector
P=sys.argv[-1];D=json.load(open(P+'/web/public/scene.json'));G=json.load(open(P+'/web/public/models/b/index.json'));Gd=D['ground'];B=[(b['id'],np.array([p[:2] for p in b['ring']],float)) for b in D['buildings']]
print({k:(v if not isinstance(v,list) else len(v)) for k,v in Gd.items()});N=int(round((Gd['e1']-Gd['e0'])/Gd['step']))+1 if 'e1' in Gd else int(len(Gd['z'])**.5);Z=np.array(Gd['z'],float).reshape(-1,N)
def gz(p):i=np.clip(((p[:,0]-Gd['e0'])/Gd['step']).round().astype(int),0,N-1);j=np.clip(((Gd['n1']-p[:,1])/Gd['step']).round().astype(int),0,len(Z)-1);return Z[j,i]-34
out={}
def inside(p,r,pad):
    c=np.zeros(len(p),bool);d=np.full(len(p),1e9)
    for a,b in zip(r,np.roll(r,-1,0)):
        with np.errstate(all='ignore'):c^=((a[1]>p[:,1])!=(b[1]>p[:,1]))&(p[:,0]<(b[0]-a[0])*(p[:,1]-a[1])/(b[1]-a[1])+a[0])
        v=b-a;t=np.clip(((p-a)@v)/max(v@v,1e-9),0,1);d=np.minimum(d,np.linalg.norm(p-a-t[:,None]*v,axis=1))
    return c|(d<pad)
for g in G:
    with bpy.data.libraries.load(f'{P}/blender/out/{g}_lite.blend') as (a,b):b.objects=a.objects
    for o in b.objects:
        if o is None or o.type!='MESH' or 'window' in o.name:continue
        me=o.data;n=len(me.polygons)
        if not n:continue
        me.calc_loop_triangles();c=np.empty(len(me.vertices)*3);me.vertices.foreach_get('co',c);M=np.array(o.matrix_basis);W=c.reshape(-1,3)@M[:3,:3].T+M[:3,3];t=np.empty(len(me.loop_triangles)*3,int);me.loop_triangles.foreach_get('vertices',t);T=W[t.reshape(-1,3)]
        h=T[:,:,2].max(1)-0;lo=T[:,:,2].min(1);z=gz(T[:,:,:2].mean(1));T=T[(h>z+.55)&(lo<z+1.4)]
        if not len(T):continue
        L=np.linalg.norm(T-np.roll(T,1,1),axis=2).max(1);pts=[]                      # sample each triangle, keep points between knee and chest
        for tri,l in zip(T,L):
            k=min(40,int(l/.5)+1);u,v=np.meshgrid(np.linspace(0,1,k+1),np.linspace(0,1,k+1));m=u+v<=1;u,v=u[m],v[m];pts.append(tri[0]+(tri[1]-tri[0])*u[:,None]+(tri[2]-tri[0])*v[:,None])
        p=np.concatenate(pts);z=gz(p[:,:2]);p=p[(p[:,2]>z+.55)&(p[:,2]<z+1.6)][:,:2]
        if not len(p):continue
        p=np.unique((p/.8).round().astype(int),axis=0)*.8;k=np.ones(len(p),bool)
        for i,r in B:
            if (r.min(0)-3<p.max(0)).all() and (r.max(0)+3>p.min(0)).all():k&=~inside(p,r,.55)
        for q in p[k]:out.setdefault(tuple(q.round(2)),o.name.split()[0])
from collections import Counter
print('POINTS',len(out),Counter(out.values()).most_common(40));json.dump([list(k) for k in out],open(P+'/web/public/solids.json','w'),separators=(',',':'))
