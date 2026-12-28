"""Offices, institute, kindergarten of the 1950s-1980s. Evidence and guesses per building: notes/modern.md"""
import bpy,math,random
from mathutils import Matrix,Vector
import geo,mats,house
from geo import G
IDS=['s599','s602','t34','s835','s830','s831','s834','s962','t202','t68','t44','t66','t67']
WTZ=['s835','s830','s831','s834']
WEB={}
# ---------------------------------------------------------------- materials
def con(name,img,tint,size=1,var=.35,streak=.5,bd=.004,rough=.88,grit=0,mott=0):
    """concrete or stone panel: tone varies per panel, rain streaks, soot in the joints"""
    m=mats.N(name);a=m.img(img,size=size);c=m.mix(1,a,tint,'MULTIPLY');i=m.island();c=m.mix(m.ramp(i,0,1,0,var),c,m.mix(1,c,(.62,.61,.6),'MULTIPLY'))
    if mott:                                                         # render: old damp patches, repairs, fine grain
        c=m.mix(m.ramp(m.noise(.35,6),.42,.68,0,mott),c,m.mix(1,c,(.60,.57,.52),'MULTIPLY'));c=m.mix(m.ramp(m.noise(.8,2,.4),.63,.65,0,mott*.6),c,m.mix(1,c,(1.22,1.2,1.16),'MULTIPLY'));c=m.mix(m.ramp(m.noise(55,3,.7),.35,.65,0,.35),c,m.mix(1,c,(.6,.58,.55),'MULTIPLY'))
    if grit:                                                         # exposed pebbles
        v=m.n('ShaderNodeTexVoronoi');m.l(m.map(grit),v.inputs['Vector']);v.inputs['Scale'].default_value=1;p=m.bw(v.outputs['Color']);c=m.mix(m.ramp(p,.25,.75,0,.6),c,m.mix(1,c,(1.7,1.6,1.45),'MULTIPLY'));c=m.mix(m.ramp(v.outputs['Distance'],.35,.6,0,.55),c,m.mix(1,c,(.4,.38,.35),'MULTIPLY'))
    s=m.noise(1,5,.6,vec=m.map((2.7,2.7,.11)));c=m.mix(m.ramp(s,.5,.75,0,streak),c,m.mix(1,c,(.42,.4,.37),'MULTIPLY'));c=m.mix(m.ramp(m.ao(.25),.45,.95,.6,0),c,m.mix(1,c,(.35,.33,.3),'MULTIPLY'))
    c=m.mix(m.ramp(m.math('ADD',m.z(),m.noise(1.7)),.5,1.6,.5,0),c,m.mix(1,c,(.45,.43,.38),'MULTIPLY'));h=m.math('MULTIPLY',m.bw(a),1)
    if mott:h=m.math('ADD',h,m.math('MULTIPLY',m.noise(65,3,.7),1.5))
    if grit:h=m.math('SUBTRACT',h,m.math('MULTIPLY',v.outputs['Distance'],.9))
    return m.pbr(c,rough,m.bump(h,bd))
def mirror(name,col):
    m=mats.N(name);i=m.island();c=m.mix(m.ramp(i,0,1,0,.55),col,tuple(v*.55 for v in col));c=m.mix(m.ramp(m.noise(1.3,5),.5,.8,0,.35),c,(.10,.085,.06));n=m.bump(m.noise(.9,1.5),.03,.30)
    return m.pbr(c,m.ramp(m.noise(3,5),.4,.8,.035,.14),n,.88)
def metal(name,col,var=.4,rough=.42,met=.6):
    m=mats.N(name);c=m.mix(m.ramp(m.island(),0,1,0,var),col,tuple(v*.55 for v in col));s=m.noise(1,5,.6,vec=m.map((5,5,.2)));c=m.mix(m.ramp(s,.5,.76,0,.45),c,m.mix(1,c,(.5,.46,.42),'MULTIPLY'));return m.pbr(c,m.ramp(m.noise(4),.3,.7,rough-.06,rough+.14),None,met)
def materials():
    d={};W=WEB
    def tex(k,n,img,tint,size,web=None,**a):d[k]=con('modern '+n,img,tint,size,**a);W['modern '+n]=dict(k='tex',tex=img,tint=list(web or tint),size=size,rough=.9,metal=0)
    def ren(k,n,tint,decay,coarse=False,light=1.4):d[k]=mats.plaster('modern '+n,tint,decay,coarse,light);W['modern '+n]=dict(k='plaster',tint=[v*light*.8 for v in tint],decay=max(0,decay),tex='grey_plaster_02',size=2.9)
    def fl(k,n,col,rough=.6,me=0,maker=None,**a):d[k]=(maker or mats.flat)('modern '+n,col,**a) if maker else mats.flat('modern '+n,col,rough,me);W['modern '+n]=dict(k='flat',col=list(col),rough=rough,metal=me,op=1)
    d['mir']=mirror('modern bronze mirror glass',(.33,.215,.115));W['modern bronze mirror glass']=dict(k='flat',col=[.34,.19,.075],rough=.09,metal=.9,op=1)
    d['bro']=metal('modern bronze panel',(.058,.041,.027),.35,.40,.45);W['modern bronze panel']=dict(k='flat',col=[.095,.056,.027],rough=.45,metal=.4,op=1)
    d['prof']=metal('modern bronze profile',(.115,.09,.064),.1,.38,.6);W['modern bronze profile']=dict(k='flat',col=[.15,.11,.07],rough=.42,metal=.5,op=1)
    d['alu']=metal('modern grey aluminium',(.42,.42,.41),.15,.45,.6);W['modern grey aluminium']=dict(k='flat',col=[.36,.36,.35],rough=.5,metal=.4,op=1)
    tex('conc','concrete panel','concrete_wall_007',(1.12,1.25,1.70),1.5);tex('cdark','grey fair concrete','concrete_wall_007',(.80,.89,1.18),1.3)
    tex('wash','washed concrete','gravel_concrete_03',(3.1,2.95,2.9),.8,grit=42,bd=.008,web=(2.9,2.75,2.7));tex('washd','washed concrete dark','gravel_concrete_03',(1.7,1.55,1.5),.8,grit=42,bd=.008)
    for k,n,tint,mo,gr in(('cream','cream render',(1.75,1.50,1.10),.6,0),('grey','grey render',(1.02,.98,.92),.75,0),('base','rusticated grey render',(.92,.90,.86),.8,0),('trimc','pale render trim',(1.75,1.58,1.28),.4,0),('kita','pebble-dash render',(1.12,.94,.74),.6,55)):
        tex(k,n,'plastered_wall_04',tint,1,var=0,streak=.55,bd=.004,grit=gr,mott=mo)
    ren('store','store render',(.66,.60,.50),.5,True,1.2)
    fl('seal','joint sealant',(.055,.055,.052),.9);fl('ledge','orange-brown steel strip',(.36,.15,.065),.55);fl('blind','blinds',(.55,.52,.43),.8);fl('steelw','white painted steel',(.62,.62,.58),.5);fl('ply','plate stone',(.20,.21,.22),.7);fl('tray','grey roof tray',(.45,.45,.43),.7)
    for k,n,col,wear in(('blue','blue window paint',(.035,.13,.36),.2),('white','white window paint',(.62,.60,.54),.3),('redb','red-brown paint',(.135,.042,.028),.35),('steelg','grey steel window paint',(.20,.215,.20),.5),('gate','grey-green gate paint',(.17,.215,.18),.6),('wood','brown door paint',(.12,.06,.03),.4),('board','white painted boards',(.52,.50,.44),.75)):
        d[k]=mats.paint('modern '+n,col,wear=wear);W['modern '+n]=dict(k='flat',col=list(col),rough=.55,metal=0,op=1)
    d['cop']=mats.N('modern channel glass');m=d['cop'];c=m.mix(m.ramp(m.noise(1.2),.3,.7),(.22,.27,.24),(.34,.38,.34));d['cop']=m.pbr(c,.16);W['modern channel glass']=dict(k='flat',col=[.24,.285,.255],rough=.2,metal=0,op=1)
    tex('light','light roof felt','tarred_gravel',(5.2,5.3,5.5),1.2,var=0,streak=0,web=(4.6,4.7,4.9));tex('felt','dark roof felt','tarred_gravel',(1.15,1.1,1.05),1.,var=0,streak=0)
    return d
# ---------------------------------------------------------------- helpers
def ccw(r):
    r=[tuple(p[:2]) for p in r];r=[p for i,p in enumerate(r) if math.dist(p,r[i-1])>.05];return r if sum(r[k-1][0]*r[k][1]-r[k][0]*r[k-1][1] for k in range(len(r)))>0 else r[::-1]
def fr(a,b,z):
    l=math.dist(a,b);u=((b[0]-a[0])/l,(b[1]-a[1])/l);return Matrix(((u[0],-u[1],0,a[0]),(u[1],u[0],0,a[1]),(0,0,1,z),(0,0,0,1))),l
def loop(r):m=((r[-1][0]+r[0][0])/2,(r[-1][1]+r[0][1])/2);return[m]+list(r)+[m]
class Units:
    """windows and wall units, one mesh per kind"""
    def __init__(s,M):s.c={};s.M=M
    def get(s,key,fn):
        if key in s.c:return s.c[key]
        g=G();fn(g,random.Random(str(key)));V=[];F=[];I=[];me=bpy.data.meshes.new('window '+' '.join(map(str,key))[:48])
        for i,(m,(v,f)) in enumerate(g.m.items()):n=len(V);V+=v;F+=[tuple(x+n for x in q) for q in f];I+=[i]*len(f);me.materials.append(s.M[m])
        me.from_pydata(V,[],F);me.polygons.foreach_set('material_index',I)
        if not geo.LITE:
            o=bpy.data.objects.new('tmp',me);bpy.context.scene.collection.objects.link(o);b=o.modifiers.new('b','BEVEL');b.width=.003;b.segments=1;b.limit_method='ANGLE';b.angle_limit=math.radians(60);b.use_clamp_overlap=True
            m2=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()));bpy.data.objects.remove(o);m2.name=me.name;me=m2
        s.c[key]=me;return me
