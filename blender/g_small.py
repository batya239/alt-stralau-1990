"""97 mostly small buildings known only from the 1990 aerial photo: barracks, boathouses, nursery, garages, sheds, low street fronts, yard halls.
A parametric generator: SPEC gives each id a type, cladding, front rhythm and roof; outline, eaves and ridge come from scene.json. See notes/small.md."""
import bpy,math,random,json,os
from mathutils import Matrix,Vector
import geo,mats,house
from geo import G
IDS=json.load(open(os.path.dirname(os.path.abspath(__file__))+'/groups.json'))['small']
WEB={}
def rgb(v):return[round(float(x),3) for x in v]
def materials():
    d={}
    for k,t,dc in(('rcream',(.74,.66,.51),.25),('rgrey',(.55,.53,.49),.45),('rochre',(.80,.62,.37),.35),('rgreen',(.54,.57,.45),.3),('rpale',(.84,.80,.71),.2),('rbrown',(.60,.49,.39),.55)):
        n='small render '+k[1:];d[k]=mats.plaster(n,t,dc);WEB[n]=dict(k='plaster',tint=rgb(t),decay=dc,tex='grey_plaster_02',size=2.9)
    def tx(k,n,img,t,size=1,rough=.85,web=None,metal=0,**a):
        n='small '+n;d[k]=mats.simple(n,img,t,size,rough,metal=metal,**a);WEB[n]=dict(k='tex',tex=img,tint=rgb(t),size=size,rough=rough,metal=metal);WEB[n].update(web or{})
    tx('brickr','red brick','red_bricks_04',(.80,.60,.54),1,bd=.008);tx('bricky','yellow brick','yellow_brick',(.92,.82,.68),1,bd=.008);tx('brickd','dark brick','red_bricks_04',(.5,.36,.33),1,bd=.008)
    for k,t in(('brown',(.95,.80,.66)),('tar',(.42,.38,.35)),('grey',(2.1,2.15,2.1)),('ox',(1.5,.52,.36)),('cream',(3.3,3.1,2.5))):
        tx('vb_'+k,'boards upright '+k,'weathered_plank_siding',t,1);tx('hb_'+k,'boards level '+k,'weathered_plank_siding',t,1)
    tx('vb_green','boards upright green','green_rough_planks',(.62,.66,.55),1);tx('hb_green','boards level green','green_rough_planks',(.62,.66,.55),1)
    tx('panel','barrack panel','concrete_wall_007',(1.15,1.10,.94),1);tx('panelg','barrack panel grey green','concrete_wall_007',(.78,.86,.72),1);tx('conc','raw concrete','concrete_wall_007',(.80,.78,.73),1)
    tx('ac','asbestos cement sheets','concrete_wall_007',(.84,.84,.80),1.2,moss=.3,web=dict(tex='corrugated_iron_02',tint=[4.3,4.3,4.1],size=1.75));tx('acd','old asbestos cement sheets','concrete_wall_007',(.50,.49,.46),1.2,moss=.55,web=dict(tex='corrugated_iron_02',tint=[2.5,2.45,2.3],size=1.75))
    tx('sheet','corrugated steel','concrete_wall_007',(.25,.32,.33),1.3,.6,metal=.3,web=dict(tex='corrugated_iron_02',tint=[1.9,2.05,1.95],size=1.75));tx('sheetr','rusty corrugated steel','concrete_wall_007',(.40,.24,.15),1.3,.75,metal=.2,web=dict(tex='corrugated_iron_02',tint=[2.3,1.3,.8],size=1.75))
    tx('feltl','pale gravelled felt','tarred_gravel',(4.6,4.5,4.2),1);tx('felt','roof felt','bitumen',(1.0,.97,.94),.35,.9)
    def fl(k,n,c,r=.8,m=0,op=1,mk=None):n='small '+n;d[k]=mk(n) if mk else mats.flat(n,c,r,m);WEB[n]=dict(k='flat',col=rgb(c),rough=r,metal=m,op=op)
    for k,n,c in(('pgreen','paint green',(.03,.07,.042)),('pgrey','paint grey',(.16,.17,.165)),('pblue','paint blue',(.04,.075,.12)),('pbrown','paint brown',(.065,.032,.019)),('pox','paint oxide red',(.105,.026,.017)),('pcream','paint cream',(.52,.48,.36))):fl(k,n,c,.5,mk=lambda n,c=c:mats.paint(n,c,wear=.55))
    fl('white','whitewashed panes',(.70,.71,.67),.75,op=.9,mk=lambda n:mats.cloth(n,(.74,.75,.70),.5));fl('leaf','nursery plants',(.07,.15,.03),.7)
    return d
def fr(a,b,z):
    l=math.dist(a,b);u=((b[0]-a[0])/l,(b[1]-a[1])/l);return Matrix(((u[0],-u[1],0,a[0]),(u[1],u[0],0,a[1]),(0,0,1,z),(0,0,0,1))),l
def inr(x,y,P):
    c=False
    for k in range(len(P)):
        a,e=P[k],P[k-1]
        if(a[1]>y)!=(e[1]>y) and x<(e[0]-a[0])*(y-a[1])/(e[1]-a[1])+a[0]:c=not c
    return c
def offset(r,ds):
    """outline moved outwards by ds[k] along edge k (counter-clockwise ring); negative = inwards"""
    n=len(r);O=[]
    for k in range(n):
        a,p,e=r[k-1],r[k],r[(k+1)%n];l0,l1=math.dist(a,p),math.dist(p,e);u=((p[0]-a[0])/l0,(p[1]-a[1])/l0);v=((e[0]-p[0])/l1,(e[1]-p[1])/l1);d0,d1=ds[k-1],ds[k];X=(p[0]+u[1]*d0,p[1]-u[0]*d0);Y=(p[0]+v[1]*d1,p[1]-v[0]*d1);den=u[0]*v[1]-u[1]*v[0]
        if abs(den)<.08:O.append(((X[0]+Y[0])/2,(X[1]+Y[1])/2));continue
        t=((Y[0]-X[0])*v[1]-(Y[1]-X[1])*v[0])/den;O.append((X[0]+u[0]*t,X[1]+u[1]*t))
    return O
