"""Put houses, street and surroundings together. Usage: Blender -b --factory-startup -P 04_scene.py -- <project> <out.blend>"""
import bpy,sys,json,math,random,re,numpy as np
P,out=sys.argv[sys.argv.index('--')+1:];sys.path.insert(0,P+'/blender')
from mathutils import Matrix,Vector
import mats,street,geo
from street import XY,U,VV,VC
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;mats.setup(P)
with bpy.data.libraries.load(P+'/blender/surroundings.blend') as (a,b):b.objects=a.objects
sur=bpy.data.collections.new('surroundings');S.collection.children.link(sur)
for o in b.objects:
    if o:sur.objects.link(o)
with bpy.data.libraries.load(P+'/blender/houses.blend') as (a,b):b.collections=['Krachtstrasse']
S.collection.children.link(b.collections[0]);bpy.context.view_layer.update()
def wco(o):n=len(o.data.vertices);c=np.empty(n*3);o.data.vertices.foreach_get('co',c);m=np.array(o.matrix_world);return c.reshape(-1,3)@m[:3,:3].T+m[:3,3]
uv=lambda W:(W[:,0]*U[0]+W[:,1]*U[1],W[:,0]*VV[0]+W[:,1]*VV[1])
road=[o for o in sur.objects if o.type=='MESH' and o.name.startswith('Krachtstrasse')];W=np.concatenate([wco(o) for o in road]);u,v=uv(W);k=np.abs(v-VC)<4;pf=np.polyfit(u[k&(u>1155)&(u<1280)],W[k&(u>1155)&(u<1280),2],3);zu=lambda x:float(np.polyval(pf,min(max(x,1156),1279)))
print('road height',[round(zu(x),2) for x in range(1160,1280,20)])
import bmesh
for o in list(sur.objects):                                     # clear the strip that is rebuilt
    if o.type!='MESH' or re.match(r'water|[st]\d+ ',o.name):continue
    W=wco(o)
    if not len(W):continue
    u,v=uv(W);k=(u>street.U0+.05)&(u<street.U1-.05)&(v>street.WF-.2)&(v<street.EF+.2)
    if o.name.startswith('ground') and 'plant' not in o.name:
        W[k,2]-=.16;mi=np.array(o.matrix_world.inverted());o.data.vertices.foreach_set('co',(W@mi[:3,:3].T+mi[:3,3]).ravel());o.data.update();continue
    if re.search('tree|trunk|leaf|leaves|bark|wood',o.name):k|=(u>1150)&(u<1290)&(v>-606)&(v<-576)
    if re.match('car',o.name):k|=(u>1156)&(u<1290)&(v>-601)&(v<-581)
    if not k.any():continue
    if k.all():bpy.data.objects.remove(o);continue
    b=bmesh.new();b.from_mesh(o.data);b.verts.ensure_lookup_table();bmesh.ops.delete(b,geom=[b.verts[i] for i in np.nonzero(k)[0]],context='VERTS');b.to_mesh(o.data);b.free();print('cleared',o.name,int(k.sum()))
for o in sur.objects:                                          # walls go down into the ground
    if o.type=='MESH' and re.match(r'[st]\d+ .*walls',o.name):
        W=wco(o);u,v=uv(W)
        if u.min()>1300 or u.max()<1090 or v.min()>-540 or v.max()<-660:continue
        k=W[:,2]<W[:,2].min()+.08;W[k,2]-=1.2;mi=np.array(o.matrix_world.inverted());o.data.vertices.foreach_set('co',(W@mi[:3,:3].T+mi[:3,3]).ravel());o.data.update()
C=bpy.data.collections.new('street');S.collection.children.link(C);q=random.Random(11)
st=street.Street(zu,street.surf(),C);st.trees=[(1170,-1),(1199,-1),(1186,1),(1214,1)];st.build(P)
bark=mats.simple('bark','brown_mud_03',(.34,.30,.26),.5,.95,.03,dirt=.4)
T=[street.tree('robinia',3,10.8,3.3,bark,street.leafmat('leaf r',(.10,.17,.03),(.17,.25,.05)),95000,.058,.34,True),street.tree('maple',8,9.0,2.9,bark,street.leafmat('leaf m',(.09,.16,.025),(.18,.24,.05)),42000,.095,.3),street.tree('maple 2',21,9.6,3.0,bark,bpy.data.materials['leaf m'],46000,.095,.31)]
for (a,s),t in zip(st.trees,[0,1,2,1]):
    for me in T[t]:st.world(me.name,me,(*XY(a,VC+s*4.05),st.pz(a,VC+s*4)-.03),q.uniform(0,6))