class Face(house.House):
    def __init__(s,id,k,a,b,z,c,U):
        m,s.L=fr(a,b,z);super().__init__(f'{id} wall{k}',m,c.M,c.W,f'{id}{k}',c.C);s.U=U;s.id=id;s.H=[]
    def u(s,key,fn,x,z,y=0,sx=1):
        o=bpy.data.objects.new(f'{s.id} {s.n.split()[-1]} window',s.U.get(key,fn));s.c.objects.link(o);o.matrix_world=s.M@Matrix.Translation((x,y,z))@Matrix.Diagonal((sx,1,1,1));return o
    def win(s,x,z,w,h,y=0,hole=True,**k):
        v=s.q.randrange(6);w=round(w,2);h=round(h,2);s.u(('w',w,h,v,*sorted(k.items())),lambda g,q:window(g,q,w,h,v,**k),x,z,y)
        if hole:s.H.append((x,z,w,h,0))
    def zsill(s,x,z,w,m='zinc',o=.09):s.g.box(m,x-w/2-.05,x+w/2+.05,-o,.1,z-.035,z-.005)
    def panel(s,x0,x1,z0,z1,m,holes=(),j=.011,y=0,rev=.13):
        """one precast panel with its joint"""
        s.g.wall(x0+j,x1-j,z0+j,z1-j,[(a,z,w,h,0) for a,z,w,h in holes],m,y=y,rev=rev);P=[(x0+j,z0+j),(x1-j,z0+j),(x1-j,z1-j),(x0+j,z1-j)]
        for a,b in zip(P,P[1:]+P[:1]):s.g.poly(m,[(a[0],y,a[1]),(a[0],y+.03,a[1]),(b[0],y+.03,b[1]),(b[0],y,b[1])])
        for q in((x0-.03,x0+.03,z0,z1),(x1-.03,x1+.03,z0,z1),(x0,x1,z0-.03,z0+.03),(x0,x1,z1-.03,z1+.03)):
            q=(max(q[0],0),min(q[1],s.L),q[2],q[3]);d=.016 if q[1]-q[0]>.1 else .019;s.g.poly('seal',[(q[0],y+d,q[2]),(q[1],y+d,q[2]),(q[1],y+d,q[3]),(q[0],y+d,q[3])])
    def plain(s,m,top,z0=-.6,rev=.18):s.g.wall(0,s.L,z0,top,s.H,m,rev=rev)
    def pipe(s,x,top,z0=.05,m='zinc',y=-.09):
        s.g.tube(m,[(x,y,top),(x,y,z0+.9)],.05,10);s.g.tube('iron',[(x,y,z0+1),(x,y,z0-.2)],.06,10);z=1.8
        while z<top-.3:s.g.tube(m,[(x,y,z),(x,y,z+.04)],.062,10);s.g.box('iron',x-.012,x+.012,y,.02,z,z+.03);z+=2.2
    def lamp(s,x,z):s.g.box('black',x-.05,x+.05,-.12,0,z,z+.06);s.g.ball('enamel',(x,-.13,z-.06),.08,.08,.08,10,6)
    def done(s):
        bv={k:.006 for k in('conc','wash','washd','cdark','trimc','stone','base','white','wood','gate','redb')};return s.g.make(s.n,s.M,s.mats,bv,s.c)
def frame(g,m,x0,x1,z0,z1,y0,y1,t):
    g.box(m,x0,x0+t,y0,y1,z0,z1);g.box(m,x1-t,x1,y0,y1,z0,z1);g.box(m,x0+t,x1-t,y0,y1,z0,z0+t);g.box(m,x0+t,x1-t,y0,y1,z1-t,z1)
def pane(g,q,x0,x1,z0,z1,y,m='glass',e=.004):
    a,b,c=[q.uniform(-e,e) for _ in range(3)];g.poly(m,[(x0,y+a,z0),(x1,y+b,z0),(x1,y+c,z1),(x0,y-b,z1)])
def room(g,w,h,d=1.2,y=.18):
    for m,P in(('roomw',[(-w/2,y,0),(-w/2,d,0),(-w/2,d,h),(-w/2,y,h)]),('roomw',[(w/2,d,0),(w/2,y,0),(w/2,y,h),(w/2,d,h)]),('room',[(-w/2,d,0),(w/2,d,0),(w/2,d,h),(-w/2,d,h)]),('roomw',[(-w/2,y,h),(-w/2,d,h),(w/2,d,h),(w/2,y,h)]),('roomw',[(-w/2,y,0),(w/2,y,0),(w/2,d,0),(-w/2,d,0)])):g.poly(m,P)
def drape(g,q,m,x0,x1,z0,z1,y,a=.02):
    n=max(4,int((x1-x0)/(.09 if geo.LITE else .02)));p=q.random()*6;V=[(x0+(x1-x0)*i/n,y+a*math.sin(p+i*(x1-x0)/n*45+math.sin(i*.2+p)),z) for z in(z0,z1) for i in range(n+1)];g.add(m,V,[(i,i+1,n+2+i,n+1+i) for i in range(n)])
def window(g,q,w,h,v,cols=2,rows=(.67,),paint='white',y=.10,t=.055,sash=.04,cur=1,bars=0):
    """timber or steel window: cols x rows of sashes; rows = heights of the cross-bars as fractions"""
    frame(g,paint,-w/2,w/2,0,h,y,y+.08,t);X=[-w/2+t+(w-2*t)*i/cols for i in range(cols+1)];Z=[t]+[h*r for r in rows]+[h-t]
    for x in X[1:-1]:g.box(paint,x-t*.55,x+t*.55,y-.012,y+.08,t,h-t)
    for z in Z[1:-1]:g.box(paint,-w/2+t,w/2-t,y-.022,y+.078,z-t*.55,z+t*.55)
    for i in range(cols):
        for j in range(len(Z)-1):
            x0,x1=X[i]+(t*.55 if i else 0),X[i+1]-(t*.55 if i<cols-1 else 0);z0,z1=Z[j]+(t*.55 if j else 0),Z[j+1]-(t*.55 if j<len(Z)-2 else 0)
            if sash:frame(g,paint,x0+.004,x1-.004,z0+.004,z1-.004,y+.012,y+.055,sash)
            pane(g,q,x0+sash,x1-sash,z0+sash,z1-sash,y+.034)
            for b in range(1,bars+1):z=z0+(z1-z0)*b/(bars+1);g.box(paint,x0+sash,x1-sash,y+.018,y+.05,z-.011,z+.011)
    room(g,w,h);a,b=-w/2+.02,w/2-.02
    if cur==1:                                                       # nets and curtains
        if v in(0,3):drape(g,q,'net',a,b,.03,h-.05,.34)
        if v in(1,3):[drape(g,q,'drape' if v==1 else 'drape2',x,x+w*.22,.02,h-.03,.40,.03) for x in(a,b-w*.22)]
        if v==4:drape(g,q,'net',a,b,.03,h*.62,.34)
    elif cur==2:                                                     # office: curtains or slatted blinds at different heights
        if v in(0,1,3):
            z=h*(.12,.45,0,.72)[v];n=int((h-z)/(.12 if geo.LITE else .05))
            for i in range(n):zz=z+(h-.04-z)*i/n;g.add('blind',[(a,.24,zz),(b,.24,zz),(b,.275,zz+(.09 if geo.LITE else .032)),(a,.275,zz+(.09 if geo.LITE else .032))],[(0,1,2,3)])
        if v==4:[drape(g,q,'drape',x,x+w*.2,.02,h-.03,.36,.03) for x in(a,b-w*.2)]
        if v==2:drape(g,q,'net',a,b,.03,h-.05,.34)
def flat_roof(name,r,z,top,c,wallm,roofm,cap='zinc',t=.26,capo=.05,extra=None,o=.02):
    """roof surface at z behind a parapet up to top"""
    g=G();P=loop(r);g.poly(roofm,[(x,y,z) for x,y in r]);g.sweep(wallm,[(-o,top-.02),(-t,top-.02),(-t,z-.1),(-o,z-.1)],P,False);g.sweep(cap,[(capo,top-.09),(capo,top+.015),(-t-.03,top+.03),(-t-.03,top-.05),(-t+.0,top-.05),(-t,top-.0),(capo-.012,top-.012),(capo-.012,top-.09)],P,False)
    if extra:extra(g)
    g.make(name,Matrix.Identity(4),c.M,{},c.C)
def vent(g,x,y,z,h=.5,r=.09,m='zinc'):g.tube(m,[(x,y,z-.05),(x,y,z+h)],r,8);g.tube(m,[(x,y,z+h+.04),(x,y,z+h+.1),(x,y,z+h+.16)],[r*1.9,r*1.7,.02],8)
def obox(g,m,cx,cy,u,l,w,z0,z1):g.box(m,cx-l/2,cx+l/2,cy-w/2,cy+w/2,z0,z1,math.atan2(u[1],u[0]))
def ladder(g,x,y,z0,z1,m='steelw',w=.45):
    for d in(-w/2,w/2):g.tube(m,[(x+d,y,z0),(x+d,y,z1)],.022,6)
    n=int((z1-z0)/.3)
    for i in range(n):z=z0+.2+i*.3;g.tube(m,[(x-w/2,y,z),(x+w/2,y,z)],.012,5)
    for i in range(int((z1-z0)/2.2)+1):
        for d in(-w/2,w/2):g.box(m,x+d-.02,x+d+.02,y,.02,z0+.4+i*2.2,z0+.44+i*2.2)
def mast(g,x,y,z,h):
    g.tube('zinc',[(x,y,z-.1),(x,y,z+h)],.03,8)
    for k,l in((.96,1.4),(.8,1.0)):
        g.tube('zinc',[(x-l/2,y,z+h*k),(x+l/2,y,z+h*k)],.012,5)
        for i in range(6):a=x-l/2+l*i/5;g.tube('zinc',[(a,y-.3,z+h*k),(a,y+.3,z+h*k)],.007,4)
