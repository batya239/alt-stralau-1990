"""Works halls and yard buildings (57), known only from the aerial photo of 1 May 1990: outline, roof shape and roof tone.
Fronts are typical for use, size and period, not documented. Seven types: A old brick hall, B rendered hall, C precast hall, D rooflight hall,
E asbestos-cement / metal shed, F multi-storey works building, G low yard building. Roof features in FE are read off the aerial photo."""
import bpy,math,random,json,os
from mathutils import Matrix,Vector
import mats,geo,house
from mats import N
from geo import G
IDS=json.load(open(os.path.dirname(os.path.abspath(__file__))+'/groups.json'))['halls']
# id: (type, wall material, options). ridge=1: ridge runs along the SHORT side; lan: ridge lantern; fl: floors; pale: share of the roof with pale sheets
CFG=dict(t8=('A','hyel',{}),t12=('A','hred',dict(lan=1)),t15=('F','hred',dict(fl=2,old=1)),t16=('A','hred',{}),t18=('F','hyel',dict(fl=3,old=1)),t19=('G','hrend2',{}),t20=('A','hred',{}),
 t23=('C','hpre',{}),t26=('D','hred',{}),t28=('B','hrend1',{}),t30=('G','hrend1',{}),t36=('F','hrend2',dict(fl=3)),t37=('C','hpre2',{}),t38=('E','hac',{}),t39=('C','hpre',{}),t40=('B','hrend2',{}),
 t48=('A','hyel',{}),t59=('G','hsand',{}),t61=('B','hrend3',{}),t62=('F','hrend1',dict(fl=2)),t63=('G','hred2',{}),t65=('A','hred2',dict(pale=.22)),t69=('G','hrend3',{}),t73=('G','hsand',{}),t77=('G','hred2',{}),
 t81=('B','hrend1',{}),t89=('E','hac',{}),t90=('B','hrend3',{}),t91=('G','hrend2',{}),t95=('D','hsand',{}),t97=('D','hred2',{}),t98=('E','hgreen',{}),t99=('F','hyel',dict(fl=2,old=1)),t100=('C','hpre2',{}),t101=('F','hpre',dict(fl=2,pre=1)),
 t145=('A','hyel',{}),t146=('B','hrend2',{}),t147=('G','hred2',{}),t148=('F','hred2',dict(fl=2,old=1)),t151=('D','hred2',{}),t153=('A','hyel',{}),t154=('A','hred',{}),t156=('B','hrend1',{}),t157=('G','hrend2',{}),t158=('G','hred2',{}),
 t159=('A','hred',dict(lan=1)),t162=('F','hred',dict(fl=3,old=1)),t163=('G','hpre2',{}),t165=('A','hred',dict(ridge=1)),t169=('C','hpre2',{}),t170=('G','hrend1',{}),t172=('A','hyel',dict(lan=1)),t173=('E','hgrey',{}),t174=('F','hred2',dict(fl=3,old=1)),
 t203=('A','hred2',{}),t204=('B','hrend3',{}),t206=('A','hred2',{}))
# seen on the roof in the aerial photo; coordinates are pixels in a 300 px tile centred on the outline (see tile()); mon = glazed monitor, sky = ridge skylight, lite = small rooflight, cap = vent, joint = upstand between roof fields, drum, stack
FE=dict(t174=[('mon',158,108,128,178,5.5)],t26=[('sky',80,170,162,95,1.0)]+[('sky',120+18*i,205-17*i,132+18*i,194-17*i,.9) for i in range(4)]+[('sky',90+18*i,128-17*i,102+18*i,117-17*i,.9) for i in range(3)],
 t95=[('mon',222,97,190,178,4.5),('joint',178,72,95,243)]+[('lite',90-i*13.5+c*47,88+i*30+c*19) for c in range(3) for i in range(4 if c else 5)]+[('lite',228-i*13,180+i*28-28) for i in range(3)],t97=[('lite',248-i*12-96,80+i*28) for i in range(4)]+[('lite',198-i*13,110+i*29) for i in range(4)],
 t81=[('cap',85,110),('cap',135,125),('cap',102,148),('cap',138,160),('cap',165,152),('cap',146,188)],t151=[('lite',165+c*22-i*22,95+c*10+i*42) for c in range(3) for i in range(3)]+[('cap',116+i*7,170+i*3) for i in range(3)],
 t36=[('cap',150-i*15,85+i*32) for i in range(5)]+[('plant',176,130)],t39=[('joint',118,170,212,222),('joint',152,110,118,188),('joint',205,125,170,205)],t69=[('joint',150,95,205,122),('joint',98,195,150,218),('joint',172,95,112,240)],t91=[('joint',92,116,78,146),('joint',134,137,122,163),('joint',178,158,167,184)],
 t77=[('drum',118,215,5.2)],t162=[('joint',152,100,192,142),('joint',222,60,232,105)],t169=[('stack',110,142)],t28=[('cap',190-i*28,85+i*27) for i in range(5)],t154=[('joint',118,68,195,106)],t15=[('sky',160+i*20,95+i*7,150+i*20,118+i*7,1.) for i in range(2)]+[('sky',95+i*40,105+i*30,86+i*40,125+i*30,1.) for i in range(2)])
WEB={}
def wallm(name,img,tint,size=1,patch=0,streak=.6,bd=.008,rough=.88,pale=.25):
    """brick or concrete wall: rain streaks, soot under ledges, damp foot, salts, repaired fields"""
    m=N(name);a=m.img(img,size=size);c=m.mix(1,a,tint,'MULTIPLY');dk=lambda c,v:m.mix(1,c,v,'MULTIPLY')
    if patch:c=m.mix(m.ramp(m.noise(.33,2,.4),.655,.66,0,patch),c,dk(c,(1.35,1.35,1.4)))
    c=m.mix(m.ramp(m.noise(.21,4),.35,.7),c,dk(c,(.6,.57,.55)));st=m.noise(1,5,.6,vec=m.map((2.6,2.6,.11)));c=m.mix(m.ramp(st,.5,.76,0,streak),c,dk(c,(.34,.32,.31)))
    z=m.z();c=m.mix(m.ramp(m.math('ADD',z,m.math('MULTIPLY',m.noise(1.4),1.2)),.6,1.9,.6,0),c,dk(c,(.45,.44,.40)))
    c=m.mix(m.ramp(m.math('MULTIPLY',m.noise(.9,7,.65),m.ramp(z,3.5,.8,.8,1.12)),.60,.78,0,pale),c,(.36,.33,.29))
    c=m.mix(m.ramp(m.ao(.35),.45,.95,.8,0),c,dk(c,(.3,.28,.26)));return m.pbr(c,rough,m.bump(m.bw(a),bd))
def fglass(name,d0,lo,hi):
    """dusty factory glass"""
    m=N(name);nn=m.bump(m.noise(1.3,1),.012,.35);gl=m.n('ShaderNodeBsdfGlossy');gl.inputs['Roughness'].default_value=.06;m.l(nn,gl.inputs['Normal']);tr=m.n('ShaderNodeBsdfTransparent');tr.inputs[0].default_value=(.7,.76,.72,1);d=m.n('ShaderNodeBsdfDiffuse');i=m.island();m.l(m.mix(i,d0,tuple(v*.55 for v in d0)),d.inputs[0])
    a=m.n('ShaderNodeMixShader');m.set(a.inputs[0],m.math('MULTIPLY',m.ramp(m.noise(3,6),.35,.75,lo,hi),m.ramp(i,0,1,.6,1.2)));m.l(tr.outputs[0],a.inputs[1]);m.l(d.outputs[0],a.inputs[2]);f=m.n('ShaderNodeFresnel');f.inputs[0].default_value=1.6;b=m.n('ShaderNodeMixShader');m.l(f.outputs[0],b.inputs[0]);m.l(a.outputs[0],b.inputs[1]);m.l(gl.outputs[0],b.inputs[2]);m.l(b.outputs[0],m.out.inputs[0]);return m.m
def materials():
    d={}
    def T(k,n,m,tex,tint,size=1,rough=.88,metal=0):n='halls '+n;d[k]=m(n);WEB[n]=dict(k='tex',tex=tex,tint=list(tint),size=size,rough=rough,metal=metal)
    def B(k,n,tex,tint,size=1,**o):T(k,n,lambda s:wallm(s,tex,tint,size,**o),tex,[v*.8 for v in tint],size)
    def S(k,n,tex,tint,size=1,rough=.85,**o):T(k,n,lambda s:mats.simple(s,tex,tint,size,rough,**o),tex,[v*.85 for v in tint],size,rough)
    def P(k,n,tint,decay):n='halls '+n;d[k]=mats.plaster(n,tint,decay);WEB[n]=dict(k='plaster',tint=list(tint),decay=decay,tex='grey_plaster_02',size=2.9)
    def Q(k,n,col,wear=.4,rough=.5):n='halls '+n;d[k]=mats.paint(n,col,(.16,.075,.035),wear,rough);WEB[n]=dict(k='flat',col=[v*.8 for v in col],rough=rough,metal=0,op=1)
    B('hred','red brick','church_bricks_03',(.78,.40,.25),1,patch=.5,pale=.12);B('hred2','dark red brick','church_bricks_03',(.55,.29,.21),1,patch=.4,pale=.12);B('hyel','yellow brick','yellow_brick',(.86,.78,.66),1,patch=.4);B('hsand','sand-lime brick','yellow_brick',(.92,1.08,1.45),1,patch=.5)
    B('hdark','clinker','church_bricks_03',(.36,.20,.17),1,pale=.12);B('hpre','precast concrete','concrete_wall_007',(.98,.97,1.02),1.3,streak=.8,bd=.004);B('hpre2','aggregate panels','gravel_concrete_03',(1.75,1.55,1.4),1,streak=.75,bd=.006);B('hconc','cast concrete','concrete_wall_007',(.72,.71,.74),1,streak=.8)
    P('hrend1','render grey-brown',(.60,.53,.44),.6);P('hrend2','render ochre',(.80,.64,.42),.5);P('hrend3','render grey',(.52,.50,.46),.8);P('hbase','render base',(.33,.31,.28),.5)
    S('hfelt','roof felt dark','tarred_gravel',(.50,.50,.53),1.6,.92);S('hfelt2','roof felt grey','tarred_gravel',(1.7,1.7,1.7),1.6,.92);S('hgrav','roof gravel','gravel_concrete_03',(3.0,2.9,2.7),1.4,.95,dirt=.35);S('hplank','door boards','weathered_plank_siding',(.55,.50,.44),1);S('hgpl','green door boards','green_rough_planks',(.75,.8,.7),1)
    T('hac','asbestos cement',lambda s:wallm(s,'concrete_wall_007',(.82,.90,1.10),1,streak=.45,bd=.002,pale=.1),'corrugated_iron_02',(3.1,3.1,3.2),1.7,.92);WEB['halls asbestos cement']['metal']=0
    for k,n,c in(('hgreen','sheet green',(.13,.19,.13)),('hgrey','sheet grey',(.15,.165,.17)),('hgrp','translucent sheet',(.34,.36,.27))):T(k,n,lambda s,c=c:mats.paint(s,c,(.16,.07,.03),.35,.55),'corrugated_iron_02',[v*9 for v in c],1.7,.6)
    Q('hsg','steel grey',(.17,.18,.175));Q('hsn','steel green',(.07,.115,.085));Q('hsr','steel red-brown',(.12,.04,.028));Q('hsb','steel blue-grey',(.12,.17,.21));Q('hrust','rusty steel',(.11,.06,.04),1.2,.8);Q('hlag','pipe lagging',(.42,.42,.39),.3,.6)
    for k,n,c,lo,hi in(('hgl','dusty glass',(.20,.195,.165),.05,.42),('hgl2','wired glass',(.27,.29,.265),.45,.8)):n='halls '+n;d[k]=fglass(n,c,lo,hi);WEB[n]=dict(k='flat',col=[v*(.22 if k=='hgl' else .6) for v in c],rough=.12 if k=='hgl' else .3,metal=0,op=1)
    n='halls plywood';d['hply']=mats.flat(n,(.15,.115,.08),.85);WEB[n]=dict(k='flat',col=[.13,.1,.07],rough=.9,metal=0,op=1);return d
