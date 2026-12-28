"""Build one group of buildings. Usage: Blender -b --factory-startup -P build.py -- <project> <group> <out.blend> [lite] [ids]
Group module g_<group>.py: IDS (list), build(c) and optionally materials() -> {key: Cycles material}, WEB {material NAME: browser spec}."""
import bpy,sys,json,time,importlib
P,grp,out,*ids=sys.argv[sys.argv.index('--')+1:];sys.path.insert(0,P+'/blender')
import mats,geo,house
geo.LITE='lite' in ids;ids=[i for i in ids if i!='lite']
bpy.ops.wm.read_factory_settings(use_empty=True);mats.setup(P);t0=time.time();g=importlib.import_module('g_'+grp)
class C:pass
c=C();c.P=P;c.lite=geo.LITE;c.M=mats.house()
if hasattr(g,'materials'):c.M.update(g.materials())
c.W=house.Win(c.M);c.D=json.load(open(P+'/web/public/scene.json'));c.B={b['id']:b for b in c.D['buildings']};c.C=bpy.data.collections.new('houses');bpy.context.scene.collection.children.link(c.C);c.ids=ids or list(g.IDS)
g.build(c);bpy.context.scene['ids']=json.dumps(list(g.IDS));bpy.context.scene['web']=json.dumps(getattr(g,'WEB',{}))
print('BUILT',grp,len(c.ids),'buildings',len(c.C.objects),'objects',sum(len(o.data.polygons) for o in c.C.objects if o.type=='MESH'),'polygons',round(time.time()-t0,1),'s');bpy.ops.wm.save_as_mainfile(filepath=out)
