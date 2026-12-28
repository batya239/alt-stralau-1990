"""Setting plus all finished building files. Usage: Blender -b --factory-startup -P 21_all.py -- <project> <out.blend> [setting=<file>] [append] [blocks]
Links collection `houses` from out/<group>.blend (groups.json; missing files and *_lite skipped) and `Krachtstrasse` from houses.blend.
append = copy the buildings into the file; blocks = plain grey stand-ins for buildings that have no file yet (tests only)."""
import bpy,sys,os,json,time,numpy as np
P,out,*opt=sys.argv[sys.argv.index('--')+1:];sys.path.insert(0,P+'/blender');T0=time.time();fs=next((o[8:] for o in opt if o.startswith('setting=')),P+'/blender/out/setting.blend')
import setting_lib as L,mats
bpy.ops.wm.open_mainfile(filepath=os.path.abspath(fs));S=bpy.context.scene;GR=json.load(open(P+'/blender/groups.json'));B=json.load(open(P+'/web/public/scene.json'))['buildings'];have=set();ln='append' not in opt
def add(f,name,ids):
    with bpy.data.libraries.load(f,link=ln) as (a,b):
        if name not in a.collections:print('NOTE no collection',name,'in',f);return
        b.collections=[name]
    c=b.collections[0];S.collection.children.link(c);have.update(ids);print('LINKED' if ln else 'APPENDED',os.path.basename(f),name,len(c.all_objects),'objects',flush=True)
for g,ids in GR.items():
    if g=='kracht':continue                                       # those five come from houses.blend
    f=f'{P}/blender/out/{g}.blend'
    if os.path.exists(f):
        try:add(f,'houses',ids)
        except Exception as e:print('NOTE skipped',g,e)           # e.g. being written right now
    else:print('MISSING',g)
add(P+'/blender/houses.blend','Krachtstrasse',GR['kracht'])
# nothing of the setting may stand inside a building
R=[np.array([p[:2] for p in b['ring']],float) for b in B]
def inside(x,y,pad=.03):
    k=np.zeros(len(x),bool)
    for r in R:
        m=np.nonzero((x>r[:,0].min())&(x<r[:,0].max())&(y>r[:,1].min())&(y<r[:,1].max()))[0]
        if len(m):k[m]|=L.inring(x[m],y[m],r)&(L.dring(x[m],y[m],r)>pad)
    return k
C=bpy.data.collections['setting'];cut=0
for o in list(C.all_objects):
    if 'scatter' in o:
        n=len(o.data.vertices);c=np.empty(n*3,np.float32);o.data.vertices.foreach_get('co',c);c=c.reshape(-1,3).astype(float);k=inside(c[:,0],c[:,1])
        if k.any():cut+=int(k.sum());print('  cut',o.name,int(k.sum()));L.keep_points(o,~k)
    elif o.name.split('.')[0].startswith(('lamp','garden hut','barge','boat','car ','street tree')):
        if inside(np.array([o.matrix_world.translation.x]),np.array([o.matrix_world.translation.y]))[0]:bpy.data.objects.remove(o);cut+=1
print('removed inside outlines:',cut)
if 'blocks' in opt:
    m=mats.N('stand-in').pbr((.42,.38,.32),.9);V=[];F={}
    for b in B:
        if b['id'] in have:continue
        r=[tuple(p[:2]) for p in b['ring']];n=len(r);s=sum(r[k-1][0]*r[k][1]-r[k][0]*r[k-1][1] for k in range(n));r=r if s>0 else r[::-1];z=b['g']-34;o=len(V);V+=[(*p,z-.6) for p in r]+[(*p,z+b['eaves_h']) for p in r];F.setdefault(n,[]).append(range(o+n,o+2*n))
        for k in range(n):q=(k+1)%n;F.setdefault(4,[]).append((o+k,o+q,o+n+q,o+n+k))
    if V:c=bpy.data.collections.new('stand-ins');S.collection.children.link(c);L.link(c,'stand-ins',L.fastmesh('stand-ins',V,[np.array([list(f) for f in v]) for v in F.values()],m,False))
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(out));print('SAVED',out,round(os.path.getsize(out)/1e6),'MB, buildings',len(have),'of',len(B),round(time.time()-T0,1),'s')