# lamps (type as in the early 1990s photo: steel post, short arm, box-shaped head)
steel=mats.paint('lamp paint',(.19,.2,.18),(.2,.09,.04),.4);lm=mats.flat('lamp glass',(.5,.5,.45),.25)
for a,s in((1163.5,-1),(1196,1),(1229,-1),(1259,1)):
    g=geo.G();g.tube('p',[(0,0,-.2),(0,0,1.1)],.085,16);g.tube('p',[(0,0,1.1),(0,0,1.16),(0,0,6.4)],[.085,.06,.045],16);g.tube('p',[(0,0,6.38),(0,-.25,6.55),(0,-.9,6.62)],.03,10);g.box('p',-.13,.13,-1.45,-.75,6.56,6.70);g.box('g',-.11,.11,-1.42,-.8,6.50,6.56);g.box('p',-.05,.05,-.092,-.08,.35,.75)
    fx=Matrix.Translation((*XY(a,VC+s*3.75),st.pz(a,VC+s*3.7)))@Matrix.Rotation(math.atan2(U[1],U[0])+(math.pi if s<0 else 0),4,'Z');g.make('lamp',fx,{'p':steel,'g':lm},.004,C,('p',))
# weeds along walls, kerbs and in the tree pits
def imp(f):
    a=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=f);return [o for o in bpy.data.objects if o not in a]
lib=[]
for k in('grass_medium_01','dandelion_01','nettle_plant','weed_plant_02'):
    n=imp(f'{P}/web/public/ph/m/{k}/{k}.gltf');L=[]
    for o in n:
        if o.type=='MESH':
            c=wco(o);me=o.data.copy();cx,cy=c[:,0].mean(),c[:,1].mean();me.vertices.foreach_set('co',(c-[cx,cy,c[:,2].min()]).ravel());L.append(me)
        bpy.data.objects.remove(o)
    lib.append(L);print(k,len(L),[len(m.vertices) for m in L][:8])
def weed(u,v,z=None,sc=1,kinds=(0,0,0,0,1,3)):
    L=lib[q.choice(kinds)];me=q.choice(L);st.world('weed',me,(*XY(u,v),(st.pz(u,v) if z is None else z)-.01),q.uniform(0,6.3),None,sc*q.uniform(.45,1.05))
for i in range(700):
    u=q.uniform(1160,1262);s=q.choice((-1,1));n=math.sin(u*.9+s)*math.sin(u*.37)
    if n<-.1 and q.random()<.85:continue
    weed(u,(street.WF+q.uniform(.06,.22)) if s<0 else street.EF-q.uniform(.06,.22),sc=.55)
for i in range(260):u=q.uniform(1159,1270);s=q.choice((-1,1));weed(u,VC+s*3.04,zu(u)+.0,.35,(0,0,0,1))
for a,s in st.trees:
    for i in range(46):weed(a+q.uniform(-.66,.66),VC+s*4.04+q.uniform(-.66,.66),sc=.7,kinds=(0,0,0,0,1,1,3))
# ground outside the strip: grass, gravel and mud after the same mask as in the walkable scene
gr=next(o for o in sur.objects if o.name.startswith('ground') and 'plant' not in o.name);m=mats.N('yard ground');mk=m.n('ShaderNodeTexImage');mk.image=bpy.data.images.load(P+'/web/public/mask.jpg');mk.image.colorspace_settings.name='Non-Color';m.l(m.n('ShaderNodeTexCoord').outputs['UV'],mk.inputs[0])
f=m.ramp(m.math('ADD',m.bw(mk.outputs[0]),m.math('MULTIPLY',m.noise(.5),.35)),.35,.7);g1=m.mix(1,m.img('gravel_ground_01',size=1.),(.85,.78,.66),'MULTIPLY');g2=m.mix(1,m.img('leafy_grass',size=1.),(.8,.9,.55),'MULTIPLY');c=m.mix(f,m.mix(m.ramp(m.noise(.21),.45,.6),g1,m.mix(1,m.img('brown_mud_03'),(.8,.72,.6),'MULTIPLY')),g2);m.pbr(c,.95,m.bump(m.bw(c),.03));gr.data.materials.clear();gr.data.materials.append(m.m)
bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();cnt=0
for i in range(26000):
    u=q.uniform(1118,1166) if i<17000 else q.uniform(1166,1290);v=q.uniform(-640,-555)
    if street.WF-13<v<street.EF+(13 if u>1172 else .4) and u>1158:continue
    if abs(v-VC)<6.2 or math.sin(u*.5)*math.sin(v*.43)+.5*math.sin(u*1.3+v)<-.25:continue
    x,y=XY(u,v);h=S.ray_cast(dg,Vector((x,y,40)),Vector((0,0,-1)))
    if h[0] and h[4].name==gr.name:weed(u,v,h[1].z,.85,(0,0,0,0,0,1,2,3));cnt+=1
