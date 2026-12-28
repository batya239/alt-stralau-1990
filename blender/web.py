"""Light houses for the browser. Usage: Blender -b <group_lite.blend> -P web.py -- <out.glb>; also writes <out>.json (building ids, browser materials)
UVs are metres in each wall's own frame, so the browser can tile textures and place damage by height."""
import bpy,sys,json,numpy as np
out=sys.argv[-1];C=bpy.data.collections['houses'];dg=bpy.context.evaluated_depsgraph_get();new=[];by={}
def uvs(me):
    n=len(me.loops)
    if not n:return
    L=me.uv_layers.new(name='UVMap') if not me.uv_layers else me.uv_layers[0];co=np.empty(len(me.vertices)*3);me.vertices.foreach_get('co',co);co=co.reshape(-1,3);vi=np.empty(n,int);me.loops.foreach_get('vertex_index',vi);tot=np.empty(len(me.polygons),int);me.polygons.foreach_get('loop_total',tot);nr=np.empty(len(me.polygons)*3);me.polygons.foreach_get('normal',nr);a=np.abs(np.repeat(nr.reshape(-1,3),tot,0));p=co[vi];uv=np.stack([p[:,0],p[:,2]],1);k=(a[:,0]>a[:,1])&(a[:,0]>a[:,2]);uv[k]=p[k][:,[1,2]];k=(a[:,2]>=a[:,0])&(a[:,2]>a[:,1]*1.2);uv[k]=p[k][:,[0,1]];L.data.foreach_set('uv',uv.astype('f4').ravel())
seen=set()
for o in list(C.objects):
    if o.name.split()[2:3]==['window'] or ' window' in o.name:
        if o.data.name not in seen:seen.add(o.data.name);uvs(o.data)
        continue
    me=bpy.data.meshes.new_from_object(o.evaluated_get(dg));me.materials.clear() if False else None;uvs(me)
    m=(o.data.materials[0].name if o.data.materials else 'black');q=bpy.data.objects.new('kr '+m,me);q.matrix_world=o.matrix_world;C.objects.link(q);co=[q.matrix_world@__import__('mathutils').Vector(v) for v in (q.bound_box[0],q.bound_box[6])];by.setdefault((m,int((co[0].x+co[1].x)/2//130),int((co[0].y+co[1].y)/2//130)),[]).append(q)   # merged per 130 m square, so the browser can skip what is out of view
    bpy.data.objects.remove(o)
for m in bpy.data.materials:                                         # names only; the browser makes its own materials
    m.use_nodes=True;m.node_tree.nodes.clear();a=m.node_tree.nodes.new('ShaderNodeOutputMaterial');b=m.node_tree.nodes.new('ShaderNodeBsdfPrincipled');m.node_tree.links.new(b.outputs[0],a.inputs[0])
for (m,*_),L in by.items():
    with bpy.context.temp_override(active_object=L[0],selected_editable_objects=L,object=L[0],selected_objects=L):
        if len(L)>1:bpy.ops.object.join()
tri=0
for o in C.objects:tri+=sum(len(p.vertices)-2 for p in o.data.polygons)
print('objects',len(C.objects),'triangles',tri,{str(m):sum(len(p.vertices)-2 for p in L[0].data.polygons) for m,L in by.items()})
w=[o for o in C.objects if ' window' in o.name];print('windows',len(w),'kinds',len({o.data.name for o in w}))
bpy.ops.export_scene.gltf(filepath=out,export_format='GLB',export_gpu_instances=True,export_apply=False,export_draco_mesh_compression_enable=True,export_draco_mesh_compression_level=6,export_draco_position_quantization=16,export_draco_texcoord_quantization=14,export_yup=True,export_animations=False)
S=bpy.context.scene;json.dump(dict(ids=json.loads(S['ids']),mats=json.loads(S['web'])),open(out[:-4]+'.json','w'))
