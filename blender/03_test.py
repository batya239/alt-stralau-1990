"""quick look: Blender -b <houses.blend> -P 03_test.py -- <out prefix> <samples> [x,y,z,tx,ty,tz,lens ...]"""
import bpy,sys,math
from mathutils import Vector
o,sm,*cs=sys.argv[sys.argv.index('--')+1:];S=bpy.context.scene;S.render.engine='CYCLES';p=bpy.context.preferences.addons['cycles'].preferences;p.compute_device_type='METAL';p.get_devices()
for d in p.devices:d.use=d.type=='METAL'
S.cycles.device='GPU';S.cycles.samples=int(sm);S.cycles.use_denoising=True;S.render.resolution_x=1500;S.render.resolution_y=1000;S.view_settings.view_transform='AgX'
if not S.world:S.world=bpy.data.worlds.new('w')
S.world.use_nodes=True;t=S.world.node_tree;t.nodes.clear();k=t.nodes.new('ShaderNodeTexSky');b=t.nodes.new('ShaderNodeBackground');u=t.nodes.new('ShaderNodeOutputWorld');t.links.new(k.outputs[0],b.inputs[0]);t.links.new(b.outputs[0],u.inputs[0]);print('sky types',[e.identifier for e in k.bl_rna.properties['sky_type'].enum_items])
k.sun_elevation=math.radians(38);k.sun_rotation=math.radians(118);b.inputs[1].default_value=.12
if not bpy.data.objects.get('gr'):bpy.ops.mesh.primitive_plane_add(size=400,location=(80,1350,.55));bpy.context.object.name='gr'
c=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',c);S.collection.objects.link(co);S.camera=co
for i,q in enumerate(cs):
    x=list(map(float,q.split(',')));co.location=x[:3];co.rotation_euler=(Vector(x[3:6])-Vector(x[:3])).to_track_quat('-Z','Y').to_euler();c.lens=x[6];S.render.filepath=f'{o}{i}.jpg';S.render.image_settings.file_format='JPEG';bpy.ops.render.render(write_still=True)