print('meadow plants',cnt)
# cars: models from the walkable scene, repainted
def carpaint(name,col,tex=None):
    m=mats.N(name);c=col
    if tex:x=m.n('ShaderNodeTexImage');x.image=tex;b=m.bw(x.outputs[0]);c=m.mix(1,m.mix(m.ramp(b,.0,.5),(0.02,.02,.02),(1.15,1.15,1.15)),col,'MULTIPLY')
    c=m.mix(m.ramp(m.math('ADD',m.math('MULTIPLY',m.noise(3,8,.7),.6),m.math('MULTIPLY',m.z(),-.5)),.0,.28,0,.55),c,(.13,.115,.09));r=m.ramp(m.noise(4,6),.3,.7,.28,.5);m.pbr(c,r,Coat_Weight=.55,Coat_Roughness=.12);return m.m
gl=mats.N('car glass').pbr((.008,.01,.01),.03,Coat_Weight=1);chrome=mats.N('chrome').pbr((.55,.55,.55),.18,metal=1);white=mats.flat('plate white',(.72,.72,.68),.4);rub=mats.N('tyre').pbr((.012,.012,.012),.85)
ROLE={'trabant':{'initialShadingGroup':'tint','aiStandardSurface1SG':'glass'},'vaz2106':{'Steel':'paint','Glass':'glass','Chrome':'chrome','Rubber':'rub'},'zastava':{'Paint_Metallic_Cream':'paint','Glass_Basic_Grey':'glass','Tire':'rub','Steel_Rough_1':'chrome'},'trabant2':{'Object012_mtl':'tint'},'golf':{'phong4SG':'paint','phong1SG':'glass'}}
def car(k,u,v,turn,col):
    n=imp(f'{P}/web/public/models/{k}.glb');R=Matrix.Translation((*XY(u,v),zu(u)+.045*(1-((v-VC)/2.78)**2)+.004))@Matrix.Rotation(math.atan2(U[1],U[0])+turn,4,'Z')
    for o in n:
        if o.type!='MESH':continue
        mw=o.matrix_world.copy();o.parent=None;o.matrix_world=R@mw
        for c in list(o.users_collection):c.objects.unlink(o)
        C.objects.link(o)
        for s in o.material_slots:
            if not s.material:continue
            r=ROLE.get(k,{}).get(re.sub(r'\.\d+$','',s.material.name))
            if r=='glass':s.material=gl
            elif r=='chrome':s.material=chrome
            elif r=='rub':s.material=rub
            elif r in('paint','tint'):s.material=carpaint(f'{k} {col}',col,next((x.image for x in s.material.node_tree.nodes if x.type=='TEX_IMAGE' and x.image),None) if r=='tint' else None)
    for o in n:
        if o.type!='MESH':bpy.data.objects.remove(o)
    if k=='trabant':                                          # the model has a joke plate; cover it with a plain East Berlin one (number invented)
        dg=bpy.context.evaluated_depsgraph_get();bpy.context.view_layer.update();h=S.ray_cast(bpy.context.evaluated_depsgraph_get(),R@Vector((-3,0,.64)),(R.to_3x3()@Vector((1,0,0))));X=(R.inverted()@h[1]).x if h[0] else -1.76;g=geo.G();g.box('pl',X-.012,X+.01,-.27,.27,.51,.655);g.make('plate',R,{'pl':white},.003,C)
        cu=bpy.data.curves.new('plate','FONT');cu.body=f'I{q.choice("ABCDEFH")} {q.randint(10,99)}-{q.randint(10,99)}';cu.size=.115;cu.align_x='CENTER';o=bpy.data.objects.new('plate no',cu);C.objects.link(o);o.data.materials.append(rub);o.matrix_world=R@Matrix.Translation((X-.014,0,.54))@Matrix.Rotation(-math.pi/2,4,'Z')@Matrix.Rotation(math.pi/2,4,'X')
        h=S.ray_cast(bpy.context.evaluated_depsgraph_get(),R@Vector((3,0,.27)),(R.to_3x3()@Vector((-1,0,0))));X=(R.inverted()@h[1]).x if h[0] else 1.8;print('front plate',h[0],round(X,3));g=geo.G();g.box('pl',X-.01,X+.02,-.21,.21,.175,.36);g.make('plate front',R,{'pl':white},.003,C)
        f=bpy.data.objects.new('plate no front',cu.copy());f.data.size=.09;C.objects.link(f);f.matrix_world=R@Matrix.Translation((X+.022,0,.235))@Matrix.Rotation(math.pi/2,4,'Z')@Matrix.Rotation(math.pi/2,4,'X')
