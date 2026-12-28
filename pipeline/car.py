# car.py in.glb out.glb length_m forward(+x|-x|+y|-y) maxtris [cutground]  -> +X forward, wheels on z=0, metres
import bpy,sys,math,mathutils
f,o,L,fw,mt=sys.argv[-5:];L=float(L);mt=int(mt)
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=f);s=bpy.context.scene
ms=[x for x in s.objects if x.type=='MESH'];bpy.context.view_layer.update()
for x in ms:
    M=x.matrix_world.copy();x.parent=None;x.data=x.data.copy();x.data.transform(M);x.matrix_world=mathutils.Matrix()
    if M.determinant()<0:x.data.flip_normals()
for x in list(s.objects):
    if x.type!='MESH':bpy.data.objects.remove(x)
bpy.ops.object.select_all(action='DESELECT')
for x in ms:x.select_set(True);x.animation_data_clear()
bpy.context.view_layer.objects.active=ms[0]
if len(ms)>1:bpy.ops.object.join()
a=bpy.context.view_layer.objects.active;me=a.data
rot={'+x':0,'-x':math.pi,'+y':-math.pi/2,'-y':math.pi/2}[fw];me.transform(mathutils.Matrix.Rotation(rot,4,'Z'))
import numpy as np
v=np.empty(len(me.vertices)*3,'f');me.vertices.foreach_get('co',v);v=v.reshape(-1,3);lo,hi=v.min(0),v.max(0);k=L/(hi[0]-lo[0])
me.transform(mathutils.Matrix.Scale(k,4)@mathutils.Matrix.Translation((-(lo[0]+hi[0])/2,-(lo[1]+hi[1])/2,-lo[2])))
n=sum(len(p.vertices)-2 for p in me.polygons)
if n>mt:
    m=a.modifiers.new('d','DECIMATE');m.ratio=mt/n;bpy.ops.object.modifier_apply(modifier='d')
ar={}
for p in a.data.polygons:ar[p.material_index]=ar.get(p.material_index,0)+p.area
print('CAR',o.split('/')[-1],n,'->',sum(len(p.vertices)-2 for p in a.data.polygons),'dims',[round(float(q),2) for q in (hi-lo)*k])
for i,m in enumerate(a.data.materials):
    if not m or not m.use_nodes:continue
    b=next((q for q in m.node_tree.nodes if q.type=='BSDF_PRINCIPLED'),None);c=[round(q,2) for q in b.inputs['Base Color'].default_value[:3]] if b else None
    t=[l.from_node.image.size[:] for l in b.inputs['Base Color'].links if l.from_node.type=='TEX_IMAGE'] if b else ''
    if ar.get(i,0)>.05:print('   ',i,m.name[:28],c,t,'a=%.2f'%ar[i],'alpha',round(b.inputs['Alpha'].default_value,2) if b else '','tr',round(b.inputs['Transmission Weight'].default_value,2) if b else '')
for im in bpy.data.images:
    if max(im.size)>1024:im.scale(int(im.size[0]*1024/max(im.size)),int(im.size[1]*1024/max(im.size)))
bpy.ops.export_scene.gltf(filepath=o,export_format='GLB',export_image_format='AUTO',use_selection=False,export_animations=False,export_yup=True)