def door(f,x,z,w,h,m='wood',glass=True,leaves=1,y=.12,hole=True):
    """glazed or solid door with frame, handle and step"""
    step=glass or leaves==1
    g=f.g;frame(g,m,x-w/2,x+w/2,z,z+h,y,y+.09,.07);lw=(w-.14)/leaves
    for i in range(leaves):
        a=x-w/2+.07+i*lw+.006;b=a+lw-.012;frame(g,m,a,b,z+.02,z+h-.075,y+.02,y+.065,.11)
        if glass:g.box(m,a+.11,b-.11,y+.03,y+.055,z+.12,z+.75);g.box(m,a+.1,b-.1,y+.02,y+.065,z+.75,z+.85);pane(g,f.q,a+.11,b-.11,z+.85,z+h-.19,y+.042)
        else:
            n=max(2,round((b-a-.22)/.13))
            for k in range(n):u=a+.11+(b-a-.22)*k/n;g.box(m,u+.004,u+(b-a-.22)/n-.004,y+.03,y+.055,z+.12,z+h-.19)
            g.box(m,a+.1,b-.1,y+.018,y+.06,z+h*.5-.06,z+h*.5+.06)
        g.box('zinc',b-.075,b-.035,y+.0,y+.02,z+1.0,z+1.2);g.tube('zinc',[(b-.055,y-.0,z+1.12),(b-.055,y-.05,z+1.12),(b-.16,y-.05,z+1.12)],.01,6)
    for P in([(x-w/2,.9,z),(x+w/2,.9,z),(x+w/2,.9,z+h),(x-w/2,.9,z+h)],):g.poly('room',P)
    for e in(-w/2,w/2):g.poly('roomw',[(x+e,.2,z),(x+e,.9,z),(x+e,.9,z+h),(x+e,.2,z+h)])
    g.poly('roomw',[(x-w/2,.2,z+h),(x+w/2,.2,z+h),(x+w/2,.9,z+h),(x-w/2,.9,z+h)]);g.box('stone',x-w/2-(.25 if step else 0),x+w/2+(.25 if step else 0),-.95 if step else -.06,.2,-.35,z-.0)
    if z>.25:g.box('stone',x-w/2-.25,x+w/2+.25,-1.3,-.95,-.35,z-.17)
    if hole:f.H.append((x,z,w,h,0))
def canopy(f,x,z,w,d,m='cdark',posts=True):
    g=f.g;g.box(m,x-w/2,x+w/2,-d,.02,z,z+.18);g.box('zinc',x-w/2-.03,x+w/2+.03,-d-.03,.0,z+.18,z+.21)
    if posts:[g.tube('steelg',[(x+e*(w/2-.2),-d+.2,-.3),(x+e*(w/2-.2),-d+.2,z)],.05,10) for e in(-1,1)]
# ---------------------------------------------------------------- Goldenes Haus
F0,ST=4.2,3.6                                                          # ground floor, storey height
def bay(g,q,v,H=ST,gz=1.65,low=False):
    """1.2 m of curtain wall: mirror pane (z 0-1.65) and the metal panel above it"""
    w=1.2;y=.045;g.box('prof',-w/2-.028,-w/2+.028,-.055,.09,0,H);t=.035;frame(g,'prof',-w/2+.028,w/2-.028,.0,gz,y-.03,y+.04,t);a,b=-w/2+.063,w/2-.063
    if v==5:                                                         # a vent light on the latch
        frame(g,'prof',a,b,gz-.62,gz-.56,y-.02,y+.03,.02);pane(g,q,a,b,t,gz-.61,y+.01,'mir',.007);g.poly('mir',[(a,y+.02,gz-.57),(b,y+.02,gz-.57),(b,y-.10,gz-.08),(a,y-.10,gz-.08)]);g.poly('black',[(a,y+.05,gz-.6),(b,y+.05,gz-.6),(b,y+.05,gz-.03),(a,y+.05,gz-.03)])
    else:pane(g,q,a,b,t,gz-t,y+.01,'mir',.007)
    e=(q.uniform(-.004,.004),q.uniform(-.004,.004));z0,z1=gz+.012,H-.012;n=2 if H-gz>2.2 else 1
    for i in range(n):
        c,d=z0+(z1-z0)*i/n+.004,z0+(z1-z0)*(i+1)/n-.004;P=[(-w/2+.034,c),(w/2-.034,c),(w/2-.034,d),(-w/2+.034,d)];Q=[(-w/2+.075,c+.04),(w/2-.075,c+.04),(w/2-.075,d-.04),(-w/2+.075,d-.04)];V=[(x,y+.0,z) for x,z in P]+[(x,y-.028+e[k%2],z) for k,(x,z) in enumerate(Q)];g.add('bro',V,[(4,5,6,7)]+[(k,(k+1)%4,4+(k+1)%4,4+k) for k in range(4)])
    g.box('prof',-w/2+.028,w/2-.028,-.03,.05,H-.02,H+.02)
def gbay(g,q,v):
    """ground floor window: clear brownish glass in bronze frames"""
    w=1.2;h=2.45;g.box('prof',-w/2-.028,-w/2+.028,-.02,.12,0,h);frame(g,'prof',-w/2+.028,w/2-.028,0,h,.05,.11,.045);g.box('prof',-w/2+.05,w/2-.05,.045,.11,h*.72-.025,h*.72+.025);pane(g,q,-w/2+.07,w/2-.07,.045,h*.72-.025,.08);pane(g,q,-w/2+.07,w/2-.07,h*.72+.025,h-.045,.08);room(g,w,h,1.4,.12)
    if v%3==0:drape(g,q,'net',-w/2+.03,w/2-.03,.03,h-.04,.3)
    if v%3==1:drape(g,q,'drape',-w/2+.03,w/2-.4,.03,h-.04,.36,.03)
def copilit(f,x0,x1,z0,z1,y=.10):
    """strip of upright glass channels, usual for East German stairs"""
    g=f.g;n=max(1,round((x1-x0)/.26));z=z0
    while z<z1-.1:
        e=min(z+2.9,z1);frame(g,'steelg',x0,x1,z,e,y-.02,y+.07,.05)
        for i in range(n):a=x0+.05+(x1-x0-.1)*i/n;b=x0+.05+(x1-x0-.1)*(i+1)/n;g.add('cop',[(a+.004,y+.035,z+.05),(a+.02,y+.0,z+.05),(b-.02,y+.0,z+.05),(b-.004,y+.035,z+.05),(a+.004,y+.035,e-.05),(a+.02,y,e-.05),(b-.02,y,e-.05),(b-.004,y+.035,e-.05)],[(0,1,5,4),(1,2,6,5),(2,3,7,6)])
        z=e
    g.poly('black',[(x0,y+.06,z0),(x1,y+.06,z0),(x1,y+.06,z1),(x0,y+.06,z1)])
def panelcols(f,xs,zs,m,holes=()):
    for a,b in zip(xs,xs[1:]):
        for c,d in zip(zs,zs[1:]):f.panel(a,b,c,d,m(a,c) if callable(m) else m,[h for h in holes if a<h[0]<b and c<h[1]<d])