BOX=[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
class Units:
    """windows and doors, one shared mesh per size"""
    def __init__(s,c):s.c=c;s.m={}
    def get(s,kind,*a):
        k=(kind,)+tuple(round(v,2) if isinstance(v,float) else v for v in a)
        if k not in s.m:
            g=G();getattr(s,kind)(g,random.Random(str(k)),*a);me=bpy.data.meshes.new('halls '+kind);V=[];F=[];I=[]
            for i,(m,(v,f)) in enumerate(g.m.items()):n=len(V);V+=v;F+=[tuple(x+n for x in q) for q in f];I+=[i]*len(f);me.materials.append(s.c.M[m])
            me.from_pydata(V,[],F);me.polygons.foreach_set('material_index',I);s.m[k]=me
        return s.m[k]
    def room(s,g,w,h,d=1.6,y=.2):
        a,b=-w/2,w/2;g.poly('room',[(a,d,0),(b,d,0),(b,d,h),(a,d,h)]);g.poly('roomw',[(a,y,0),(a,d,0),(a,d,h),(a,y,h)]);g.poly('roomw',[(b,y,0),(b,y,h),(b,d,h),(b,d,0)]);g.poly('roomw',[(a,y,h),(a,d,h),(b,d,h),(b,y,h)]);g.poly('room',[(a,y,0),(b,y,0),(b,d,0),(a,d,0)])
    def deep(s,g,q,w,h,d):s.room(g,w,h,d,.25)
    def steel(s,g,q,w,h,r,nc,nr,m,var,dp=2.2):
        """steel sash with small panes; r = rise of the segmental head"""
        Y=.13;hw=w/2;R=(hw*hw+r*r)/(2*r) if r else 0;top=(lambda x:h-R+math.sqrt(max(0,R*R-x*x))) if r else(lambda x:h);hs=h-r;t=.045
        def bar(x0,x1,z0,z1,d=.03,yf=lambda z:0,o=0):
            V=[(x,Y+o+yf(z)+e,z) for z in(z0,z1) for x,e in((x0,-d),(x1,-d),(x1,d),(x0,d))];g.add(m,V,BOX if not geo.LITE else [BOX[2],BOX[3],BOX[5]] if z1-z0>x1-x0 else [BOX[2],BOX[0],BOX[1]])
        xs=[-hw+w*i/nc for i in range(nc+1)];zs=[hs*i/nr for i in range(nr+1)];mc=2 if nc%2==0 and nc>3 else 3 if nc%3==0 and nc>3 else 99
        so=(min(nc-2,var%nc//2*2) if nc>=4 else 0,max(1,nr-2-(var%2))) if nr>=3 else None;ns=min(2,nc);nz=2;op=math.tan(.30) if var in(1,4) else 0
        bar(-hw,-hw+t,0,top(-hw));bar(hw-t,hw,0,top(hw));bar(-hw+t,hw-t,0,t)
        if r:house.band(g,m,0,h-R,R-t,R,math.pi/2-math.asin(hw/R),math.pi/2+math.asin(hw/R),Y-.03,Y+.03,8 if geo.LITE else 16)
        else:bar(-hw+t,hw-t,h-t,h)
        sash=lambda i,j:so and so[0]<=i<so[0]+ns and so[1]<=j<so[1]+nz and j<nr
        zc=(zs[so[1]]+zs[min(nr,so[1]+nz)])/2 if so else 0;yo=lambda z:(z-zc)*op-.012
        for i in range(1,nc):
            e=.026 if i%mc==0 else .013;x=xs[i]
            if so and so[0]<i<so[0]+ns:
                a,b=zs[so[1]],zs[min(nr,so[1]+nz)];bar(x-e,x+e,t,a,.022);bar(x-e,x+e,a,b,.018,yo)
                if top(x)-b>.03:bar(x-e,x+e,b,top(x)-.02,.022)
            else:bar(x-e,x+e,t,top(x)-.02,.022)
        for j in range(1,nr+(1 if r else 0)):
            z=zs[j];e=.026 if (r and j==nr) else .013
            if so and so[1]<j<so[1]+nz:
                a,b=xs[so[0]],xs[so[0]+ns];bar(a,b,z-e,z+e,.017,yo)
                if a>-hw+.1:bar(-hw+t,a,z-e,z+e,.021)
                if b<hw-.1:bar(b,hw-t,z-e,z+e,.021)
            else:bar(-hw+t,hw-t,z-e,z+e,.021)
        if so:
            a,b,c,d=xs[so[0]]+.02,xs[so[0]+ns]-.02,zs[so[1]]+.02,zs[min(nr,so[1]+nz)]-.02
            for u in((a,a+.035,c,d),(b-.035,b,c,d),(a,b,c,c+.035),(a,b,d-.035,d)):bar(*u,.022,yo)
        bad=q.randrange(nc*nr*3)
        for i in range(nc):
            for j in range(nr+(1 if r else 0)):
                x0,x1=xs[i],xs[i+1];z0=zs[j];k=i+j*nc;a,b=q.uniform(-.004,.004),q.uniform(-.004,.004);mm='hply' if k==bad else 'hgl2' if q.random()<.05 else 'hgl';yy=yo if sash(i,j) else(lambda z:0)
                if j<nr:z1=zs[j+1];g.poly(mm,[(x0,Y+a+yy(z0),z0),(x1,Y+b+yy(z0),z0),(x1,Y-a+yy(z1),z1),(x0,Y-b+yy(z1),z1)])
                else:g.poly('hgl',[(x0,Y,z0),(x1,Y,z0)]+[(x1+(x0-x1)*e/4,Y,max(z0,top(x1+(x0-x1)*e/4)-.01)) for e in range(5)])
        s.room(g,w,h,dp)
    def leaf(s,g,q,w,h,m,style):
        """one hanging door leaf, face at y=0, built 6 cm thick"""
        if style=='wood':
            n=max(3,round(w/.15))
            for i in range(n):a=-w/2+w*i/n;y=q.uniform(-.004,.004);g.box(m,a+.004,a+w/n-.004,y,.045,.02,h)
            for z in(.18,h*.5,h-.25):g.box(m,-w/2,w/2,-.028,.0,z,z+.16)
            L=math.hypot(w-.1,h*.5-.4);a=(w/2-.05);
            for z0,z1 in((.34,h*.5),(h*.5+.16,h-.25)):g.add(m,[(x,y,z) for y in(-.022,0) for x,z in((-a,z0),(-a+.16,z0),(a,z1),(a-.16,z1))],[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)])
            g.box('hrust',-w/2,w/2,-.032,.05,0,.17)
        else:
            g.box(m,-w/2,w/2,0,.045,0,h)
            for x in(-w/2+.03,w/2-.03,0):g.box(m,x-.03,x+.03,-.03,0,0,h)
            for z in(.0,h*.33,h*.64,h-.07):g.box(m,-w/2,w/2,-.027,0,z,z+.07)
            if style=='glazed':
                for x0,x1 in((-w/2+.09,-.06),(.06,w/2-.09)):g.box('black',x0,x1,-.006,.0,h*.64+.13,h-.14);g.poly('hgl2',[(x0,-.009,h*.64+.13),(x1,-.009,h*.64+.13),(x1,-.009,h-.14),(x0,-.009,h-.14)])
            g.box('hrust',-w/2+.06,w/2-.06,-.006,0,.07,.32)
        g.box('iron',w/2-.14,w/2-.11,-.07,-.0,1.0,1.25)
    def fold(s,g,q,w,h,m,style):
        n=max(2,round(w/1.0));lw=w/n
        for i in range(n):
            x0=-w/2+i*lw+.008;x1=x0+lw-.016;g.box(m,x0,x1,.14,.18,.03,h-.02)
            for a,b in((x0,x0+.06),(x1-.06,x1)):g.box(m,a,b,.115,.14,.03,h-.02)
            for z in(.03,h*.36,h*.62,h-.09):g.box(m,x0,x1,.118,.14,z,z+.07)
            for k in range(2):
                z0,z1=h*.62+.10+(h*.38-.2)*k/2,h*.62+.07+(h*.38-.2)*(k+1)/2;g.poly('hgl2' if q.random()<.4 else 'hgl',[(x0+.08,.132,z0),(x1-.08,.132,z0),(x1-.08,.132,z1),(x0+.08,.132,z1)])
            g.box('hrust',x0+.05,x1-.05,.13,.14,.1,.34)
            for z in(.35,h*.5,h-.4):g.tube('iron',[(x0-.008,.112,z),(x0-.008,.112,z+.14)],.013,5)
        for a,b in((-w/2-.0,-w/2+.012),(w/2-.012,w/2)):g.box('hrust',a,b,.0,.2,0,h)
        g.box('hrust',-w/2,w/2,.0,.2,h-.02,h)
    def sdoor(s,g,q,w,h,m,style):
        """hinged door, one or two leaves"""
        n=1 if w<1.3 else 2;lw=(w-.12)/n;zt=h
        g.box(m,-w/2,-w/2+.06,.1,.2,0,h);g.box(m,w/2-.06,w/2,.1,.2,0,h);g.box(m,-w/2+.06,w/2-.06,.1,.2,h-.06,h)
        for i in range(n):
            x0=-w/2+.06+i*lw+.004;x1=x0+lw-.008;g.box(m,x0,x1,.14,.19,.02,h-.065)
            if style=='wood':
                k=max(4,round((x1-x0)/.13))
                for j in range(k):a=x0+(x1-x0)*j/k;g.box(m,a+.003,a+(x1-x0)/k-.003,.122,.14,.05,h-.08)
                for z in(.35,h-.6):g.box('iron',x0 if i==0 else x1-.6*lw,x0+.6*lw if i==0 else x1,.112,.123,z,z+.05)
            else:
                for z0,z1 in((.12,h*.45),(h*.5,h-.2)):
                    if style=='glazed' and z0>.5:g.box('black',x0+.12,x1-.12,.134,.14,z0,z1);g.poly('hgl2',[(x0+.12,.131,z0),(x1-.12,.131,z0),(x1-.12,.131,z1),(x0+.12,.131,z1)]);g.box(m,x0+.12,x1-.12,.12,.135,(z0+z1)/2-.015,(z0+z1)/2+.015)
                    else:g.box(m,x0+.1,x1-.1,.128,.14,z0,z1)
            g.box('hrust',x0+.03,x1-.03,.118,.128,.03,.2)
        hx=w/2-.16 if n==1 else .07;g.tube('iron',[(hx,.14,1.05),(hx,.085,1.05),(hx-.11,.085,1.05)],.011,5);g.box('iron',hx-.025,hx+.025,.122,.14,.95,1.12)
    def roll(s,g,q,w,h,m,style):
        k=int(h/.1)
        for i in range(k):
            z0,z1=h*i/k,h*(i+1)/k;g.add(m,[(x,y,z) for z,y in((z0,.15),(z0+.02,.13),(z1-.02,.125),(z1,.15)) for x in(-w/2,w/2)],[(0,1,3,2),(2,3,5,4),(4,5,7,6)])
        for a,b in((-w/2,-w/2+.08),(w/2-.08,w/2)):g.box('hrust',a,b,.08,.2,0,h)
        g.box('hrust',-w/2+.08,w/2-.08,.09,.17,0,.09)
def ccw(r):
    r=[tuple(p[:2]) for p in r];r=[p for i,p in enumerate(r) if math.dist(p,r[i-1])>.05];A=sum(p[0]*q[1]-q[0]*p[1] for p,q in zip(r,r[1:]+r[:1]));return r if A>0 else r[::-1]
def inside(P,x,y):
    c=False
    for i,a in enumerate(P):
        e=P[i-1]
        if(a[1]>y)!=(e[1]>y) and x<(e[0]-a[0])*(y-a[1])/(e[1]-a[1])+a[0]:c=not c
    return c
def edist(P,x,y):
    m=9e9
    for a,b in zip(P,P[1:]+P[:1]):
        l=math.dist(a,b)**2;t=max(0,min(1,((x-a[0])*(b[0]-a[0])+(y-a[1])*(b[1]-a[1]))/l));m=min(m,math.hypot(x-a[0]-t*(b[0]-a[0]),y-a[1]-t*(b[1]-a[1])))
    return m
class Hall:
    def __init__(s,c,i,U):
        s.c=c;s.i=i;s.U=U;s.b=b=c.B[i];s.q=random.Random(i);s.t,s.mat,s.o=CFG[i];s.z=b['g']-34;s.H=b['eaves_h']+s.q.uniform(-.05,.05);s.R=b['ridge_h'];s.tone=b.get('tone',120);s.gab=b['roof_type']=='gable';r=ccw(b['ring']);n=len(r)
        E=[math.dist(r[k],r[(k+1)%n]) for k in range(n)]
        if s.gab:
            k=0 if (E[0]+E[2]>E[1]+E[3])!=bool(s.o.get('ridge')) else 1;r=r[k:]+r[:k]
            m0=((r[3][0]+r[0][0])/2,(r[3][1]+r[0][1])/2);m1=((r[1][0]+r[2][0])/2,(r[1][1]+r[2][1])/2)
        else:k=E.index(max(E));r=r[k:]+r[:k];m0,m1=r[0],r[1]
        s.r=r;s.n=n;l=math.dist(m0,m1);s.u=((m1[0]-m0[0])/l,(m1[1]-m0[1])/l);s.O=r[0];s.F=Matrix(((s.u[0],-s.u[1],0,s.O[0]),(s.u[1],s.u[0],0,s.O[1]),(0,0,1,s.z),(0,0,0,1)));s.l=[s.loc(p) for p in r];s.m0,s.m1=s.loc(m0),s.loc(m1);s.g=G()
        s.near=[(ccw(x['ring']),x['eaves_h']+x['g']-b['g']) for x in c.D['buildings'] if x['id']!=i and min(math.dist(p,q) for p in x['ring'] for q in r)<140]
        s.W=[];s.L=[]
        for k in range(n):
            a,e=r[k],r[(k+1)%n];l=math.dist(a,e);u=((e[0]-a[0])/l,(e[1]-a[1])/l);s.L.append(l);s.W.append(dict(k=k,a=a,u=u,L=l,M=Matrix(((u[0],-u[1],0,a[0]),(u[1],u[0],0,a[1]),(0,0,1,s.z),(0,0,0,1))),g=G(),holes=[],occ=[],doors=[]))
        gz=[s.gz(w,x) for w in s.W for x in[w['L']*j/10 for j in range(11)]];s.zb=min(-.6,min(gz)-.4)
        for w in s.W:
            S=[w['L']*(j+.5)/12 for j in range(12)];w['fire']=sum(s.blk(w,x,1.8,.1) for x in S)>=8;w['open']=sum(min(30,s.clear(w,x)) for x in S)/12;w['y']=.03 if w['fire'] else 0
    def loc(s,p):x,y=p[0]-s.O[0],p[1]-s.O[1];return(x*s.u[0]+y*s.u[1],-x*s.u[1]+y*s.u[0])
    def wor(s,p):return(s.O[0]+p[0]*s.u[0]-p[1]*s.u[1],s.O[1]+p[0]*s.u[1]+p[1]*s.u[0])
    def out(s,w,x,d):u=w['u'];return(w['a'][0]+u[0]*x+u[1]*d,w['a'][1]+u[1]*x-u[0]*d)
    def gz(s,w,x,d=.8):
        X,Y=s.out(w,x,d);D=s.c.D['ground'];n=D['n'];i=(X-D['e0'])/D['step'];j=(D['n1']-Y)/D['step'];a,b=int(i),int(j);f,g=i-a,j-b;q=lambda a,b:D['z'][min(max(b,0),n-1)*n+min(max(a,0),n-1)];return(q(a,b)*(1-f)+q(a+1,b)*f)*(1-g)+(q(a,b+1)*(1-f)+q(a+1,b+1)*f)*g-s.b['g']
    def blk(s,w,x,z,hw=.6,D=(.35,1.0,1.7)):
        """is another building (or an own wing) in front of this place on the wall, at height z?"""
        for d in D:
            for e in(-hw,0,hw):
                p=s.out(w,x+e,d)
                if inside(s.r,*p) or any(h>z and inside(P,*p) for P,h in s.near):return True
        return False
    def clear(s,w,x):
        for d in range(1,31):
            p=s.out(w,x,d-.5)
            if inside(s.r,*p) or any(inside(P,*p) for P,h in s.near):return d-1
        return 30
    def depth(s,w,x,W,D):
        """how deep the dark room behind an opening may be without coming out through the next wall"""
        for d in D:
            if all(inside(s.r,*s.out(w,x+e*W/2,-t*d)) and edist(s.r,*s.out(w,x+e*W/2,-t*d))>min(.4,t*d*.5) for e in(-1,1) for t in(.5,1)):return d
        return D[-1]
    def fit(s,w,x0,x1,z0,z1,pad=.12):return x0>.15 and x1<w['L']-.15 and not any(x0<b+pad and x1>a-pad and z0<d+pad and z1>c-pad for a,b,c,d in w['occ'])
    def take(s,w,x0,x1,z0,z1):w['occ'].append((x0,x1,z0,z1))
    def spot(s,w,hw,z0,z1,pref):
        """free place for something fixed to the wall, nearest to the wished position"""
        L=w['L'];C=sorted((abs(L*j/80-pref),L*j/80) for j in range(1,80))
        for _,x in C:
            if s.fit(w,x-hw,x+hw,z0,z1,.05) and not s.blk(w,x,z0+.5,hw):return x
    def put(s,w,me,x,y,z,name='window'):
        o=bpy.data.objects.new(f'{s.i} {name}'+('' if 'window' in name else ' window'),me);s.c.C.objects.link(o);o.matrix_world=w['M']@Matrix.Translation((x,y,z));return o
    # openings
    def win(s,w,x,z,W,h,rise=0,cols=None,rows=None,kind='steel',head=None):
        W,h=round(W*4)/4,round(h*5)/5;gr=max(s.gz(w,x-W/2),s.gz(w,x+W/2))
        while z<gr+.35 and h>.9:z+=.2;h=round(h-.2,1)
        if w['fire'] or z<gr+.2 or h<.45 or not s.fit(w,x-W/2,x+W/2,z,z+h) or s.blk(w,x,z+.4,W/2):return False
        w['holes'].append((x,z,W,h,rise));s.take(w,x-W/2-.1,x+W/2+.1,z-.2,z+h+.25);g=w['g']
        dp=s.depth(w,x,W,(2.2,1.2,.6,.35))
        if kind=='gdr' and dp>1:s.put(w,s.c.W.get(W,h,'std',s.q.choice((0,4,6,3 if s.t!='G' else 0,5))),x,0,z)
        else:s.put(w,s.U.get('steel',W,h,round(rise,2),cols or max(2,round(W/.42)),rows or max(2,round((h-rise)/.48)),s.steel,s.q.randrange(5)%(3 if geo.LITE else 5),dp),x,0,z)
        sm=s.trim;g.add(sm,[(x+a*(W/2+.1),y,z+e) for e,yy in((-.11,0),(0,1)) for a,y in((-1,-.09),(1,-.09),(1,.12),(-1,.12))][:4]+[(x-W/2-.1,-.09,z-.05),(x+W/2+.1,-.09,z-.05),(x+W/2+.1,.12,z+.0),(x-W/2-.1,.12,z+.0)],BOX)
        if rise:
            R=(W*W/4+rise*rise)/(2*rise);A=math.asin(W/2/R);house.band(g,s.arch,x,z+h-R,R+.005,R+.24,math.pi/2-A-.04,math.pi/2+A+.04,-.025,.02,5 if geo.LITE else 14)
            if s.q.random()<.3 and not geo.LITE:g.box(s.arch,x-.1,x+.1,-.045,0,z+h-.02,z+h+.3)
        elif head!=0:g.box(s.lint,x-W/2-.18,x+W/2+.18,-.014,.06,z+h+.002,z+h+.22)
        return True
    def lamp(s,w,x,z):
        g=w['g'];g.tube('iron',[(x,.02,z),(x,-.25,z+.12),(x,-.42,z+.05)],.014,6);g.tube('enamel',[(x,-.42,z+.06),(x,-.42,z+.02),(x,-.42,z-.06)],[.03,.06,.17],6 if geo.LITE else 10);g.ball('hgl2',(x,-.42,z-.06),.055,.055,.07,*((5,2) if geo.LITE else (8,4)))
    def door(s,w,x,W,h,kind,z=None,lamp=True,hole=True):
        """big or small door standing on the local ground, or at height z"""
        W,h=round(W*5)/5,round(h*5)/5;gr=max(s.gz(w,x+e*W/2) for e in(-1,0,1));z0=gr+.04 if z is None else z
        while z0+h>s.H-.35 and h>1.9:h=round(h-.1,1)
        if w['fire'] or not s.fit(w,x-W/2,x+W/2,z0,z0+h) or s.blk(w,x,z0+.5,W/2,(.35,1.,2.,3.)) or z0+h>s.H-.15:return False
        g=w['g'];m=s.dm;w['holes'].append((x,z0,W,h,0));s.take(w,x-W/2-.15,x+W/2+.15,s.zb,z0+h+.4);w['doors'].append((x,W,z0))
        if kind=='slide':
            st='wood' if m in('hplank','hgpl') else 'glazed';lw=W/2+.06;me=s.U.get('leaf',lw,h+.06,m,st);aj=s.q.choice((0,0,.35,.9));y=-.2;s.put(w,me,x-W/4-.01,y,z0,'door');s.put(w,me,x+W/4+.01+aj,y-.0,z0,'door')
            s.put(w,s.U.get('deep',W,h,s.depth(w,x,W,(4.,2.2,1.2,.5))),x,0,z0,'inside');ra,rb=max(.05,x-W*.8),min(w['L']-.05,x+W*.8);g.box('hrust',ra,rb,-.21,-.13,z0+h+.12,z0+h+.24);g.box('hrust',ra-.03,rb+.03,-.27,.0,z0+h+.26,z0+h+.29)
            for k in range(5):a=ra+.05+(rb-ra-.1)*k/4;g.box('hrust',a-.03,a+.03,-.13,.0,z0+h+.1,z0+h+.26)
            for a in(-W/2+.2,-.25,.25+aj,W/2-.2+aj):g.box('iron',x+a-.03,x+a+.03,-.225,-.205,z0+h-.12,z0+h+.17)
            s.take(w,x-W*.8,x+W*.8,z0+h+.05,z0+h+.35)
        elif kind=='fold':s.put(w,s.U.get('fold',W,h,m,''),x,0,z0,'door')
        elif kind=='roll':s.put(w,s.U.get('roll',W,h,m,''),x,0,z0,'door');g.box(m,x-W/2-.1,x+W/2+.1,-.3,0,z0+h+.03,z0+h+.36);s.take(w,x-W/2-.1,x+W/2+.1,z0+h,z0+h+.4)
        else:s.put(w,s.U.get('sdoor',W,h,m,kind),x,0,z0,'door')
        if kind!='slide' and kind!='roll':g.box(s.lint,x-W/2-.15,x+W/2+.15,-.02,.05,z0+h+.002,z0+h+.24)
        if W>2.2:
            for e in(-1,1):g.tube('hrust',[(x+e*(W/2+.12),-.30,z0-.6),(x+e*(W/2+.12),-.30,z0+.75)],.07,8)
            for e in(-1,1):
                if kind!='slide':g.box('hrust',x+e*W/2-.05,x+e*W/2+.05,-.012,.08,z0,z0+h)
        if z is None:g.box('hconc',x-W/2-.25,x+W/2+.25,-(1.1 if W>1.5 else .7),.2,z0-.55,z0)
        if lamp and z0+h+.55<s.H-.2:s.lamp(w,x+(W/2+.0 if kind=='slide' else 0),z0+h+.5)
        return True
    def ramp(s,w,x0,x1,nd):
        """loading platform with steps, doors and a canopy"""
        gm=[s.gz(w,x0+(x1-x0)*j/6,d) for j in range(7) for d in(.5,2.2)];z=max(gm)+1.05
        if z+3.3>s.H or any(s.blk(w,x0+(x1-x0)*j/8,.5,.3,(.4,1.5,3,5)) for j in range(9)):return False
        g=w['g'];d=2.2;ok=0
        for j in range(nd):ok+=s.door(w,x0+(x1-x0)*(j+.5)/nd,2.2,2.4,s.q.choice(('slide','wood' if s.dm in('hplank','hgpl') else 'steel')),z,False)
        if not ok:return False
        zl=min(gm)-.5;g.box('hconc',x0,x1,-d,.03,z-.2,z);g.box('hbase',x0+.12,x1-.12,-d+.18,.0,zl,z-.2);g.box('hrust',x0-.012,x1+.012,-d-.014,-d+.09,z-.1,z+.006)
        for j in range(int((x1-x0)/1.5)):a=x0+.7+j*1.5;g.box('black',a-.09,a+.09,-d-.09,-d,z-.42,z-.12)
        k=6;ge=s.gz(w,x1+.9,1.)
        n=max(1,math.ceil((z-ge)/.18))
        for j in range(n):g.box('hconc',x1+j*.28,x1+(j+1)*.28,-1.25,-.02,zl,z-(j+1)*(z-ge)/(n+0)+.0)
        for y in(-1.22,):g.tube('hrust',[(x1-.05,y,z),(x1-.05,y,z+.95),(x1+n*.28-.05,y,ge+.95),(x1+n*.28-.05,y,ge-.1)],.02,6)
        for j in range(3):a=x0-.03;g.tube('hrust',[(a+.05,-.1-j*.95,z),(a+.05,-.1-j*.95,z+1)],.02,6)
        g.tube('hrust',[(x0+.02,-.1,z+1),(x0+.02,-2.0,z+1)],.02,6)
        h=z+2.95;st=s.q.random()<.5 or s.t in('E','C');a,b=x0-.2,x1+.2;D=d+.35                                                       # canopy
        if st:
            M=Matrix.Identity(4);s.corr(g,'hac',(a,-D,h+.0),(b,-D,h+.0),(b,0,h+.32),(a,0,h+.32),1);nb=max(2,round((b-a)/2.6))
            for j in range(nb+1):
                x=a+.15+(b-a-.3)*j/nb;g.add('hrust',[(x+e,y,zz) for e in(-.03,.03) for y,zz in((-D+.05,h-.12),(-D+.05,h-.04),(0,h+.25),(0,h+.12))],[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)]);g.tube('hrust',[(x,-D*.75,h-.05),(x,0,h-.75)],.025,6)
            for y,zz in((-D+.1,h-.03),(-D*.5,h+.13)):g.box('hrust',a+.02,b-.02,y-.03,y+.03,zz-.02,zz+.03)
        else:
            g.box('hconc',a,b,-D,.02,h,h+.16);g.box(s.felt,a-.02,b+.02,-D-.02,.0,h+.16,h+.185)
            for j in range(max(2,round((b-a)/3))+1):x=a+.4+(b-a-.8)*j/max(2,round((b-a)/3));g.tube('hrust',[(x,-D+.3,h),(x,-.02,min(s.H-.3,h+1.3))],.018,6)
        s.take(w,a,b,h-.8,h+.6);s.take(w,x0-.2,x1+n*.28+.2,s.zb,z+.2);return True
    def corr(s,g,m,a,b,c,d,rows=0,grp=None,am=.028,pitch=.177,lift=0):
        """corrugated sheets on the plane a-b (eaves) d-c (top); grp(u,v) True = translucent sheet; light version: a plain plane, waves come from the texture"""
        a,b,c,d=map(Vector,(a,b,c,d));L=(b-a).length;S=((d-a).length+(c-b).length)/2;rows=rows or max(1,round(S/2.2));nz=(b-a).cross(d-a).normalized();P=lambda u,v:a.lerp(b,u).lerp(d.lerp(c,u),v)+nz*lift;cols=max(1,round(L/1.06)) if grp else 1
        if geo.LITE:
            for i in range(cols):
                j=0
                while j<rows:
                    k=j+1;t=grp and grp(i/cols,j/rows)
                    while k<rows and (grp and grp(i/cols,k/rows))==t:k+=1
                    g.poly('hgrp' if t else m,[P(i/cols,j/rows),P((i+1)/cols,j/rows),P((i+1)/cols,k/rows),P(i/cols,k/rows)]);j=k
            return
        wv=max(1,round(L/cols/pitch))
        for j in range(rows):
            v0,v1=max(0,j/rows-.12/S) if j else 0,(j+1)/rows
            for i in range(cols):
                k=wv*6;V=[P((i+e/k)/cols,v)+nz*(am*math.cos(e/6*2*math.pi)+o) for v,o in((v0,.022),(v1,.0)) for e in range(k+1)];g.add('hgrp' if grp and grp(i/cols,j/rows) else m,V,[(e,e+1,k+2+e,k+1+e) for e in range(k)])
    def cwall(s,w,m,z0,top,holes,xs):
        """wall of corrugated sheets with openings; top may be a function of x (gable)"""
        g=w['g'];L=w['L'];H=[(x-a/2,x+a/2,z,z+h) for x,z,a,h,_ in holes];X=sorted({0,L,*xs,*[v for h in H for v in h[:2]]});y=w['y']
        for a,b in zip(X,X[1:]):
            q=(a+b)/2;cut=sorted((h[2],h[3]) for h in H if h[0]<q<h[1]);z=z0
            for c,d in cut+[(None,None)]:
                last=c is None;k=1 if geo.LITE else max(1,round((b-a)/.03));xx=[a+(b-a)*i/k for i in range(k+1)];f=lambda x:0 if geo.LITE else -.014*max(-1,min(1,1.7*math.cos(x/.2*2*math.pi)))-.014
                if last or c>z+.01:g.add(m,[(x,y+f(x),zz) for i,zz in enumerate((0,1)) for x,zz in((x,z if not i else(top(x) if last else c)) for x in xx)],[(i,i+1,k+2+i,k+1+i) for i in range(k)])
                if not last:z=max(z,d)
        for a,b,c,d in H:
            for x0,x1,z0_,z1_ in((a-.07,a,max(z0,c-.07),d+.07),(b,b+.07,max(z0,c-.07),d+.07),(a,b,d,d+.07))+(((a,b,c-.07,c),) if c>z0+.03 else ()):g.box(s.steel,x0,x1,y-.045,y+.2,z0_,z1_)
    # walls
    def body(s,w,m,gable=False,attic=None):
        """the wall itself with all openings; gable walls end in the slope of the roof"""
        g=w['g'];L=w['L'];H=s.H;y=w['y'];hs=[h for h in w['holes']];R=s.R;xm=L/2;top=lambda x:H+(R-H)*max(0,1-abs(x-xm)/xm) if gable else H
        if s.t=='E' and m in('hac','hgreen','hgrey'):
            zp=max(1.0,max(s.gz(w,L*j/8) for j in range(9))+.6);low=[(x,z,a,min(h,zp-z),0) for x,z,a,h,_ in hs if z<zp-.02];g.wall(0,L,s.zb,zp,low,'hbase',y,.2);g.box('hconc',0,L,y-.06,y+.05,zp-.02,zp+.04) if not low else None
            s.cwall(w,m,zp,top,[(x,max(z,zp),a,h-max(0,zp-z),0) for x,z,a,h,_ in hs],[xm]);
            return
        g.zcut=[v for v in(s.zp,) if v];f=(lambda z:'hdark' if z<s.zp and s.t in('A','F') and s.mat in('hred','hred2','hyel') else 'hbase' if z<s.zp and s.mat[:5]=='hrend' else m) if s.zp else m;g.wall(0,L,s.zb,H,hs,f,y,.2)
        if gable:
            P=lambda *q:g.poly(m2,[(x,y,z) for x,z in q]);m2=s.gm or m
            if m2=='hac':s.cwall(w,m2,H,top,[],[xm]);g.box(s.steel,0,L,y-.05,y+.02,H-.12,H+.03);return
            if attic and top(xm-attic[0]/2)>H+.5+attic[1]+.2:
                a,h,r=attic;z=H+.45;x0,x1=xm-a/2,xm+a/2;P((0,H),(L,H),(L-(L-x1)*(z-H)/(top(x1)-H) if 0 else x1,z),(x0,z)) ;P((0,H),(x0,z),(x0,top(x0)));P((L,H),(x1,top(x1)),(x1,z));gg=G();gg.wall(x0,x1,z,z+h,[(xm,z,a,h,r)],m2,y,.2)
                for k,(V,F) in gg.m.items():g.add(k,V,F)
                P((x0,z+h),(x1,z+h),(x1,top(x1)),(xm,R),(x0,top(x0)));s.put(w,s.U.get('steel',a,h,r,max(2,round(a/.42)),max(2,round((h-r)/.45)),s.steel,0),xm,0,z);g.box(s.trim,x0-.1,x1+.1,-.08,.1,z-.1,z)
                if r:RR=(a*a/4+r*r)/(2*r);A=math.asin(a/2/RR);house.band(g,s.arch,xm,z+h-RR,RR+.005,RR+.24,math.pi/2-A-.04,math.pi/2+A+.04,-.025,.02,10)
            else:P((0,H),(L,H),(xm,R))
    def foot(s,w,p=.05,m=None):
        """plinth in front of the wall, interrupted at doors"""
        e=-p+.004 if not w['fire'] else 0;L=w['L'];g=w['g'];cut=sorted((x-W/2,x+W/2) for x,W,z in w['doors'] if z<s.zp+.05)+[(L+p-.004,0)];z=s.zp
        if w['fire']:return
        for a,b in cut:
            if a-e>.05:g.sweep(m or('hbase' if s.mat[:5]=='hrend' or s.t=='E' else 'hdark'),[(-.03,s.zb),(p,s.zb),(p,z-.06),(0.004,z),(-.03,z)],[(e,0),(a,0)])
            e=b
    def pil(s,w,xs,d,z0,z1,m,wd=.5):
        """pilasters or columns; corner ones run round the corner"""
        L=w['L'];g=w['g']
        for x in xs:
            a,b=x-wd/2,x+wd/2
            if a<=0:a,b=-d+.004,wd
            if b>=L:a,b=L-wd,L+d-.004
            if s.blk(w,min(max(x,.3),L-.3),1,.2,(.15,)) or any(o[0]<b and o[1]>a and o[2]<z1 and o[3]>z0+.3 for o in w['occ']):continue
            g.box(m,a,b,-d,.02,z0,z1);s.take(w,a,b,-9,z1) if 0 else None;w.setdefault('pil',[]).append((a,b))
    def eaves(s,w,m,style):
        """top of the wall below a gutter or a parapet"""
        if w['fire']:return
        g=w['g'];L=w['L'];H=s.H-(.0 if s.gab else .0);e=.10
        if style=='corbel':
            top=H-.08;P=[(-e+.004,0),(L+e-.004,0)];g.sweep(m,[(-.03,top-.42),(.03,top-.42),(.03,top-.36),(-.03,top-.36)],[(-.026,0),(L+.026,0)]);g.sweep(m,[(-.03,top-.16),(.10,top-.16),(.10,top-.08),(.14,top-.08),(.14,top),(-.03,top)],[(-.096,0),(L+.096,0)]);n=int(L/(.5 if geo.LITE else .38))
            for i in range(n):x=L*(i+.5)/n;g.box(m,x-.085,x+.085,-.07,0,top-.34,top-.16)
        elif style=='slab':g.sweep('hconc',[(-.03,H-.26),(.10,H-.26),(.13,H-.10),(.13,H-.02),(-.03,H-.02)],[(-.126,0),(L+.126,0)])
        elif style=='fascia':g.sweep(m,[(-.03,H-.75),(.06,H-.75),(.06,H-.01),(-.03,H-.01)],[(-.056,0),(L+.056,0)])
    def drain(s,w,o,gut=True):
        """gutter along the eaves and downpipes"""
        g=w['g'];L=w['L'];H=s.H;y=-(o+.09)
        if w['fire']:return
        zg=H-.02 if s.gab else H-.12
        if gut:n=6;R=.085;V=[(x,y-R*math.cos(t),zg-R*math.sin(t)) for x in(-.1,L+.1) for t in[j/n*math.pi for j in range(n+1)]];g.add('zinc',V,[(j,j+1,n+2+j,n+1+j) for j in range(n)]+[(j+1,j,n+1+j,n+2+j) for j in range(0)]);g.tube('zinc',[(-.1,y-R,zg+.004),(L+.1,y-R,zg+.004)],.012,5);[g.box('zinc',x-.012,x+.012,y-R-.004,y+R,zg-.0,zg+.012) for x in[.5+j*1.2 for j in range(0 if geo.LITE else int((L-.6)/1.2))]]
        k=max(1,round(L/16));P=[.45,L-.45][:1 if L<14 else 2]+[L*j/k for j in range(1,k)]
        for p in P:
            x=s.spot(w,.09,s.gz(w,p)+.0,H-.5,p)
            if x is None or abs(x-p)>3:continue
            fl=-.1-max([.12 for a,b in w.get('pil',[]) if a-.08<x<b+.08]+[0]);zz=s.gz(w,x,.15);pr=.055
            if gut:T=[(x,y,zg-R),(x,y,zg-.22),(x,fl,zg-.32-abs(y-fl)*.8),(x,fl,zz+.25),(x,fl-.0,zz-.1)]
            else:g.box('zinc',x-.17,x+.17,fl-.13,-.0,H-.72,H-.42);g.box('zinc',x-.12,x+.12,fl-.08,-.0,H-.84,H-.72);T=[(x,fl,H-.84),(x,fl,zz+.25),(x,fl,zz-.1)]
            g.tube('zinc',T,pr,8 if geo.LITE else 12);g.tube('iron',[(x,fl,zz+1.5),(x,fl,zz-.1)],pr+.012,8 if geo.LITE else 12);s.take(w,x-.1,x+.1,-9,H-.4);z=zz+2.4
            while z<H-1:g.box('zinc',x-.075,x+.075,fl-.075,.0,z,z+.035);z+=2.2
    def ladder(s,w,pref):
        H=s.H;x=s.spot(w,.42,2.4,H,pref)
        if x is None:return
        g=w['g'];z0=s.gz(w,x)+1.6;y=-.26-(.12 if w.get('pil') else 0);s.take(w,x-.45,x+.45,z0,H)
        for e in(-.23,.23):g.tube('hrust',[(x+e,y,z0),(x+e,y,H+.95),(x+e,.05,H+.95),(x+e,.45,H+.95),(x+e,.45,H-.3)],.022,6)
        for j in range(int((H+.2-z0)/.3)):g.tube('hrust',[(x-.23,y,z0+.15+j*.3),(x+.23,y,z0+.15+j*.3)],.012,5)
        z=z0+.4
        while z<H-.2:[g.box('hrust',x+e-.02,x+e+.02,y,.02,z,z+.05) for e in(-.23,.23)];z+=2
        if H-z0>4.5:
            C=lambda z:[(x+.36*math.sin(t),y-.33+.36*math.cos(t)*-1+.0,z) for t in[-2.5+5*j/8 for j in range(9)]];zs=[z0+1.7+j*.9 for j in range(int((H+.9-z0-1.7)/.9)+1)]
            for z in zs:g.tube('hrust',C(z),.012,4)
            for j in(1,3,4,5,7):p=C(zs[0])[j];g.tube('hrust',[p,(p[0],p[1],zs[-1])],.010,4)
    def extras(s):
        """pipes, vents, cables, boxes on free stretches of wall"""
        q=s.q;W=sorted([w for w in s.W if not w['fire'] and w['L']>5],key=lambda w:w['open']);H=s.H
        if not W:return
        w=W[0];x=s.spot(w,.35,0,H-.8,w['L']*q.uniform(.2,.8))
        if x is not None:                                                                      # lagged steam pipes rising from the ground and entering the wall
            g=w['g'];zz=s.gz(w,x);zt=H-q.uniform(.9,1.3);o=-.24-(.12 if w.get('pil') else 0)
            for e,r in((-.14,.085),(.15,.06)):
                g.tube('hlag',[(x+e,o,zz-.2),(x+e,o,zt-.15),(x+e,o+.05,zt),(x+e,.05,zt)],r,8 if geo.LITE else 12);g.tube('hrust',[(x+e,.01,zt),(x+e,-.03,zt)],r+.05,10);z=zz+.7
                while z<zt-.3:g.tube('zinc',[(x+e,o,z),(x+e,o,z+.03)],r+.006,8);z+=1.0
            z=zz+1.8
            while z<zt-.3:g.box('hrust',x-.28,x+.28,o+.05,.02,z,z+.05);z+=2.1
            s.take(w,x-.35,x+.35,-9,zt+.2)
        for w in s.W:
            if w['fire'] or w['L']<4:continue
            g=w['g']
            if q.random()<.75:
                zc=max(1.4,s.gz(w,w['L']/2)+1.4);x=s.spot(w,.28,zc-.1,zc+.8,w['L']*q.random())
                if x is not None:g.box('hsg',x-.22,x+.22,-.2,.0,zc,zc+.62);g.box('hsg',x-.24,x+.24,-.22,.0,zc+.62,zc+.65);g.tube('black',[(x+.1,-.06,zc+.65),(x+.1,-.06,min(H-.6,zc+3))],.018,5);s.take(w,x-.28,x+.28,zc-.1,zc+.8)
            for _ in range(int(w['L']/14)+1):
                z=H-q.uniform(1.0,1.5)-(.4 if s.t=='A' else 0);x=s.spot(w,.42,z-.1,z+.7,w['L']*q.random())
                if x is None or q.random()<.4:continue
                g.box('hrust',x-.32,x+.32,-.05,.01,z,z+.6);[g.add('hrust',[(x+a,y,zz) for a in(-.28,.28) for y,zz in((-.05,z+.1*j+.13),(-.11,z+.1*j+.05))],[(0,1,3,2)]) for j in range(5)];g.box('hrust',x-.36,x+.36,-.16,.0,z+.6,z+.63);s.take(w,x-.42,x+.42,z-.1,z+.7)
        w=max(s.W,key=lambda w:w['open']*(not w['fire']));L=w['L'];g=w['g'];z=H-.62 if s.t!='A' else H-.72               # one loose cable
        if not w['fire'] and L>8:g.tube('black',[(.3+(L-.6)*j/40,-.03 if s.t not in('C','A') else -.16,z-.035*math.sin(j*1.9)**2) for j in range(41)],.009,4)
    # facades
    def bays(s,w,b):n=max(1,round(w['L']/b));return[w['L']*(i+.5)/n for i in range(n)],w['L']/n
    def front(s):
        q=s.q;H=s.H;o=s.o;t=s.t;W=[w for w in s.W if not w['fire'] and w['L']>4.5];s.zp=.55;s.gm=None
        s.steel=q.choice(('hsg','hsg','hsn','hsr') if t in('A','D','F') else('hsg','hsb','hsn'));s.dm=q.choice(('hplank','hgpl','hsr') if t=='A' else('hsn','hsb','hsg','hgpl') if t in('B','G') else('hsg','hsb','hsn'));s.trim='hdark' if t=='A' and s.mat!='hyel' else 'hconc';s.arch='hred' if s.mat=='hyel' else 'hdark';s.lint='hconc'
        s.felt='hfelt' if s.tone<118 else 'hfelt2' if s.tone<176 else 'hgrav'
        if not W:W=[max(s.W,key=lambda w:w['open'])]
        rank=sorted(W,key=lambda w:-(w['open']+min(25,w['L'])*.35+(14 if t=='E' and s.gab and w['k'] in(1,3) else 0)));main=rank[0];sec=rank[1] if len(rank)>1 and rank[1]['open']>7 else None
        big={'A':(3.2,3.5),'B':(3.2,3.4),'C':(4.0,4.2),'D':(3.6,3.8),'E':(4.4,4.4),'F':(2.4,2.7),'G':(2.6,2.6)}[t];bk={'A':'slide','B':q.choice(('fold','slide')),'C':'fold','D':q.choice(('fold','roll')),'E':'slide','F':'steel','G':'wood' if s.dm=='hgpl' else 'steel'}[t]
        bay={'A':4.1,'B':4.8,'C':6.0,'D':5.4,'E':5.2,'F':4.2 if o.get('old') else 3.6 if not o.get('pre') else 6.0,'G':3.3}[t]
        def mainbays(w,X):
            k=[j for j,x in enumerate(X) if s.clear(w,x)>5] or list(range(len(X)));return X[q.choice(k[len(k)//4:max(len(k)//4+1,len(k)*3//4)])]
        for w in s.W:w['X'],w['bw']=s.bays(w,bay);w['gab']=s.gab and w['k'] in(1,3);w['px']=[j*w['bw'] for j in range(len(w['X'])+1)]
        # loading platform on a long free side of the larger halls
        if t in('A','B','C','D','F') and s.b['eaves_h']>=6 and s.b['id'] not in('t203',) and q.random()<.62:
            for w in rank:
                if w['L']>17 and w['open']>9:
                    n=2 if w['L']<30 else 3;j=max(0,len(w['X'])//2-n+ (1 if len(w['X'])>4 else 0));a=w['px'][j]+.1
                    if s.ramp(w,a,min(w['L']-3.2,a+w['bw']*n-.2),n):break
        if t=='G':                                                       # yard building: a row of garage doors on the free side
            w=main;k=max(2,int(len(w['X'])*q.uniform(.4,.8)));f=q.random()<.5;Q=[x for x in(w['X'] if f else w['X'][::-1]) if s.clear(w,x)>5][:k]
            for x in Q:s.door(w,x,min(2.6,w['bw']-.55),2.5,bk,lamp=False)
            for x in w['X']:
                if s.fit(w,x-.6,x+.6,.5,2):s.door(w,x,1.0,2.1,'wood' if s.dm=='hgpl' else 'glazed');break
        else:
            m=[(main,1 if t!='E' else 1)]+([(sec,1)] if sec and t!='F' else [])
            for w,n in m:
                for _ in range(4):
                    x=mainbays(w,w['X']) if not(w['gab'] and (len(w['X'])%2 or t=='E')) else w['L']/2;hh=min(big[1],H-1.1)
                    if s.door(w,x,min(big[0],w['bw']-.7),hh,bk if big[0]>2.5 else 'steel'):break
            for w in rank[:3]:
                X=w['X'][:];q.shuffle(X)
                for x in X:
                    if s.clear(w,x)>2 and s.door(w,x+(w['bw']*.0),1.1 if t!='F' else 1.6,2.2,'glazed' if q.random()<.4 else 'steel'):
                        if t=='F' or q.random()<.6:
                            z=s.gz(w,x)+2.7;w['g'].box('hconc',x-1.1,x+1.1,-.95,.0,z,z+.1) if H>z+1.2 and not s.blk(w,x,z,1) else None;s.take(w,x-1.1,x+1.1,z-.1,z+.2)
                        break
        # windows
        for w in s.W:
            if w['fire'] or w['L']<2.2:continue
            X,bw=w['X'],w['bw'];rear=w['open']<5
            if t=='A':
                for x in X:
                    ww=min(2.5,bw-1.35);h=H-1.25-1.15;r=.32
                    if h>2.9 or not rear:s.win(w,x,1.25,ww,min(h,3.9),r)
                    else:s.win(w,x,H-2.75,ww,1.4,r)
                    # high window over a door
                    s.win(w,x,H-2.0,ww,.9,.2,rows=1)
            elif t=='B':
                g=w['g'];z=1.35 if H<5.6 else 1.5;h=min(2.4,H-z-1.0);f=len(X)
                for j,x in enumerate(X):
                    if (j*7+len(s.i)+int(s.b['g']*10))%6==5:s.win(w,x,z+.2,1.3,min(1.5,h),kind='gdr');continue
                    d=min(1.5,(bw-1.1)/2-.1);d=round(d,1);k=0
                    for e in(-1,1):k+=s.win(w,x+e*(d/2+.11),z,d,h,cols=3,head=0)
                    if k==2:zz=max(o_[3] for o_ in w['occ'][-2:])-.25;g.box('hconc',x-d-.35,x+d+.35,-.03,.03,zz,zz+.24);g.box('hconc',x-.105,x+.105,-.02,.05,zz-h+.0,zz)
                    elif not k:s.win(w,x,H-1.75,2*d,.8,rows=1,cols=6)
            elif t=='C':
                for x in X:
                    a=bw-.62
                    if w['gab'] and rear:continue
                    if H>6.6:s.win(w,x,1.5,a,1.5,cols=max(3,round(a/.95)),rows=2,head=0);s.win(w,x,H-2.3,a,1.2,cols=max(3,round(a/.95)),rows=1,head=0)
                    else:s.win(w,x,1.6,a,min(2.1,H-2.7),cols=max(3,round(a/.95)),rows=3,head=0)
            elif t=='D':
                for x in X:
                    a=bw-1.0;h=min(4.4,H-1.6-1.0)
                    if not rear:s.win(w,x,1.6,a,h,cols=max(4,2*round(a/1.1)),rows=max(3,round(h/.62)),head=1)
                    s.win(w,x,H-2.1,a,1.1,cols=max(4,2*round(a/1.1)),rows=2)
            elif t=='E':
                for x in X:s.win(w,x,max(1.5,H-2.6),bw-1.3,1.2,cols=max(4,round(bw/.6)),rows=2,head=0) if H<7 else(s.win(w,x,1.6,bw-1.3,1.5,cols=6,rows=2,head=0),s.win(w,x,H-2.2,bw-1.3,1.2,cols=6,rows=2,head=0))
            elif t=='F':
                fl=o['fl'];fh=(H-.75)/fl;st=X[len(X)//2] if w is main and len(X)>3 else None
                for x in X:
                    for f in range(fl):
                        z=f*fh+1.15;h=min(2.5,fh-1.75)
                        if x==st:                                       # stairs: windows between the floors
                            if f:s.win(w,x,f*fh-.2,1.5,min(2.0,fh-1.2),rows=4,cols=3,rise=.2 if o.get('old') else 0)
                        elif o.get('old'):s.win(w,x,z,min(2.2,bw-1.5),h,.28)
                        elif o.get('pre'):s.win(w,x,z,bw-.62,min(1.8,h+.2),cols=6,rows=2,head=0)
                        else:s.win(w,x,z,1.9,min(1.6,h+.2),kind='gdr')
            elif t=='G':
                for x in X:
                    h=1.2 if not rear else .7;z=1.2 if not rear else H-1.7
                    if q.random()<(.85 if not rear else .5):s.win(w,x,z,1.3 if not rear else 1.0,min(h,H-z-.7),kind='gdr' if q.random()<.35 and not rear else 'steel',cols=3,rows=3 if not rear else 1)
        s.dress()
    def dress(s):
        t=s.t;H=s.H;q=s.q;ov=s.b['eaves_h']<5.6 and not s.gab and t=='G';s.ov=ov
        s.gm='hac' if t=='C' and s.gab else None
        for w in s.W:
            L=w['L'];g=w['g'];gab=w['gab'];X=w['px'];m=s.mat
            if t=='A' or(t=='F' and s.o.get('old')):
                if not w['fire']:s.pil(w,X,.12,s.zb,H-(.5 if not gab else .1),m,.55)
                if not gab:s.eaves(w,m,'corbel')
                s.foot(w,.05 if t=='F' else .055)
                if gab and not w['fire']:
                    for j in range(2,len(X)-2 if len(X)>4 else 0):
                        x=X[j];zt=H+(s.R-H)*(1-abs(x-L/2)/(L/2))-.55
                        if zt>H+.4 and abs(x-L/2)>1.4:g.box(m,x-.275,x+.275,-.12,.02,H-.1,zt)
                    s.gb=1;g.sweep(m,[(-.03,H-.05),(.07,H-.05),(.07,H+.06),(-.03,H+.1)],[(0,0),(L,0)]) if 0 else None
                    for x in(L*.25,L*.75):[g.tube('iron',[(x-.18,-.035,H-.3),(x+.18,-.035,H+.06)],.018,5),g.tube('iron',[(x+.18,-.035,H-.3),(x-.18,-.035,H+.06)],.018,5)]
                if t=='F' and not w['fire']:
                    fh=(H-.75)/s.o['fl']
                    for f in range(1,s.o['fl']):z=f*fh+.55;[g.box(m,a+.28,b-.28,-.05,.01,z,z+.16) for a,b in zip(X,X[1:]) if not any(o[0]<b-.28 and o[1]>a+.28 and o[2]<z+.16 and o[3]>z for o in w['occ'])]
            elif t=='B' or(t=='F' and not s.o.get('pre')):
                s.foot(w)
                if not gab:s.eaves(w,m,'slab')
                if not w['fire'] and L>12 and t=='B':s.pil(w,X[::2] if len(X)%2 else X,.05,s.zp,H-.3,m,.45)
            elif t=='C' or t=='F':
                s.zp=.55
                if not w['fire']:
                    s.pil(w,X,.13,s.zb,H-.02,'hconc',.42)
                    for a,b in zip(X,X[1:]):                             # joints between the panels
                        z=.6
                        while z<H-.5:
                            if not any(o[0]<b-.2 and o[1]>a+.2 and o[2]+.15<z<o[3]-.2 for o in w['occ']):g.box('black',a+.21,b-.21,-.003,.01,z-.009,z+.009)
                            z+=1.2
                if not gab:s.eaves(w,'hac' if 0 else 'hconc','fascia')
            elif t=='D':
                s.foot(w)
                if not w['fire']:
                    s.pil(w,X,.03,s.zb,H-.4,'hconc',.4)
                s.eaves(w,'hconc','slab');g.box('hconc',.1,L-.1,w['y']-.02,w['y']+.02,H-.65,H-.26)
            elif t=='G':s.foot(w,.03)
            elif t=='E' and not w['fire']:
                for a,b in((-.055,.09),(L-.09,L+.055)):g.box(s.mat,a,b,-.055,.03,1.6 if 0 else max(1.05,s.gz(w,a)+.7),H-.05)
            wall=('hrend3' if s.mat[:5]=='hrend' else 'hred2' if s.mat in('hred','hred2','hyel','hsand') else 'hpre') if w['fire'] and t!='E' else m
            s.body(w,wall,gab,((1.6,1.6,.25) if t=='A' else(1.6,1.0,0)) if not w['fire'] and t in('A','B') else None)
            if gab:continue
            s.drain(w,.35 if s.gab or ov else 0,s.gab or(ov and w is max((v for v in s.W if not v['fire']),key=lambda v:v['L'],default=None))) if s.gab or not ov or w is max((v for v in s.W if not v['fire']),key=lambda v:v['L'],default=None) else None
        F=[w for w in s.W if not w['fire'] and w['L']>5 and not w['gab']]
        if F and H>4.8 and not s.gab:w=min(F,key=lambda w:w['open']);s.ladder(w,w['L']*q.uniform(.3,.8))
        s.extras()
    # roofs
    def off(s,D):
        P=s.l;n=len(P);O=[]
        for k in range(n):
            a,p,e=P[k-1],P[k],P[(k+1)%n];nn=lambda u,v:((v[0]-u[0])/math.dist(u,v),(v[1]-u[1])/math.dist(u,v));u,v=nn(a,p),nn(p,e);d0,d1=D[k-1],D[k];X=(p[0]-u[1]*d0,p[1]+u[0]*d0);Y=(p[0]-v[1]*d1,p[1]+v[0]*d1);den=u[0]*v[1]-u[1]*v[0]
            if abs(den)<.08:O.append(((X[0]+Y[0])/2,(X[1]+Y[1])/2));continue
            t=((Y[0]-X[0])*v[1]-(Y[1]-X[1])*v[0])/den;O.append((X[0]+u[0]*t,X[1]+u[1]*t))
        return O
    def ring(s,m,A,B,za,zb):
        """strip between two outlines"""
        n=len(A)
        for k in range(n):j=(k+1)%n;s.g.poly(m,[(*A[k],za),(*A[j],za),(*B[j],zb),(*B[k],zb)])
    def flat(s):
        g=s.g;H=s.H;n=s.n;z0=lambda d:[d]*n
        if s.ov:
            O=s.off([0.02 if w['fire'] else -.35 for w in s.W]);I=s.off(z0(.05));J=[(a[0]+(b[0]-a[0])*.35,a[1]+(b[1]-a[1])*.35) for a,b in zip(O,I)];s.deck=H;fm=s.felt
            g.poly(fm,[(*p,H) for p in J]);s.ring(fm,O,J,H+.05,H);s.ring('zinc',O,O,H-.13,H+.05);s.ring('hplank',I,O,H-.2,H-.13);E=s.off(z0(.0));s.ring(s.mat,I,I,H-.2,H)
        else:
            t=.32;I=s.off(z0(t));s.deck=H-.38;C0=s.off([-.0 if w['fire'] else -.16 if s.t=='A' or s.o.get('old') else -.15 if s.t in('B','D','F') and not s.o.get('pre') else -.09 for w in s.W]);C1=s.off(z0(t+.03));m='zinc' if s.t in('A','F') else 'hconc'
            g.poly(s.felt,[(*p,s.deck) for p in I]);s.ring(s.felt,I,s.off(z0(t-.0)),s.deck,H);h=.05;s.ring(m,C0,C0,H-.03,H+h);s.ring(m,C0,C1,H+h,H+h+.012);s.ring(m,C1,C1,H+h+.012,H-.03);s.ring(m,C1,C0,H-.03,H-.03);J=s.off(z0(t+.14));s.ring(s.felt,J,I,s.deck+.005,s.deck+.14)
        s.I=s.off(z0(.45));xs=[p[0] for p in s.I];ys=[p[1] for p in s.I]
        # laps of the felt
        y=min(ys)+.7
        while y<max(ys):
            X=sorted((a[0]+(b[0]-a[0])*(y-a[1])/(b[1]-a[1])) for a,b in zip(s.I,s.I[1:]+s.I[:1]) if (a[1]>y)!=(b[1]>y))
            if s.felt!='hgrav' and not geo.LITE:[g.box(s.felt,a,b,y,y+.10,s.deck-.01,s.deck+.012) for a,b in zip(X[::2],X[1::2]) if b-a>.5]
            y+=.95
        for f in FE.get(s.i,[]):s.feature(*f)
        q=s.q;A=abs(sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(s.I,s.I[1:]+s.I[:1])))/2;T=0;k=0
        while k<max(3,int(A/90)) and T<60:
            T+=1;x,y=q.uniform(min(xs),max(xs)),q.uniform(min(ys),max(ys))
            if s.free(x,y,.7):s.cap(x,y,q.randrange(4));k+=1
    def free(s,x,y,r):
        if not inside(s.I,x,y) or edist(s.I,x,y)<r or any(math.hypot(x-a,y-b)<r+c for a,b,c in getattr(s,'rf',[])):return False
        p=s.wor((x,y));return not any(h>s.deck-.2 and(inside(P,*p) or edist(P,*p)<r) for P,h in s.near)
    def res(s,x,y,r):s.rf=getattr(s,'rf',[])+[(x,y,r)]
    def cap(s,x,y,k):
        g=s.g;z=s.deck;n=8 if geo.LITE else 14;s.res(x,y,.5)
        if k==0:g.tube('zinc',[(x,y,z-.1),(x,y,z+.55)],.11,n);g.tube('zinc',[(x,y,z+.6),(x,y,z+.66),(x,y,z+.8)],[.24,.24,.03],n);[g.box('zinc',x+.09*a-.01,x+.09*a+.01,y+.09*b-.01,y+.09*b+.01,z+.5,z+.62) for a,b in((1,0),(-1,0),(0,1),(0,-1))]
        elif k==1:g.tube('iron',[(x,y,z-.1),(x,y,z+.45)],.055,n);g.tube('zinc',[(x,y,z-.02),(x,y,z+.12)],[.16,.07],n)
        elif k==2:g.box('hdark',x-.3,x+.3,y-.3,y+.3,z-.1,z+.75);g.box('hconc',x-.36,x+.36,y-.36,y+.36,z+.75,z+.82);[g.box('black',x-.2,x+.2,y+e*.301-.002,y+e*.301+.002,z+.42,z+.64) for e in(-1,1)]
        else:g.box('zinc',x-.45,x+.45,y-.4,y+.4,z-.1,z+.32);g.box('zinc',x-.5,x+.5,y-.45,y+.45,z+.32,z+.37)
    def tile(s,px,py):
        r=s.b['ring'];xs=[p[0] for p in r];ys=[p[1] for p in r];h=max(max(xs)-min(xs),max(ys)-min(ys))/2+7;return s.loc(((min(xs)+max(xs))/2+(px-150)*2*h/300,(min(ys)+max(ys))/2-(py-150)*2*h/300))
    def feature(s,k,*a):
        g=s.g;z=s.deck;P=s.tile(*a[:2])
        def pull(p,r):                                                                       # keep inside the parapet
            c=(sum(v[0] for v in s.I)/len(s.I),sum(v[1] for v in s.I)/len(s.I))
            for _ in range(60):
                if inside(s.I,*p) and edist(s.I,*p)>=r:break
                p=(p[0]+(c[0]-p[0])*.04,p[1]+(c[1]-p[1])*.04)
            return p
        if k in('mon','sky','joint'):
            A,B=P,s.tile(*a[2:4]);d=(B[0]-A[0],B[1]-A[1]);ax=0 if abs(d[0])>abs(d[1]) else 1
            if 1:
                m=(A[1-ax]+B[1-ax])/2;A,B=[(p[0],m) if ax==0 else(m,p[1]) for p in(A,B)]
            if k=='joint':
                A,B=[pull(p,.0) for p in(A,B)];l=math.dist(A,B)
                if l<2:return
                n=(-(B[1]-A[1])/l*.13,(B[0]-A[0])/l*.13);V=[(p[0]+e*n[0],p[1]+e*n[1],zz) for zz in(z-.1,z+.24) for p,e in((A,-1),(B,-1),(B,1),(A,1))];g.add(s.felt if s.felt!='hgrav' else 'hconc',V,BOX);V=[(p[0]+e*n[0]*1.3,p[1]+e*n[1]*1.3,zz) for zz in(z+.24,z+.27) for p,e in((A,-1),(B,-1),(B,1),(A,1))];g.add('zinc',V,BOX);[s.res(A[0]+(B[0]-A[0])*j/12,A[1]+(B[1]-A[1])*j/12,.5) for j in range(13)];return
            w=a[4];A,B=[pull(p,w/2+.2) for p in(A,B)]
            if ax==0:m=(A[1]+B[1])/2;x0,x1=sorted((A[0],B[0]))
            else:m=(A[0]+B[0])/2;x0,x1=sorted((A[1],B[1]))
            T=(lambda x,y,zz:(x,m+y,zz)) if ax==0 else(lambda x,y,zz:(m-y,x,zz));(s.monitor if k=='mon' else s.sky)(g,T,x0,x1,w,z);[s.res(*T(x0+(x1-x0)*j/12,0,0)[:2],w/2+.6) for j in range(13)]
        elif k=='lite':
            p=pull(P,1.4)
            if s.free(*p,1.1):s.sky(g,lambda x,y,zz:(p[0]+x,p[1]+y,zz),-1.1,1.1,1.5,z);s.res(*p,1.6)
        elif k=='cap':
            p=pull(P,.6)
            if s.free(*p,.5):s.cap(*p,2 if s.i=='t81' else 0)
        elif k=='drum':
            p=pull(P,a[2]+.1);r=min(a[2],edist(s.I,*p)-.05);g.tube('hconc',[(*p,z-.1),(*p,z+.24)],r,48);g.tube('hgrav',[(*p,z+.24),(*p,z+.27),(*p,z+.3)],[r+.05,r+.05,.1],48);s.res(*p,r)
        elif k=='stack':
            p=pull(P,.8);g.box('hconc',p[0]-.5,p[0]+.5,p[1]-.5,p[1]+.5,z-.1,z+.25);g.tube('hrust',[(*p,z+.2),(*p,z+4.6)],.19,16);g.tube('zinc',[(*p,z+4.75),(*p,z+4.95)],[.32,.03],12);[g.tube('iron',[(p[0]+.12*c,p[1]+.12*e,z+4.5),(p[0]+.12*c,p[1]+.12*e,z+4.8)],.012,4) for c,e in((1,0),(-1,0),(0,1))]
            for t in(.5,2.6,4.7):g.tube('iron',[(*p,z+3.4),(p[0]+2*math.cos(t),p[1]+2*math.sin(t),z)],.008,4)
            s.res(*p,1.)
        elif k=='plant':
            p=pull(P,1.6);x,y=p;g.box('zinc',x-1.1,x+1.1,y-.7,y+.7,z+.12,z+1.25);[g.box('iron',x+e*.9-.05,x+e*.9+.05,y-.65,y+.65,z-.05,z+.12) for e in(-1,1)];g.tube('zinc',[(x+1.0,y,z+.8),(x+1.7,y,z+.8),(x+1.7,y,z-.1)],.24,14);g.tube('zinc',[(x-.4,y,z+1.2),(x-.4,y,z+2.2)],.2,14);s.res(x,y,2.1)
    def sky(s,g,T,x0,x1,w,z,h=None):
        """kerb with a small glazed saddle roof"""
        b=.32;h=h or w*.32;y=w/2;q=lambda m,*P:g.poly(m,[T(*p) for p in P])
        for a in(((x0,-y),(x1,-y)),((x1,-y),(x1,y)),((x1,y),(x0,y)),((x0,y),(x0,-y))):q(s.felt if s.felt!='hgrav' else 'hconc',(*a[0],z-.05),(*a[1],z-.05),(*a[1],z+b),(*a[0],z+b))
        n=max(2,round((x1-x0)/.7));e=.04
        for i in range(n):
            a,c=x0+(x1-x0)*i/n,x0+(x1-x0)*(i+1)/n
            for f in(-1,1):P=[(a,f*(y+e),z+b),(c,f*(y+e),z+b),(c,0,z+b+h),(a,0,z+b+h)];q('hgl2' if (i*3+f)%4 else 'hgl',*(P if f<0 else P[::-1]))
        for i in range(n+1):
            a=x0+(x1-x0)*i/n
            for f in(-1,1):V=[T(a+d,f*yy,zz) for d in(-.018,.018) for yy,zz in((y+e,z+b),(y+e,z+b+.035),(0,z+b+h+.035),(0,z+b+h))];g.add('hrust',V,[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3)])
        for a in(x0,x1):q('zinc',(a,-y-e,z+b),(a,y+e,z+b),(a,0,z+b+h))
        V=[T(a,yy,zz) for a in(x0-.05,x1+.05) for yy,zz in((-.12,z+b+h-.02),(0,z+b+h+.05),(.12,z+b+h-.02))];g.add('zinc',V,[(0,3,4,1),(1,4,5,2)])
        V=[T(a,yy,zz) for zz in(z+b-.05,z+b+.012) for a,yy in((x0-.05,-y-.06),(x1+.05,-y-.06),(x1+.05,y+.06),(x0-.05,y+.06))];g.add('zinc',V,BOX[2:])
    def monitor(s,g,T,x0,x1,w,z,h=1.25,rise=.45,base=.35,low=.05):
        """raised lantern with glazed sides and its own shallow saddle roof"""
        y=w/2;q=lambda m,*P:g.poly(m,[T(*p) for p in P]);wood='hplank' if s.mat in('hred','hyel','hred2') else 'zinc';n=max(2,round((x1-x0)/.8));zt=z+base+h
        for f in(-1,1):
            q(wood,(x0,f*y,z-low),(x1,f*y,z-low),(x1,f*y,z+base),(x0,f*y,z+base));q(wood,(x0,f*y,zt-.12),(x1,f*y,zt-.12),(x1,f*y,zt),(x0,f*y,zt))
            for i in range(n):a,c=x0+(x1-x0)*i/n,x0+(x1-x0)*(i+1)/n;q('hgl2' if (i*5+f)%7==0 else 'hgl',(a,f*(y-.03),z+base),(c,f*(y-.03),z+base),(c,f*(y-.03),zt-.12),(a,f*(y-.03),zt-.12))
            for i in range(n+1):
                a=x0+(x1-x0)*i/n;t=.05 if i%4==0 else .02;V=[T(b,f*yy,zz) for zz in(z+base-.02,zt-.1) for b,yy in((a-t,y+.02),(a+t,y+.02),(a+t,y-.05),(a-t,y-.05))];g.add(s.steel,V,BOX)
            V=[T(b,f*yy,zz) for zz in(z+base-.06,z+base) for b,yy in((x0-.04,y+.07),(x1+.04,y+.07),(x1+.04,y-.05),(x0-.04,y-.05))];g.add('zinc',V,BOX)
            if h>.9:V=[T(b,f*yy,zz) for zz in(z+base+(h-.12)/2-.015,z+base+(h-.12)/2+.015) for b,yy in((x0,y+.01),(x1,y+.01),(x1,y-.05),(x0,y-.05))];g.add(s.steel,V,BOX)
        for a in(x0,x1):q(wood,(a,-y,z-low),(a,y,z-low),(a,y,zt),(a,0,zt+rise),(a,-y,zt))
        o=.22;zo=zt-rise*o/y;V=[T(a,yy,zz) for a in(x0-.2,x1+.2) for yy,zz in((-y-o,zo-.05),(-y-o,zo+.03),(0,zt+rise+.08),(y+o,zo+.03),(y+o,zo-.05),(0,zt+rise))];g.add(s.felt if not s.gab else s.gf,V,[(1,7,8,2),(2,8,9,3)]);g.add('hplank',V,[(0,6,7,1),(3,9,10,4),(4,10,11,5),(5,11,6,0),(0,1,2,3,4,5),(6,11,10,9,8,7)])
    def gable(s):
        g=s.g;q=s.q;H,R=s.H,s.R;l=s.l;pale=s.tone>150 or s.t in('E','C');s.gf='hac' if pale else 'hfelt';par=s.t=='A';w1,w3=s.W[1],s.W[3];r0,r1=(*s.m0,R),(*s.m1,R);sl=0;D=[]
        for a,b,ra,rb,w in((l[0],l[1],r0,r1,s.W[0]),(l[2],l[3],r1,r0,s.W[2])):
            a,b,ra,rb=Vector((*a,H)),Vector((*b,H)),Vector(ra),Vector(rb);o=.0 if w['fire'] else .35;en=lambda W:-.12 if par or W['fire'] else .18;wa,wb=(w3,w1) if w['k']==0 else(w1,w3);d=(rb-ra).normalized()
            for p,rr in((a,ra),(b,rb)):
                h=math.hypot(p.x-rr.x,p.y-rr.y);sl=max(sl,(R-H)/h);p+=(p-rr)*(o/h)
            a-=d*en(wa);ra-=d*en(wa);b+=d*en(wb);rb+=d*en(wb);Z=Vector((0,0,1));n=6;P=lambda u,v,e=0,a=a,b=b,ra=ra,rb=rb:a.lerp(b,u).lerp(ra.lerp(rb,u),v)+Vector((0,0,e));cs=s.gf=='hac';up,lo=(-.0,-.07) if cs else(.06,-.06);D.append(P)
            sp=s.o.get('pale',0);U=[j/n for j in range(n+1)]+([1-sp if w['k']==0 else sp] if sp else []);U=sorted(U);n=len(U)-1
            for j in range(n):
                u,v=U[j],U[j+1]
                if not cs:g.poly('hgrav' if sp and ((u+v)/2>1-sp if w['k']==0 else(u+v)/2<sp) else s.gf,[P(u,0,up),P(v,0,up),P(v,1,up),P(u,1,up)])
                g.poly('hplank' if s.t!='C' else 'hsg',[P(v,0,lo),P(u,0,lo),P(u,1,lo),P(v,1,lo)])
            g.poly('hplank' if not cs else 'zinc',[P(0,0,lo),P(1,0,lo),P(1,0,up),P(0,0,up)]);g.poly('hplank',[P(0,1,lo),P(0,0,lo),P(0,0,up),P(0,1,up)]);g.poly('hplank',[P(1,0,lo),P(1,1,lo),P(1,1,up),P(1,0,up)])
            L=(b-a).length
            if cs:
                ln=max(1,round(L/6));gr=(lambda u,v:.34<v<.8 and int(u*L/1.06)%6 in(2,3)) if s.t in('E','C') or s.b['id']=='t40' else None
                if geo.LITE or gr is None:pass
                s.corr(g,'hac',P(0,0),P(1,0),P(1,1),P(0,1),0,gr,lift=.045)
            else:
                k=round(L/1.0)
                for j in range(1,k):                                                         # triangular battens under the felt
                    x=j/k;t=.03/L;mt='hgrav' if sp and (x>1-sp if w['k']==0 else x<sp) else s.gf;g.add(mt,[P(x-t,0,up-.002),P(x+t,0,up-.002),P(x,0,up+.045),P(x-t,1,up-.002),P(x+t,1,up-.002),P(x,1,up+.045)],[(0,1,2),(0,2,5,3),(1,4,5,2)])
        e=-.1 if par else .2;x0,x1=s.m0[0]-(e if not w3['fire'] else -.1),s.m1[0]+(e if not w1['fire'] else -.1);y=s.m0[1];z=R+(.10 if s.gf=='hac' else .075);k=.26;c=sl*k          # ridge piece
        g.add('hac' if s.gf=='hac' else s.gf,[(x,y+a,z+b) for x in(x0,x1) for a,b in((-k,-c),(-.06,-.06*sl+.03),(.06,-.06*sl+.03),(k,-c),(0,-c-.05))],[(0,5,6,1),(1,6,7,2),(2,7,8,3),(3,8,9,4),(4,9,5,0),(0,1,2,3,4),(9,8,7,6,5)])
        for w,W2 in((w1,0),(w3,0)):                                                           # gable tops
            L=w['L'];gg=w['g'];xm=L/2;sg=(R-H)/xm;yy=w['y']
            if par or w['fire']:
                t=.34;p=.26;Q=[(-.0,H-.1),(-.0,H+p),(.35,H+p+sg*.12),(xm,R+p),(L-.35,H+p+sg*.12),(L,H+p),(L,H-.1)];back=.02+t
                P=[(x,z) for x,z in Q];hh=lambda x:H+(R-H)*(1-abs(x-xm)/xm)
                gg.poly(s.mat if s.t!='E' else 'hbase',[(0,yy+.0,H),(xm,yy+.0,R),(xm,yy,R+p),(.35,yy,Q[2][1]),(0,yy,H+p)]);gg.poly(s.mat if s.t!='E' else 'hbase',[(L,yy,H),(L,yy,H+p),(L-.35,yy,Q[2][1]),(xm,yy,R+p),(xm,yy,R)])
                gg.poly('hbase',[(x,back,z) for x,z in reversed(Q[1:6])]+[(0,back,H-.1),(xm,back,R-.1),(L,back,H-.1)])
                for a,b in zip(Q[1:5],Q[2:6]):house.prism(gg,'hconc' if s.q.random()<2 else 'zinc',[a,b,(b[0],b[1]+.07),(a[0],a[1]+.07)],yy-.06,back+.05)
                for x in(0,L):gg.poly(s.mat if s.t!='E' else 'hbase',[(x,yy,H-.1),(x,back,H-.1),(x,back,H+p),(x,yy,H+p)])
            else:                                                                            # verge boards
                for f in(0,1):
                    a,b=(0,H),(xm,R);a=(a[0]-.35,a[1]-.35*sg);V=[(x if not f else L-x,y_,z+d) for y_ in(-.2,-.165) for x,z in(a,b) for d in(-.12,.09)];gg.add('hplank' if s.gf!='hac' else 'zinc',V,[(0,1,3,2),(4,6,7,5),(1,5,7,3),(0,2,6,4),(0,4,5,1)])
        s.deck=H;Rl=s.m1[0]-s.m0[0];xa=s.m0[0]
        if s.o.get('lan'):
            w=2.4;f=.12;b=.3;s.monitor(g,lambda x,yy,zz:(x,y+yy,zz),xa+Rl*f,xa+Rl*(1-f),w,R-.25,.62,.32,b,sl*w/2+.05)
        else:
            nv=max(2,int(Rl/7))
            for j in range(nv):                                                               # ridge or slope ventilators
                x=xa+Rl*(j+.5)/nv;z=R
                if s.t in('E','C','B'):g.tube('zinc',[(x,y,z-.1),(x,y,z+.42)],.16,12);g.tube('zinc',[(x,y,z+.48),(x,y,z+.54),(x,y,z+.68)],[.33,.33,.04],12);[g.box('zinc',x+.13*a_-.012,x+.13*a_+.012,y+.13*b_-.012,y+.13*b_+.012,z+.4,z+.5) for a_,b_ in((1,0),(-1,0),(0,1),(0,-1))]
        if not pale and s.t in('A','B'):                                                     # skylights lying in the slope, chimney
            for si,P in enumerate(D):
                L=Rl;k=max(1,int(L/8))
                for j in range(k):
                    u=(j+.5)/k;du=.55/L;v0,v1=.38,.60
                    if s.o.get('lan'):v0,v1=.22,.42
                    V=[P(u-du,v0,.05),P(u+du,v0,.05),P(u+du,v1,.05),P(u-du,v1,.05)];T=[v+Vector((0,0,.13)) for v in V];g.add('zinc',V+T,[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]);m=(T[0]+T[1])/2;n=(T[2]+T[3])/2
                    for a,b,c,d in((T[0],m,n,T[3]),(m,T[1],T[2],n)):e=(b-a)*.06;g.poly('hgl2' if (j+si)%3 else 'hgl',[a+e,b-e,c-e,d+e])
                    for p,o in((T[0],T[3]),(m,n),(T[1],T[2])):t=Vector((.03,0,0));z_=Vector((0,0,.025));g.add('zinc',[p-t,p+t,o+t,o-t,p-t+z_,p+t+z_,o+t+z_,o-t+z_],BOX)
        if s.t in('A','B') and q.random()<.7:
            P=D[q.randrange(2)];p=P(q.choice((.16,.84)) if not s.o.get('lan') else .06,.72);x,yy,z=p;w=.32;g.box('hred' if s.mat!='hred2' else 'hred2',x-w,x+w,yy-w,yy+w,z-.8,R+.95);g.box('hconc',x-w-.06,x+w+.06,yy-w-.06,yy+w+.06,R+.95,R+1.03);g.tube('pot',[(x,yy,R+1.02),(x,yy,R+1.3)],[.12,.1],10)
    def run(s):
        s.front();(s.gable if s.gab else s.flat)()
        bv={'hconc':.012,'hdark':.008,'hred':.008,'hyel':.008,'hred2':.008} if not geo.LITE else 0
        for w in s.W:w['g'].make(f"{s.i} wall {w['k']}",w['M'],s.c.M,bv,s.c.C)
        s.g.make(s.i+' roof',s.F,s.c.M,bv,s.c.C)
def build(c):
    U=Units(c)
    for i in c.ids:
        try:h=Hall(c,i,U);h.run()
        except Exception as e:print('NOTE failed',i,repr(e));raise
        if c.lite or len(c.ids)<12:print('NOTE',i,h.t,h.mat,'fire',[w['k'] for w in h.W if w['fire']],'windows',sum(len(w['holes']) for w in h.W),'doors',sum(len(w['doors']) for w in h.W))
