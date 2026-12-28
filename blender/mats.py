"""Cycles materials. Textures: the CC0 sets already used by the walkable scene (credits in SOURCES.md)."""
import bpy,os,json
PH=None;SZ=None
def setup(root):
    global PH,SZ;PH=root+'/web/public/ph/';SZ=json.load(open(PH+'sizes.json'))
class N:
    """small helper around a node tree"""
    def __init__(s,name):
        s.m=bpy.data.materials.new(name);s.m.use_nodes=True;s.t=s.m.node_tree;s.t.nodes.clear();s.out=s.n('ShaderNodeOutputMaterial')
    def n(s,k,**a):
        x=s.t.nodes.new(k)
        for q,v in a.items():setattr(x,q,v)
        return x
    def l(s,a,b):s.t.links.new(a,b)
    def set(s,sock,v):
        if hasattr(v,'node'):s.l(v,sock)
        elif isinstance(v,(tuple,list)) and len(v)==3 and sock.type=='RGBA':sock.default_value=(*v,1)
        else:sock.default_value=v
    def co(s):
        if not hasattr(s,'_c'):s._c=s.n('ShaderNodeTexCoord').outputs['Object']
        return s._c
    def map(s,scale,rot=(0,0,0)):
        x=s.n('ShaderNodeMapping');s.l(s.co(),x.inputs[0]);x.inputs['Scale'].default_value=scale if isinstance(scale,tuple) else(scale,)*3;x.inputs['Rotation'].default_value=rot;return x.outputs[0]
    def img(s,id,kind='diff',size=1,rot=(0,0,0),blend=.15):
        f=f'{PH}{id}/{kind}.jpg';x=s.n('ShaderNodeTexImage',projection='BOX',projection_blend=blend);x.image=bpy.data.images.load(f,check_existing=True)
        if kind!='diff':x.image.colorspace_settings.name='Non-Color'
        s.l(s.map(1/(SZ[id]*size),rot),x.inputs[0]);return x.outputs[0]
    def noise(s,scale,det=6,rough=.55,dist=0,vec=None):
        x=s.n('ShaderNodeTexNoise');s.l(vec or s.map(scale),x.inputs['Vector']);x.inputs['Scale'].default_value=1;x.inputs['Detail'].default_value=det;x.inputs['Roughness'].default_value=rough;x.inputs['Distortion'].default_value=dist;return x.outputs[0]
    def ramp(s,v,a,b,lo=0,hi=1):
        x=s.n('ShaderNodeMapRange',interpolation_type='SMOOTHSTEP');s.set(x.inputs[0],v)
        for i,q in enumerate((a,b,lo,hi)):s.set(x.inputs[i+1],q)
        return x.outputs[0]
    def math(s,op,a,b=0,clamp=False):
        x=s.n('ShaderNodeMath',operation=op,use_clamp=clamp);s.set(x.inputs[0],a);s.set(x.inputs[1],b);return x.outputs[0]
    def mix(s,f,a,b,mode='MIX'):
        x=s.n('ShaderNodeMix',data_type='RGBA',blend_type=mode);s.set(x.inputs[0],f);s.set(x.inputs[6],a);s.set(x.inputs[7],b);return x.outputs[2]
    def z(s):
        x=s.n('ShaderNodeSeparateXYZ');s.l(s.co(),x.inputs[0]);return x.outputs[2]
    def ao(s,d=.35,n=6):
        x=s.n('ShaderNodeAmbientOcclusion',samples=n);x.inputs['Distance'].default_value=d;return x.outputs['AO']
    def bw(s,c):
        x=s.n('ShaderNodeRGBToBW');s.l(c,x.inputs[0]);return x.outputs[0]
    def bump(s,h,d=.01,st=1,prev=None):
        x=s.n('ShaderNodeBump');s.set(x.inputs['Height'],h);x.inputs['Distance'].default_value=d;x.inputs['Strength'].default_value=st
        if prev:s.l(prev,x.inputs['Normal'])
        return x.outputs[0]
    def pbr(s,col,rough=.85,nor=None,metal=0,**k):
        x=s.n('ShaderNodeBsdfPrincipled');s.set(x.inputs['Base Color'],col);s.set(x.inputs['Roughness'],rough);x.inputs['Metallic'].default_value=metal
        if nor:s.l(nor,x.inputs['Normal'])
        for q,v in k.items():s.set(x.inputs[q.replace('_',' ')],v)
        s.l(x.outputs[0],s.out.inputs[0]);return s.m
    def island(s):return s.n('ShaderNodeNewGeometry').outputs['Random Per Island']