def gold(c,U,ids):
    base=c.B['s599']['g']-34;R={i:ccw(c.B[i]['ring']) for i in('s599','s602')};TOP=30.12                    # one level over both parts; ground differs by 0.4 m
    extras=[]
    for i in ids:
        r=R[i];n=len(r);top=TOP;o=R['s602' if i=='s599' else 's599'];shared=lambda p:min(seg(p,o[k-1],o[k]) for k in range(len(o)))<.15
        for k in range(n):
            a,b=r[k],r[(k+1)%n];f=Face(i,k,a,b,base,c,U);L=f.L;g=f.g;j=shared(((a[0]+b[0])/2,(a[1]+b[1])/2));lo=-1.0
            if L<.15:continue
            if j:continue
            if L<1.6:
                panelcols(f,[0,L],[lo,F0-.2]+[F0-.2+(top-F0+.2)*t/8 for t in range(1,9)],'conc');f.done();continue
            ent=i=='s599' and 160<a[0]<162 and a[1]<1147;stair=4.8<L<5.2 and not ent
            if stair:                                                # fair concrete stair shaft with a tall light strip
                w=1.55;x0,x1=L/2-w/2,L/2+w/2;zs=[lo,1.2]+[1.2+(top-1.2)*t/8 for t in range(1,9)]
                for u,v in((0,x0),(x1,L)):panelcols(f,[u,v],zs,'conc')
                f.panel(x0,x1,lo,1.2,'conc');f.panel(x0,x1,top-1.5,top,'conc');copilit(f,x0,x1,1.2,top-1.5)
                for x in(x0,x1):g.poly('conc',[(x,0,1.2),(x,.2,1.2),(x,.2,top-1.5),(x,0,top-1.5)])
                g.box('conc',x0-.03,x1+.03,-.06,.12,1.14,1.2);f.done();continue
            nb=max(1,round(L/1.2));w=L/nb;sx=w/1.2;q=f.q
            levels=[F0+ST*t for t in range(7)];first=F0+.85;zs=.95
            for t in range(nb):
                x=(t+.5)*w
                for z in levels:
                    v=q.choice([0,1,2,3,4,0,1,2,3,4,6,7,8,9,5]);last=z==levels[-1];H=top-z-.85 if last else ST;f.u(('bay',v,round(H,2)),lambda g,qq,v=v,H=H:bay(g,qq,v,H),x,z+.85,0,sx)
                if not(ent and 1<=t<nb-1):v=q.randrange(6);f.u(('gb',v),lambda g,qq,v=v:gbay(g,qq,v),x,zs,0,sx);f.panel(t*w,(t+1)*w,lo,zs,'washd')
                f.panel(t*w,(t+1)*w,zs+2.45,first,'bro',y=.02)
            g.box('prof',L-.05,L+.0,-.055,.09,first,top);g.poly('black',[(0,.14,first),(L,.14,first),(L,.14,top-.1),(0,.14,top-.1)])
            if ent:
                x=L/2;W=(nb-2)*w;door(f,x,.12,W,2.55,'prof',True,2,.14,False);g.box('bro',x-W/2,x+W/2,.02,.16,2.67,zs+2.45);[g.poly('conc',[(x+e,.0,-.1),(x+e,.3,-.1),(x+e,.3,3.4),(x+e,0,3.4)]) for e in(-W/2,W/2)];canopy(f,x,2.95,W+1.6,2.3,'conc');f.lamp(x+W/2+.35,2.4)
            f.done()
        u=(.4965,.868);v=(.868,-.4965);cx,cy=[151.25+u[0]*7.3+v[0]*4.7,1161.35+u[1]*7.3+v[1]*4.7]
        def top_(g,i=i):
            Z=base+top-.45;q=random.Random(i)
            if i=='s599':
                P=[(cx+u[0]*s*7.1+v[0]*t*4.5,cy+u[1]*s*7.1+v[1]*t*4.5) for s,t in((-1,1),(1,1),(1,-1),(-1,-1))];pr=ccw(P);z1=Z+3.0
                for k in range(4):
                    f=Face(i,f'top{k}',pr[k],pr[(k+1)%4],Z,c,U);nx=round(f.L/2.4);panelcols(f,[f.L*t/nx for t in range(nx+1)],[-.1,1.5,3.0],'conc')
                    for e in(.25,.75):                                # louvres
                        x=f.L*e;f.g.box('steelg',x-.9,x+.9,-.05,.02,1.0,2.3)
                        for m in range(8):zz=1.08+m*.15;f.g.add('zinc',[(x-.84,-.06,zz+.1),(x+.84,-.06,zz+.1),(x+.84,-.12,zz),(x-.84,-.12,zz)],[(0,1,2,3)])
                    f.done()
                g.poly('light',[(*p,z1) for p in pr]);g.sweep('zinc',[(.06,z1-.1),(.06,z1+.06),(-.2,z1+.06),(-.2,z1-.02),(.03,z1-.02),(.03,z1-.1)],loop(pr),False);mast(g,cx+2,cy+4,z1,4.5);mast(g,cx-3,cy-4,z1,3.2);obox(g,'zinc',cx+1,cy-1,u,1.6,1.1,z1-.05,z1+.8)
                for s in range(6):
                    for t in(0,1):x=170.0+u[0]*s*1.35+v[0]*t*2.3;y=1175.2+u[1]*s*1.35+v[1]*t*2.3;vent(g,x,y,Z,.45)
                obox(g,'light',163.5,1150.5,u,2.2,1.6,Z-.05,Z+.7)
            else:
                for s in range(4):
                    for t in(0,1):x=175.8+u[0]*s*1.35+v[0]*t*2.3;y=1187.3+u[1]*s*1.35+v[1]*t*2.3;vent(g,x,y,Z,.45)
                obox(g,'conc',178.2,1196,u,2.4,2.0,Z-.05,Z+1.9);obox(g,'zinc',178.2,1196,u,2.6,2.2,Z+1.9,Z+1.98)
        extras.append(top_)
    if not ids:return
    m=R[ids[0]]
    if len(ids)==2:                                                  # both outlines joined along the common wall
        A,B=R['s599'],R['s602'];k=next(k for k in range(len(A)) if min(math.dist(A[k],p) for p in B)<.05);q=min(range(len(B)),key=lambda t:math.dist(B[t],A[k]));m=A[:k+1]+[B[(q+t)%len(B)] for t in range(1,len(B)-1)]+A[k+1:]
    flat_roof('s599 roof',m,base+TOP-.45,base+TOP,c,'conc','light','prof',extra=lambda g:[e(g) for e in extras],o=.17)
def seg(p,a,b):
    dx,dy=b[0]-a[0],b[1]-a[1];l=dx*dx+dy*dy;t=max(0,min(1,((p[0]-a[0])*dx+(p[1]-a[1])*dy)/l));return math.hypot(p[0]-a[0]-t*dx,p[1]-a[1]-t*dy)
# ---------------------------------------------------------------- slab block t34
SHAFT=((13.0,19.3),(62.9,69.2))                                        # stair shafts on the north-west side, metres from the north corner (aerial 13_206)
BEDS=((0,7),(8.2,12),(20,26),(27.1,36.4),(38,49.3),(50.5,55.1),(56.3,60.5),(70,73.4),(74.7,79.4))
def slab(c,U):
    b=c.B['t34'];z=b['g']-34;r=ccw(b['ring']);top=30.;B0,S=.75,3.1;zs=[B0+S*k for k in range(10)];iN=max(range(4),key=lambda k:r[k][1]);N,W=r[iN],r[(iN+1)%4]
    l=math.dist(N,W);d=((W[0]-N[0])/l,(W[1]-N[1])/l);nn=(-d[1],d[0]);P=lambda t,o:(N[0]+d[0]*t+nn[0]*o,N[1]+d[1]*t+nn[1]*o)      # t south-west along the wall, o into the block
    def field(f,x0,x1,n):
        w=(x1-x0)/n;g=f.g
        for i in range(n):
            u,v=x0+i*w,x0+(i+1)*w;x=(u+v)/2;f.panel(u,v,-.6,B0,'cdark');f.panel(u,v,zs[-1],top,'conc')
            if i%2==0:g.box('black',x-.35,x+.35,-.004,.01,.2,.5);[g.box('iron',x-.33+j*.11,x-.32+j*.11,-.012,0,.2,.5) for j in range(7)]
            for z0,z1 in zip(zs,zs[1:]):h=(x,z0+.95,2.1,1.6);f.panel(u,v,z0,z1,'wash',[h]);f.win(*h,hole=False,cols=3,rows=(.72,),paint='white',cur=2);f.zsill(x,h[1],2.1)
    for k in range(4):
        a,e=r[k],r[(k+1)%4];f=Face('t34',k,a,e,z,c,U);L=f.L;g=f.g
        if k==iN:
            (a0,a1),(b0,b1)=SHAFT;field(f,0,a0,4);field(f,a1,b0,15);field(f,b1,L,4);[f.pipe(x,top-.6) for x in(.12,L-.12)]
        elif L>50:field(f,0,L,28);[f.pipe(x,top-.6) for x in(.12,L-.12)]
        else:
            n=5;w=L/n
            for i in range(n):
                x0,x1=i*w,(i+1)*w;x=(x0+x1)/2;f.panel(x0,x1,-.6,B0,'cdark');f.panel(x0,x1,zs[-1],top,'conc')
                for z0,z1 in zip(zs,zs[1:]):
                    if i==2:h=(x,z0+.95,1.2,1.6);f.panel(x0,x1,z0,z1,'wash',[h]);f.win(*h,hole=False,cols=2,rows=(.72,),paint='white',cur=2);f.zsill(x,h[1],1.2)
                    else:f.panel(x0,x1,z0,z1,'washd' if i in(1,3) else 'wash')
            if a[1]<1260 and e[1]<1260:ladder(g,w,-.2,2.6,top+.9)
        if L>50:                                                     # cover strip of the movement joint in the middle
            g.box('tray',L/2-.09,L/2+.09,-.035,.01,-.5,top-.1)
        f.done()
    J=.9
    for m,(t0,t1) in enumerate(SHAFT):                               # projecting stair shafts
        Q=[P(t0,0),P(t0,-J),P(t1,-J),P(t1,0)];Z=[-.6,B0]+zs[1:]+[top-.12]
        for k in range(3):
            f=Face('t34',f'shaft{m}{k}',Q[k],Q[k+1],z,c,U);L=f.L;g=f.g
            if k!=1:panelcols(f,[0,L],Z,'conc');f.done();continue
            X=L/2;h=.8;panelcols(f,[0,X-h],Z,'conc');panelcols(f,[X+h,L],Z,'conc');copilit(f,X-h,X+h,4.0,zs[-1]);f.panel(X-h,X+h,zs[-1],top-.12,'conc');f.panel(X-h,X+h,-.6,.15,'cdark')
            for e_ in(-h,h):g.poly('conc',[(X+e_,0,.1),(X+e_,.25,.1),(X+e_,.25,zs[-1]),(X+e_,0,zs[-1])])
            door(f,X,.15,2*h,2.5,'steelg',True,2,.12,False);g.box('cdark',X-h,X+h,.02,.2,2.65,4.0);canopy(f,X,2.85,3.8,2.2);f.lamp(X+1.3,2.45);g.box('enamel',X-1.6,X-1.15,-.03,0,1.5,1.95);f.done()
    def ex(g):
        Z=z+top-.5;q=random.Random(34)
        for t0,t1 in SHAFT:x,y=P((t0+t1)/2,-J/2+.02);obox(g,'tray',x,y,d,t1-t0+.1,J+.06,z+top-.12,z+top+.035)
        for x,y,o in((143.6,1289.2,1),(124.0,1254.9,-1)):              # stair huts with pale rims, positions from the aerial photos
            obox(g,'conc',x,y,d,4.4,4.2,Z-.05,Z+1.8);obox(g,'tray',x,y,d,4.8,4.6,Z+1.8,Z+2.0);obox(g,'felt',x,y,d,4.1,3.9,Z+1.99,Z+2.02);X,Y=x+nn[0]*2.12,y+nn[1]*2.12;obox(g,'steelg',X,Y,d,.85,.06,Z+.05,Z+1.7);X,Y=x-d[0]*o*2.22,y-d[1]*o*2.22;obox(g,'steelg',X,Y,d,.06,1.3,Z+.8,Z+1.5)
        for i in range(9):x,y=P(6+i*8.8,10.4+q.uniform(-.6,.6));vent(g,x,y,Z,.6,.14)
        for t,o,a,b_,h in((73,6,2.6,1.6,1.3),(76.0,8.5,1.4,1.2,1.0),(74.5,10.5,3.0,.7,.6)):x,y=P(t,o);obox(g,'tray',x,y,d,a,b_,Z+.15,Z+h);obox(g,'steelg',x,y,d,a*.8,b_*.8,Z-.05,Z+.16)
        x,y=P(70.5,5);mast(g,x,y,Z,6);x,y=P(66,8);mast(g,x,y,Z,4)
        for t0,t1 in BEDS:                                           # planted beds along the foot: the dark rectangles of 13_206
            x,y=P((t0+t1)/2,-2.75);w=2.7;obox(g,'soil',x,y,d,t1-t0-.1,w-.1,z-.6,z+.06)
            for s_ in(-1,1):
                X,Y=P((t0+t1)/2,-2.75+s_*(w/2-.04));obox(g,'cdark',X,Y,d,t1-t0,.08,z-.6,z+.1);X,Y=P((t0+t1)/2+s_*((t1-t0)/2-.04),-2.75);obox(g,'cdark',X,Y,d,.08,w-.16,z-.6,z+.1)
            for _ in range(int((t1-t0)*(14 if geo.LITE else 130))):
                X,Y=P(q.uniform(t0+.2,t1-.2),-2.75+q.uniform(-1.15,1.15));A=q.uniform(0,6.28);h=q.uniform(.15,.5);k=.22 if geo.LITE else .09;dx,dy=math.cos(A)*k,math.sin(A)*k;zz=z+.05;g.poly('green',[(X-dy*.5,Y+dx*.5,zz),(X+dy*.5,Y-dx*.5,zz),(X+dx+dy*.6,Y+dy-dx*.6,zz+h),(X+dx-dy*.6,Y+dy+dx*.6,zz+h*.9)])
    flat_roof('t34 roof',r,z+top-.5,z+top,c,'conc','felt',extra=ex)