lerp=lambda a,b,t:tuple(p+(q-p)*t for p,q in zip(a,b))
# ---------------------------------------------------------------- windows, doors, gates: one mesh per kind, size and variant
PAINTS=['pgreen','pgrey','pbrown','pox','pblue']
class Units:
    def __init__(s,M):s.c={};s.M=M
    def get(s,kind,w,h,var):
        k=(kind,round(w,2),round(h,2),var)
        if k not in s.c:s.c[k]=s.make(*k)
        return s.c[k]
    def make(s,kind,w,h,var):
        g=G();q=random.Random(str((kind,w,h,var)));L=geo.LITE;B=g.box;glassy=kind in('cas','gdr','steel','shop','small')
        def frame(m,x0,x1,z0,z1,y0,y1,t):B(m,x0,x0+t,y0,y1,z0,z1);B(m,x1-t,x1,y0,y1,z0,z1);B(m,x0+t,x1-t,y0,y1,z0,z0+t);B(m,x0+t,x1-t,y0,y1,z1-t,z1)
        def pane(x0,x1,z0,z1,y,m='glass'):a,b=q.uniform(-.004,.004),q.uniform(-.004,.004);g.poly(m,[(x0,y+a,z0),(x1,y+b,z0),(x1,y-a,z1),(x0,y-b,z1)])
        def boards(m,x0,x1,z0,z1,y,bw=.13):
            n=max(2,round((x1-x0)/bw));bw=(x1-x0)/n
            if L:g.box(m,x0,x1,y+.006,y+.04,z0,z1);[g.box('black',x0+i*bw-.004,x0+i*bw+.004,y+.002,y+.008,z0,z1) for i in range(1,n,2)]
            else:[g.box(m,x0+i*bw+.003,x0+(i+1)*bw-.003,y+q.uniform(0,.004),y+.03,z0+q.uniform(0,.008),z1) for i in range(n)];g.box('black',x0,x1,y+.028,y+.04,z0,z1)
        def brace(m,p,r,y,t=.05):
            a,b=Vector((p[0],0,p[1])),Vector((r[0],0,r[1]));d=(b-a).normalized();n=Vector((-d.z,0,d.x))*t;V=[]
            for yy in(y-.022,y+.008):V+=[(v.x,yy,v.z) for v in(a-n,b-n,b+n,a+n)]
            g.add(m,V,[(0,1,2,3),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)])
        p=['wpaint','wpaint','pcream','wdark','wpaint','pgreen'][var%6];Y=.09
        if glassy:
            RD=.75
            for P,m in(([(-w/2,.18,0),(-w/2,RD,0),(-w/2,RD,h),(-w/2,.18,h)],'roomw'),([(w/2,.18,0),(w/2,RD,0),(w/2,RD,h),(w/2,.18,h)],'roomw'),([(-w/2,RD,0),(w/2,RD,0),(w/2,RD,h),(-w/2,RD,h)],'room'),([(-w/2,.18,h),(w/2,.18,h),(w/2,RD,h),(-w/2,RD,h)],'roomw'),([(-w/2,.18,0),(w/2,.18,0),(w/2,RD,0),(-w/2,RD,0)],'roomw')):g.poly(m,P)
            def net(z0,z1,y=.36,m='net'):
                n=max(6,int(w/(.09 if L else .02)));a=q.random()*6;V=[(-w/2+.01+(w-.02)*i/n,y+.018*math.sin(a+i*(w/n)*55),z) for z in(z0,z1) for i in range(n+1)];g.add(m,V,[(i,i+1,n+2+i,n+1+i) for i in range(n)])
        if kind=='cas':                                                # timber casement, one glazing bar per leaf
            n=max(1,round(w/.6));frame(p,-w/2,w/2,0,h,Y,Y+.08,.05);cw=(w-.1)/n;zt=h*.68 if h>1.35 else h-.05
            if h>1.35:B(p,-w/2+.05,w/2-.05,Y-.015,Y+.08,zt-.035,zt+.035)
            for i in range(n):
                a=-w/2+.05+i*cw+.008;b=a+cw-.016;rows=[(.055,zt-(.04 if h>1.35 else .005))]+([(zt+.04,h-.055)] if h>1.35 else[])
                for r,(z0,z1) in enumerate(rows):
                    frame(p,a,b,z0,z1,Y+.012,Y+.055,.045);X=(a+.045,b-.045);zs=[z0+.045,(z0+z1)/2,z1-.045] if not r else[z0+.045,z1-.045]
                    for c,e in zip(zs,zs[1:]):
                        pane(*X,c,e,Y+.034)
                        if c>z0+.05:B(p,*X,Y+.016,Y+.05,c-.011,c+.011)
            if var//6==0:net(.02,h-.05)
            if var//6==1:net(.02,h*.55)
        elif kind=='gdr':                                              # 1960-80s single window with a narrow vent leaf
            m='pcream' if var%3==2 else 'wpaint';x=w*.16;frame(m,-w/2,w/2,0,h,Y,Y+.07,.055);B(m,x-.04,x+.04,Y-.01,Y+.07,.055,h-.055)
            for a,b,zz in((-w/2+.055,x-.04,[(.055,h-.055)]),(x+.04,w/2-.055,[(.055,h*.66),(h*.66+.02,h-.055)])):
                for z0,z1 in zz:frame(m,a+.006,b-.006,z0,z1,Y-.004,Y+.05,.05);pane(a+.056,b-.056,z0+.05,z1-.05,Y+.03)
            if var%3!=1:net(.02,h-.06 if var%2 else h*.6)
        elif kind=='steel':                                            # factory glazing in small panes
            nx,nz=max(2,round(w/.46)),max(2,round(h/.42));frame('iron',-w/2,w/2,0,h,Y,Y+.05,.035);X=[-w/2+.02+(w-.04)*i/nx for i in range(nx+1)];Z=[.02+(h-.04)*j/nz for j in range(nz+1)]
            for x in X[1:-1]:B('iron',x-.012,x+.012,Y+.008,Y+.045,.03,h-.03)
            for z in Z[1:-1]:B('iron',-w/2+.03,w/2-.03,Y+.01,Y+.043,z-.012,z+.012)
            i0=nx//2-1 if nx>2 else 0;j0=max(0,nz-3)
            if nz>2:frame('iron',X[i0]-.01,X[i0+2 if nx>1 else 1]+.01,Z[j0]-.01,Z[j0+2]+.01,Y-.015,Y+.05,.03)
            for i in range(nx):
                for j in range(nz):v=q.random();pane(X[i]+.01,X[i+1]-.01,Z[j]+.01,Z[j+1]-.01,Y+.028,'white' if v<.07 else 'room' if v>.985 else 'glass')
        elif kind=='shop':
            m=['pbrown','pgreen','pcream','wdark'][var%4];z0=.0;zt=h-.5;frame(m,-w/2,w/2,0,h,Y-.02,Y+.08,.07);n=1 if w<1.9 else 2 if w<3 else 3;cw=(w-.14)/n;B(m,-w/2+.07,w/2-.07,Y-.03,Y+.08,zt-.04,zt+.04)
            for i in range(n):
                a=-w/2+.07+i*cw;b=a+cw
                if i:B(m,a-.03,a+.03,Y-.03,Y+.08,.07,h-.07)
                pane(a+.02,b-.02,.07,zt-.04,Y+.03);[pane(a+cw*j/2+.02,a+cw*(j+1)/2-.02,zt+.04,h-.07,Y+.03) for j in(0,1)];B(m,(a+b)/2-.014,(a+b)/2+.014,Y,Y+.05,zt+.04,h-.07)
            net(.05,h*(.45 if var%2 else .8),.42)
        elif kind=='small':
            frame(p,-w/2,w/2,0,h,Y,Y+.06,.05);pane(-w/2+.05,w/2-.05,.05,h-.05,Y+.03)
            if w>.9:B(p,-.02,.02,Y,Y+.06,.05,h-.05)
            if var%2:[g.tube('iron',[(-w/2+w*i/6,.045,0),(-w/2+w*i/6,.045,h)],.008,4 if L else 6) for i in range(1,6)];B('iron',-w/2,w/2,.038,.052,h/2-.012,h/2+.012)
        elif kind=='louv':
            m='pgrey';frame(m,-w/2,w/2,0,h,.02,.09,.05);n=max(3,int(h/.09));B('black',-w/2+.04,w/2-.04,.085,.09,.04,h-.04)
            for i in range(n):z=.05+(h-.1)*i/n;g.poly(m,[(-w/2+.05,.03,z),(w/2-.05,.03,z),(w/2-.05,.08,z+(h-.1)/n*1.2),(-w/2+.05,.08,z+(h-.1)/n*1.2)])
        elif kind in('led','stl','pan'):                               # doors
            m=PAINTS[var%5];y=.07;fm=m if kind!='stl' else 'iron';B(fm,-w/2,-w/2+.07,y-.02,y+.08,0,h);B(fm,w/2-.07,w/2,y-.02,y+.08,0,h);B(fm,-w/2+.07,w/2-.07,y-.02,y+.08,h-.07,h);a,b=-w/2+.075,w/2-.075
            if kind=='led':
                boards(m,a,b,.02,h-.075,y+.01)
                for z in(.32,h-.42):B('iron',a,b-.12,y-.002,y+.014,z-.022,z+.022)
            elif kind=='stl':
                B(m,a,b,y+.01,y+.05,.015,h-.075)
                for z in(.12,h*.5,h-.2):B(m,a+.04,b-.04,y,y+.012,z-.02,z+.02)
                for z in range(4):B('black',-.16,.16,y+.004,y+.012,h-.42+z*.045,h-.40+z*.045)
            else:
                frame(m,a,b,.015,h-.075,y+.01,y+.05,.11);B(m,a+.11,b-.11,y+.01,y+.05,.95,1.07);B(m,a+.11,b-.11,y+.028,y+.045,.12,.96);B(m,a+.19,b-.19,y+.014,y+.03,.24,.85)
                pane(a+.11,b-.11,1.07,h-.185,y+.03);g.poly('room',[(a+.1,y+.075,1),(b-.1,y+.075,1),(b-.1,y+.075,h-.1),(a+.1,y+.075,h-.1)]);B(m,-.013,.013,y+.016,y+.046,1.07,h-.185)
            B('iron',b-.10,b-.055,y-.004,y+.012,.93,1.13);B('iron',b-.17,b-.06,y-.05,y-.032,1.045,1.065);B('iron',b-.085,b-.065,y-.05,y,1.045,1.065)
            B('black',-w/2,w/2,.148,.15,0,h)
        elif kind in('gtim','gstl','gbig'):                            # double gates; gbig has a glazed row and four leaves when wide
            m=(['pgreen','pbrown','pgrey','pox','pblue'] if kind!='gbig' else ['pgreen','pbrown','pgrey'])[var%(5 if kind!='gbig' else 3)];y=.07;fm='iron' if kind=='gstl' else m;B(fm,-w/2,-w/2+.09,y-.02,y+.09,0,h);B(fm,w/2-.09,w/2,y-.02,y+.09,0,h);B(fm,-w/2+.09,w/2-.09,y-.02,y+.09,h-.09,h)
            n=2 if w<3.7 else 4;cw=(w-.18)/n;zt=h-.09;gl=kind=='gbig'
            for i in range(n):
                a=-w/2+.09+i*cw+.006;b=a+cw-.012;zb=.03;zz=zt-.75 if gl else zt-.006
                if kind=='gstl':
                    B(m,a,b,y+.012,y+.05,zb,zz);frame(m,a,b,zb,zz,y-.004,y+.014,.045);B(m,a+.045,b-.045,y-.002,y+.014,(zb+zz)/2-.022,(zb+zz)/2+.022)
                    for z in range(3):B('black',(a+b)/2-.14,(a+b)/2+.14,y+.006,y+.014,zz-.3+z*.05,zz-.275+z*.05)
                else:
                    boards(m,a,b,zb,zz,y+.012);[B(m,a,b,y-.01,y+.016,z-.06,z+.06) for z in(zb+.16,zz-.12)];sg=i<n/2;brace(m,(a+.06 if sg else b-.06,zb+.22),(b-.06 if sg else a+.06,zz-.18),y)
                    if gl:
                        frame(m,a,b,zz,zt-.006,y+.004,y+.05,.06);k=max(1,round((b-a-.12)/.4));[pane(a+.06+(b-a-.12)*j/k+.008,a+.06+(b-a-.12)*(j+1)/k-.008,zz+.06,zt-.066,y+.03) for j in range(k)];[B(m,a+.06+(b-a-.12)*j/k-.011,a+.06+(b-a-.12)*j/k+.011,y+.012,y+.048,zz+.06,zt-.066) for j in range(1,k)];g.poly('room',[(a,y+.078,zz),(b,y+.078,zz),(b,y+.078,zt),(a,y+.078,zt)])
                hx=a if i<n/2 else b;sg=1 if i<n/2 else -1
                for z in(zb+.3,zz-.25):B('iron',min(hx,hx+sg*cw*.5),max(hx,hx+sg*cw*.5),y-.018,y-.008,z-.02,z+.02)
            B('iron',-.02,.16,y-.03,y-.006,1.02,1.06);B('black',-w/2,w/2,.158,.16,0,h)
        elif kind=='roll':
            m=['pgrey','pgreen'][var%2];n=int(h/.11);B('iron',-w/2,-w/2+.07,.04,.12,0,h);B('iron',w/2-.07,w/2,.04,.12,0,h);V=[];F=[]
            for i in range(n):z=h*i/n;dz=h/n;V+=[(x,y_,zz) for y_,zz in((.10,z),(.075,z+dz*.35),(.075,z+dz*.75),(.10,z+dz)) for x in(-w/2+.05,w/2-.05)];F+=[(i*8+2*j,i*8+2*j+1,i*8+2*j+3,i*8+2*j+2) for j in range(3)]
            g.add(m,V,F);B('iron',-w/2+.07,w/2-.07,.06,.12,0,.08)
        elif kind=='slide':                                            # sliding gate hung outside the wall on a rail
            m=['pgrey','pgreen','pox'][var%3];a,b=-w/2-.12,w/2+.12;B('black',-w/2,w/2,.1,.12,0,h);B(m,a,b,-.085,-.05,.05,h+.06);n=round((b-a)/.3)
            for i in range(n+1):x=a+(b-a)*i/n;B(m,max(a,x-.022),min(b,x+.022),-.10,-.084,.06,h+.05)
            for z in(.12,h*.5,h-.02):B(m,a,b,-.108,-.098,z-.05,z+.05)
            B('iron',a-.05,b+w*.95,-.10,-.04,h+.16,h+.24);[B('iron',x-.03,x+.03,-.112,-.10,h-.02,h+.22) for x in(a+.3,b-.3)];B('iron',a-.05,b+w*.95,-.11,.0,h+.24,h+.255);B('iron',b-.2,b-.17,-.15,-.10,.95,1.25)
        me=bpy.data.meshes.new(f'window {kind} {w}x{h} {var}');V=[];F=[];I=[]
        for i,m in enumerate(g.m):n0=len(V);V+=g.m[m][0];F+=[tuple(x+n0 for x in f) for f in g.m[m][1]];I+=[i]*len(g.m[m][1]);me.materials.append(s.M[m])
        me.from_pydata(V,[],F);me.polygons.foreach_set('material_index',I)
        if L:return me
        o=bpy.data.objects.new('tmp',me);bpy.context.scene.collection.objects.link(o);b=o.modifiers.new('b','BEVEL');b.width=.003;b.segments=1;b.limit_method='ANGLE';b.angle_limit=math.radians(60);b.use_clamp_overlap=True
        m2=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()));bpy.data.objects.remove(o);m2.name=me.name;return m2
