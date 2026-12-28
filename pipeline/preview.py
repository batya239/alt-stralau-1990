# preview.py glb outpng : one quick Cycles preview per model
import bpy,sys,math,mathutils
f,o=sys.argv[-2:]
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=f)
s=bpy.context.scene;ms=[x for x in s.objects if x.type=='MESH'];bpy.context.view_layer.update()
P=[x.matrix_world@mathutils.Vector(c) for x in ms for c in x.bound_box]
a=mathutils.Vector([min(p[i] for p in P) for i in range(3)]);b=mathutils.Vector([max(p[i] for p in P) for i in range(3)]);c=(a+b)/2;r=(b-a).length/2
w=bpy.data.worlds.new('w');s.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.6,.7,.85,1)
l=bpy.data.lights.new('s','SUN');l.energy=3;l.angle=.02;L=bpy.data.objects.new('s',l);L.rotation_euler=(.9,0,.6);s.collection.objects.link(L)
cd=bpy.data.cameras.new('c');cd.clip_end=r*20;cd.clip_start=r/100;C=bpy.data.objects.new('c',cd);s.collection.objects.link(C);s.camera=C
d=mathutils.Vector((.75,-1,.4)).normalized();C.location=c+d*r*3;C.rotation_euler=d.to_track_quat('Z','Y').to_euler();cd.lens=60
s.render.engine='CYCLES';p=bpy.context.preferences.addons['cycles'].preferences;p.compute_device_type='METAL';p.get_devices();[setattr(x,'use',x.type=='METAL') for x in p.devices];s.cycles.device='GPU'
s.cycles.samples=24;s.cycles.use_denoising=True;s.render.resolution_x=480;s.render.resolution_y=320;s.render.filepath=o;s.render.image_settings.file_format='JPEG';s.view_settings.view_transform='AgX';bpy.ops.render.render(write_still=True)
print('DIM',f[-37:-29],[round(v,2) for v in (b-a)],len(ms),sum(len(m.data.polygons) for m in ms))