# ---------------------------------------------------------------- brewing research centre
def bwin(g,q,v):
    """blue steel window, three rows (2011 photo)"""
    window(g,q,1.05,2.2,v,cols=1,rows=(.34,.67),paint='blue',y=.05,t=.055,sash=.022,cur=2)
def wtz(c,U,ids):
    TOP=48.42-34;R={i:ccw(c.B[i]['ring']) for i in WTZ};G0=min(c.B[i]['g'] for i in WTZ)-34;fl=[TOP-12.8+.25+3.85*k for k in range(3)]
    for i in ids:
        r=R[i];n=len(r)
        for k in range(n):
            a,b=r[k],r[(k+1)%n];m=((a[0]+b[0])/2,(a[1]+b[1])/2)
            if math.dist(a,b)<.1 or any(min(seg(m,R[o][j-1],R[o][j]) for j in range(len(R[o])))<.15 for o in WTZ if o!=i):continue
            f=Face(i,k,a,b,0,c,U);L=f.L;g=f.g;N=max(1,round(L/2.13));w=L/N;xs=[w*t for t in range(N+1)];lo=c.B[i]['g']-34-.6
            zs=[lo,fl[0]+.95]
            for q0 in fl:zs+=[q0+.95+2.2];zs+=[q0+3.85+.12,q0+3.85+.95] if q0!=fl[-1] else [TOP-.62,TOP]
            band=N>=5;ent=i=='s835' and b[0]>a[0]+5 and b[1]>a[1] and L>15
            for t in range(N):
                for z0,z1 in zip(zs,zs[1:]):
                    iswin=any(abs(z0-q0-.95)<.01 for q0 in fl)
                    if iswin and band and 1<=t<N-1:
                        if ent and t==3 and z0<fl[1]:
                            door(f,(t+.5)*w,fl[0]+.02,w-.1,2.35,'blue',True,2,.08,False);g.box('blue',t*w,(t+1)*w,.05,.12,fl[0]+2.37,z1);[g.box('blue',e-.05,e+.05,.02,.2,fl[0],z1) for e in(t*w,(t+1)*w)];canopy(f,(t+.5)*w,fl[0]+2.75,w+1.4,1.9,posts=True);continue
                        for h in(.25,.75):v=f.q.randrange(6);f.u(('bw',v),lambda gg,q,v=v:bwin(gg,q,v),(t+h)*w,z0,0,w/2/1.05)
                        g.box('blue',t*w-.035,t*w+.035,.03,.13,z0,z1);g.box('zinc',t*w,(t+1)*w,-.045,.12,z0-.02,z0+.012)
                    elif ent and t==3 and z0<lo+.1:f.panel(xs[t],xs[t+1],z0,fl[0]+.02,'conc')
                    else:f.panel(xs[t],xs[t+1],z0,z1,'conc')
            if band:
                g.box('blue',(N-1)*w-.035,(N-1)*w+.0,.03,.13,fl[0]+1,fl[0]+3.1)
                for q0 in fl:
                    for x in(w,(N-1)*w):g.poly('conc',[(x,0,q0+.95),(x,.2,q0+.95),(x,.2,q0+3.15),(x,0,q0+3.15)])
                    g.poly('conc',[(w,0,q0+3.15),(w,.2,q0+3.15),((N-1)*w,.2,q0+3.15),((N-1)*w,0,q0+3.15)])
            for z0 in(fl[1]+.12,fl[2]+.12,TOP-.62):g.box('ledge',0,L,-.045,.01,z0-.022,z0+.022)
            if i=='s834' and L>10 and b[0]>a[0] and b[1]>a[1]:
                for x in(w*.5,):ladder(g,x,-.22,fl[0]+2.4,TOP+1.0)
                for x in(L-w*.35,L-w*.65):g.tube('steelw',[(x,-.12,TOP-.3),(x,-.12,fl[0])],.05,10)
            elif band:f.pipe(w*.45,TOP-.3)
            f.done()
        def ex(g,i=i):
            Z=TOP-.35;q=random.Random(i);u=(.4965,.868);X=sum(p[0] for p in r)/n;Y=sum(p[1] for p in r)/n
            if i=='s830':obox(g,'conc',178.7,1271.6,u,4.2,3.6,Z-.05,Z+2.4);obox(g,'zinc',178.7,1271.6,u,4.4,3.8,Z+2.4,Z+2.48);obox(g,'steelg',178.7-2.15*u[0],1271.6-2.15*u[1],u,.06,.9,Z+.1,Z+2.1)
            if i=='s834':obox(g,'alu',184,1261,u,2.4,1.4,Z+.2,Z+1.4);obox(g,'steelg',184,1261,u,2.0,1.1,Z-.05,Z+.21);[vent(g,186+j*.9,1264.5-j*.5,Z,.8,.12) for j in range(3)];g.tube('alu',[(184.8,1262.4,Z+.8),(187.6,1267.2,Z+.8),(187.6,1267.2,Z-.05)],.18,10)
            if i=='s835':[obox(g,'tray',x,y,u,1.3,1.3,Z-.05,Z+.4) or obox(g,'cop',x,y,u,1.15,1.15,Z+.4,Z+.5) for x,y in((165,1258.5),(170,1255.6),(175,1252.7),(171,1248.6))]
            if i=='s831':[vent(g,161+j*2,1277-j*1.15,Z,.6,.12) for j in range(4)]
        g=G();g.poly('light',[(x,y,TOP-.35) for x,y in r])
        for k in range(n):                                           # parapet only on free edges
            a,b=r[k],r[(k+1)%n];m=((a[0]+b[0])/2,(a[1]+b[1])/2)
            if math.dist(a,b)<.1 or any(min(seg(m,R[o][j-1],R[o][j]) for j in range(len(R[o])))<.15 for o in WTZ if o!=i):continue
            g.sweep('conc',[(-.03,TOP-.02),(-.24,TOP-.02),(-.24,TOP-.45),(-.03,TOP-.45)],[a,b]);g.sweep('zinc',[(.05,TOP-.06),(.05,TOP+.02),(-.27,TOP+.03),(-.27,TOP-.05)],[a,b])
        ex(g);g.make(i+' roof',Matrix.Identity(4),c.M,{},c.C)
# ---------------------------------------------------------------- waterways institute
def xwin(f,x,z,w=1.1,h=1.65,sur='trimc',**k):
    a=dict(cols=2,rows=(.66,),paint='white');a.update(k);f.win(x,z,w,h,**a);g=f.g
    if sur:
        for p in((x-w/2-.13,x-w/2,z-.0,z+h+.13),(x+w/2,x+w/2+.13,z,z+h+.13),(x-w/2,x+w/2,z+h,z+h+.13)):g.box(sur,p[0],p[1],-.028,.03,p[2],p[3])
        g.box(sur,x-w/2-.17,x+w/2+.17,-.07,.05,z-.1,z-.0)
    f.zsill(x,z+.03,w,o=.1)
def tall(f,x,z,w,h,n=10):
    """steel hall window with ten rows of panes (photo HB22217)"""
    v=f.q.randrange(4);w=round(w,2);h=round(h,2)
    def mk(g,q):
        frame(g,'steelg',-w/2,w/2,0,h,.12,.17,.035)
        for i in range(n):
            a,b=.035+(h-.07)*i/n,.035+(h-.07)*(i+1)/n;pane(g,q,-w/2+.035,w/2-.035,a+.01,b-.01,.145,e=.006)
            if i:g.box('steelg',-w/2+.035,w/2-.035,.125,.165,a-.012,a+.012)
        room(g,w,h,2.2,.17)
    f.u(('tall',w,h,v),mk,x,z);f.H.append((x,z,w,h,0));f.g.box('trimc',x-w/2-.06,x+w/2+.06,-.07,.12,z-.09,z)
def gate(f,x,w,h,z=.02):
    """framed plank doors, two leaves"""
    door(f,x,z,w,h,'gate',False,2,.1);g=f.g
    for e in(-1,1):
        for zz in(z+.35,z+h-.5):g.box('iron',x+e*(w/2-.02)-(.5 if e>0 else 0),x+e*(w/2-.02)+(.5 if e<0 else 0),.095,.105,zz,zz+.05)