def plaster(name,tint,decay=.5,coarse=False,light=1.):
    m=N(name);a=m.img('worn_mossy_plasterwall',size=1.3);b=m.img('grey_plaster_02',size=2.7);c=m.mix(m.ramp(m.noise(.55),.4,.62),m.mix(1,a,(1.5*light,)*3,'MULTIPLY'),m.mix(1,b,(1.25*light,)*3,'MULTIPLY'))
    c=m.mix(1,c,tint,'MULTIPLY');big=m.noise(.23,4);c=m.mix(m.ramp(big,.35,.7),c,m.mix(1,c,(.62,.58,.54),'MULTIPLY'))
    st=m.noise(1,5,.6,vec=m.map((3.1,3.1,.13)));c=m.mix(m.ramp(st,.5,.74,0,.62),c,m.mix(1,c,(.36,.33,.3),'MULTIPLY'))      # rain streaks
    ao=m.ao(.4);c=m.mix(m.ramp(ao,.45,.95,.8,0),c,m.mix(1,c,(.3,.27,.24),'MULTIPLY'))                                              # soot in corners
    c=m.mix(m.ramp(m.math('ADD',m.z(),m.math('MULTIPLY',m.noise(1.7),1.3)),.7,2.0,.6,0),c,m.mix(1,c,(.42,.4,.36),'MULTIPLY'))
    # where the render has come off: pale brick with an edge of older plaster
    z=m.z();n=m.noise(.62,9,.6,.35);th=m.ramp(z,1.0,7.5,.0,.10);k=m.math('SUBTRACT',m.math('SUBTRACT',n,th),.70-.13*decay);hole=m.ramp(k,0,.012);rim=m.ramp(k,-.035,0)
    br=m.mix(m.ramp(m.noise(3),.4,.6),m.mix(1,m.img('yellow_brick',size=1.05),(.95,.86,.72),'MULTIPLY'),m.mix(1,m.img('red_bricks_04',size=1.),(.95,.85,.78),'MULTIPLY'))
    c=m.mix(rim,c,m.mix(1,c,(1.35,1.3,1.22),'MULTIPLY'));c=m.mix(hole,c,br)
    fine=m.noise(38 if coarse else 70,3,.7);h=m.math('ADD',m.math('MULTIPLY',m.bw(a),.35),m.math('MULTIPLY',fine,.55 if coarse else .12));h=m.math('ADD',h,m.math('MULTIPLY',m.noise(1.1,3),1.2))
    nr=m.bump(h,.012 if coarse else .007);h2=m.math('ADD',m.math('MULTIPLY',hole,-1),m.math('MULTIPLY',m.math('MULTIPLY',m.bw(br),hole),.45));nr=m.bump(h2,.022,1,nr)
    return m.pbr(c,m.ramp(m.bw(a),.1,.6,.95,.8),nr)
def simple(name,img,tint,size=1,rough=.8,bd=.006,rand=0,dirt=.5,moss=0,metal=0):
    m=N(name);a=m.img(img,size=size);c=m.mix(1,a,tint,'MULTIPLY')
    if rand:
        i=m.island();c=m.mix(m.ramp(i,0,1,0,rand),c,m.mix(1,c,(.45,.42,.42),'MULTIPLY'));j=m.math('FRACT',m.math('MULTIPLY',i,37.7));c=m.mix(m.ramp(j,.6,1,0,rand),c,m.mix(1,c,(1.7,1.5,1.3),'MULTIPLY'))
    if moss:c=m.mix(m.ramp(m.math('ADD',m.noise(1.3),m.math('MULTIPLY',m.noise(14),.3)),.68,.86,0,moss),c,(.055,.062,.025))
    if dirt:c=m.mix(m.ramp(m.noise(.8),.35,.7,0,dirt),c,m.mix(1,c,(.45,.42,.38),'MULTIPLY'));c=m.mix(m.ramp(m.ao(.2),.4,.95,.7,0),c,m.mix(1,c,(.3,.28,.26),'MULTIPLY'))
    return m.pbr(c,rough,m.bump(m.bw(a),bd),metal)
def paint(name,col,under=(.23,.17,.12),wear=.5,rough=.45):
    m=N(name);r=m.n('ShaderNodeObjectInfo').outputs['Random'];c=m.mix(m.ramp(r,0,1,0,.55),col,tuple(v*.62 for v in col));q=m.n('ShaderNodeVectorMath',operation='ADD');m.l(m.map(1),q.inputs[0]);sc=m.n('ShaderNodeCombineXYZ');[m.l(m.math('MULTIPLY',r,91.7*(i+1)),sc.inputs[i]) for i in range(3)];m.l(sc.outputs[0],q.inputs[1]);sv=m.n('ShaderNodeVectorMath',operation='SCALE');m.l(q.outputs[0],sv.inputs[0]);sv.inputs[3].default_value=1;nz=m.noise(1,9,.72,vec=sv.outputs[0]);nz.node.inputs['Scale'].default_value=9;k=m.math('ADD',nz,m.ramp(m.z(),.0,.35,.10,0));p=m.ramp(k,.74-.10*wear,.755-.10*wear)
    c=m.mix(p,c,under);c=m.mix(m.ramp(m.ao(.06),.3,.9,.75,0),c,m.mix(1,c,(.35,.32,.28),'MULTIPLY'));return m.pbr(c,m.ramp(p,0,1,rough,.85),m.bump(m.math('MULTIPLY',p,-1),.0012))
