"""Blender -b <scene.blend> -P 05_render.py -- <out dir> <width> <samples> [camera ...]"""
import bpy,sys,time
o,w,sm,*cs=sys.argv[sys.argv.index('--')+1:];S=bpy.context.scene;S.render.engine='CYCLES';p=bpy.context.preferences.addons['cycles'].preferences;p.compute_device_type='METAL';p.get_devices()
for d in p.devices:d.use=d.type=='METAL'
c=S.cycles;c.device='GPU';c.samples=int(sm);c.use_adaptive_sampling=True;c.adaptive_threshold=.012;c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE';c.max_bounces=10;c.diffuse_bounces=4;c.transparent_max_bounces=24;c.sample_clamp_indirect=6;S.render.resolution_x=int(w);S.render.resolution_y=int(int(w)*2/3);S.render.use_persistent_data=True
S.render.image_settings.file_format='PNG'
for n in cs or [x.name for x in bpy.data.objects if x.type=='CAMERA']:
    S.camera=bpy.data.objects[n];S.render.filepath=f'{o}/{n}.png';t=time.time();bpy.ops.render.render(write_still=True);print('RENDERED',n,round(time.time()-t),'s',flush=True)