# ---------------------------------------------------------------- what each building is
# clad: wall finish; front/side/back: rhythm of openings, repeated (w window, s small window, d door, g gate, S shop window, . nothing); mod: bay width
# win/gate/door: kind,width,height,(sill); st,fh: storeys; roof: felt batten ac acd tile par(apet); face: street water long; doors: extra doors at these fractions
def T(**k):return dict(dict(clad='rgrey',front='w',side='w.',back='s.',mod=3.2,win=('cas',1.1,1.25,.95),gate=('gtim',2.5,2.4),door='led',st=1,fh=2.9,roof='felt',face='long',doors=(.5,),plinth=.35,pm='conc',flue=0,chim=0,sky=0,vents=1,eave=.28,trim=None,gab=None,rot=0,les=0,cor=0),**k)
def BA(**k):return T(**dict(dict(clad='hb_brown',front='w',side='.w',back='w',mod=2.7,win=('cas',1.2,1.2,.95),door='pan',doors=(.12,.5,.88),flue=3,roof='batten',eave=.4,trim='wpaint'),**k))
def BO(**k):return T(**dict(dict(clad='vb_brown',front='g',side='s',back='.s',mod=4.0,win=('cas',1.1,1.2,1.0),gate=('gbig',3.3,3.0),doors=(),roof='batten',face='water',eave=.4,trim='wpaint',vents=0),**k))
def GA(**k):return T(**dict(dict(front='g',side='.',back='....v',mod=2.95,gate=('gtim',2.45,2.15),doors=(),plinth=0,eave=.22,vents=0),**k))
def ST(**k):return T(**dict(dict(clad='rcream',face='street',front='w',side='w',back='w.',win=('cas',1.15,1.65,.95),door='pan',plinth=.5,mod=2.9,chim=1,cor=1),**k))
SPEC=dict(
 t7=T(clad='brickr',front='wdg',doors=(),roof='felt',win=('steel',1.4,1.0,1.3),flue=1),
 t9=ST(clad='rcream',roof='tile',st=2,fh=2.95,win=('cas',1.05,1.6,1.0),chim=2,plinth=.7,pm='brickd',mod=2.8,cor=2),
 t10=T(clad='vb_tar',front='g.',mod=3.4,gate=('gtim',2.45,2.15),back='.',roof='felt',side='s'),
 t14=T(clad='brickr',st=3,fh=3.05,win=('steel',1.85,1.7,1.0),mod=2.9,side='w',back='w',door='stl',doors=(.2,),les=1,sky=1),
 t17=ST(clad='rochre',front='Sw',win=('cas',1.15,1.5,1.0),st=1,roof='par',gate=('gtim',2.9,2.9)),
 t21=ST(clad='rgrey',st=2,fh=2.8,roof='tile',win=('cas',1.0,1.4,.95),mod=2.7,chim=2,cor=1,pm='brickd'),
 t22=T(clad='brickr',front='wwg',mod=3.5,win=('steel',2.3,1.7,1.5),gate=('gtim',2.9,3.0),side='w',back='w.',roof='acd',face='street',les=1,doors=(.05,)),
 t24=ST(clad='brickr',st=2,fh=3.5,win=('steel',1.85,1.9,1.1),roof='par',back='w',les=1,door='stl',mod=2.8,doors=(.1,)),
 t25=ST(clad='rgrey',front='gwg',win=('steel',1.85,1.4,1.7),gate=('gstl',2.9,3.2),roof='par',mod=4.0,doors=(.5,),chim=0,door='stl',st=1),
 t27=T(clad='rbrown',front='wgw',side='w',back='w',mod=5.3,st=2,fh=4.2,win=('steel',3.2,2.5,1.35),gate=('gbig',4.2,4.0),face='street',roof='felt',les=1,doors=(),plinth=.8,pm='brickd',cor=2,sky=4,vents=4,sdoor=(.3,.8)),
 t33=GA(clad='rpale',roof='feltl',front='gg',gate=('gstl',2.45,2.3)),
 t41=BA(clad='rpale',st=2,fh=2.65,win=('gdr',1.4,1.2,.95),roof='ac',plinth=.45,mod=2.9,flue=0,chim=2,trim=None,eave=.45,cor=0),
 t42=BA(clad='rcream',st=2,fh=2.85,win=('cas',1.2,1.35,1.0),roof='ac',plinth=.5,pm='brickd',mod=2.7,flue=0,chim=3,trim=None,eave=.45,back='w'),
 t43=BA(clad='panel',st=2,fh=2.75,win=('gdr',1.4,1.2,.95),roof='ac',plinth=.4,mod=2.5,flue=2,trim=None,eave=.4),
 t45=T(clad='rbrown',front='wdg',mod=3.4,doors=(),win=('steel',1.4,1.2,1.2)),
 t46=T(clad='rcream',front='wwwgw',mod=3.3,win=('cas',1.2,1.7,1.1),gate=('gtim',2.7,3.1),side='w',back='wgw.',roof='acd',face='street',door='pan',doors=(.18,.85),plinth=.6,pm='brickd',chim=3,cor=1,les=0,eave=.35),
 t47=ST(clad='panel',front='SdS',doors=(),mod=2.6,side='w',win=('gdr',1.4,1.2,.95),roof='feltl',chim=0,flue=1,cor=0),
 t49=ST(clad='rbrown',st=2,fh=2.75,win=('cas',1.15,1.35,.95),roof='par',front='wgwww',mod=2.95,gate=('gtim',2.45,2.4),doors=(.9,)),
 t50=ST(clad='bricky',front='wwgww',win=('steel',2.3,2.4,1.3),gate=('gtim',2.9,3.3),mod=3.7,roof='ac',les=1,doors=(.05,),chim=1,pm='brickd',door='stl'),
 t51=ST(clad='rochre',roof='tile',front='wdw',doors=(),mod=2.2,win=('cas',1.05,1.35,.95),chim=1),
 t52=T(clad='sheet',front='.g.',back='....d',side='.g',mod=5.0,gate=('slide',3.2,3.3),win=('steel',2.3,.9,3.2),face='water',roof='acd',plinth=.3,doors=(),vents=3,eave=.25),
 t53=ST(clad='panel',front='SdS',doors=(),mod=2.7,side='w',back='w.',win=('gdr',1.7,1.2,.95),roof='feltl',chim=0,vents=2,cor=0),
 t54=ST(clad='rpale',front='dS',doors=(),mod=2.8,side='wwg',win=('steel',1.85,1.2,1.3),gate=('roll',2.5,2.7),roof='feltl',chim=0,cor=0),
 t55=T(clad='vb_brown',front='dsg',doors=(),mod=2.9,win=('cas',1.1,1.0,1.1),gate=('gtim',2.45,2.15),roof='acd',trim='pcream',side='.w'),
 t56=GA(clad='rbrown',back='s..'),
 t57=T(clad='brickr',front='s.d',doors=(),mod=2.6,win=('small',.9,.7,1.8),door='stl',roof='feltl',side='.',eave=.12),
 t58=T(clad='rgrey',front='wdwg',doors=(),mod=2.9,win=('gdr',1.4,1.2,.95),gate=('gstl',2.45,2.3)),
 t60=T(clad='bricky',front='wdwg',doors=(),mod=3.1,win=('steel',1.4,1.1,1.5),gate=('gtim',2.45,2.6),roof='felt',chim=1,side='w',gab='vb_brown',back='w.'),
 t64=T(clad='brickd',front='wdg',doors=(),mod=3.0,win=('small',.9,.7,1.4)),
 t70=T(clad='rgreen',front='wdw',doors=(),win=('gdr',1.4,1.2,.95),flue=1,back='s'),
 t71=T(clad='bricky',front='wdw',doors=(),win=('cas',1.1,1.4,1.0),roof='tile',chim=1,door='pan',side='w',back='w',pm='brickd'),
 t72=ST(clad='rpale',st=2,fh=2.8,roof='tile',win=('cas',1.05,1.4,.95),front='wdw',doors=(),chim=1,cor=2,pm='brickd',mod=2.8),
 t74=GA(clad='rgrey',front='g.g'),
 t75=GA(clad='conc',roof='feltl',gate=('gstl',2.45,2.15)),
 t76=T(clad='brickr',front='wwdw',doors=(.75,),mod=2.9,win=('cas',1.1,1.1,.95),roof='felt',chim=2,side='w',back='s',gab='vb_brown',door='pan',eave=.35),
 t78=GA(clad='rgrey',roof='feltl',gate=('gstl',2.45,2.15)),
 t79=GA(clad='bricky',roof='feltl'),
 t80=ST(clad='rpale',st=1,front='wwwd',doors=(),win=('gdr',1.7,1.35,1.0),side='w',back='wd',roof='feltl',mod=2.8,cor=0,vents=3),
 t82=ST(clad='vb_green',front='Sd',doors=(),mod=2.2,roof='felt',trim='pcream',chim=0,flue=1,cor=0,plinth=.2,back='.',side='w',win=('cas',1.1,1.0,1.1)),
 t83=T(clad='brickr',front='wdg',doors=(),mod=2.9,win=('steel',1.4,1.2,1.3),roof='felt',gab='vb_tar',chim=1),
 t84=GA(clad='panel',roof='feltl',gate=('gstl',2.45,2.15)),
 t85=T(clad='rcream',front='wdww',doors=(),mod=2.7,win=('cas',1.1,1.35,.95),roof='tile',chim=1,door='pan',side='w',back='w',plinth=.5,pm='brickd'),
 t92=T(clad='brickr',front='wgd',doors=(),mod=3.1,win=('steel',1.4,1.1,1.3),flue=1),
 t93=GA(clad='brickr',front='g',gate=('gtim',2.45,2.4)),
 t94=T(clad='vb_grey',front='g.d',doors=(),mod=3.1,roof='ac',gate=('gtim',2.45,2.15),back='.',side='.'),
 t96=T(clad='rbrown',st=2,fh=3.2,win=('steel',1.85,1.6,1.1),side='w',back='w',door='stl',mod=2.9,roof='par',sky=1),
 t102=BO(clad='vb_brown',roof='felt',gate=('gbig',3.3,3.0),flue=1),
 t103=BO(clad='hb_green',roof='ac',gate=('gbig',2.9,3.0),side='s.'),
 t104=GA(clad='rpale',roof='feltl',gate=('gtim',2.45,2.15)),
 t105=ST(clad='brickr',st=2,fh=2.8,roof='tile',front='wdw',doors=(),win=('cas',1.0,1.4,.95),mod=2.8,chim=2,cor=1),
 t106=ST(clad='rgrey',roof='tile',front='wdw',doors=(),win=('cas',1.05,1.5,1.0),mod=2.7,gab='vb_brown'),
 t107=T(clad='brickd',front='wgdw',doors=(),mod=3.2,win=('steel',1.4,1.2,1.2),gab='vb_brown',roof='batten',chim=1),
 t108=BA(clad='hb_brown',roof='felt',flue=4,vents=3),
 t109=BA(clad='vb_green',roof='batten',flue=4,doors=(.1,.5,.9)),
 t110=BA(clad='hb_tar',roof='felt',flue=1,doors=(.5,),mod=2.8),
 t111=BA(clad='vb_brown',roof='batten',flue=3,win=('cas',1.2,1.35,1.0),mod=2.9),
 t112=T(clad='rgrey',front='wwd',mod=3.0,win=('gdr',1.4,1.3,.95),back='w',side='w',flue=1),
 t113=T(clad='rpale',front='wgw',mod=3.6,win=('steel',2.3,1.6,1.4),gate=('gstl',2.9,3.2),roof='feltl',door='stl',doors=()),
 t114=T(clad='brickr',front='gwgd',mod=3.5,win=('steel',2.3,1.6,1.4),gate=('slide',2.5,3.0),roof='feltl',door='stl',doors=(),mods=1),
 t115=ST(clad='rgreen',st=2,fh=2.75,win=('gdr',1.4,1.3,.95),side='w',back='w',roof='feltl',mod=2.8,cor=0,chim=1,vents=2),
 t116=T(clad='bricky',front='wdw',win=('steel',1.85,1.5,1.3),roof='feltl',doors=(),side='wg',gate=('gstl',2.45,2.6)),
 t117=T(clad='rcream',st=2,fh=3.4,win=('steel',2.3,1.8,1.2),side='w',back='w',roof='par',mod=3.3,door='stl',les=1,sky=1),
 t118=GA(clad='rgrey',roof='felt',back='....'),
 t119=T(clad='vb_brown',front='dg',doors=(),mod=3.2,roof='feltl',gate=('gtim',2.45,2.15),side='s'),
 t120=GA(clad='rbrown',face='street',gate=('gtim',2.45,2.15)),
 t121=T(clad='brickr',st=1,front='wdwg',doors=(),mod=2.8,win=('steel',1.4,1.5,1.3),gate=('gtim',2.45,2.8),roof='felt',chim=1,gab='vb_tar',side='w'),
 t122=T(clad='rgrey',front='wwgwd',doors=(),mod=3.4,win=('steel',2.3,1.6,1.3),gate=('gtim',2.9,3.1),roof='batten',chim=1,side='w',back='w.',gab='vb_brown'),
 t123=BO(clad='hb_brown',gate=('gbig',3.3,3.2),chim=0,side='w'),
 t124=BO(clad='rcream',gab='vb_green',gate=('gbig',3.8,3.6),roof='acd',side='w',win=('steel',1.85,1.4,1.8),plinth=.5,trim=None,sky=2),
 t125=BO(clad='vb_tar',roof='felt',gate=('gbig',3.3,2.7),mod=3.9),
 t126=BO(clad='hb_green',roof='feltl',face='long',gate=('gtim',2.45,2.4),mod=3.0,front='gg.'),
 t127=BO(clad='vb_ox',roof='ac',rot=1,gate=('gbig',3.8,3.8),mod=4.4,side='w',win=('cas',1.2,1.35,1.4),plinth=.5,pm='brickd',back='w'),
 t128=T(clad='vb_green',front='wdw',doors=(),mod=2.3,win=('cas',1.1,1.1,.95),trim='wpaint',plinth=.2),
 t129=T(clad='brickr',front='wwgw',side='w',back='w',mod=4.6,win=('steel',3.2,2.2,2.0),gate=('slide',3.6,3.9),roof='acd',les=1,doors=(),sdoor=(.5,),sky=3,vents=3,plinth=.5,pm='brickd',door='stl'),
 t130=T(clad='brickd',front='wwg',mod=3.6,win=('steel',2.3,1.4,1.6),gate=('gtim',2.9,3.2),back='w.',doors=(.95,)),
 t131=T(clad='vb_grey',front='g.g',mod=3.7,gate=('slide',2.5,2.9),roof='felt',back='.s',doors=()),
 t132=T(clad='rpale',front='wwgww',side='w',back='w',mod=5.0,win=('steel',3.6,2.3,3.2),gate=('gbig',4.2,4.6),roof='feltl',les=1,doors=(),sdoor=(.5,),plinth=.7,sky=6,vents=4,cor=1,door='stl'),
 t133=T(clad='rgrey',front='wgwwd',mod=4.0,win=('steel',2.6,1.9,1.9),gate=('gstl',3.2,3.7),roof='feltl',doors=(),side='w',back='w.',les=1,sky=2,door='stl'),
 t134=ST(clad='rpale',front='wdw',doors=(),st=1,win=('gdr',1.4,1.35,1.0),roof='feltl',mod=2.6,cor=0),
 t135=T(clad='brickr',st=2,fh=2.8,win=('gdr',1.4,1.3,.95),roof='feltl',side='w',back='w',door='stl',mod=2.8),
 t136=T(clad='sheet',front='.g.',mod=5.6,gate=('slide',3.6,3.7),side='..g',win=('steel',3.2,.9,3.6),back='w',roof='feltl',doors=(.04,),door='stl',vents=3,sky=2),
 t137=T(clad='rcream',front='wgw',mod=3.6,win=('steel',2.3,1.6,1.5),gate=('gtim',2.9,3.2),roof='feltl',doors=(.95,),back='w'),
 t138=T(clad='hb_brown',front='wdw',doors=(),mod=2.8,win=('cas',1.1,1.1,.95),roof='batten',trim='wpaint',flue=1,side='w',door='pan'),
 t139=ST(clad='rochre',st=2,fh=2.75,roof='tile',front='wdw',doors=(),mod=2.6,win=('cas',1.0,1.4,.95),chim=1,cor=1),
 t152=GA(clad='rgrey',roof='feltl',front='gg.',gate=('gstl',2.45,2.4)),
 t155=T(clad='bricky',front='wgd',doors=(),mod=3.5,win=('steel',2.3,1.8,1.4),gate=('gstl',2.9,3.2),roof='feltl',door='stl',back='w'),
 t164=T(clad='hb_tar',front='wdg',doors=(),mod=3.0,win=('cas',1.1,.95,1.1),gate=('gtim',2.45,2.05),roof='felt'),
 t166=T(clad='brickr',front='wgw',mod=4.2,win=('steel',2.6,1.9,1.9),gate=('gstl',3.2,3.7),roof='feltl',doors=(.03,),door='stl',side='w',back='w.',les=1),
 t167=T(clad='sheetr',front='.g.',mod=5.2,gate=('slide',3.2,3.3),side='.',win=('steel',2.3,.9,3.0),back='...',roof='ac',doors=(),vents=2),
 t168=T(clad='vb_tar',front='gg.',mod=3.6,gate=('gtim',2.9,2.6),back='.',side='s',roof='felt',doors=()),
 t171=T(clad='brickr',front='wwdg',doors=(),mod=3.2,win=('steel',1.85,1.5,1.3),gate=('gtim',2.45,2.8),flue=1,back='w.',side='w'),
 t175=T(clad='conc',front='gd',doors=(),mod=3.3,gate=('roll',2.5,2.5),roof='feltl',vents=3),
 t205=ST(clad='brickd',front='wdww',doors=(),mod=2.6,win=('steel',1.4,1.3,1.2),roof='felt',side='w',back='.',cor=0,door='stl'),
 t207=GA(clad='brickd',face='street',gate=('gtim',2.45,2.15)))
