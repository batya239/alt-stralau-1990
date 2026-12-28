# ortho.py in.glb outprefix pxwidth : straight-on albedo + depth of the dominant wall of a scan
import bpy,sys,math,mathutils,numpy as np
f,o,W=sys.argv[-3:];W=int(W)
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=f);s=bpy.context.scene;bpy.context.view_layer.update()
ms=[x for x in s.objects if x.type=='MESH'];N=[];A=[];C=[]
for x in ms:
    M=np.array(x.matrix_world);me=x.data;n=len(me.polygons);a=np.empty(n,'f');me.polygons.foreach_get('area',a);q=np.empty(n*3,'f');me.polygons.foreach_get('normal',q);c=np.empty(n*3,'f');me.polygons.foreach_get('center',c)
    R=np.linalg.inv(M[:3,:3]).T;q=q.reshape(-1,3)@R.T;q/=np.linalg.norm(q,axis=1,keepdims=True)+1e-9;N.append(q);A.append(a);C.append(c.reshape(-1,3)@M[:3,:3].T+M[:3,3])
N=np.vstack(N);A=np.concatenate(A);C=np.vstack(C);k=abs(N[:,2])<.3;th=np.arctan2(N[k,1],N[k,0]);h,_=np.histogram(th,360,(-np.pi,np.pi),weights=A[k]);h=np.convolve(np.r_[h[-5:],h,h[:5]],np.ones(5),'same')[5:-5]
t=(h.argmax()+.5)/360*2*np.pi-np.pi;d=np.angle(np.exp(1j*(th-t)));w=abs(d)<.15;t+=np.average(d[w],weights=A[k][w])
n=np.array([math.cos(t),math.sin(t),0]);r=np.array([-n[1],n[0],0]);P=np.vstack([np.array([x.matrix_world@v.co for v in x.data.vertices]) for x in ms])
u=P@r;v=P[:,2];z=P@n;F=k&(N@n>.9);pl=np.average(C[F]@n,weights=A[F]);U=(u.min(),u.max());Vv=(v.min(),v.max());w,h=U[1]-U[0],Vv[1]-Vv[0]
cd=bpy.data.cameras.new('c');cd.type='ORTHO';cd.ortho_scale=max(w,h);C0=bpy.data.objects.new('c',cd);s.collection.objects.link(C0);s.camera=C0;D=z.max()-z.min()+1
C0.location=mathutils.Vector(r*(U[0]+U[1])/2+n*(z.max()+.5)+np.array([0,0,(Vv[0]+Vv[1])/2]));C0.rotation_euler=mathutils.Vector(n).to_track_quat('Z','Y').to_euler();cd.clip_end=D*3;cd.clip_start=.01
s.render.engine='CYCLES';p=bpy.context.preferences.addons['cycles'].preferences;p.compute_device_type='METAL';p.get_devices();[setattr(x,'use',x.type=='METAL') for x in p.devices];s.cycles.device='GPU';s.cycles.samples=16;s.cycles.use_denoising=False;s.cycles.max_bounces=0;s.cycles.transparent_max_bounces=0
s.render.resolution_x=W;s.render.resolution_y=max(4,round(W*h/w));s.view_settings.view_transform='Standard';s.render.film_transparent=True
for m in bpy.data.materials:
    T=m.node_tree;b=next((q for q in T.nodes if q.type=='BSDF_PRINCIPLED'),None);out=next((q for q in T.nodes if q.type=='OUTPUT_MATERIAL'),None)
    if not b:continue
    e=T.nodes.new('ShaderNodeEmission');e.name='E'
    L=b.inputs['Base Color'].links or b.inputs['Emission Color'].links
    if L:T.links.new(L[0].from_socket,e.inputs[0])
    else:e.inputs[0].default_value=b.inputs['Base Color'].default_value
    T.links.new(e.outputs[0],out.inputs[0])
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGBA';s.render.filepath=o+'_a.png';bpy.ops.render.render(write_still=True)
# depth: 0.5 = wall plane, +-R scan units
R=.12*h
for m in bpy.data.materials:
    T=m.node_tree;e=T.nodes.get('E')
    if not e:e=T.nodes.new('ShaderNodeEmission');T.links.new(e.outputs[0],next(q for q in T.nodes if q.type=='OUTPUT_MATERIAL').inputs[0])
    for l in list(e.inputs[0].links):T.links.remove(l)
    cn=T.nodes.new('ShaderNodeCameraData');mr=T.nodes.new('ShaderNodeMapRange');d0=z.max()+.5-pl;mr.inputs[1].default_value=d0+R;mr.inputs[2].default_value=d0-R;T.links.new(cn.outputs['View Z Depth'],mr.inputs[0]);T.links.new(mr.outputs[0],e.inputs[0])
s.view_settings.view_transform='Raw';s.render.image_settings.color_depth='16';s.render.filepath=o+'_d.png';bpy.ops.render.render(write_still=True)
print('ORTHO',o.split('/')[-1],'size',round(float(w),2),round(float(h),2),'R',round(float(R),3))