def rustic(f,holes,z1=3.0,m='base'):
    """courses with channel joints on the ground storey"""
    g=f.g;z=.45;g.box(m,0,f.L,-.05,.02,-.6,.42) if not any(h[1]<.3 for h in holes) else None
    if any(h[1]<.3 for h in holes):
        e=0
        for a,b in sorted((h[0]-h[2]/2-.1,h[0]+h[2]/2+.1) for h in holes if h[1]<.3)+[(f.L,f.L)]:
            if a-e>.05:g.box(m,e,a,-.05,.02,-.6,.42)
            e=max(e,b)
    while z<z1-.1:
        e=0;t=min(z+.5,z1)
        for a,b in sorted((h[0]-h[2]/2,h[0]+h[2]/2) for h in holes if h[1]<t and h[1]+h[3]>z)+[(f.L,f.L)]:
            if a-e>.03:g.box(m,e,a,-.028,.02,z,t-.03)
            e=max(e,b)
        z=t
def text(c,M,s,size,x,y,z,m,al='CENTER'):
    cu=bpy.data.curves.new('sign','FONT');cu.body=s;cu.size=size;cu.align_x=al;cu.extrude=.006;cu.resolution_u=2 if geo.LITE else 6;o=bpy.data.objects.new('modern sign '+s[:12],cu);c.C.objects.link(o);o.data.materials.append(c.M[m]);o.matrix_world=M@Matrix.Translation((x,y,z))@Matrix.Rotation(math.pi/2,4,'X')
CORN=lambda z:[(-.04,z-.32),(.04,z-.32),(.06,z-.22),(.22,z-.14),(.30,z-.10),(.30,z),(-.04,z+.05)]
def institute(c,U):
    b=c.B['t68'];z=b['g']-34;r=ccw(b['ring']);top=11.5;K=9.75
    for k in range(len(r)):
        a,e=r[k],r[(k+1)%len(r)];f=Face('t68',k,a,e,z,c,U);L=f.L;g=f.g;s=(round(a[0]),round(e[0]));rows=((4.0,1.65),(7.0,1.65));low=dict(h=1.15,w=1.1)
        def axis(x,base=True,up=(0,1)):
            for i in up:xwin(f,x,*[rows[i][0]],h=rows[i][1])
            if base:xwin(f,x,1.35,1.1,1.15,None,rows=())
        if s==(309,335):                                             # street front (photos of 2012)
            for i in range(6):axis(1.75+i*2.82)
            for x in(19.75,27.3):axis(x)
            x=23.5;xwin(f,x,4.35,2.6,1.3,cols=3,rows=());xwin(f,x,7.0,2.6,1.65,cols=4);door(f,x,.42,2.0,2.35,'wood',True,2,.55,True);w=2.0
            g.box('cream',x-1.65,x+1.65,-.10,.02,2.95,4.2);g.box('trimc',x-1.75,x+1.75,-.17,.02,4.12,4.24);[g.box('trimc',x+d-.16,x+d+.16,-.10,.02,-.3,2.95) for d in(-1.3,1.3)]
            g.box('ply',x-1.1,x+1.1,-.13,-.09,3.12,3.98);[text(c,f.M,t,.205,x,-.131,3.72-i*.25,'tray') for i,t in enumerate(('Forschungsanstalt','für Schiffahrt,','Wasser- und Grundbau'))];g.box('enamel',x-.2,x+.2,-.02,.12,2.66,2.76)
            for e_ in(-1,1):g.poly('cream',[(x+e_,.1,.42),(x+e_,.6,.42),(x+e_,.6,2.77),(x+e_,.1,2.77)])
            g.poly('cream',[(x-1,.1,2.77),(x+1,.1,2.77),(x+1,.6,2.77),(x-1,.6,2.77)]);[g.box('cream',X-.18,X+.18,-.045,.02,3.05,K-.3) for X in(17.75,L-.2)];f.pipe(17.4,K-.35)
        elif s in((335,343),(343,366)):
            n=round(L/2.9);[axis((i+.5)*L/n) for i in range(n)];[f.pipe(x,K-.35) for x in((L*.25+.0*n,L*.75) if L>30 else(L-.4,))]
        elif s==(366,353):
            n=5;[axis((i+.5)*L/n) for i in range(n) if i!=2];x=L/2;axis(x,False);door(f,x,.3,1.5,2.2,'wood',True,2);canopy(f,x,2.65,2.4,1.1,'trimc',False)
        elif s==(353,330):                                           # 1.5 m from the hall t66: upper windows only
            n=round(L/3.6);[axis((i+.5)*L/n,False,(1,)) for i in range(n)]
        base=s not in((353,330),(330,317),(317,309));up='cream' if base else 'grey'
        g.wall(0,L,-.6,3.05,[h for h in f.H if h[1]<3],'base',y=0,rev=.18);g.wall(0,L,3.05,top,[h for h in f.H if h[1]>3],up,rev=.18)
        if base:rustic(f,f.H);g.sweep('trimc',[(-.02,3.0),(.05,3.0),(.075,3.06),(.075,3.14),(-.02,3.2)],[(0,0),(21.85,0)] if s==(309,335) else[(0,0),(L,0)])
        if s==(309,335):g.sweep('trimc',[(-.02,3.0),(.05,3.0),(.075,3.06),(.075,3.14),(-.02,3.2)],[(25.15,0),(L,0)])
        f.done()
    def ex(g):
        g.sweep('trimc',CORN(z+K),loop(r),False);g.sweep('zinc',[(.31,z+K-.02),(.31,z+K+.01),(-.02,z+K+.065),(-.02,z+K+.055)],loop(r),False)
        Z=z+top-.6;obox(g,'tray',337.5,1041.5,(.88,-.47),2.4,2.0,Z-.05,Z+.7);obox(g,'cop',337.5,1041.5,(.88,-.47),2.2,1.8,Z+.7,Z+.82)
        for x,y in((345,1056),(350,1066),(355,1076),(325,1044),(332,1041)):vent(g,x,y,Z,.6,.12)
        for x,y in((340.5,1052),(357,1084)):obox(g,'brick',x,y,(.47,.88),1.6,.55,Z-.05,Z+1.3);obox(g,'concrete',x,y,(.47,.88),1.75,.7,Z+1.3,Z+1.38)
    flat_roof('t68 roof',r,z+top-.6,z+top,c,'cream','felt',extra=ex)
def hall66(c,U):
    b=c.B['t66'];z=b['g']-34;r=ccw(b['ring']);top=9.
    for k in range(len(r)):
        a,e=r[k],r[(k+1)%len(r)];f=Face('t66',k,a,e,z,c,U);L=f.L;g=f.g;s=(round(a[0]),round(e[0]))
        if s==(327,316):                                             # two storeys, cross-bar windows, small canopy (photo HB22216)
            for i in range(7):
                x=(i+.5)*L/7;xwin(f,x,5.35,1.15,1.9,None)
                if i==3:door(f,x,.35,1.6,2.35,'wood',True,2);canopy(f,x,2.95,2.5,1.0,'cdark',False);f.lamp(x+1.2,2.6)
                else:xwin(f,x,1.35,1.15,1.9,None)
            f.pipe(.5,top-.2);f.pipe(L-.5,top-.2);g.tube('black',[(L*i/40,-.03,4.35-.05*math.sin(i*1.3)**2) for i in range(41)],.008,5);g.box('enamel',L/2-1.75,L/2-1.3,-.02,0,1.6,1.9)
        elif s==(347,327):                                           # hall end with groups of three tall windows and plank doors (photo HB22217)
            for x in(3.7,L-3.7):
                for d in(-1.25,0,1.25):tall(f,x+d,3.7,.85,4.3)
                gate(f,x,2.5,3.1)
            for d in(-1.25,0,1.25):tall(f,L/2+d,3.7,.85,4.3)
            f.pipe(L/2+3.4,top-.2,m='steelg')
        elif s in((329,347),):
            for i in range(6):xwin(f,(i+.5)*L/6,6.6,1.15,1.5,None)
        f.plain('grey',top);g.sweep('base',[(-.03,-.6),(.04,-.6),(.04,.5),(-.03,.55)],[(0,0),(L,0)]) if not any(h[1]<.5 for h in f.H) else None;f.done()
    def ex(g):
        q=(324,1088);Z=z+top-.2
        g.sweep('black',[(.28,z+top-.1),(.28,z+top+.04),(-.05,z+top+.06),(-.05,z+top-.1)],loop(r),False);g.tube('zinc',[(326,1090,Z-.1),(326,1090,Z+3.6)],.38,16);g.tube('zinc',[(326,1090,Z+3.55),(326,1090,Z+3.7)],.44,16);g.tube('iron',[(326,1090,Z+1.4),(326,1090,Z+1.46)],.41,16)
        for d in(-.18,.18):g.tube('iron',[(326.5,1090+d,Z),(326.5,1090+d,Z+3.7)],.018,5)
        for i in range(11):g.tube('iron',[(326.5,1089.82,Z+.25+i*.32),(326.5,1090.18,Z+.25+i*.32)],.012,5)
        u=(.479,.878)
        for i in range(5):x,y=326.5+u[0]*i*5.2,1066+u[1]*i*5.2;obox(g,'tray',x,y,u,3.4,1.7,Z-.05,Z+.45);obox(g,'cop',x,y,u,3.2,1.5,Z+.45,Z+.58)
    g=G();g.poly('light',[(x,y,z+top+.045) for x,y in r]);ex(g);g.make('t66 roof',Matrix.Identity(4),c.M,{},c.C)