# ---------------------------------------------------------------- one building
class Bld:
    def __init__(s,c,b,U):
        s.c=c;s.b=b;s.id=b['id'];s.U=U;s.z=b['g']-34;s.H=b['eaves_h'];s.R=b['ridge_h'];s.q=random.Random('small'+s.id);r=[tuple(p[:2]) for p in b['ring']];r=[p for i,p in enumerate(r) if math.dist(p,r[i-1])>.05]
        if sum(a[0]*e[1]-e[0]*a[1] for a,e in zip(r,r[1:]+r[:1]))<0:r.reverse()
        s.r=r;s.n=len(r);bb=lambda P:(min(p[0] for p in P),min(p[1] for p in P),max(p[0] for p in P),max(p[1] for p in P));k=bb(r);s.near=[o for o in c.D['buildings'] if o['id']!=s.id and(lambda a:a[0]<k[2]+4 and a[2]>k[0]-4 and a[1]<k[3]+4 and a[3]>k[1]-4)(bb(o['ring']))]
    def free(s,x,y,z):return not any(inr(x,y,o['ring']) and o['g']-34+o['eaves_h']>z+s.z for o in s.near)
    def edge(s,k):return s.r[k],s.r[(k+1)%s.n]
    def out(s,k):a,e=s.edge(k);l=math.dist(a,e);return((e[1]-a[1])/l,-(e[0]-a[0])/l)
    def face(s,how):
        D=s.c.D;best=None
        for k in range(s.n):
            a,e=s.edge(k);l=math.dist(a,e);m=((a[0]+e[0])/2,(a[1]+e[1])/2);o=s.out(k);bl=sum(not s.free(*[lerp(a,e,t)[i]+o[i]*1.2 for i in(0,1)],1.5) for t in(.2,.5,.8));v=bl*60-min(l,40)*(.5 if how!='long' else 3)
            if l<4.2:v+=80
            if how=='street':
                d=(1e9,0,0)
                for P in[D['street']]+list(D['sides'].values()):
                    for p,q in zip(P,P[1:]):
                        L2=(q[0]-p[0])**2+(q[1]-p[1])**2 or 1;t=max(0,min(1,((m[0]-p[0])*(q[0]-p[0])+(m[1]-p[1])*(q[1]-p[1]))/L2));w=(p[0]+(q[0]-p[0])*t-m[0],p[1]+(q[1]-p[1])*t-m[1]);d=min(d,(math.hypot(*w),*w))
                v+=d[0]+(1-(d[1]*o[0]+d[2]*o[1])/(d[0] or 1))*30
            elif how=='water':
                g=D['ground'];t=0
                while t<90:
                    i,j=int((m[0]+o[0]*t-g['e0'])/g['step']),int((g['n1']-m[1]-o[1]*t)/g['step'])
                    if g['z'][j*g['n']+i]<D['water']+.05:break
                    t+=1
                v+=t*2
            if best is None or v<best[0]:best=(v,k)
        return best[1]
    # ---- geometry in the building's own frame: x along the ridge or the front
    def setup(s,sp):
        s.sp=sp;s.main=s.face(sp['face']);t=s.b['roof_type'];s.gable=t in('gable','hip') and s.n==4;s.hip=t=='hip' and s.gable;k0=s.main
        if s.gable:
            L=[math.dist(*s.edge(k)) for k in range(4)];k0=0 if L[0]+L[2]>L[1]+L[3] else 1
            if sp['rot']:k0=1-k0
        a,e=s.edge(k0);s.M,_=fr(a,e,s.z);inv=s.M.inverted();s.k0=k0;s.l=[tuple((inv@Vector((*s.r[(k0+i)%s.n],s.z)))[:2]) for i in range(s.n)]   # local ring starts with the eaves edge
        s.tch=[]
        for i in range(s.n):
            a,e=s.edge((k0+i)%s.n);o=s.out((k0+i)%s.n);s.tch.append(any(not s.free(a[0]+(e[0]-a[0])*t+o[0]*.45,a[1]+(e[1]-a[1])*t+o[1]*.45,s.H-1) for t in(.08,.3,.5,.7,.92)))
        s.g=G();s.gv=G();s.mi=(s.main-k0)%s.n
        s.eps=(int(s.id[1:])%7-3)*.012
        if s.gable:s.zf=None
        elif sp['roof']=='par':s.zf=lambda x,y:s.H+.1
        else:                                                          # shallow fall away from the front
            a,e=s.l[s.mi],s.l[(s.mi+1)%s.n];l=math.dist(a,e);v=(-(e[1]-a[1])/l,(e[0]-a[0])/l);D=[(p[0]-a[0])*v[0]+(p[1]-a[1])*v[1] for p in s.l];lo,hi=min(D),max(D);s.zf=lambda x,y:s.H-.10+s.eps+.36*(.5-(((x-a[0])*v[0]+(y-a[1])*v[1])-lo)/(hi-lo))
    def top(s,i,x,L):
        """underside of the roof above point x of local edge i"""
        if s.gable:return s.H+.04 if s.hip or i in(0,2) else s.H+.04+(s.R-s.H-.02)*(1-abs(2*x/L-1))
        a,e=s.l[i],s.l[(i+1)%s.n];p=lerp(a,e,x/L);return s.zf(*p)
    def done(s):
        def emit(g,M,nm,sw):
            if g.m:g.make(nm,M,s.c.M,{k:.006 for k in('conc','brickd','stone','wpaint','brick')},s.c.C,('ac','acd','sheet','sheetr'))
        emit(s.g,s.M,s.id+' roof',0)
    # ---- walls
    def walls(s):
        sp=s.sp
        for i in range(s.n):
            k=(s.k0+i)%s.n;a,e=s.edge(k);M,L=fr(a,e,s.z);opp=s.n>2 and i==(s.mi+s.n//2)%s.n;role='front' if i==s.mi else 'back' if opp else 'side';w=WallB(s,i,k,M,L,role);w.build()
    # ---- roof
    def roof(s):
        sp=s.sp;g=s.g;q=s.q;LT=geo.LITE;R=sp['roof'];mat={'batten':'felt','tile':'tileflat','par':'felt'}.get(R,R)
        if s.gable:return s.pitched(R,mat)
        l=s.l;n=s.n;P=lambda p,dz=0:(p[0],p[1],s.zf(*p)+dz)
        if R=='par':
            zt=s.H+.1;zr=s.H-.3;I=offset(l,[-.26]*n);E=offset(l,[.05 if not t else .0 for t in s.tch]);cm='zinc' if q.random()<.6 else 'conc'
            g.poly('felt',[(*p,zr) for p in offset(l,[-.2]*n)])
            for i in range(n):
                j=(i+1)%n;g.poly(sp['clad'] if sp['clad'][:2] not in('vb','hb') else 'conc',[(*I[j],zr-.05),(*I[i],zr-.05),(*I[i],zt),(*I[j],zt)]);g.poly(cm,[(*E[i],zt+.05),(*E[j],zt+.05),(*I[j],zt+.03),(*I[i],zt+.03)]);g.poly(cm,[(*E[i],zt-.03),(*E[j],zt-.03),(*E[j],zt+.05),(*E[i],zt+.05)]);g.poly(cm,[(*I[j],zt-.03),(*I[i],zt-.03),(*I[i],zt+.03),(*I[j],zt+.03)])
                if not s.tch[i]:g.poly(cm,[(*l[i],zt-.03),(*l[j],zt-.03),(*E[j],zt-.03),(*E[i],zt-.03)])
                f0,f1=offset(l,[-.45]*n)[i],offset(l,[-.45]*n)[j];g.poly('felt',[(*I[i],zr+.16),(*I[j],zr+.16),(*f1,zr+.012),(*f0,zr+.012)])
            s.rz=lambda x,y:zr;s.fit(offset(l,[-1.3]*n));s.pipe((s.mi+n//2)%n,zt-.5,0);return
        d=[.0 if t else sp['eave'] for t in s.tch];E=offset(l,d);I=offset(l,[x-.13 for x in d]);fm='wpaint' if sp['trim']=='wpaint' else ['pbrown','pgrey','zinc'][q.randrange(3)];up=.13
        s.rz=lambda x,y:s.zf(x,y)+up
        cor=R in('ac','acd')
        if cor and n==4:                                               # corrugated sheets laid down the fall
            m=s.mi;A,B,C_,D_=[P(E[(m+t)%4],up) for t in range(4)];s.corr(mat,D_,C_,B,A)
        else:
            g.poly(mat if not cor else 'feltl',[P(p,up) for p in I])
            if not LT and not cor:s.seams(I,up)
        for i in range(n):
            j=(i+1)%n
            if not(cor and n==4):g.poly(mat,[P(E[i],up+.045),P(E[j],up+.045),P(I[j],up+.045),P(I[i],up+.045)]);g.poly(mat,[P(I[i],up+.045),P(I[j],up+.045),P(I[j],up-.01),P(I[i],up-.01)])
            t=up+(.045 if not(cor and n==4) else 0);g.poly('zinc',[P(E[i],up-.05),P(E[j],up-.05),P(E[j],t),P(E[i],t)]);g.poly(fm,[P(E[i],-.04),P(E[j],-.04),P(E[j],up-.05),P(E[i],up-.05)])
            if d[i]>.01:g.poly('plank',[P(l[i],-.04),P(l[j],-.04),P(E[j],-.04),P(E[i],-.04)])
        b=(s.mi+n//2)%n;bl=max(range(n),key=lambda i:(not s.tch[i])*10-(s.zf(*lerp(l[i],l[(i+1)%n],.5)))*8+(math.dist(l[i],l[(i+1)%n])>4)*3)
        if not s.tch[bl]:s.gutter(E[bl],E[(bl+1)%n],P(E[bl])[2]+.04,P(E[(bl+1)%n])[2]+.04);s.pipe(bl,None,d[bl],E)
        s.fit(offset(l,[-1.2]*n))
    def seams(s,I,up):
        """laps of the felt rolls: thin raised strips across the fall"""
        x0,x1=min(p[0] for p in I),max(p[0] for p in I);x=x0+.6+s.q.random()*.4
        while x<x1:
            Y=sorted(p[1]+(e[1]-p[1])*(x-p[0])/(e[0]-p[0]) for p,e in zip(I,I[1:]+I[:1]) if(p[0]>x)!=(e[0]>x))
            for a,b in zip(Y[::2],Y[1::2]):
                if b-a>.3:z=lambda y:s.zf(x,y)+up+.007;s.g.poly('felt',[(x,a+.05,z(a)),(x+.09,a+.05,z(a)),(x+.09,b-.05,z(b)),(x,b-.05,z(b))]);s.g.poly('black',[(x-.004,a+.05,z(a)-.006),(x,a+.05,z(a)),(x,b-.05,z(b)),(x-.004,b-.05,z(b)-.006)])
            x+=.98
    def corr(s,mat,a,b,c,d):
        """corrugated sheets on the patch a-b (eaves, left to right) to d-c (top)"""
        a,b,c,d=map(Vector,(a,b,c,d))
        if geo.LITE:s.patch(mat,a,b,c,d);return
        N=(b-a).cross(d-a).normalized();L=max((b-a).length,(c-d).length);nx=int(L/.0443);S=((d+c)/2-(a+b)/2).length;m=max(1,round(S/1.55));V=[];F=[]
        for j in range(m):
            for r,(f,h) in enumerate(((j/m,.045),(min(1,(j+1)/m+.03/S),.033))):
                p,e=a.lerp(d,f),b.lerp(c,f)
                for i in range(nx+1):V.append(p.lerp(e,i/nx)+N*(h+(.0 if r else .006)+.024*math.sin(i*math.pi/2)))
            o=j*2*(nx+1);F+=[(o+i,o+i+1,o+nx+2+i,o+nx+1+i) for i in range(nx)]
        s.g.add(mat,V,F)
    def gutter(s,a,b,za,zb):
        n=4 if geo.LITE else 8;R=.065;arc=lambda r:[(.075-r*math.cos(math.pi*i/n),-r*math.sin(math.pi*i/n)) for i in range(n+1)];pr=arc(R)+[(o,z) for o,z in reversed(arc(R-.012))];k=len(pr);L=math.dist(a,b);u=((b[0]-a[0])/L,(b[1]-a[1])/L);nn=(u[1],-u[0]);V=[(p[0]+nn[0]*o,p[1]+nn[1]*o,zz+z) for p,zz in((a,za),(b,zb)) for o,z in pr]
        s.g.add('zinc',V,[(j,k+j,k+(j+1)%k,(j+1)%k) for j in range(k)]+[tuple(range(k)),tuple(reversed(range(k,2*k)))])
        for e,z in((0,za),(k,zb)):s.g.add('zinc',[V[e+i] for i in range(n+1)],[tuple(range(n+1))])
        if not geo.LITE:
            m=int(L/.85)
            for i in range(m):t=(i+.5)/m;p=lerp((*a,za),(*b,zb),t);s.g.tube('zinc',[(p[0]+nn[0]*(.075-.07*math.cos(math.pi*j/6)),p[1]+nn[1]*(.075-.07*math.cos(math.pi*j/6)),p[2]-.07*math.sin(math.pi*j/6)) for j in range(7)],.006,4)
    def pipe(s,i,z,ov,E=None,end=None):
        """downpipe near one end of local edge i"""
        if s.tch[i]:return
        a,b=s.l[i],s.l[(i+1)%s.n];L=math.dist(a,b);u=((b[0]-a[0])/L,(b[1]-a[1])/L);o=(u[1],-u[0]);t=.3 if(end if end is not None else s.q.random()<.5) else L-.3;p=lambda d,z:(a[0]+u[0]*t+o[0]*d,a[1]+u[1]*t+o[1]*d,z);n=5 if geo.LITE else 10
        W=s.M@Vector(p(.4,1))
        if not s.free(W.x,W.y,1):return
        if E:zz=s.zf(*p(ov,0)[:2])-.02 if s.zf else z;P=[p(ov+.075,zz),p(ov+.075,zz-.10),p(.08,zz-.16-ov*.75),p(.08,.22),p(.17,.08)]
        else:P=[p(-.05,z),p(.08,z-.08),p(.08,.22),p(.17,.08)];s.g.box('zinc',*sorted((p(-.0,0)[0]-u[0]*.13,p(.18,0)[0]+u[0]*.13)),*sorted((p(-.0,0)[1]-u[1]*.13,p(.18,0)[1]+u[1]*.13)),z-.06,z+.16)
        s.g.tube('zinc',P,.045,n)
        for h in(.9,2.6,4.6,6.6,8.4):
            if h<P[-3][2]-.2:s.g.tube('zinc',[p(.08,h),p(.08,h+.05)],.056,n)
    def chimney(s,x,y,z0,z1,w=.5,d=.42):
        g=s.g;g.box('brick',x-w/2,x+w/2,y-d/2,y+d/2,z0-.6,z1);g.box('brick',x-w/2-.045,x+w/2+.045,y-d/2-.045,y+d/2+.045,z1-.22,z1-.08);g.box('conc',x-w/2-.06,x+w/2+.06,y-d/2-.06,y+d/2+.06,z1,z1+.06);g.box('zinc',x-w/2-.05,x+w/2+.05,y-d/2-.05,y+d/2+.05,z0-.5,z0+.07)
        for m in range(max(1,int(w/.3))):xx=x-w/2+.17+m*.26;g.tube('pot',[(xx,y,z1+.05),(xx,y,z1+.3)],[.09,.075],6 if geo.LITE else 12)
    def flue(s,x,y,z,h):
        n=6 if geo.LITE else 12;g=s.g;g.tube('iron',[(x,y,z-.3),(x,y,z+h)],.065,n);g.tube('zinc',[(x,y,z-.02),(x,y,z+.14)],[.17,.075],n);g.tube('iron',[(x,y,z+h+.07),(x,y,z+h+.15)],[.15,.02],n);[g.box('iron',x+a-.008,x+a+.008,y-.008,y+.008,z+h-.05,z+h+.09) for a in(-.05,.05)]
    def light(s,x,y,z,w=1.5,d=1.0,sl=0):
        """rooflight: kerb and a small pitched glass top"""
        g=s.g;h=.28;t=lambda yy:z(x,yy) if callable(z) else z;zz=max(t(y-d/2),t(y+d/2))
        g.box('conc' if s.H>5 else 'felt',x-w/2,x+w/2,y-d/2,y+d/2,min(t(y-d/2),t(y+d/2))-.15,zz+h);top=zz+h+d*.32;e=.05;A=[(x-w/2-e,y-d/2-e,zz+h),(x+w/2+e,y-d/2-e,zz+h),(x+w/2+e,y,top),(x-w/2-e,y,top)];B=[(p[0],2*y-p[1],p[2]) for p in A];g.poly('glass',[A[0],A[1],A[2],A[3]]);g.poly('glass',[B[1],B[0],B[3],B[2]]);g.poly('glass',[A[3],B[0],A[0]]);g.poly('glass',[A[1],B[1],A[2]]);g.poly('black',[(x-w/2+.02,y-d/2+.02,zz+h+.004),(x+w/2-.02,y-d/2+.02,zz+h+.004),(x+w/2-.02,y+d/2-.02,zz+h+.004),(x-w/2+.02,y+d/2-.02,zz+h+.004)])
        for i in range(4):
            xx=x-w/2-e+(w+2*e)*i/3
            for m in(-1,1):g.tube('iron',[(xx,y+m*(d/2+e),zz+h),(xx,y,top)],.016,4)
        g.tube('zinc',[(x-w/2-e,y,top+.01),(x+w/2+e,y,top+.01)],.03,5)
    def fit(s,I):
        """vents, flues, chimneys, rooflights on a flat roof, kept clear of each other"""
        sp=s.sp;q=s.q;U=[];x0,x1=min(p[0] for p in I),max(p[0] for p in I);y0,y1=min(p[1] for p in I),max(p[1] for p in I);o=s.near
        def spot(m):
            for _ in range(60):
                x,y=q.uniform(x0,x1),q.uniform(y0,y1)
                if all(inr(x+a,y+b,I) for a,b in((m,0),(-m,0),(0,m),(0,-m))) and all(math.dist((x,y),u)>1.6+m for u in U):
                    w=s.M@Vector((x,y,0))
                    if s.free(w.x,w.y,s.H-.5):U.append((x,y));return x,y
        for n,m,f in((sp['sky'],.6,lambda x,y:s.light(x,y,s.rz)),(sp['chim'],.1,lambda x,y:s.chimney(x,y,s.rz(x,y),s.rz(x,y)+q.uniform(.9,1.4))),(sp['flue'],.1,lambda x,y:s.flue(x,y,s.rz(x,y),q.uniform(.7,1.2))),(sp['vents'],.0,lambda x,y:(s.g.tube('felt',[(x,y,s.rz(x,y)-.1),(x,y,s.rz(x,y)+.35)],.07,6 if geo.LITE else 12),s.g.tube('zinc',[(x,y,s.rz(x,y)+.38),(x,y,s.rz(x,y)+.45)],[.13,.03],6 if geo.LITE else 12)))):
            for _ in range(n):
                p=spot(m)
                if p:f(*p)
    def patch(s,mat,a,b,c,d,dz=0):
        """slightly twisted roof plane as a grid, so that every layer follows the same surface"""
        a,b,c,d=(Vector(p)+Vector((0,0,dz)) for p in(a,b,c,d));tri=(c-d).length<.01;n=4 if geo.LITE else 10;m=1 if tri else n
        if tri:s.g.poly(mat,[a,b,c]);return
        V=[a.lerp(d,j/m).lerp(b.lerp(c,j/m),i/n) for j in range(m+1) for i in range(n+1)];s.g.add(mat,V,[(j*(n+1)+i,j*(n+1)+i+1,(j+1)*(n+1)+i+1,(j+1)*(n+1)+i) for j in range(m) for i in range(n)])
    def pitched(s,R,mat):
        sp=s.sp;g=s.g;q=s.q;l=s.l;H,T_=s.H,s.R;LT=geo.LITE;ov=sp['eave'];d=[(0 if s.tch[i] else(ov if s.hip or i in(0,2) else ov*.7)) for i in range(4)];o=offset(l,d);mid=lambda a,b:lerp(a,b,.5)
        Y=mid(l[3],l[0]),mid(l[1],l[2]);hw=(math.dist(l[0],l[3])+math.dist(l[1],l[2]))/4;sl=(T_-H)/hw;A,Z=mid(o[3],o[0]),mid(o[1],o[2])
        if s.hip:
            f=min(.42,hw*.9/math.dist(A,Z));A,Z=lerp(A,Z,f),lerp(A,Z,1-f)
        th=.10;ze=[H-sl*d[0],H-sl*d[2]];W=lambda p,z:(p[0],p[1],z)
        P=[W(o[0],ze[0]),W(o[1],ze[0]),W(o[2],ze[1]),W(o[3],ze[1])];A3,Z3=W(A,T_),W(Z,T_)
        if s.hip:P=[W(p,H-sl*ov*.9) for p in o]
        upv=lambda p,h=th:(p[0],p[1],p[2]+h);faces=[(P[0],P[1],Z3,A3),(P[2],P[3],A3,Z3)]+([(P[1],P[2],Z3,Z3),(P[3],P[0],A3,A3)] if s.hip else[])
        fm='wpaint' if sp['trim']=='wpaint' else 'pbrown'
        for a,b,c,e in faces:
            a2,b2,c2,e2=map(upv,(a,b,c,e));tri=c==e
            if R=='tile':
                s.patch('tileflat' if LT else 'black',a2,b2,c2,e2,0 if LT else -.02)
                if not LT:house.roof(g,upv(a,th+.01),upv(b,th+.01),upv(c,th+.01),upv(e,th+.01),q)
            elif R in('ac','acd'):
                if not LT:s.patch('felt',a2,b2,c2,e2,-.02)
                s.corr(mat,a2,b2,c2,e2)
            else:
                s.patch('felt',a2,b2,c2,e2);L=math.dist(a,b);m=int(L/(1.0 if R=='batten' else 1.0))
                for i in range(1,m):
                    p,r=Vector(lerp(a2,b2,i/m)),Vector(lerp(e2,c2,i/m));u=(Vector(b2)-Vector(a2)).normalized();N=u.cross(Vector(e2)-Vector(a2)).normalized()
                    if R=='batten':g.add('felt',[p-u*.04,p+u*.04,p+N*.05,r-u*.04,r+u*.04,r+N*.05],[(0,1,2),(3,5,4),(0,2,5,3),(1,4,5,2)])
                    elif not LT:g.add('felt',[p+N*.008,p+u*.09+N*.008,r+u*.09+N*.008,r+N*.008],[(0,1,2,3)])
            s.patch('plank',b,a,e,c);g.poly(fm,[upv(a,-.05),upv(b,-.05),b2,a2]);g.poly(fm,[b,a,upv(a,-.05),upv(b,-.05)])
        if not s.hip:
            for a,k in((A3,(P[3],P[0])),(Z3,(P[1],P[2]))):
                i=1 if a is Z3 else 3
                u=(Vector(Z3)-Vector(A3)).normalized()*(1 if a is Z3 else -1)*.03
                for p in k:
                    V=[Vector(p)+Vector((0,0,-.09)),Vector(a)+Vector((0,0,-.09)),Vector(a)+Vector((0,0,th+.02)),Vector(p)+Vector((0,0,th+.02))];g.add(fm,V+[v+u for v in V],[(0,1,2,3),(4,5,6,7),(3,2,6,7),(0,4,5,1),(0,3,7,4),(1,5,6,2)])
        # ridge and hips
        rg=[(A3,Z3)]+([(A3,P[0]),(A3,P[3]),(Z3,P[1]),(Z3,P[2])] if s.hip else[]);rm={'tile':'tileflat','ac':'conc','acd':'conc'}.get(R,'felt')
        for i,(a,b) in enumerate(rg):
            a,b=Vector(upv(a)),Vector(upv(b));r=.10 if R=='tile' else .07
            if R=='tile' and not LT:
                L=(b-a).length;m=max(1,round(L/.36))
                for j in range(m):g.tube('tile',[a.lerp(b,j/m),a.lerp(b,min(1,(j+1.12)/m))],[.115,.10],10)
            else:g.tube(rm,[a+Vector((0,0,.0)),b],r,5 if LT else 8)
        for i in((0,1,2,3) if s.hip else(0,2)):
            if s.tch[i]:continue
            j=(i+1)%4;z=P[i][2]+.03;s.gutter(o[i],o[j],z,z);s.pipe(i,z-.03,d[i],o,end=(i==0) if not s.hip else(i%2==0))
            if math.dist(o[i],o[j])>24:s.pipe(i,z-.03,d[i],o,end=(i!=0))
        cen=lambda f,v:(lambda a,b:(a[0]+(b[0]-a[0])*f-(b[1]-a[1])/math.dist(a,b)*v,a[1]+(b[1]-a[1])*f+(b[0]-a[0])/math.dist(a,b)*v))(A,Z);rz=lambda x,y,v:T_+th-sl*abs(v)
        n=sp['chim']
        for i in range(n):f=(i+.5)/n+q.uniform(-.1,.1);v=q.choice((-.5,.5));x,y=cen(f,v);s.chimney(x,y,rz(x,y,v)-.2,T_+q.uniform(.65,.95),q.choice((.5,.65,.8)))
        n=sp['flue']
        for i in range(n):f=(i+.5)/n+q.uniform(-.08,.08);v=q.choice((-1,1))*hw*q.uniform(.3,.55);x,y=cen(f,v);s.flue(x,y,rz(x,y,v),1.0+sl*abs(v)*.6)
        n=sp['sky']
        for i in range(n):
            for m in(-1,1):
                f=(i+.5)/n;v=m*hw*.5;x,y=cen(f,v);w,dd=1.6,1.1;V=[]
                for h in(.03,.17):V+=[(x+a*w/2,y+b*dd/2,rz(x,y,v+(b if True else 0)*dd/2)+h) for a,b in((-1,-1),(1,-1),(1,1),(-1,1))]
                g.add('zinc',V,[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]);g.poly('glass',[(p[0],p[1],p[2]-.01) for p in V[4:]]);g.poly('black',[(p[0],p[1],p[2]+.01) for p in V[:4]]);[g.tube('iron',[lerp(V[4],V[5],t),lerp(V[7],V[6],t)],.014,4) for t in(0,.33,.67,1)]
        for i in range(sp['vents'] if sp['vents']>1 else 0):
            f=(i+.5)/sp['vents'];x,y=cen(f,0);n=6 if LT else 12;g.tube('zinc',[(x,y,T_),(x,y,T_+.5)],.16,n);g.tube('zinc',[(x,y,T_+.56),(x,y,T_+.74)],[.30,.04],n);[g.box('iron',x+a-.01,x+a+.01,y-.01,y+.01,T_+.45,T_+.62) for a in(-.13,.13)]
class WallB:
    """one wall: openings, cladding, plinth, sills, doorsteps, lamps"""
    def __init__(s,B,i,k,M,L,role):s.B=B;s.i=i;s.k=k;s.M=M;s.L=L;s.role=role;s.g=G();s.gv=G();s.q=random.Random(f'{B.id} wall {k}');s.items=[];s.sp=B.sp;s.lo=min(B.top(i,0,L),B.top(i,L,L))-(.40 if s.sp['roof']=='par' else 0)
    def clear(s,x,z,w,h,d=.5):
        for t in(-.5,0,.5):
            p=s.M@Vector((x+t*w,-d,0))
            if not s.B.free(p.x,p.y,z+h*.4):return False
        return True
    def add(s,kind,w,h,x,z,door=False):
        if x-w/2<.4 or x+w/2>s.L-.4 or z+h>s.lo-.12 or not s.clear(x,z,w,h,.9 if door else .5):return False
        x0,x1=x-w/2-.16,x+w/2+.16
        if kind=='slide':
            x1+=w*.95
            if x1>s.L-.1:return False
        if any(x0<i[3]+i[1]/2+(i[1]*.95+.1 if i[0]=='slide' else 0) and x1>i[3]-i[1]/2 and z-.12<i[4]+i[2]+(.3 if i[0]=='slide' else 0) and z+h+.12+(.25 if kind=='slide' else 0)>i[4] for i in s.items):return False
        s.items.append((kind,w,h,x,z,door));return True
    def plan(s):
        sp=s.sp;L=s.L;cy=sp[s.role];n=max(1,int((L-.7)/sp['mod']));cw=(L-.7)/n;big=sp['gate'][1]>=3 and L>7
        if L<2.6:return
        cells=[cy[j%len(cy)] for j in range(n)]
        if s.role=='front' and len(cy)>1 and n<len(cy):                # too short for the whole rhythm: keep a way in
            for ch in 'gd':
                if ch in cy and ch not in cells:cells[-1 if ch=='g' else 0]=ch
        for f in(sp['doors'] if s.role=='front' else sp.get('sdoor',()) if s.role=='side' else(.5,) if s.role=='back' and sp['clad'][:2] in('hb','vb','ra') and L>30 else()):cells[min(n-1,int(f*n))]='d'
        if s.role=='front' and not any(ch in 'dg' for ch in cells):cells[n//2]='d'
        wk,ww,wh,wz=sp['win'];gk,gw,gh=sp['gate'];top=s.lo;dh=2.05
        for j,ch in enumerate(cells):
            x=.35+cw*(j+.5);v=ch
            if v=='g':
                h=min(gh,top-.3);w=gw
                if gk=='slide':ok=s.add(gk,w,h,x,.03,True) or s.add('gstl',w,h,x,.03,True)
                else:ok=h>1.9 and s.add(gk,w,h,x,.03,True)
                if not ok:v='d' if L<5 else 'w'
            if v=='S':
                if not s.add('shop',min(2.4,cw-.55) if cw>2.2 else 1.5,min(2.05,top-.85),x,.6):v='w'
            if v=='d' and not s.add(sp['door'],.98,dh,x,.16,True):v='w'
            if v=='s':s.add('small',.9,.65,x,min(1.5,top-1.1))
            if v=='v':s.add('louv',.5,.35,x,top-.75)
            for f in range(sp['st']):
                if f==0 and v!='w' or v in 's.v' and f==0:continue
                z=wz+f*sp['fh'];h=min(wh,top-.3-z)
                if h>=min(.62,wh):s.add(wk,ww if cw>ww+.3 else 1.0,h,x,z)
        if sp['clad'] in('sheet','sheetr') and s.role!='front' and wz<top-1.1:
            for j in range(n):s.add(wk,ww,min(wh,top-.3-wz),.35+cw*(j+.5),wz)
    def spans(s,z,m=.0,only=None):
        """free x intervals at height z"""
        X=[(0,s.L)]
        for kd,w,h,x,zz,dr in s.items:
            if zz-m<z<zz+h+m:X=[p for a,b in X for p in((a,min(b,x-w/2-m)),(max(a,x+w/2+m),b)) if p[1]-p[0]>.015]
        return X
    def build(s):
        B=s.B;sp=s.sp;L=s.L;g=s.g;q=s.q;top=lambda x:B.top(s.i,x,L);cl=sp['clad'];ti=B.tch[s.i];s.plan();vert=cl[:2]=='vb';tim=cl[:2] in('vb','hb');LT=geo.LITE;peak=B.gable and not B.hip and s.i in(1,3);base=(s.gv if vert else g)
        ends=(top(0),top(L));lo=min(ends);gm=sp['gab'] if peak and sp['gab'] else cl
        base.wall(0,L,-.6,lo,[(x,z,w,h,0) for k,w,h,x,z,d in s.items],cl,rev=.18)
        if peak:(s.gv if gm[:2]=='vb' else g).poly(gm,[(0,0,lo),(L,0,lo),(L/2,0,top(L/2))])
        elif max(ends)-lo>.004:base.poly(cl,[(0,0,lo),(L,0,lo)]+([(L,0,ends[1])] if ends[1]>lo+.002 else[])+([(0,0,ends[0])] if ends[0]>lo+.002 else[]))
        # cladding
        def battens(gg,m,z0f,sp_=.24,x0=0):
            x=sp_/2
            while x<L:
                zt=top(x)-.02;Z=[(z0f,zt)]
                for k,w,h,xx,z,d in s.items:
                    if abs(x-xx)<w/2+.12:Z=[p for a,b in Z for p in((a,min(b,z-.1)),(max(a,z+h+.1),b)) if p[1]-p[0]>.05]
                for a,b in Z:e=.021;y=-.018;gg.add(m,[(x-e,.0,a),(x-e,y,a),(x+e,y,a),(x+e,0,a),(x-e,0,b),(x-e,y,b),(x+e,y,b),(x+e,0,b)],[(0,1,5,4),(1,2,6,5),(2,3,7,6),(0,3,2,1)])
                x+=sp_
        def laps(gg,m,z0f,hh):
            z=z0f
            while z<top(L/2)-.05:
                z1=min(z+hh,top(L/2));xs=s.spans((z+z1)/2,.09)
                if z>=lo-hh and peak:f=max(0,(z1-lo)/(top(L/2)-lo));xs=[(max(a,L/2*f+.0),min(b,L-L/2*f)) for a,b in xs]
                elif z1>lo+.03:break
                for a,b in xs:
                    if b-a>.03:gg.add(m,[(a,-.026,z),(b,-.026,z),(b,-.007,z1),(a,-.007,z1),(a,0,z),(b,0,z)],[(0,1,2,3),(4,5,1,0)])
                z+=hh
        z0=sp['plinth'] or .1
        if tim and not(ti and not s.items):
            if vert:battens(s.gv,cl,z0)
            else:laps(g,cl,z0,.30 if LT else .155)
            ct=sp['trim'] or cl.replace('vb','hb');g.box(ct,-.03,.08,-.034,0,z0,ends[0]-.03);g.box(ct,L-.08,L+.03,-.034,0,z0,ends[1]-.03)
        elif gm[:2]=='vb':battens(s.gv,gm,lo+.06);g.box('pbrown',0,L,-.04,0,lo-.04,lo+.08)
        if cl in('sheet','sheetr') and not LT:
            nx=int(L/.0443)
            zs=sorted({z0,lo}|{v for k,w,h,x,z,d in s.items for v in(z,z+h) if z0<v<lo})
            for a,b in zip(zs,zs[1:]):
                for xa,xb in s.spans((a+b)/2):
                    i0,i1=math.ceil(xa/.0443),int(xb/.0443);X=[xa]+[i*.0443 for i in range(i0,i1+1)]+[xb];V=[(x,-.028-.02*math.sin(x/.0443*math.pi/2),z) for z in(a,b) for x in X];n=len(X);g.add(cl,V,[(i,i+1,n+i+1,n+i) for i in range(n-1)])
            if peak:
                X=[i*L/nx for i in range(nx+1)];V=[(x,-.028-.02*math.sin(x/.0443*math.pi/2),z) for f in(0,1) for x in X for z in((top(x)-.01) if f else lo,)];g.add(cl,V,[(i,i+1,nx+2+i,nx+1+i) for i in range(nx)])
        if cl in('panel','panelg'):
            m='pcream' if cl=='panel' else 'pgrey';n=max(1,round(L/1.25))
            for i in range(n+1):
                x=min(L-.03,max(.03,L*i/n));Z=[(z0,top(x)-.02)]
                for k,w,h,xx,z,d in s.items:
                    if abs(x-xx)<w/2+.05:Z=[p for a,b in Z for p in((a,min(b,z)),(max(a,z+h),b)) if p[1]-p[0]>.05]
                for a,b in Z:g.box(m,x-.03,x+.03,-.018,0,a,b)
            if sp['st']>1:g.box(m,0,L,-.024,0,sp['fh']+.05,sp['fh']+.17)
        # plinth, cornice, pilasters
        def band(m,y,a,b,mm=0,at=None):
            for x0,x1 in s.spans(at or(a+b)/2,mm):g.box(m,x0-(-y*.98 if x0<.01 and not ti else 0),x1+(-y*.98 if x1>L-.01 and not ti else 0),y,.0,a,b)
        if sp['plinth'] and not ti:band(sp['pm'],-.035,-.6,.025);band(sp['pm'],-.035,.025,sp['plinth'],at=max(.17,sp['plinth']*.8))
        brick=cl[:5] in('brick',)
        if sp['cor'] and not ti:
            ct='trim' if not brick else cl;zc=lo-(.36 if sp['roof']=='par' else .22);zc=max([zc]+[z+h+.06 for k,w,h,x,z,d in s.items if z+h>zc-.1])
            for y,a,b in((-.05,zc,zc+.08),(-.10,zc+.08,min(lo-.03,zc+.2))):
                if b>a+.02:band(ct,y,a,b)
            if sp['cor']>1 and sp['st']>1:
                zf=sp['fh']+.14
                if not any(z<zf+.1 and z+h>zf for k,w,h,x,z,d in s.items):band(ct,-.045,zf,zf+.12)
        if brick and not sp['cor'] and not ti and not LT:                       # brick dentils under the eaves
            for i in range(int(L/.27)):x=.13+i*.27;g.box(cl,x-.06,x+.06,-.05,0,lo-.28,lo-.14)
            g.box(cl,0,L,-.055,0,lo-.14,lo-.03)
        if sp['les'] and not ti and L>5:
            n=max(1,int((L-.7)/sp['mod']));cw=(L-.7)/n;m=cl
            for j in range(n+1):
                x=.35+cw*j;x=min(L-.27,max(.27,x))
                if all(abs(x-xx)>w/2+.3+(w if k=='slide' and x>xx else 0) for k,w,h,xx,z,d in s.items) and s.clear(x,1,.4,2):g.box(m,x-.2,x+.2,-.08,0,-.6,lo-.3);g.box(m,x-.25,x+.25,-.1,0,lo-.3,lo-.2)
        # openings
        tr=sp['trim'] or('pcream' if tim else None)
        for n,(k,w,h,x,z,d) in enumerate(s.items):
            col=s.vr if hasattr(s,'vr') else None
            if col is None:s.vr=col=random.Random(B.id+'paint').randrange(30)
            v=col%30 if k in('steel','cas','gdr','shop') else col
            if k in('cas','gdr'):v=col%6+6*q.randrange(3) if k=='cas' else q.randrange(6)
            elif k in('gtim','gstl') and B.sp['back']=='....v' or k in('gtim','gstl') and len(s.items)>5:v=q.randrange(5) if q.random()<.6 else col%5
            else:v=v%({'steel':3,'shop':4,'small':6,'led':5,'stl':5,'pan':5,'gtim':5,'gstl':5,'gbig':3,'roll':2,'slide':3,'louv':1}[k])
            if k=='steel':v=q.randrange(3)
            me=B.U.get(k,w,h,v);o=bpy.data.objects.new(f'{B.id} {s.k} window',me);B.c.C.objects.link(o);o.matrix_world=s.M@Matrix.Translation((x,-.07 if tim and k!='slide' else 0,z))
            a,b=x-w/2,x+w/2
            if tr:
                e=.09;zz=(z-(e if not d else 0),z+h+e);g.box(tr,a-e,a+.0,-.04,.0,*zz);g.box(tr,b,b+e,-.04,.0,*zz)
                if k!='slide':g.box(tr,a,b,-.04,.0,z+h,z+h+e)
                if not d:g.box(tr,a-e-.03,b+e+.03,-.075,.0,z-e,z-e+.045);g.box(tr,a,b,-.04,.0,z-e+.045,z)
            elif not d:
                m='brickd' if brick else 'conc';V=[(a-.06,-.09,z-.075),(b+.06,-.09,z-.075),(b+.06,.09,z-.075),(a-.06,.09,z-.075),(a-.06,-.09,z-.03),(b+.06,-.09,z-.03),(b+.06,.0,z+.004),(a-.06,.0,z+.004)]
                g.add(m,V,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(3,0,4,7)]);g.poly(m,[(a,0,z+.004),(b,0,z+.004),(b,.1,z+.008),(a,.1,z+.008)])
            if brick and k!='slide' and z+h+.26<top(x)-.28:g.box('brickd',a-.12,b+.12,-.012,.0,z+h,z+h+.24)
            elif not tr and sp['cor']>1 and not d:g.box('trim',a-.1,b+.1,-.06,0,z+h+.06,z+h+.16);g.box('trim',a-.09,a,-.025,0,z,z+h+.06);g.box('trim',b,b+.09,-.025,0,z,z+h+.06)
            if d:
                if w<1.3:
                    g.box('stone',a-.15,b+.15,-.62,.04,-.35,z-.005);z>.3 and g.box('stone',a-.15,b+.15,-.95,-.6,-.35,z*.5);s.lamp(x,z+h+.36 if z+h+.6<lo else z+h+.16)
                    if q.random()<.3 and x+w/2+.9<L and not any(abs(x+w/2+.55-i[3])<i[1]/2+.35 for i in s.items):g.box('pgrey',b+.32,b+.78,-.14,0,1.05,1.7);g.tube('iron',[(b+.55,-.05,1.7),(b+.55,-.05,min(lo-.35,3.2))],.016,5)
                else:
                    g.box('conc',a-.05,b+.05,-1.1,.1,-.4,.022)
                    if w>=2.9 or q.random()<.25:s.lamp(x,z+h+(.45 if k=='slide' else .36)) if z+h+.75<top(x) else None
                    if w>=2.9 and not tim and k!='slide':[g.tube('conc',[(xx,-.12,-.3),(xx,-.12,.55)],[.13,.08],6 if LT else 12) for xx in(a-.02,b+.02)]
        if peak and not ti and top(L/2)-lo>1.7 and L>5:                       # loft hatch or vent in the gable
            zz=lo+.42;w,h=(.9,min(1.15,(top(L/2)-lo)*.42)) if q.random()<.5 else(.7,.6);k='led' if w==.9 else 'louv'
            if s.clear(L/2,zz,w,h):
                yy=-.03 if gm[:2] in('vb','hb') else -.0;m='pbrown' if k=='led' else 'pgrey'
                g.box(m,L/2-w/2,L/2+w/2,yy-.045,0,zz,zz+h);[g.box('black',L/2-w/2+.08,L/2+w/2-.08,yy-.048,yy-.04,zz+.08+j*.1,zz+.12+j*.1) for j in range(int((h-.12)/.1))] if k=='louv' else [g.box('iron',L/2-w/2,L/2+w/2-.15,yy-.055,yy-.04,zz+t,zz+t+.04) for t in(.15,h-.2)]+[g.box('black',L/2-.004,L/2+.004,yy-.049,yy-.04,zz,zz+h)]
        for gg,vv in((g,0),(s.gv,1)):
            if not gg.m:continue
            M=s.M
            if vv:                                                      # own frame turned by 90 degrees so that board textures run upright
                R=Matrix(((0,0,1,0),(0,1,0,0),(-1,0,0,0),(0,0,0,1)));M=s.M@R;iv=R.inverted()
                for m in gg.m:gg.m[m][0]=[tuple(iv@Vector(p)) for p in gg.m[m][0]]
            gg.make(f'{B.id} wall {s.k}',M,B.c.M,{k:.005 for k in('conc','brickd','stone','trim')},B.c.C,('sheet','sheetr'))
    def lamp(s,x,z):
        g=s.g;n=6 if geo.LITE else 14;g.tube('iron',[(x,0,z),(x,-.16,z+.1),(x,-.3,z+.1),(x,-.36,z+.03)],.012,4 if geo.LITE else 8);g.tube('pgreen',[(x,-.36,z+.04),(x,-.36,z-.0),(x,-.36,z-.08)],[.04,.06,.17],n);g.ball('enamel',(x,-.36,z-.07),.045,.045,.06,6 if geo.LITE else 10,3 if geo.LITE else 6);g.box('iron',x-.04,x+.04,-.015,0,z-.05,z+.05)
# ---------------------------------------------------------------- nursery greenhouses
def greenhouse(B,sp):
    c=B.c;q=B.q;LT=geo.LITE;g=B.g=G();L0=[math.dist(*B.edge(k)) for k in range(4)];k0=0 if L0[0]+L0[2]>L0[1]+L0[3] else 1;a,e=B.edge(k0);B.M,_=fr(a,e,B.z);inv=B.M.inverted();r=[tuple((inv@Vector((*B.r[(k0+i)%4],B.z)))[:2]) for i in range(4)];N=(math.dist(r[0],r[1])+math.dist(r[3],r[2]))/2
    if B.id=='t88':W=[(4,1),(6,0),(6,0),(4,1),(0,0),(0,0)];rest=(N-20)/2;W[4]=W[5]=(rest,0)      # pale and glazed strips as in the aerial photo
    else:n=round(N/3.65);W=[(N/n,0)]*n
    tot=sum(w for w,_ in W);T=[0]
    for w,_ in W:T.append(T[-1]+w/tot)
    RZ=3.62
    def slope(p,m,s2,t2,sp_,rows,m2,pw):
        """glazing on the patch p-m (bottom) to s2-t2 (top)"""
        p,m,s2,t2=map(Vector,(p,m,s2,t2));l=(m-p).length;n=max(1,round(l/sp_));nn=(m-p).cross(s2-p).normalized();nn=nn if nn.z>-.01 else -nn;pv=False;u=(m-p).normalized()
        for i in range(n+1):
            a,b=p.lerp(m,i/n),s2.lerp(t2,i/n)
            if (a-b).length<.05:continue
            w=.016;h=.03;g.add('wpaint',[a-u*w,a+u*w,a+u*w+nn*h,a-u*w+nn*h,b-u*w,b+u*w,b+u*w+nn*h,b-u*w+nn*h],[(3,2,6,7),(0,3,7,4),(2,1,5,6),(1,0,4,5)] if not LT else[(3,2,6,7),(0,3,7,4),(2,1,5,6)])
            if i==n:break
            c_,d_=p.lerp(m,(i+1)/n),s2.lerp(t2,(i+1)/n)
            for j in range(rows):
                f0,f1=j/rows,(j+1)/rows;o=nn*(.012+.004*(j%2 if not LT else 0));pv=(pv if q.random()<.78 else q.random()<pw);mt='white' if pv else 'glass';V=[a.lerp(b,f0),c_.lerp(d_,f0),c_.lerp(d_,f1),a.lerp(b,f1)];t=[nn*q.uniform(-.003,.003) for _ in V];V=[v+o+x for v,x in zip(V,t)]
                if (V[2]-V[3]).length<.01:V=V[:3]
                elif (V[1]-V[0]).length<.01:V=V[1:]
                g.poly(m2 if m2 and q.random()<.93 else mt,V)
    nb=len(W);GZ=2.25 if B.id!='t88' else 2.05;base=.72;pat=0
    for i in range(nb):
        P=[(*lerp(r[0],r[1],T[i]),GZ),(*lerp(r[0],r[1],T[i+1]),GZ),(*lerp(r[3],r[2],T[i+1]),GZ),(*lerp(r[3],r[2],T[i]),GZ)];A,Z=(*lerp(P[0],P[1],.5)[:2],RZ-(.35 if W[i][0]<4.1 and B.id=='t88' else 0)),(*lerp(P[3],P[2],.5)[:2],RZ-(.35 if W[i][0]<4.1 and B.id=='t88' else 0));wh='white' if W[i][1] else None
        pat=.5*pat+.5*q.random()*.3;rows=2 if LT else 4
        slope(P[0],P[3],A,Z,.62,rows,wh,pat);slope(P[2],P[1],Z,A,.62,rows,wh,pat)
        g.tube('wpaint',[A,Z],.045,4 if LT else 8)
        if i:x=[Vector(P[0]),Vector(P[3])];u=(x[1]-x[0]).normalized();s_=Vector((u.y,-u.x,0))*.11;g.add('zinc',[x[0]-s_,x[0]+s_,x[1]+s_,x[1]-s_]+[v-Vector((0,0,.12)) for v in(x[0]-s_*.6,x[0]+s_*.6,x[1]+s_*.6,x[1]-s_*.6)],[(4,5,6,7),(0,1,5,4),(2,3,7,6),(1,2,6,5),(3,0,4,7)])
        # ridge vents, some propped open
        l=math.dist(A,Z)
        for j in range(int(l/4)):
            t0=(j*4+1.4)/l;t1=(j*4+2.7)/l;sd=0 if i%2 else 1;b0,b1=(P[0],P[3]) if sd else(P[1],P[2]);op=.28 if q.random()<.3 else .05;V=[];f=.27
            for t,ff in((t0,0),(t1,0),(t1,f),(t0,f)):p=Vector(A).lerp(Vector(Z),t);e_=Vector(b0).lerp(Vector(b1),t);v=p.lerp(e_,ff);V.append(v+Vector((0,0,.06 if not ff else .03+op)))
            g.poly('glass',V);[g.tube('wpaint',[V[x],V[(x+1)%4]],.02,4) for x in range(4)]
            if op>.1:g.tube('iron',[(V[2]+V[3])/2,(V[2]+V[3])/2-Vector((0,0,op+.03))],.01,4)
        # benches with plants
        for f0,f1 in(((.12,.42),(.58,.88)) if W[i][0]>3 else((.2,.8),)):
            C_=[(*lerp(P[0],P[1],f0)[:2],0),(*lerp(P[0],P[1],f1)[:2],0),(*lerp(P[3],P[2],f1)[:2],0),(*lerp(P[3],P[2],f0)[:2],0)];C_=[lerp(C_[0],C_[3],.06),lerp(C_[1],C_[2],.06),lerp(C_[1],C_[2],.94),lerp(C_[0],C_[3],.94)];hh=.72;up=[(p[0],p[1],hh) for p in C_]
            g.add('conc',C_+up,[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]);g.poly('soil',up)
            if q.random()<.8:
                m,n=(3,14) if LT else(9,90);V=[(*lerp(lerp(up[0],up[3],y/n),lerp(up[1],up[2],y/n),.04+.92*x/m)[:2],hh+.02+(q.uniform(.05,.33) if 0<x<m and 0<y<n else 0)) for y in range(n+1) for x in range(m+1)];g.add('leaf',V,[(y*(m+1)+x,y*(m+1)+x+1,(y+1)*(m+1)+x+1,(y+1)*(m+1)+x) for y in range(n) for x in range(m)])
        for t in(.25,.5,.75):
            if i:p=lerp(P[0],P[3],t);g.tube('iron',[(p[0],p[1],-.1),(p[0],p[1],GZ-.1)],.03,5)
    # outer walls: brick base, posts, upright glazing; gables of the bays on the long sides
    for k in range(4):
        a,b=r[k],r[(k+1)%4];M,L=fr((*a,),(*b,),0);long=k in(0,2);h=G();X=[L*t for t in(T if k==0 else[1-t for t in reversed(T)])] if long else[L*j/round(L/2.6) for j in range(round(L/2.6)+1)];D=[]
        if long:D=[(X[j]+X[j+1])/2 for j in range(len(X)-1) if j%4==1 and X[j+1]-X[j]>3]
        wd=1.05;dh=2.0;WW=(B.M@M)
        D=[x for x in D if (lambda p:B.free(p.x,p.y,1))(WW@Vector((x,-1.2,0)))]
        h.wall(0,L,-.6,base,[(x,.03,wd,base-.03-.0001,0) for x in D],'brickr',rev=.2);z=0;xs=[0]
        for x in D:h.box('conc',xs[-1],x-wd/2,-.03,.2,base-.001,base+.06);xs.append(x+wd/2)
        h.box('conc',xs[-1],L,-.03,.2,base-.001,base+.06);h.poly('brickr',[(0,.2,-.1),(L,.2,-.1),(L,.2,.05),(0,.2,.05)])
        def bar(x,z0,z1,w=.02,d=.05):h.box('wpaint',x-w,x+w,.04,.04+d,z0,z1)
        WT=[w for _,w in W] if k==0 else[w for _,w in reversed(W)]
        for j in range(len(X)-1):
            x0,x1=X[j],X[j+1];xm=(x0+x1)/2;rz=(RZ-(.35 if B.id=='t88' and WT[j] else 0)) if long else GZ;top=(lambda x:GZ+(rz-GZ)*(1-abs(x-xm)/((x1-x0)/2))) if long else(lambda x:GZ);bar(x0+(.06 if j==0 else 0),base+.05,GZ,.05,.09);dx=next((x for x in D if x0<x<x1),None);n=max(2,round((x1-x0)/.6));n+=n%2 if long else 0;S=[x0+(x1-x0)*i/n for i in range(n+1)]
            for i in range(n):
                p,e=S[i],S[i+1];zb=base+.05
                if dx is not None:
                    cut=[(p,e,zb)] if e<=dx-wd/2+1e-6 or p>=dx+wd/2-1e-6 else[(p,max(p,dx-wd/2),zb),(max(p,dx-wd/2),min(e,dx+wd/2),dh+.03),(min(e,dx+wd/2),e,zb)]
                else:cut=[(p,e,zb)]
                for p1,e1,z1 in cut:
                    if e1-p1<.01:continue
                    V=[(p1,.065,z1),(e1,.065,z1),(e1,.065,top(e1)),(p1,.065,top(p1))];V=[v for vi,v in enumerate(V) if vi<2 or v[2]>z1+.01];h.poly('white' if(long and WT[j] or q.random()<.1) else 'glass',V)
                if i and not(dx is not None and abs(p-dx)<wd/2):bar(p,zb,top(p)-.01)
                elif i:bar(p,dh+.03,top(p)-.01)
            h.box('wpaint',x0,x1,.03,.10,GZ-.04,GZ+.02) if dx is None or GZ>dh+.05 else None
            if long:[h.tube('wpaint',[(x0,.06,GZ),(xm,.06,rz)],.045,4),h.tube('wpaint',[(xm,.06,rz),(x1,.06,GZ)],.045,4)]
            if dx is not None:
                me=B.U.get('pan',wd,dh,0);o=bpy.data.objects.new(f'{B.id} {k} window',me);c.C.objects.link(o);o.matrix_world=WW@Matrix.Translation((dx,0,.03));h.box('conc',dx-.6,dx+.6,-.9,0,-.4,.025);[h.box('wpaint',xx-.04,xx+.04,.02,.16,.03,dh+.05) for xx in(dx-wd/2-.03,dx+wd/2+.03)]
        bar(L-.06,base+.05,GZ,.05,.09)
        h.make(f'{B.id} side {k}',WW,c.M,0,c.C)
    B.done()
def build(c):
    U=Units(c.M)
    for i in c.ids:
        B=Bld(c,c.B[i],U)
        if c.B[i]['roof_type']=='glass':greenhouse(B,None);continue
        B.setup(SPEC[i]);B.walls();B.roof();B.done()
