"""Import the walkable scene's export, cut out the old Krachtstrasse houses, save surroundings.blend.
Usage: Blender -b --factory-startup -P 01_surroundings.py -- <export.glb> <scene.json> <out.blend>"""
import bpy,sys,json,re,numpy as np,collections
from mathutils import Vector
glb,sj,out=sys.argv[sys.argv.index('--')+1:]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=glb)
D=json.load(open(sj));K={'s878','s869','s895','s1040','s945'};R=[b['ring'] for b in D['buildings'] if b['id'] in K]
def near(P,pad):
    m=np.zeros(len(P),bool)
    for r in R:
        A=np.array(r,float)[:,:2];c=np.zeros(len(P),bool);d=np.full(len(P),1e9)
        for i in range(len(A)):
            a,b=A[i],A[i-1];e=((a[1]>P[:,1])!=(b[1]>P[:,1]))&(P[:,0]<(b[0]-a[0])*(P[:,1]-a[1])/(b[1]-a[1]+1e-12)+a[0]);c^=e
            v=b-a;t=np.clip(((P-a)@v)/(v@v),0,1);d=np.minimum(d,np.linalg.norm(P-a-t[:,None]*v,axis=1))
        m|=c|(d<pad)
    return m
kill=0;names=collections.Counter()
for o in list(bpy.data.objects):
    if o.type!='MESH':continue
    n=o.name;names[re.sub(r'[\d.]+$','',n)[:22]]+=1
    if n.split()[0] in K:bpy.data.objects.remove(o);kill+=1;continue
    if re.match(r'[st]\d+ |ground|water|car|kerb|pave|road|Kracht|Alt|Bahr|Fried|Kynast|leaf|tree|bark|gutter|grass|plants',n):continue
    me=o.data;N=len(me.vertices);co=np.empty(N*3);me.vertices.foreach_get('co',co);M=np.array(o.matrix_world);W=co.reshape(-1,3)@M[:3,:3].T+M[:3,3]
    if W[:,0].min()>140 or W[:,0].max()<40:continue
    k=near(W[:,:2],1.9)&(W[:,2]>.3)
    if not k.any():continue
    if k.all():bpy.data.objects.remove(o);kill+=1;continue
    import bmesh;b=bmesh.new();b.from_mesh(me);b.verts.ensure_lookup_table();bmesh.ops.delete(b,geom=[b.verts[i] for i in np.nonzero(k)[0]],context='VERTS');b.to_mesh(me);b.free();print('cut',n,int(k.sum()))
print('removed',kill,'objects');print(names.most_common(90))
bpy.ops.wm.save_as_mainfile(filepath=out,compress=False)