def hall67(c,U):
    b=c.B['t67'];z=b['g']-34;r=ccw(b['ring']);top=11.75;K=10.05;F=3.3   # 0.25 m over the given height, so that cornice and roof run on from t68
    for k in range(4):
        a,e=r[k],r[(k+1)%4];f=Face('t67',k,a,e,z,c,U);L=f.L;g=f.g;s=(round(a[0]),round(e[0]))
        if s==(298,308):                                             # street end: tall windows over two floors, blind grey base (photo of 2012)
            for i in range(4):x=1.55+i*(L-3.1)/3;tall(f,x,F+.95,1.05,3.75,10)
            H=list(f.H)
            for i in range(4):xwin(f,1.55+i*(L-3.1)/3,1.5,1.1,1.15,None,rows=())
            g.wall(0,L,-.6,F,[h for h in f.H if h[1]<F],'base');g.wall(0,L,F,top,H,'cream',rev=.2);rustic(f,[h for h in f.H if h[1]<F],F-.05);g.sweep('trimc',[(-.02,F-.05),(.05,F-.05),(.075,F+.01),(.075,F+.09),(-.02,F+.15)],[(0,0),(L,0)])
        elif s==(315,298):                                           # yard side after HB22217
            for x in(4.2,12.2,20.2,28.2):
                for d in(-1.2,0,1.2):tall(f,x+d,4.4,.85,4.6)
            gate(f,12.2,2.6,3.2);door(f,24.2,.2,1.0,2.1,'wood',False,1);f.plain('grey',top);[f.pipe(x,K-.35,m='steelg') for x in(8.2,16.4,31.6)];f.lamp(14.3,3.4)
        else:f.plain('grey',top)
        f.done()
    def ex(g):
        g.sweep('trimc',CORN(z+K),loop(r),False);g.sweep('zinc',[(.31,z+K-.02),(.31,z+K+.01),(-.02,z+K+.065),(-.02,z+K+.055)],loop(r),False);u=(.48,.877)
        for i in range(4):x,y=305+u[0]*(3+i*6.4),1050+u[1]*(3+i*6.4);vent(g,x,y,z+top-.6,.7,.16)
    flat_roof('t67 roof',r,z+top-.6,z+top,c,'cream','felt',extra=ex)
# ---------------------------------------------------------------- kindergarten
def kwin(f,x,z,w,h,s,bar=.7):
    f.win(x,z,w,h,cols=2,rows=(bar,),paint='white');g=f.g
    for p in((x-w/2-s,x-w/2,z,z+h+s),(x+w/2,x+w/2+s,z,z+h+s),(x-w/2,x+w/2,z+h,z+h+s)):g.box('redb',p[0],p[1],-.05,.03,p[2],p[3])
    g.box('redb',x-w/2-s-.06,x+w/2+s+.06,-.12,.08,z-.10,z)
    if s>.1:[g.box('redb',x+d-.07,x+d+.07,-.08,.02,z-.26,z-.1) for d in(-w/2-s+.08,w/2+s-.08)]
    else:f.zsill(x,z+.03,w,o=.13)
def kita(c,U):
    b=c.B['s962'];z=b['g']-34;SE,SW,NW,NE=(237.36,1155.55),(209.36,1170.16),(215.03,1181.03),(243.04,1166.42)
    R1,R2=(217.17,1173.05,13.08),(235.61,1163.44,13.08);hs,hg=8.56-z,9.14-z                              # wall tops: street, garden
    for k,(a,e,t0,t1) in enumerate(((NE,NW,hs,hs),(NW,SW,hs,hg),(SW,SE,hg,hg),(SE,NE,hg,hs))):
        f=Face('s962',k,a,e,z,c,U);L=f.L;g=f.g;lo=min(t0,t1);U_=4.75;D_=1.6
        if k==0:
            for i in range(13):
                x=(i+.5)*L/13
                if i==6:                                             # stair window over the door
                    g.box('kita',x-1.1,x-.75,-.09,.02,-.3,7.0);g.box('kita',x+.75,x+1.1,-.09,.02,-.3,7.0);g.box('kita',x-1.1,x+1.1,-.09,.02,6.62,7.0);w,h=1.3,4.5
                    f.win(x,2.1,w,h,cols=2,rows=(.2,.4,.6,.8),paint='white',cur=0);frame(g,'redb',x-.77,x+.77,1.98,6.72,-.12,.03,.12);door(f,x,.35,1.3,1.6,'redb',True,1);g.box('redb',x-1.15,x+1.15,-.75,.02,1.96,2.08);g.box('zinc',x-1.18,x+1.18,-.78,.0,2.08,2.1);f.lamp(x+.93,1.75);continue
                kwin(f,x,U_+.55,1.1,1.45,.06,.5);kwin(f,x,D_,1.25,1.95,.17)
        elif k==2:
            for i in range(14):
                x=(i+.5)*L/14;kwin(f,x,U_+.55,1.05,1.45,.06,.5)
                if i==1:door(f,x,.35,1.1,2.9,'redb',True,1)
                elif i in(6,7):pass
                elif i in(11,12):door(f,x,.35,1.1,2.8,'redb',True,1)
                else:kwin(f,x,D_,1.2,1.95,.17)
            x=L/2;w,h=3.4,3.1;f.H.append((x,.35,w,h,0));y=1.5            # garden porch, set back
            for P in([(x-w/2,.1,.35),(x-w/2,y,.35),(x-w/2,y,.35+h),(x-w/2,.1,.35+h)],[(x+w/2,y,.35),(x+w/2,.1,.35),(x+w/2,.1,.35+h),(x+w/2,y,.35+h)],[(x-w/2,.1,.35+h),(x-w/2,y,.35+h),(x+w/2,y,.35+h),(x+w/2,.1,.35+h)]):g.poly('kita',P)
            g.box('stone',x-w/2-.3,x+w/2+.3,-1.2,y,-.35,.34);g.box('stone',x-w/2-.3,x+w/2+.3,-1.55,-1.2,-.35,.16);n=3
            for i in range(n):
                u=x-w/2+w*i/n;v=u+w/n;frame(g,'white',u,v,.35,.35+h,y-.08,y,.07);g.box('white',u+.07,v-.07,y-.075,y-.01,2.5,2.58)
                if i==1:frame(g,'white',u+.07,v-.07,.4,2.5,y-.07,y-.02,.1);g.box('white',u+.17,v-.17,y-.06,y-.03,.5,1.1)
                else:g.box('white',u+.07,v-.07,y-.07,y-.02,.42,1.0)
                pane(g,f.q,u+.08,v-.08,1.0,2.5,y-.045);pane(g,f.q,u+.08,v-.08,2.58,.28+h,y-.045)
            g.poly('room',[(x-w/2,y+.9,.35),(x+w/2,y+.9,.35),(x+w/2,y+.9,3.5),(x-w/2,y+.9,3.5)]);[g.poly('roomw',[(x+e_,y,.35),(x+e_,y+.9,.35),(x+e_,y+.9,3.45),(x+e_,y,3.45)]) for e_ in(-w/2,w/2)];g.poly('roomw',[(x-w/2,y,3.44),(x+w/2,y,3.44),(x+w/2,y+.9,3.44),(x-w/2,y+.9,3.44)])
        else:
            for x in(3.2,L-3.2):kwin(f,x,U_+.55,1.05,1.45,.06,.5);kwin(f,x,D_,1.2,1.95,.17)
        g.wall(0,L,-.6,lo,f.H,'kita',rev=.18)
        if t0!=t1:g.poly('kita',[(0,0,lo),(L,0,lo),(L,0,t1)] if t1>t0 else[(0,0,lo),(L,0,lo),(0,0,t0)])
        e0=0                                                         # grey plinth, open at the doors
        for p,q in sorted((h[0]-h[2]/2-.1,h[0]+h[2]/2+.1) for h in f.H if h[1]<.5)+[(L,L)]:
            if p-e0>.1:g.sweep('base',[(-.03,-.6),(.04,-.6),(.04,.42),(-.03,.47)],[(e0,0),(p,0)])
            e0=max(e0,q)
        [f.pipe(x,lo-.45,y=-.1) for x in((.35,L-.35) if k in(0,2) else())];f.done()
    # hipped roof on the surveyed planes, eaves carried out along the hips
    c3=lambda p,h:Vector((p[0],p[1],h+z));P={n:c3(p,h) for n,p,h in(('NE',NE,hs),('NW',NW,hs),('SW',SW,hg),('SE',SE,hg))};A,B=Vector(R1),Vector(R2);o={n:p+(p-(A if n in('NW','SW') else B))*.075 for n,p in P.items()};up=Vector((0,0,.05));g=G();q=random.Random(9)
    house.roof(g,o['NE']+up,o['NW']+up,A+up,B+up,q);house.roof(g,o['SW']+up,o['SE']+up,B+up,A+up,q);house.roof(g,o['NW']+up,o['SW']+up,A+up,A+up,q);house.roof(g,o['SE']+up,o['NE']+up,B+up,B+up,q)
    lp=[o['NE'],o['NW'],o['SW'],o['SE']]
    for i in range(4):
        a,b_=lp[i],lp[(i+1)%4];pa,pb=[P[n] for n in('NE','NW','SW','SE')][i],[P[n] for n in('NE','NW','SW','SE')][(i+1)%4];d=Vector((0,0,.10));g.add('redb',[a-d,b_-d,b_+up,a+up],[(0,1,2,3)]);g.add('plank',[a-d,b_-d,pb-Vector((0,0,.12)),pa-Vector((0,0,.12))],[(3,2,1,0)])
        n=(b_-a).cross(Vector((0,0,1))).normalized();g.tube('zinc',[a+n*.07+Vector((0,0,-.02)),b_+n*.07+Vector((0,0,-.02))],.065,8)
    if not geo.LITE:g.poly('black',[a-Vector((0,0,.02)) for a in(o['NE'],o['NW'],A,B)]);g.poly('black',[a-Vector((0,0,.02)) for a in(o['SW'],o['SE'],B,A)]);g.poly('black',[a-Vector((0,0,.02)) for a in(o['NW'],o['SW'],A)]);g.poly('black',[a-Vector((0,0,.02)) for a in(o['SE'],o['NE'],B)])
    for a,b_ in((A,B),(A,o['NW']),(A,o['SW']),(B,o['NE']),(B,o['SE'])):
        n=max(1,int((b_-a).length/.34))
        for i in range(n):g.tube('tileflat' if geo.LITE else 'tile',[b_.lerp(a,i/n)+up,b_.lerp(a,min(1,(i+1.12)/n))+up*1.1],[.10,.085],5 if geo.LITE else 9)
    g.make('s962 roof',Matrix.Identity(4),c.M,{},c.C)
    # dormers: four towards the street, one long one towards the garden (aerial photos of 1 May 1990)
    f=Face('s962','dormers',NE,NW,z,c,U);g=f.g;L=f.L;run=7.05;rise=(13.08-8.56)/run;pl=lambda y:hs+rise*y
    for t in(.283,.417,.60,.738):
        x=L*(1-t);y=1.7;b0=pl(y);h=1.35;w=1.5;yb=y+(h+.18)/rise;f.win(x,b0+.12,1.05,1.05,y,False,cols=2,rows=(),paint='white')
        g.wall(x-w/2,x+w/2,b0-.25,b0+h,[(x,b0+.12,1.05,1.05,0)],'redb',y=y,rev=.12)
        for e in(-w/2,w/2):g.poly('tileflat',[(x+e,y,b0-.05),(x+e,y,b0+h),(x+e,yb-.25,b0+h+.02)])
        g.add('tray',[(x-w/2-.16,y-.22,b0+h),(x+w/2+.16,y-.22,b0+h),(x+w/2+.16,yb+.3,b0+h+.14),(x-w/2-.16,yb+.3,b0+h+.14),(x-w/2-.16,y-.22,b0+h+.09),(x+w/2+.16,y-.22,b0+h+.09),(x+w/2+.16,yb+.3,b0+h+.23),(x-w/2-.16,yb+.3,b0+h+.23)],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]);g.box('zinc',x-w/2-.05,x+w/2+.05,y-.12,y+.02,b0-.02,b0+.03)
    f.done();f=Face('s962','longdormer',SW,SE,z,c,U);g=f.g;run2=5.25;s2=(13.08-9.14)/run2;y=1.35;b0=hg+s2*y;h=1.55;x0,x1=L*.212,L*.765;n=9;w=(x1-x0)/n;yb=y+(h+.1)/s2;H=[]
    for i in range(n):x=x0+(i+.5)*w;f.win(x,b0+.25,1.35,1.1,y,False,cols=2,rows=(),paint='white');H.append((x,b0+.25,1.35,1.1,0))
    g.wall(x0,x1,b0-.3,b0+h,H,'redb',y=y,rev=.12)
    for x in(x0,x1):g.poly('tileflat',[(x,y,b0-.05),(x,y,b0+h),(x,yb-.15,b0+h+.02)])
    g.add('tray',[(x0-.2,y-.28,b0+h),(x1+.2,y-.28,b0+h),(x1+.2,yb+.35,b0+h+.16),(x0-.2,yb+.35,b0+h+.16),(x0-.2,y-.28,b0+h+.1),(x1+.2,y-.28,b0+h+.1),(x1+.2,yb+.35,b0+h+.26),(x0-.2,yb+.35,b0+h+.26)],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]);g.box('zinc',x0-.05,x1+.05,y-.12,y+.02,b0-.02,b0+.03);g.tube('zinc',[(x0-.2,y-.33,b0+h+.02),(x1+.2,y-.33,b0+h+.02)],.05,8)
    f.done();g=G();x,y=A.lerp(B,.33)[:2];obox(g,'brick',x,y,(.887,-.462),1.5,.6,12.2,14.35);obox(g,'concrete',x,y,(.887,-.462),1.65,.75,14.35,14.43);[g.tube('pot',[(x+.887*d,y-.462*d,14.4),(x+.887*d,y-.462*d,14.7)],[.1,.09],10) for d in(-.5,0,.5)];g.make('s962 chimney',Matrix.Identity(4),c.M,{'brick':.01},c.C)