W_,E_=VC-1.78,VC+1.78
for a in(('trabant',1181,W_,0,(.36,.42,.36)),('vaz2106',1190.5,W_,0,(.30,.045,.03)),('golf',1209,W_,math.pi,(.42,.41,.38)),('trabant2',1217.5,W_,0,(.45,.47,.36)),('trabant',1236,W_,math.pi,(.50,.46,.34)),('zastava',1229,E_,math.pi,(.55,.43,.23)),('trabant',1176,E_,math.pi,(.20,.30,.42)),('vaz2106',1205,E_,math.pi,(.50,.48,.42))):car(*a)
# light: low morning sun from the south-east, thin high cloud
S.world=bpy.data.worlds.new('sky');S.world.use_nodes=True;t=S.world.node_tree;t.nodes.clear();N=t.nodes.new;L=t.links.new
k=N('ShaderNodeTexSky');k.sky_type='MULTIPLE_SCATTERING';k.sun_elevation=math.radians(47);k.sun_rotation=math.radians(146);k.sun_size=math.radians(.7);k.air_density=1.0;k.aerosol_density=1.6;k.sun_intensity=.7
co=N('ShaderNodeTexCoord');sp=N('ShaderNodeSeparateXYZ');L(co.outputs['Generated'],sp.inputs[0]);mx=N('ShaderNodeMath');mx.operation='MAXIMUM';L(sp.outputs[2],mx.inputs[0]);mx.inputs[1].default_value=.03
vm=N('ShaderNodeVectorMath');vm.operation='DIVIDE';cx=N('ShaderNodeCombineXYZ');[L(mx.outputs[0],cx.inputs[i]) for i in range(3)];L(co.outputs['Generated'],vm.inputs[0]);L(cx.outputs[0],vm.inputs[1]);mp=N('ShaderNodeMapping');mp.inputs['Scale'].default_value=(.35,1.1,1);mp.inputs['Rotation'].default_value=(0,0,.6);L(vm.outputs[0],mp.inputs[0]);nz=N('ShaderNodeTexNoise');nz.inputs['Detail'].default_value=9;nz.inputs['Roughness'].default_value=.62;nz.inputs['Distortion'].default_value=.6;nz.inputs['Scale'].default_value=.9;L(mp.outputs[0],nz.inputs['Vector'])
mr=N('ShaderNodeMapRange');mr.interpolation_type='SMOOTHSTEP';L(nz.outputs[0],mr.inputs[0]);[setattr(mr.inputs[i],'default_value',x) for i,x in((1,.46),(2,.82),(3,0),(4,.6))];mi=N('ShaderNodeMix');mi.data_type='RGBA';L(mr.outputs[0],mi.inputs[0]);L(k.outputs[0],mi.inputs[6]);mi.inputs[7].default_value=(11,11.2,11.6,1)
bg=N('ShaderNodeBackground');bg.inputs[1].default_value=.075;L(mi.outputs[2],bg.inputs[0]);ow=N('ShaderNodeOutputWorld');L(bg.outputs[0],ow.inputs[0])
CAM={'a_like_photo_191':((1249.5,-588.6,1.62),(1206,-598.2,5.6),27),'b_like_photo_207':((1158.6,-588.4,1.62),(1200,-585.6,4.9),22),'c_no12':((1206.8,-589.4,1.65),(1202.2,-600.7,4.3),26),'d_no14':((1186,-586.2,1.65),(1174.5,-600.7,7.6),27)}
for n,(p,tg,f) in CAM.items():
    c=bpy.data.cameras.new(n);o=bpy.data.objects.new(n,c);S.collection.objects.link(o);g=zu(min(max(p[0],1160),1275))+(.12 if abs(p[1]-VC)>3 else .04);o.location=(*XY(*p[:2]),g+p[2]);tt=Vector((*XY(*tg[:2]),g+tg[2]));d=tt-o.location;o.rotation_euler=d.to_track_quat('-Z','Y').to_euler();c.lens=f;c.clip_end=5000
    # keep verticals upright like a shift lens
    dl=math.hypot(d.x,d.y);h=Vector((d.x,d.y,0));o.rotation_euler=h.to_track_quat('-Z','Y').to_euler();c.shift_y=d.z/dl*f/36
S.camera=bpy.data.objects['a_like_photo_191'];S.view_settings.view_transform='AgX';S.view_settings.exposure=.95;S.view_settings.look='AgX - Medium High Contrast' if 'AgX - Medium High Contrast' in [i.identifier for i in S.view_settings.bl_rna.properties['look'].enum_items] else 'None'
print('objects',len(bpy.data.objects));bpy.ops.wm.save_as_mainfile(filepath=out)