def glass(name):
    m=N(name);i=m.island();nn=m.bump(m.noise(1.1,1),.012,.35);gl=m.n('ShaderNodeBsdfGlossy');gl.inputs['Roughness'].default_value=.015;m.l(nn,gl.inputs['Normal']);tr=m.n('ShaderNodeBsdfTransparent');tr.inputs[0].default_value=(.86,.9,.87,1);d=m.n('ShaderNodeBsdfDiffuse');d.inputs[0].default_value=(.32,.3,.26,1)
    a=m.n('ShaderNodeMixShader');m.set(a.inputs[0],m.ramp(m.noise(2.2,6),.45,.85,.02,.14));m.l(tr.outputs[0],a.inputs[1]);m.l(d.outputs[0],a.inputs[2])
    f=m.n('ShaderNodeFresnel');f.inputs[0].default_value=1.75;b=m.n('ShaderNodeMixShader');m.l(f.outputs[0],b.inputs[0]);m.l(a.outputs[0],b.inputs[1]);m.l(gl.outputs[0],b.inputs[2]);m.l(b.outputs[0],m.out.inputs[0]);return m.m
def cloth(name,col,tr=.45):
    m=N(name);r=m.n('ShaderNodeObjectInfo').outputs['Random'];c=m.mix(r,col,tuple(v*.6 for v in col));w=m.noise(1,3,.5,vec=m.map((60,60,60)));c=m.mix(m.ramp(w,.3,.7,0,.3),c,(.35,.32,.27));a=m.n('ShaderNodeBsdfDiffuse');m.l(c,a.inputs[0]);b=m.n('ShaderNodeBsdfTranslucent');m.l(c,b.inputs[0]);x=m.n('ShaderNodeMixShader');x.inputs[0].default_value=tr;m.l(a.outputs[0],x.inputs[1]);m.l(b.outputs[0],x.inputs[2]);m.l(x.outputs[0],m.out.inputs[0]);return m.m
def flat(name,col,rough=.8,metal=0):
    m=N(name);return m.pbr(m.mix(m.ramp(m.noise(2.1),.3,.7,0,.45),col,tuple(v*.55 for v in col)),rough,None,metal)
def house():
    T=(.56,.485,.40)
    d=dict(up=plaster('render upper',T,.45),gnd=plaster('render ground floor',(.66,.585,.48),.95,True),trim=plaster('render trim',(.44,.38,.315),.12),fire=plaster('render end wall ochre',(.95,.76,.50),.35,light=1.05),fireg=plaster('render end wall grey',(.68,.62,.53),.5),yard=plaster('render yard',(.66,.59,.50),.8),
     plinth=simple('klinker plinth','red_bricks_04',(.52,.36,.33),.95,.7,.01),brick=simple('chimney brick','red_bricks_04',(.72,.55,.5),1,.85,.01),tile=simple('beaver-tail tiles','clay_roof_tiles_03',(.52,.40,.36),1,.75,.003,.75,.5,.55),tileflat=simple('roof tiles far','clay_roof_tiles_03',(.5,.4,.37),1,.8,.02),bitumen=simple('roof felt','bitumen',(.6,.58,.56),.35,.85,.01),
     wpaint=paint('window paint',(.50,.475,.41),wear=.35),wdark=paint('window paint red-brown',(.085,.03,.02),(.2,.15,.11),.4),door=paint('door paint',(.075,.022,.014),(.16,.11,.075),.4),glass=glass('old window glass'),net=cloth('net curtain',(.78,.76,.7),.55),drape=cloth('drape',(.5,.36,.22),.25),drape2=cloth('drape green',(.22,.3,.2),.25),room=flat('room',(.12,.10,.08)),roomw=flat('room wall',(.33,.29,.22)),
     zinc=flat('zinc',(.13,.135,.14),.5,.6),iron=paint('iron',(.045,.047,.045),(.16,.07,.03),.75),sculpt=None,stone=simple('door step','concrete_wall_007',(.75,.72,.68),.8,.85),plank=simple('soffit boards','weathered_plank_siding',(.5,.42,.36),1),enamel=flat('enamel plate',(.7,.68,.6),.3),black=flat('black',(.015,.015,.015),.5),soil=flat('soil',(.05,.035,.025)),green=flat('plant',(.08,.15,.035),.7),pot=flat('flower box',(.12,.055,.035),.7),concrete=simple('balcony floor','concrete_wall_007',(.6,.57,.52),1))
    d['sculpt']=d['trim']
    for i,c in enumerate([(.80,.68,.42),(.42,.54,.38),(.70,.48,.24),(.76,.71,.6),(.42,.5,.52)]):d[f'log{i}']=plaster(f'loggia paint {i}',c,.05,light=1.15)
    return d