def store(c,U):
    b=c.B['t202'];z=b['g']-34;r=ccw(b['ring']);top=3.2
    for k in range(4):
        a,e=r[k],r[(k+1)%4];f=Face('t202',k,a,e,z,c,U);L=f.L;m=(a[0]+e[0])/2,(a[1]+e[1])/2
        if m[0]>204 and L>10:gate(f,3.0,2.5,2.35);f.win(7.2,1.3,1.3,.95,cols=3,rows=(),paint='steelg',cur=0);f.zsill(7.2,1.3,1.3);door(f,10.4,.08,.95,2.05,'wood',False,1);f.lamp(5.0,2.55)
        elif m[1]>1183 or m[1]<1174:f.win(L/2,1.3,1.3,.95,cols=3,rows=(),paint='steelg',cur=0);f.zsill(L/2,1.3,1.3)
        else:[(f.win(x,1.7,1.0,.6,cols=2,rows=(),paint='steelg',cur=0),f.zsill(x,1.7,1.0)) for x in(2.5,6.3,10.1)];f.pipe(L-.3,top-.15)
        f.plain('store',top-.02);f.done()
    g=G();g.poly('felt',[(x,y,z+top+.05) for x,y in r]);g.sweep('felt',[(.32,z+top+.02),(.32,z+top+.05),(0,z+top+.05),(0,z+top+.02)],loop(r),False);g.sweep('plank',[(.32,z+top-.13),(.32,z+top+.02),(-.05,z+top+.02),(-.05,z+top-.05)],loop(r),False);vent(g,202,1179,z+top,.5);g.make('t202 roof',Matrix.Identity(4),c.M,{},c.C)
def cabin(c,U):
    b=c.B['t44'];z=b['g']-34;r=ccw(b['ring']);E,R=3.2,4.9
    for k in range(4):
        a,e=r[k],r[(k+1)%4];f=Face('t44',k,a,e,z,c,U);L=f.L;g=f.g;lng=L>13;H0=E
        if lng:
            south=a[1]<1300 and e[1]<1299;xs=[1.6,4.2,6.8,9.4,13.2] if not south else[1.7,4.6,10.4,13.3]
            for x in xs:f.win(x,1.15,1.2,1.25,cols=2,rows=(.68,),paint='white')
            if south:door(f,7.5,.3,1.0,2.1,'wood',True,1);canopy(f,7.5,2.5,1.7,1.0,'board',False);f.lamp(8.5,2.35)
            else:door(f,11.3,.3,.95,2.1,'wood',False,1)
        else:[f.win(x,1.15,1.2,1.25,cols=2,rows=(.68,),paint='white') for x in(L*.27,L*.73)]
        g.wall(0,L,.22,E,f.H,'board',rev=.1);g.box('cdark',.02,L-.02,.0,.12,-.6,.22);hz=lambda x:E if lng else E+(R-E)*(1-abs(x-L/2)/(L/2))
        if not lng:g.poly('board',[(0,0,E),(L,0,E),(L/2,0,R)])
        for x,zz,w,h,_ in f.H:
            for p in((x-w/2-.09,x-w/2,zz,zz+h+.09),(x+w/2,x+w/2+.09,zz,zz+h+.09),(x-w/2,x+w/2,zz+h,zz+h+.09)):g.box('white',p[0],p[1],-.035,.02,p[2],p[3])
            if zz>1:g.box('white',x-w/2-.12,x+w/2+.12,-.08,.03,zz-.05,zz)
        n=int(L/.21)                                                 # cover strips over the board joints
        for i in range(n+1):
            x=min(L-.02,max(.02,i*L/n));cuts=[(h[1]-.05,h[1]+h[3]+.09) for h in f.H if abs(h[0]-x)<h[2]/2+.11];z0=.2
            for p,q in sorted(cuts)+[(hz(x)-.02,9)]:
                if p-z0>.05:g.box('board',x-.02,x+.02,-.018,.005,z0,p)
                z0=q
        f.done()
    a,b_,d,e=[Vector((*p,0)) for p in r];
    if (b_-a).length<13:a,b_,d,e=b_,d,e,a                               # a-b is a long side
    n=(b_-a).normalized();s=(e-a).normalized();W=(e-a).length;ov=.45;sl=(R-E)/(W/2);g=G();Z=lambda v,h:(v.x,v.y,z+h);m0,m1=(a+e)/2-n*.4,(b_+d)/2+n*.4
    for p,q,o in((a,b_,-1),(d,e,1)):
        dn=n if o<0 else -n;P=p-dn*.4+s*ov*o;Q=q+dn*.4+s*ov*o;h=E-sl*ov;M0,M1=(m0,m1) if o<0 else(m1,m0);t=.07
        g.add('felt',[Z(P,h+t),Z(Q,h+t),Z(M1,R+t),Z(M0,R+t)],[(0,1,2,3)]);g.add('plank',[Z(P,h),Z(Q,h),Z(M1,R),Z(M0,R)],[(3,2,1,0)]);g.add('board',[Z(P,h-.09),Z(Q,h-.09),Z(Q,h+t),Z(P,h+t)],[(0,1,2,3)])
        for A_,B_ in((P,M0),(M1,Q)):g.add('board',[Z(A_,(h if A_ is P else R)-.09),Z(B_,(R if B_ is M0 else h)-.09),Z(B_,(R if B_ is M0 else h)+t),Z(A_,(h if A_ is P else R)+t)],[(0,1,2,3)])
        f0=P+s*.06*o;f1=Q+s*.06*o;g.tube('zinc',[Z(f0,h),Z(f1,h-.03)],.055,8)
    g.tube('felt',[Z(m0,R+.07),Z(m1,R+.07)],.05,6);v=a.lerp(b_,.3)+s*W*.35;g.tube('zinc',[Z(v,3.9),Z(v,5.9)],.09,10);g.tube('zinc',[Z(v,5.95),Z(v,6.02),Z(v,6.1)],[.17,.15,.02],10);g.make('t44 roof',Matrix.Identity(4),c.M,{},c.C)
def build(c):
    U=Units(c.M);I=set(c.ids);gold(c,U,[i for i in('s599','s602') if i in I]);wtz(c,U,[i for i in WTZ if i in I])
    for i,fn in(('t34',slab),('t68',institute),('t66',hall66),('t67',hall67),('s962',kita),('t202',store),('t44',cabin)):
        if i in I:fn(c,U)
