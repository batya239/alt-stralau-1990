"""Glassworks, carpet factory Protzen and the free-standing chimneys, 1 May 1990. Evidence per building: notes/glass.md
Wall frames as in 02_build.py: x to the right for a viewer outside, y into the house, z up."""
import bpy,math,random
from mathutils import Matrix,Vector
import geo,mats,house
from geo import G
from house import prism,band
IDS=['t29','s40','s127','t2','t0','t1','t3','t4','t5','t6','t11','t13','t161','t31','t32','t200']
WEB={}
def materials():
    """opaque names start with a capital: the browser switches shadows off for every name that contains 'glass'"""
    d={}
    def tx(k,n,img,t,size=1,rough=.85,metal=0,**a):
        d[k]=mats.simple('Glass '+n,img,t,size,rough,metal=metal,**a);WEB['Glass '+n]=dict(k='tex',tex=img,tint=[v*1.12 for v in t],size=size,rough=rough,metal=metal)
    def pl(k,n,t,decay=.4,light=1.):
        d[k]=mats.plaster('Glass '+n,t,decay,light=light);WEB['Glass '+n]=dict(k='plaster',tint=list(t),decay=decay,tex='grey_plaster_02',size=2.9)
    def pt(k,n,col,under=(.16,.07,.035),wear=.5,rough=.5):
        d[k]=mats.paint('Glass '+n,col,under,wear,rough);WEB['Glass '+n]=dict(k='flat',col=[v*.85 for v in col],rough=rough+.1,metal=0,op=1)
    def fl(k,n,col,rough=.8,metal=0):
        d[k]=mats.flat('Glass '+n,col,rough,metal);WEB['Glass '+n]=dict(k='flat',col=[v*.8 for v in col],rough=rough,metal=metal,op=1)
    tx('gred','red-brown brick','red_bricks_04',(.60,.52,.50),bd=.01,dirt=.55);tx('gdark','sooty brick','red_bricks_04',(.46,.38,.37),bd=.01,dirt=.7);tx('gwork','workshop brick','red_bricks_04',(.90,.66,.56),bd=.01,dirt=.5)
    tx('gyel','yellow brick','yellow_brick',(.92,.66,.33),bd=.008,dirt=.45);tx('gyeld','weathered yellow brick','yellow_brick',(.60,.47,.29),bd=.008,dirt=.7);tx('gband','pale band brick','yellow_brick',(.52,.40,.24),bd=.006);tx('gtrim','red trim brick','red_bricks_04',(.85,.42,.34),bd=.006,dirt=.4);tx('gblack','dark glazed brick','red_bricks_04',(.24,.21,.22),bd=.008,rough=.6);tx('gchim','works chimney brick','red_bricks_04',(1.05,.88,.78),bd=.01,dirt=.6)
    tx('gconc','exposed concrete','concrete_wall_007',(.62,.60,.56),dirt=.6);tx('gpale','pale smooth concrete','concrete_wall_007',(.98,.94,.84),1.6,dirt=.35);tx('gsheet','bright roof sheet','corrugated_iron_02',(1.9,1.9,1.85),rough=.55,dirt=.3);tx('gcorr','cream corrugated sheet','corrugated_iron_02',(1.45,1.36,1.0),rough=.7,dirt=.5);tx('gtar','tarred gravel roof','tarred_gravel',(.95,.9,.85),1.2,.95)
    tx('gmoss','mossy tiles','clay_roof_tiles_03',(.34,.80,1.25),moss=.7,rand=.5,bd=.003);tx('gtile','red tiles','clay_roof_tiles_03',(.60,.42,.34),rand=.6,moss=.25,bd=.003);tx('gsett','granite setts','cobblestone_square',(.6,.58,.55))
    pl('grend','grey render',(.86,.78,.66),.1);pl('glight','light render',(1.12,1.05,.92),.15);pl('gvil','villa roughcast',(.62,.55,.46),.05);pl('gwash','whitewash',(1.0,.96,.88),1.)
    pt('gsteel','steel sash paint',(.045,.052,.048));pt('gox','red oxide steel',(.065,.012,.007),(.05,.022,.012),.6);pt('gplate','grey steel plate',(.16,.165,.16),wear=.7);pt('ggreen','green gate paint',(.03,.065,.045),wear=.6);pt('gbrown','brown gate paint',(.034,.015,.008),(.10,.07,.045),.7);pt('ggrey','grey gate paint',(.07,.08,.085),wear=.6);pt('gcream','cream sash paint',(.50,.48,.40),(.2,.15,.1),.6)
    fl('gterra','terracotta',(.20,.065,.04));fl('gfill','pane filler',(.10,.09,.07));fl('gsign','sign enamel',(.70,.69,.63),.4)
    def dirty(n,milk,col):
        m=mats.N(n);i=m.island();gl=m.n('ShaderNodeBsdfGlossy');gl.inputs['Roughness'].default_value=.06;m.l(m.bump(m.noise(1.6,2),.012,.4),gl.inputs['Normal']);t=m.n('ShaderNodeBsdfTransparent');t.inputs[0].default_value=(.62,.70,.64,1);b=m.n('ShaderNodeBsdfDiffuse');m.l(m.mix(m.ramp(i,0,1),col,tuple(v*.55 for v in col)),b.inputs[0]);a=m.n('ShaderNodeMixShader');m.set(a.inputs[0],m.math('ADD',m.ramp(m.noise(2.4,6),.35,.8,milk-.18,milk+.2),m.ramp(i,.3,1,0,.12),True));m.l(t.outputs[0],a.inputs[1]);m.l(b.outputs[0],a.inputs[2])
        f=m.n('ShaderNodeFresnel');f.inputs[0].default_value=1.6;x=m.n('ShaderNodeMixShader');m.l(f.outputs[0],x.inputs[0]);m.l(a.outputs[0],x.inputs[1]);m.l(gl.outputs[0],x.inputs[2]);m.l(x.outputs[0],m.out.inputs[0]);return m.m
    d['gpane']=dirty('glass dirty factory panes',.30,(.20,.21,.18));WEB['glass dirty factory panes']=dict(k='flat',col=[.075,.085,.08],rough=.12,metal=0,op=.72)
    d['gchan']=dirty('glass grey channel panes',.72,(.23,.245,.235));WEB['glass grey channel panes']=dict(k='flat',col=[.15,.165,.16],rough=.25,metal=0,op=.94)
    return d
# ---------------------------------------------------------------- frames and small geometry
def fr(a,b,z):
    l=math.dist(a,b);u=((b[0]-a[0])/l,(b[1]-a[1])/l);return Matrix(((u[0],-u[1],0,a[0]),(u[1],u[0],0,a[1]),(0,0,1,z),(0,0,0,1))),l
def edge(b,i,z=None):
    """frame of ring edge i seen from outside; the rings of this group all run clockwise"""
    r=b['ring'];return fr(r[(i+1)%len(r)],r[i],b['g']-34 if z is None else z)
def loc(M,b):I=M.inverted();return [tuple((I@Vector((*p,0)))[:2]) for p in b['ring']]
def off(r,d):
    n=len(r);A=sum(r[k][0]*r[(k+1)%n][1]-r[(k+1)%n][0]*r[k][1] for k in range(n));s=1 if A>0 else -1;O=[]
    for k in range(n):
        a,p,e=r[k-1],r[k],r[(k+1)%n];u=((p[0]-a[0])/math.dist(a,p),(p[1]-a[1])/math.dist(a,p));v=((e[0]-p[0])/math.dist(e,p),(e[1]-p[1])/math.dist(e,p));X=(p[0]-u[1]*s*d,p[1]+u[0]*s*d);Y=(p[0]-v[1]*s*d,p[1]+v[0]*s*d);den=u[0]*v[1]-u[1]*v[0]
        if abs(den)<.05:O.append(X);continue
        t=((Y[0]-X[0])*v[1]-(Y[1]-X[1])*v[0])/den;O.append((X[0]+u[0]*t,X[1]+u[1]*t))
    return O
def ground(c,x,y):
    G_=c.D['ground'];n=G_['n'];u=(x-G_['e0'])/G_['step'];v=(G_['n1']-y)/G_['step'];i,j=int(u),int(v);u-=i;v-=j;Z=G_['z'];return (Z[j*n+i]*(1-u)+Z[j*n+i+1]*u)*(1-v)+(Z[(j+1)*n+i]*(1-u)+Z[(j+1)*n+i+1]*u)*v-34
def inside(x,y,P):
    c=False
    for k in range(len(P)):
        a,e=P[k],P[k-1]
        if (a[1]>y)!=(e[1]>y) and x<(e[0]-a[0])*(y-a[1])/(e[1]-a[1])+a[0]:c=not c
    return c
def ringband(g,m,o,i,z0,z1):
    """closed mitred band between two outlines"""
    n=len(o);V=[(*p,z) for z in(z0,z1) for R in(o,i) for p in R];F=[]
    for k in range(n):
        j=(k+1)%n;F+=[(k,j,2*n+j,2*n+k),(n+j,n+k,3*n+k,3*n+j),(2*n+k,2*n+j,3*n+j,3*n+k),(k,n+k,n+j,j)]
    g.add(m,V,F)
def slab(g,m,q,t,under=None):
    """roof plane with thickness t; q runs round the top face"""
    n=len(q);lo=[(x,y,z-t) for x,y,z in q]
    for i in range(1,n-1):g.poly(m,[q[0],q[i],q[i+1]]);g.poly(under or m,[lo[0],lo[i+1],lo[i]])   # same diagonal above and below: some quads are not flat
    for k in range(n):j=(k+1)%n;g.poly(under or m,[q[k],lo[k],lo[j],q[j]])
def bar(g,m,p,q,r=.03):g.tube(m,[p,q],r*1.2,4)
def lathe(g,m,cx,cy,prof,n,a0=0):
    V=[(cx+r*math.cos(a0+j/n*2*math.pi),cy+r*math.sin(a0+j/n*2*math.pi),z) for r,z in prof for j in range(n)];k=len(prof);g.add(m,V,[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(k-1) for j in range(n)])
def tiled(g,m,a,b,c,d,q):g.poly(m,[a,b,c,d] if math.dist(c,d)>.01 else [a,b,c]) if geo.LITE else g.tiles(m,a,b,c,d,q)
def ridge(g,m,p,q):
    P,Q=Vector(p),Vector(q);n=max(1,int((Q-P).length/.36))
    if geo.LITE:g.tube(m,[P,Q],.085,5);return
    for i in range(n):g.tube(m,[P.lerp(Q,i/n),P.lerp(Q,min(1,(i+1.1)/n))],[.095,.08],9)
def gable(g,m,P,ze,zr,ov=.35,t=.12,under='plank'):
    """P: front eave left, front eave right, back right, back left; returns the two ridge ends"""
    A,B,C,D=[Vector(p) for p in P];u=(B-A).normalized();R0,R1=(A+D)/2-u*ov,(B+C)/2+u*ov;k=(zr-ze)/((D-A).length/2)
    for a,b,r0,r1 in((A,B,R0,R1),(C,D,R1,R0)):
        o=((a-r0)-u*(a-r0).dot(u)).normalized();s=1 if (b-a).dot(u)>0 else -1;p,q=a+o*ov-u*ov*s,b+o*ov+u*ov*s;z=ze-ov*k+t
        slab(g,m,[(*p,z),(*q,z),(*r1,zr+t),(*r0,zr+t)],t,under)
    return R0,R1
def lantern(g,cx,cy,w,l,z,h=.8,rot=0,base='gconc'):
    """saddle rooflight, length l along local x"""
    C,S=math.cos(rot),math.sin(rot);T=lambda x,y,zz:(cx+x*C-y*S,cy+x*S+y*C,zz);a,b=l/2,w/2;e=z+h*.45
    for p,q in(((-a,-b),(a,-b)),((a,-b),(a,b)),((a,b),(-a,b)),((-a,b),(-a,-b))):g.poly(base,[T(*p,z-.1),T(*q,z-.1),T(*q,e),T(*p,e)])
    for s in(-1,1):
        g.poly('gchan',[T(-a*s,-b*s,e),T(a*s,-b*s,e),T(a*s,0,z+h),T(-a*s,0,z+h)]);n=max(2,int(l/(1.6 if geo.LITE else .7)))
        for i in range(n+1):x=-a+l*i/n;bar(g,'gsteel',T(x,b*s,e+.01),T(x,0,z+h+.01),.02)
    for s in(-1,1):g.poly('gsteel',[T(a*s,-b*s,e),T(a*s,b*s,e),T(a*s,0,z+h)])
    bar(g,'gsteel',T(-a,0,z+h+.02),T(a,0,z+h+.02),.035)
def vent(g,x,y,z,r=.22,h=.9):
    n=8 if geo.LITE else 16;lathe(g,'zinc',x,y,[(r,z-.1),(r,z+h),(r*1.7,z+h+.02),(r*1.7,z+h+.14),(.02,z+h+.34)],n)
def stack(g,x,y,z,h,w=.7,d=.5,m='gred',pots=2,rot=0):
    g.box(m,x-w/2,x+w/2,y-d/2,y+d/2,z-.5,z+h,rot);g.box(m,x-w/2-.05,x+w/2+.05,y-d/2-.05,y+d/2+.05,z+h,z+h+.14,rot);g.box('gconc',x-w/2-.02,x+w/2+.02,y-d/2-.02,y+d/2+.02,z+h+.14,z+h+.19,rot)
    for i in range(pots):t=(i-(pots-1)/2)*w/max(1,pots)*1.05;X,Y=x+t*math.cos(rot),y+t*math.sin(rot);g.tube('pot',[(X,Y,z+h+.15),(X,Y,z+h+.42)],[.095,.08],8)
def flatroof(g,r,z,m='bitumen',cop='zinc',up=.28,wall='gred',th=.3):
    """roof surface below a coped parapet; z = top of the coping"""
    i=off(r,th);g.poly(m,[(*p,z-up) for p in(i if sum(i[k][0]*i[(k+1)%len(i)][1]-i[(k+1)%len(i)][0]*i[k][1] for k in range(len(i)))>0 else i[::-1])]);n=len(i)
    for k in range(n):j=(k+1)%n;g.poly(wall,[(*i[k],z-up),(*i[j],z-up),(*i[j],z-.07),(*i[k],z-.07)])
    ringband(g,cop,off(r,-.07),off(r,th+.04),z-.07,z)
# ---------------------------------------------------------------- windows and doors of the works
class Units:
    """factory windows, gates and shutters; origin at the bottom centre of the opening, one mesh per kind"""
    def __init__(s,M):s.M=M;s.c={}
    def finish(s,g,name,bev=.002):
        me=bpy.data.meshes.new(name);V=[];F=[];I=[]
        for i,m in enumerate(g.m):n=len(V);V+=g.m[m][0];F+=[tuple(x+n for x in f) for f in g.m[m][1]];I+=[i]*len(g.m[m][1]);me.materials.append(s.M[m])
        me.from_pydata(V,[],F);me.polygons.foreach_set('material_index',I)
        if geo.LITE:return me
        o=bpy.data.objects.new('tmp',me);bpy.context.scene.collection.objects.link(o);b=o.modifiers.new('b','BEVEL');b.width=bev;b.segments=1;b.limit_method='ANGLE';b.angle_limit=math.radians(60);b.use_clamp_overlap=True;m2=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()));bpy.data.objects.remove(o);m2.name=name;return m2
    def dark(s,g,w,h,d=.95):
        a=w/2;y=.21;g.poly('room',[(-a,d,0),(a,d,0),(a,d,h),(-a,d,h)])
        for x in(-a,a):g.poly('roomw',[(x,y,0),(x,d,0),(x,d,h),(x,y,h)])
        for z in(0,h):g.poly('roomw',[(-a,y,z),(a,y,z),(a,d,z),(-a,d,z)])
    def steel(s,w,h,nx,nz,var=0,paint='gsteel',pane='gpane',hop=True,mull=0):
        k=('steel',round(w,2),round(h,2),nx,nz,var,paint,pane,mull)
        if k in s.c:return s.c[k]
        g=G();q=random.Random(str(k));y=.10;f=.045;a=w/2
        for x0,x1,z0,z1 in((-a,-a+f,0,h),(a-f,a,0,h),(-a+f,a-f,0,f),(-a+f,a-f,h-f,h)):g.box(paint,x0,x1,y,y+.05,z0,z1)
        pw,ph=(w-2*f)/nx,(h-2*f)/nz;hx=hz=-9
        if hop and nx>2 and nz>2:hx=(nx-2)//2;hz=nz-2                 # one tilted vent of 2 x 1 panes
        for i in range(1,nx):x=-a+f+i*pw;t=.03 if mull and i%mull==0 else .011;g.box(paint,x-t,x+t,y+(.0 if t>.02 else .012),y+.045,f,h-f)
        for j in range(1,nz):z=f+j*ph;g.box(paint,-a+f,a-f,y+.013,y+.043,z-.011,z+.011)
        for i in range(nx):
            for j in range(nz):
                x0,x1,z0,z1=-a+f+i*pw+.01,-a+f+(i+1)*pw-.01,f+j*ph+.01,f+(j+1)*ph-.01
                if j==hz and i in(hx,hx+1):continue
                e,d=q.uniform(-.003,.003),q.uniform(-.003,.003);r=q.random();m=pane if r>.04 or pane=='gchan' else 'gfill'
                g.poly(m,[(x0,y+.03+e,z0),(x1,y+.03+d,z0),(x1,y+.03-e,z1),(x0,y+.03-d,z1)])
        if hz>0:
            x0,x1,z0,z1=-a+f+hx*pw,-a+f+(hx+2)*pw,f+hz*ph,f+(hz+1)*ph;t=q.choice([.0,.0,.12,.3]);T=lambda x,u,v:(x,y+.02-math.sin(t)*u+math.cos(t)*v,z0+math.cos(t)*u+math.sin(t)*v)      # hinged at the bottom of the vent
            def bx(xa,xb,ua,ub):g.add(paint,[T(x,u,v) for v in(-.012,.03) for x,u in((xa,ua),(xb,ua),(xb,ub),(xa,ub))],[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)])
            H=z1-z0;bx(x0+.005,x0+.03,0,H);bx(x1-.03,x1-.005,0,H);bx(x0+.03,x1-.03,0,.025);bx(x0+.03,x1-.03,H-.025,H);xm=(x0+x1)/2;bx(xm-.01,xm+.01,.025,H-.025)
            for u0,u1 in((x0+.03,xm-.01),(xm+.01,x1-.03)):g.poly(pane,[T(u0,.02,.01),T(u1,.02,.01),T(u1,H-.02,.01),T(u0,H-.02,.01)])
        s.dark(g,w,h);s.c[k]=me=s.finish(g,f'works window {k[1]}x{k[2]} {nx}x{nz} {var}');return me
    def gate(s,w,h,col='ggreen',glaze=0,leaves=2,var=0,plank=True):
        """double doors, optional glazed strip on top"""
        k=('gate',round(w,2),round(h,2),col,glaze,leaves,var)
        if k in s.c:return s.c[k]
        g=G();q=random.Random(str(k));y=.12;a=w/2;f=.09;zt=h-glaze
        for x0,x1,z0,z1 in((-a,-a+f,0,h),(a-f,a,0,h),(-a+f,a-f,h-f,h)):g.box('gsteel',x0,x1,y-.02,y+.08,z0,z1)
        if glaze:
            g.box('gsteel',-a+f,a-f,y-.02,y+.08,zt-.05,zt+.05);n=max(2,int(w/.5));p=(w-2*f)/n
            for i in range(n):
                g.poly('gpane',[(-a+f+i*p,y+.04,zt+.05),(-a+f+(i+1)*p,y+.045,zt+.05),(-a+f+(i+1)*p,y+.04,h-f),(-a+f+i*p,y+.035,h-f)])
                if i:g.box('gsteel',-a+f+i*p-.015,-a+f+i*p+.015,y+.01,y+.06,zt+.05,h-f)
        zt=zt-.05 if glaze else h-f;lw=(w-2*f)/leaves
        for i in range(leaves):
            x0,x1=-a+f+i*lw+.008,-a+f+(i+1)*lw-.008;n=max(2,int(lw/(.45 if geo.LITE else .16))) if plank else 1
            for j in range(n):u0,u1=x0+(x1-x0)*j/n,x0+(x1-x0)*(j+1)/n;g.box(col,u0+.002,u1-.002,y+.03+q.uniform(0,.004),y+.06,.03,zt)
            for z in(.25,zt*.52,zt-.35):g.box(col,x0,x1,y+.005,y+.03,z,z+.13)
            d=1 if i%2 else -1;xa,xb=(x0,x1) if d>0 else(x1,x0);prism(g,col,[(xa,.38),(xa+.13*d,.38),(xb,zt*.52),(xb-.13*d,zt*.52)][::d],y+.008,y+.03)
            for z in(.31,zt-.29):g.box('iron',(x0 if i%2==0 else x1-.45),(x0+.45 if i%2==0 else x1),y-.006,y+.006,z-.03,z+.03)
        if leaves>1:g.box('iron',-.09,-.05,y-.03,y+.01,1.0,1.35)
        s.dark(g,w,h,.6);s.c[k]=me=s.finish(g,f'works gate {k[1]}x{k[2]} {col} {var}');return me
    def louvre(s,w,h,col='ggrey'):
        k=('louvre',round(w,2),round(h,2),col)
        if k in s.c:return s.c[k]
        g=G();a=w/2
        for x0,x1,z0,z1 in((-a,-a+.05,0,h),(a-.05,a,0,h),(-a+.05,a-.05,0,.05),(-a+.05,a-.05,h-.05,h)):g.box(col,x0,x1,.06,.2,z0,z1)
        n=int(h/(.26 if geo.LITE else .13))
        for i in range(n):z=.05+(h-.1)*i/n;p=(h-.1)/n;g.add(col,[(-a+.05,.07,z),(a-.05,.07,z),(a-.05,.18,z+p*.9),(-a+.05,.18,z+p*.9),(-a+.05,.07,z+.012),(a-.05,.07,z+.012),(a-.05,.18,z+p*.9+.012),(-a+.05,.18,z+p*.9+.012)],[(0,3,2,1),(4,5,6,7),(0,1,5,4),(2,3,7,6)])
        g.poly('room',[(-a,.2,0),(a,.2,0),(a,.2,h),(-a,.2,h)]);s.c[k]=me=s.finish(g,f'works louvre {k[1]}x{k[2]}');return me
    def shutter(s,w,h,col='gplate'):
        k=('shutter',round(w,2),round(h,2),col)
        if k in s.c:return s.c[k]
        g=G();a=w/2;n=int(h/(.3 if geo.LITE else .1));p=h/n
        for i in range(n):g.add(col,[(x,y,p*(i+f)) for f,y in((0,.16),(.35,.135),(.65,.135),(1,.16)) for x in(-a+.06,a-.06)],[(0,1,3,2),(2,3,5,4),(4,5,7,6)])
        for x in(-a,a-.06):g.box('gsteel',x,x+.06,.09,.2,0,h)
        g.box(col,-a+.06,a-.06,.11,.17,0,.09);s.c[k]=me=s.finish(g,f'works shutter {k[1]}x{k[2]}');return me
class Wall(house.House):
    """one wall in its own frame with openings; mat may depend on the height, bands are cut at s.cuts"""
    def __init__(s,c,name,a,b,z,mat,h):
        M,s.L=fr(a,b,z);super().__init__(name,M,c.M,c.W,name,c.C);s.ctx=c;s.m=mat;s.h=h;s.holes=[];s.cuts=[];s.id=name.split()[0];s.col=[];s.a=a;s.b=b;s.z=z
    def unit(s,me,x,z,y=0):o=bpy.data.objects.new(f'{s.n} window',me);s.c.objects.link(o);o.matrix_world=s.M@Matrix.Translation((x,y,z));return o
    def put(s,w,h,x,y,z,kind='std',T=None):
        """few curtain variants in the light version: every kind costs draw calls in the browser"""
        me=s.W.get(w,h,kind,s.q.choice((1,3)) if geo.LITE else s.q.randrange(12));o=s.unit(me,x,z,y);return o
    def op(s,x,z,w,h,rise=0,me=None,std=None,sill=None,arch=None,at=.24):
        """opening with a window; sill / arch = material keys"""
        s.holes.append((x,z,w,h,rise))
        if std:s.put(w,h,x,0,z,std)
        elif me:s.unit(me,x,z)
        if sill:s.sill(x,z,w,0,sill)
        if arch:s.arch(x,z+h,w,rise,at,arch)
        return s
    def steel(s,x,z,w,h,nx,nz,rise=0,sill='gconc',arch=None,**k):return s.op(x,z,w,h,rise,s.ctx.U.steel(w,h,nx,nz,0 if geo.LITE else s.q.randrange(7),**k),None,sill,arch)
    def arch(s,x,zt,w,r,t,m,pr=.022):
        """header bricks over an opening"""
        g=s.g;w=w/2
        if r<.02:
            n=1 if geo.LITE else int((2*w+.3)/.077);p=(2*w+.3)/n
            for i in range(n):g.box(m,x-w-.15+i*p+.004,x-w-.15+(i+1)*p-.004,-pr,.03,zt+.004,zt+t)
            return
        R=(w*w+r*r)/(2*r);cz=zt-R;A=math.asin(min(1,w/R)) if r<=w else math.pi-math.asin(w/R)
        if geo.LITE:band(g,m,x,cz,R+.004,R+t,math.pi/2-A,math.pi/2+A,-pr,.03,8 if r>.5 else 5);return
        n=max(5,int(2*A*R/.082))
        for i in range(n):a0=math.pi/2-A+2*A*i/n;e=.004/R;band(g,m,x,cz,R+.004,R+t,a0+e,a0+2*A/n-e,-pr,.03,1)
    def strip(s,m,x0,x1,z0,z1,pr=.1,y1=.03):
        """pilaster; follows the bands of the wall when m is a function"""
        if not callable(m):s.g.box(m,x0,x1,-pr,y1,z0,z1);return
        Z=[z0]+[v for v in sorted(s.cuts) if z0<v<z1]+[z1];g=s.g
        for a,b in zip(Z,Z[1:]):
            k=m((a+b)/2);g.poly(k,[(x0,-pr,a),(x1,-pr,a),(x1,-pr,b),(x0,-pr,b)]);g.poly(k,[(x0,y1,a),(x0,-pr,a),(x0,-pr,b),(x0,y1,b)]);g.poly(k,[(x1,-pr,a),(x1,y1,a),(x1,y1,b),(x1,-pr,b)])
        g.poly(m(z1-.01),[(x0,-pr,z1),(x1,-pr,z1),(x1,y1,z1),(x0,y1,z1)]);g.poly(m(z0+.01),[(x0,y1,z0),(x1,y1,z0),(x1,-pr,z0),(x0,-pr,z0)])
    def course(s,m,z,h=.12,pr=.05,x0=0,x1=None):s.g.sweep(m,[(-.03,z),(pr*.6,z),(pr,z+h*.35),(pr,z+h*.8),(.0,z+h),(-.03,z+h)],[(x0,0),(s.L if x1 is None else x1,0)])
    def dentils(s,m,z,h=.12,w=.11,p=.24,pr=.06,x0=0,x1=None):
        x1=s.L if x1 is None else x1;n=max(1,int((x1-x0)/(p*(2 if geo.LITE else 1))));p=(x1-x0)/n
        for i in range(n):x=x0+(i+.5)*p;s.g.box(m,x-w/2,x+w/2,-pr,.02,z,z+h)
    def pipe(s,x,zt,zb=.1,y=-.13,gut=None):
        P=[(x,gut,zt),(x,gut,zt-.12),(x,y,zt-.55),(x,y,zb)] if gut else [(x,y,zt),(x,y,zb)];n=6 if geo.LITE else 12;s.g.tube('zinc',P,.055,n);s.g.tube('iron',[(x,y,zb+1.5),(x,y,zb-.05)],.064,n)
        for i in range(1,int((zt-zb)/2.2)):z=zb+i*2.2;s.g.box('iron',x-.07,x+.07,y-.0,.02,z,z+.035)
    def gutter(s,z,y=-.42,x0=0,x1=None):
        x1=s.L if x1 is None else x1;n=5 if geo.LITE else 9;s.g.add('zinc',[(x,y-.08*math.cos(t),z-.08*math.sin(t)) for x in(x0,x1) for t in[j/(n-1)*math.pi for j in range(n)]],[(j,j+1,n+1+j,n+j) for j in range(n-1)]);s.g.tube('zinc',[(x0,y-.082,z),(x1,y-.082,z)],.012,5)
    def lamp(s,x,z):
        g=s.g;g.tube('iron',[(x,0,z),(x,-.35,z+.28),(x,-.75,z+.3)],.022,6);lathe(g,'gsign',x,-.95,[(.05,z+.38),(.12,z+.36),(.2,z+.24)],8 if geo.LITE else 14);g.box('iron',x-.06,x+.06,-.02,.0,z-.12,z+.1);g.tube('iron',[(x,-.72,z+.3),(x,-.95,z+.36)],.03,6)
    def cable(s,z,x0=.2,x1=None,y=-.03):
        x1=(s.L if x1 is None else x1)-.2;n=max(2,int((x1-x0)/(2 if geo.LITE else .6)))
        for d in(0,.045):s.g.tube('black',[(x0+(x1-x0)*i/n,y,z+d-.015*(i%2)) for i in range(n+1)],.011,4)
    def free(s,x,z0,z1=None):
        """False where a neighbour stands in front"""
        p=s.M@Vector((x,0,0));n=s.M.to_3x3()@Vector((0,-1,0))
        for o in s.ctx.D['buildings']:
            if o['id']==s.id or o['eaves_h']+o['g']-34<z0+s.z+.3:continue
            if any(inside(p.x+n.x*d,p.y+n.y*d,o['ring']) for d in(.3,1.1,2.2)):return False
        return True
    def plinth(s,m='gconc',h=.5,pr=.05,gaps=()):
        e=0
        for a,b in sorted(gaps)+[(s.L,s.L)]:
            if a-e>.05:s.g.sweep(m,[(-.05,-.6),(pr,-.6),(pr,h-.05),(.0,h),(-.05,h)],[(e,0),(a,0)])
            e=max(e,b)
    def tri(s,m,pts):s.g.poly(m,[(x,0,z) for x,z in pts])
    def done(s,rev=.2,revmat=None,z0=-.6):
        s.g.zcut=[v for v in s.cuts if z0<v<s.h];s.g.wall(0,s.L,z0,s.h,s.holes,s.m,rev=rev,revmat=revmat);del s.g.zcut
        return s.g.make(s.n,s.M,s.mats,{k:.006 for k in('gconc','trim','gplate','gox','gterra')},s.c)
def roofmake(c,g,name,M):return g.make(name,M,c.M,{'gconc':.008},c.C,smooth=())
def walls(c,b,h,mat,ids=None):
    r=b['ring'];n=len(r);return [Wall(c,f"{b['id']} wall {i}",r[(i+1)%n],r[i],b['g']-34,mat,h) for i in(ids if ids is not None else range(n))]
# ---------------------------------------------------------------- plain halls
def hallwall(w,o,gates=()):
    """bays with pilasters and steel windows. o: bay, rows [(z,w,h,nx,nz)], sill, arch, pil, col"""
    n=max(1,round(w.L/o['bay']));p=w.L/n;gaps=[];q=w.q
    for i in range(n):
        x=(i+.5)*p;gt=next((t for t in gates if t[0]==i),None)
        for j,(z,ww,hh,nx,nz) in enumerate(o['rows']):
            ww=min(ww,math.floor((p-1.1)*5)/5)
            if gt and z<gt[2]+.3 or not w.free(x,z+hh*.3):continue
            if ww<.8:continue
            w.steel(x,z,ww,hh,max(2,round(nx*ww/o['rows'][j][1])),nz,o.get('rise',0),o.get('sill','gconc'),o.get('arch'),paint=o.get('paint','gsteel'),mull=o.get('mull',0))
        if gt:
            gw=min(gt[1],math.floor((p-.7)*5)/5);w.op(x,.0,gw,gt[2],0,w.ctx.U.gate(gw,gt[2],gt[3],.7 if gt[2]>3.4 else 0,2 if gw>1.5 else 1));w.g.box('gconc',x-gw/2-.25,x+gw/2+.25,-.03,.03,gt[2],gt[2]+.3);w.g.box('gconc',x-gw/2-.02,x+gw/2+.02,-.12,.2,-.6,.0);gaps.append((x-gw/2-.02,x+gw/2+.02));w.lamp(x+gw/2+.5,gt[2]+.2)
            for d in(-1,1):w.g.box('gsteel',x+d*(gw/2+.09)-.05,x+d*(gw/2+.09)+.05,-.05,.02,0,1.3)
    if o.get('pil'):
        for i in range(n+1):
            x=min(max(i*p,.22),w.L-.22)
            w.strip(o['pil'],x-.22,x+.22,-.6,w.h-.45,.09)
        w.course(o['pil'],w.h-.45,.2,.11)
    w.plinth(o.get('plinth','gconc'),.45,.05 if not o.get('pil') else .1,gaps)
    if w.L>12:
        w.cable(min(w.h-.9,o['rows'][-1][0]+o['rows'][-1][2]+.45) if o['rows'] else 3)
HALL=dict(
 t0=dict(mat='gdark',bay=5.2,rows=[(1.5,2.6,1.6,6,3),(4.4,3.6,2.9,8,5)],pil='gdark',arch='gred',gates={0:[(1,4.2,4.6,'ggrey'),(3,1.3,2.2,'ggreen')],1:[(2,3.8,4.2,'ggreen'),(9,3.8,4.2,'gbrown')],2:[(2,4.2,4.6,'ggrey')],3:[(5,1.3,2.2,'gbrown')]}),
 t1=dict(mat='gred',bay=5.0,rows=[(2.6,3.2,2.4,8,4)],arch='gred',gates={0:[(1,3.4,3.6,'ggreen')],2:[(1,3.0,3.4,'ggrey')],3:[(8,1.3,2.2,'ggreen')]}),
 t3=dict(mat='gred',bay=4.6,rows=[(2.3,2.9,2.1,7,4)],pil='gred',gates={0:[(1,3.2,3.4,'gbrown')],4:[(1,3.4,3.6,'ggreen'),(3,1.3,2.2,'ggrey')],2:[(3,3.2,3.4,'ggrey')]}),
 t4=dict(mat='gdark',bay=5.2,rows=[(1.9,3.4,2.2,8,4),(5.6,3.8,2.6,9,5)],pil='gdark',mull=3,gates={0:[(3,4.2,4.8,'ggrey')],2:[(1,4.2,4.8,'ggreen'),(3,4.2,4.8,'ggrey')],3:[(0,1.3,2.2,'ggreen')],1:[(5,3.6,4.2,'gbrown')]}),
 t5=dict(mat='grend',bay=4.0,rows=[(1.7,2.0,2.2,4,4)],paint='gcream',gates={1:[(3,3.0,3.2,'ggreen'),(8,1.2,2.2,'gbrown')],2:[(2,3.0,3.4,'gbrown')],3:[(6,1.2,2.2,'ggreen')]}),
 t6=dict(mat='glight',bay=3.8,rows=[(1.9,2.3,1.5,5,3)],paint='gcream',gates={3:[(1,2.8,3.2,'ggrey'),(3,1.2,2.2,'ggreen')],0:[(1,1.2,2.2,'ggreen')]}),
 t11=dict(mat='gwork',bay=4.9,rows=[(3.4,3.4,2.0,8,4)],pil='gwork',gates={3:[(1,3.4,3.8,'ggreen')],2:[(1,3.4,3.8,'gbrown'),(4,3.4,3.8,'ggreen')],0:[(2,1.3,2.2,'ggrey')]}),
 t161=dict(mat='gyeld',bay=4.7,rows=[(2.4,3.0,2.0,6,4)],arch='gtrim',sill='gconc',gates={2:[(2,3.4,3.6,'ggreen'),(5,1.3,2.2,'gbrown')],3:[(2,3.2,3.4,'ggrey')],0:[(4,3.2,3.4,'gbrown')]}))
def hall(c,b):
    i=b['id'];o=HALL[i];z=b['g']-34;h=b['eaves_h'];H=h
    if i=='t1':H=7.2
    M,L=edge(b,3 if i in('t0','t5') else 0);r=loc(M,b);g=G();q=random.Random(i);W=walls(c,b,H-(.07 if b['roof_type']=='flat' or i=='t4' else 0),o['mat'])
    for k,w in enumerate(W):
        hallwall(w,o,o['gates'].get(k,()))
        for x in([.55,w.L-.55] if w.L>30 else [.55]):
            if w.free(x,2):w.pipe(x,H-.1,.1,-.2 if o.get('pil') else -.12,-.38 if i in('t0','t5') and k in(1,3) else None)
    if i in('t0','t5'):                                       # saddle roof, eaves on edges 3 and 1
        R=[r[0],r[3],r[2],r[1]];R=[r[(3+1)%4],r[3]] and [loc(M,b)[k] for k in(0,3,2,1)];P=[R[0],R[1],R[2],R[3]]
        if P[0][0]>P[1][0]:P=[P[1],P[0],P[3],P[2]]
        zr=b['ridge_h']-.12;R0,R1=gable(g,'bitumen',P,h,zr)
        for k in(1,3):W[k].gutter(h+.02,-.44)
        for k in(0,2):w=W[k];w.tri(o['mat'],[(0,h),(w.L,h),(w.L/2,zr)]);w.steel(w.L/2,h+.35,2.4 if i=='t0' else 1.4,1.3 if i=='t0' else 1.0,5,3) if False else None
        D=R1-R0;l=D.length;A=math.atan2(D.y,D.x)
        at=lambda t,s:(R0+D*t+Vector((-D.y,D.x))/l*s)
        if i=='t0':                                           # long ridge vent and a strip of rooflights near the west eaves, both visible from the air
            C=at(.5,0);g.box('gplate',C.x-l*.36,C.x+l*.36,C.y-.7,C.y+.7,zr-.3,zr+.55,A);slab(g,'gsheet',[(*at(.13,-1.0),zr+.62),(*at(.87,-1.0),zr+.62),(*at(.87,0),zr+.95),(*at(.13,0),zr+.95)],.06);slab(g,'gsheet',[(*at(.87,1.0),zr+.62),(*at(.13,1.0),zr+.62),(*at(.13,0),zr+.95),(*at(.87,0),zr+.95)],.06)
            half=(Vector(P[3])-Vector(P[0])).length/2;kz=(zr-h)/half
            for s in(-1,):
                for m in range(8):
                    t0,t1=.17+m*.045,.17+m*.045+.040;a,e=half-3.6,half-2.2;z1=lambda d:zr+.12-kz*d+.07;Q=[(*at(t0,s*e),z1(e)),(*at(t1,s*e),z1(e)),(*at(t1,s*a),z1(a)),(*at(t0,s*a),z1(a))];slab(g,'gchan',Q,.1,'gsteel')
            C=at(.42,2.2);g.box('gdark',C.x-1.2,C.x+1.2,C.y-1,C.y+1,zr-1.2,zr+1.0,A);g.box('zinc',C.x-1.3,C.x+1.3,C.y-1.1,C.y+1.1,zr+1.0,zr+1.08,A)
        else:
            for t in(.2,.45,.7):p=at(t,0);vent(g,p.x,p.y,zr+.1,.25,.6)
            p=at(.82,1.6);stack(g,p.x,p.y,zr-.6,1.6,.9,.6,'gred',2,A)
    elif i=='t1':
        n=21;A0,B0,A1,B1=[Vector(v) for v in(r[3],r[2],r[0],r[1])] # side 3 runs 2->3... corners: edge 2 end, edge 0 end
        A0,B0,A1,B1=Vector(r[3]),Vector(r[2]),Vector(r[0]),Vector(r[1]);zp=8.25
        S3,S1=W[3],W[1]
        for k in range(n):
            a,e=A0.lerp(A1,k/n),B0.lerp(B1,k/n);a1,e1=A0.lerp(A1,(k+1)/n),B0.lerp(B1,(k+1)/n);u=(a1-a).normalized()*.12
            g.poly('gsheet',[(*a,H),(*e,H),(*(e1+u),zp+.04),(*(a1+u),zp+.04)]);g.poly('gplate',[(*(a1+u),zp),(*(e1+u),zp),(*(e1+u),zp+.04),(*(a1+u),zp+.04)]);g.poly('plank',[(*(a1+u),zp),(*a1,zp-.02),(*e1,zp-.02),(*(e1+u),zp)])
            g.poly('gplate',[(*a1,H),(*e1,H),(*e1,H+.2),(*a1,H+.2)]);g.poly('gchan',[(*a1,H+.2),(*e1,H+.2),(*e1,zp),(*a1,zp)]);m=max(4,int((e1-a1).length/(2.6 if c.lite else 1.0)))
            for j in range(m+1):p=a1.lerp(e1,j/m)+u*.15;g.tube('gsteel',[(*p,H+.18),(*p,zp-.01)],.022,4)
            for w,s in((S3,1),(S1,0)):
                x=lambda t:(1-t if s==0 else t)*w.L                # wall 3 is seen from the west: its left end is at edge 0
                f=(lambda t:w.L*(1-t)) if w is S3 else (lambda t:w.L*t)
                w.tri(o['mat'],[(f(k/n),H),(f((k+1)/n),H),(f((k+1)/n),zp-.02)])
    else:
        top=h+.0;flatroof(g,r,top,'gsheet' if i in('t4','t6') else 'gtar' if i=='t161' else 'bitumen','zinc',.3,o['mat']);zr=top-.3;I=M.inverted();P=lambda x,y:(I@Vector((x,y,0)))[:2];ang=lambda dx,dy:math.atan2(*(I.to_3x3()@Vector((dx,dy,0)))[1::-1])
        if i=='t4':                                           # bright roof with raised vents over the furnaces, as in the air photo
            for (x0,y0),(x1,y1),w_ in(((11.9,1438.1),(29.5,1429.0),3.4),((3.5,1422.4),(25.0,1411.2),3.0),((1.5,1415.6),(18.5,1406.6),3.0)):
                A,B=Vector(P(x0,y0)),Vector(P(x1,y1));u=(B-A).normalized();v=Vector((-u.y,u.x));w2=w_/2;zz=zr+1.25;T=lambda t,s,z_:(*(A+u*t+v*s),z_);l=(B-A).length
                for s in(-1,1):
                    nb=int(l/1.6)
                    g.poly('gplate',[T(0,s*w2,zr-.05),T(l,s*w2,zr-.05),T(l,s*w2,zr+.3),T(0,s*w2,zr+.3)][::-s]);g.poly('room',[T(0,s*(w2-.16),zr+.3),T(l,s*(w2-.16),zr+.3),T(l,s*(w2-.16),zz),T(0,s*(w2-.16),zz)])
                    for k in range(3 if c.lite else 6):y=zr+.32+k*(zz-zr-.32)/(3 if c.lite else 6);p=(zz-zr-.32)/(3 if c.lite else 6);g.poly('ggrey',[T(0,s*(w2+.03),y),T(l,s*(w2+.03),y),T(l,s*(w2-.12),y+p*.85),T(0,s*(w2-.12),y+p*.85)])
                    for k in range(nb+1):bar(g,'gsteel',T(l*k/nb,s*(w2+.02),zr),T(l*k/nb,s*(w2+.02),zz),.035)
                    slab(g,'gsheet',[T(-.25,s*(w2+.35),zz),T(l+.25,s*(w2+.35),zz),T(l+.25,0,zz+.45),T(-.25,0,zz+.45)],.06,'gplate')
                for t in(0,l):g.poly('gplate',[T(t,-w2,zr-.05),T(t,w2,zr-.05),T(t,w2,zz),T(t,0,zz+.42),T(t,-w2,zz)])
            for x,y in((33,1424),(30,1412),(12,1443),(18,1398.5)):p=P(x,y);vent(g,*p,zr,.4,1.1)
        elif i=='t3':
            p=P(1.3,1453.6);A=ang(-.38,-.93);g.box('gred',p[0]-3.1,p[0]+3.1,p[1]-2.6,p[1]+2.6,zr-.1,zr+2.5,A);g.box('zinc',p[0]-3.25,p[0]+3.25,p[1]-2.75,p[1]+2.75,zr+2.5,zr+2.62,A)
            for x,y in((-8,1437),(-13.5,1427),(-20,1412),(-3,1441)):p=P(x,y);lantern(g,*p,1.6,3.2,zr,.8,A)
            for x,y in((-9,1446),(-17,1417),(-24,1408),(-12,1415)):p=P(x,y);vent(g,*p,zr,.26,.8)
        elif i=='t6':
            for x,y in((-46.5,1439),(-42.5,1437.5),(-47,1431)):p=P(x,y);vent(g,*p,zr,.35,.7)
        elif i=='t11':
            A=ang(.87,-.5)
            for x,y,l in((45,1483,9),(43,1472,12),(41,1463,9)):p=P(x,y);lantern(g,*p,1.8,l,zr,.9,A)
            for x,y in((54,1476),(33,1466)):p=P(x,y);vent(g,*p,zr,.3,.9)
        elif i=='t161':
            A=ang(-.40,-.92)
            for x,y,l in((58.5,1509.5,7),(64.0,1506.8,7),(70.0,1502.6,9)):p=P(x,y);lantern(g,*p,2.2,l,zr,1.0,A)
            for k in range(8):p=P(52.5+k*2.5,1499.2-k*1.25);lantern(g,*p,1.0,2.6,zr,.55,A)
    for w in W:w.done()
    roofmake(c,g,i+' roof',M)
# ---------------------------------------------------------------- main block t29
def t29(c,b):
    """three storeys in 10.5 m; loading canopy 6.5 m deep along the whole street front"""
    z=b['g']-34;h=b['eaves_h'];U=c.U;r_=b['ring'];Z2,Z3,FH=5.05,7.85,2.1;top=h-.42;GH=3.9
    def upper(w,n,mg):
        p=(w.L-2*mg)/n;fw=round(p-.55,1)
        for i in range(n):
            x=mg+(i+.5)*p
            for zz in(Z2,Z3):
                if not w.free(x,zz):continue
                w.op(x,zz,fw,FH,0,U.steel(fw,FH,4,2,0 if c.lite else w.q.randrange(3),'ggrey','gchan',False),None,'gconc');w.g.box('gconc',x-fw/2-.05,x+fw/2+.05,-.02,.03,zz+FH,zz+FH+.18)
                if w.q.random()<.18:w.g.box('gsteel',x-.55,x-.05,-.10,.09,zz+FH-.8,zz+FH-.2)   # window fans
        for i in range(n+1):x=mg+i*p;w.strip('gred',x-.22,x+.22,4.8,top,.08)
        w.course('gred',top,.18,.12);w.course('gblack',Z3-.42,.12,.05);return p
    f=Wall(c,'t29 front',r_[1],r_[0],z,'gred',h-.07);n=14;mg=.7;p=upper(f,n,mg);gw=round(p-.4,1);g=f.g;L=f.L
    for i in range(n):
        x=mg+(i+.5)*p;k=i*7%5;col=['ggreen','gbrown','ggrey','ggreen','gplate'][k]
        f.op(x,0,gw,GH,0,U.shutter(gw,GH) if k==4 else U.gate(gw,GH,col,1.0,2 if k!=1 else 4,k))
    for i in range(n+1):x=mg+i*p;g.box('gconc',x-.2,x+.2,-.05,.03,-.6,GH+.02);g.box('gox',x-.215,x+.215,-.062,-.05,0,1.1)
    g.box('gconc',0,L,-.06,.03,GH+.02,GH+.22)
    # canopy: posts at 3.0 and 6.2 m leave the row of bottle pallets (4.5-5.7 m) free
    D=6.5;zt=lambda y:4.66-.036*y;slab(g,'gcorr',[(0,-D,zt(D)),(L,-D,zt(D)),(L,-.02,zt(0)),(0,-.02,zt(0))],.05,'gsteel');g.box('zinc',0,L,-.05,.0,zt(0)-.02,zt(0)+.14)
    ra=lambda x,w_:g.add('gsteel',[(x+dx,y,zt(-y)-.05-d) for y in(-D+.05,-.02) for dx,d in((-w_,.2),(w_,.2),(w_,.0),(-w_,.0))],[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)])
    m=11;P=[1.0+i*(L-2.0)/m for i in range(m+1)]
    for y in(3.0,6.2):
        zb=zt(y)-.25;g.box('gsteel',.05,L-.05,-y-.07,-y+.07,zb-.2,zb+.0)
        for x in P:
            g.box('gsteel',x-.08,x+.08,-y-.08,-y+.08,-.5,zb-.2);g.box('gox',x-.09,x+.09,-y-.09,-y+.09,-.1,.9);g.box('gsteel',x-.15,x+.15,-y-.15,-y+.15,zb-.23,zb-.2)
            for d in(-1,1):
                if .1<x+d*.65<L-.1:g.tube('gsteel',[(x+d*.05,-y,zb-.85),(x+d*.65,-y,zb-.2)],.04,4)
    for i,x in enumerate(P):
        ra(x,.05)
        if i<m:ra(x+(L-2)/m/2,.035)
        if i%2:g.tube('iron',[(x,-1.6,zt(1.6)-.24),(x,-1.6,3.95)],.012,5);lathe(g,'gsign',x,-1.6,[(.05,4.0),(.09,3.96),(.24,3.82)],8 if c.lite else 14)
    g.box('gsteel',0,L,-D-.03,-D+.03,zt(D)-.24,zt(D)-.04);f.gutter(zt(D)-.05,-D-.12)
    for x in(P[0]+.2,P[6]+.2,P[-1]-.2):g.tube('zinc',[(x,-D-.12,zt(D)-.12),(x,-D-.12,zt(D)-.3),(x,-6.2,zt(D)-.75),(x,-6.2,-.1)],.05,6 if c.lite else 12)
    for x in(.3,L-.3):f.pipe(x,top-.05,zt(0)+.1)
    f.done(rev=.25)
    r=Wall(c,'t29 rear',r_[3],r_[2],z,'gred',h-.07);p=upper(r,14,.8);gaps=[]
    for i in range(14):
        x=.8+(i+.5)*p
        if not r.free(x,1.3):continue
        if i in(2,6):r.op(x,0,2.2,3.4,0,U.gate(2.2,3.4,['ggreen','gbrown','ggrey'][i%3],.7));gaps.append((x-1.12,x+1.12));r.lamp(x+1.35,3.6)
        elif i==4:r.op(x,0,1.1,2.2,0,U.gate(1.1,2.2,'ggrey',0,1));gaps.append((x-.57,x+.57))
        else:r.steel(x,1.3,2.0,2.2,5,4)
    r.plinth('gconc',.6,.05,gaps);r.cable(4.3);[r.pipe(x,top-.05) for x in(.4,r.L/2,r.L-.4)];r.done()
    for e,docks,xs,xw in((1,(1.75,),4.55,7.2),(3,(1.8,4.5),7.45,10.9)):  # narrow ends: loading doors, one tall glazed strip with a red band
        w=Wall(c,f't29 end {e}',r_[(e+1)%4],r_[e],z,'gred',h-.07);sw=1.5;gaps=[]
        w.op(xs,Z2,sw,Z3+FH-Z2,0,U.steel(sw,Z3+FH-Z2,5,3,0,'ggrey','gchan',False),None,'gconc');w.op(xs,3.0,sw,1.45,0,U.steel(sw,1.45,5,1,0,'ggrey','gchan',False));w.g.box('gtrim',xs-sw/2,xs+sw/2,-.03,.03,4.52,4.9)
        for zz,hh in((3.0,1.45),(Z2,Z3+FH-Z2)):w.op(xs+1.12,zz,.5,hh,0,U.louvre(.5,hh))
        w.op(xs,0,sw,2.6,0,U.gate(sw,2.6,'ggreen'));gaps.append((xs-sw/2-.02,xs+sw/2+.02))
        for i,x in enumerate(docks):
            w.op(x,0,2.3,3.1,0,U.shutter(2.3,3.1,'ggreen' if i else 'gplate'));gaps.append((x-1.37,x+1.37));w.g.box('gconc',x-1.35,x+1.35,-.06,.03,3.12,3.36)
            for d in(-1,1):w.g.box('gconc',x+d*1.25-.1,x+d*1.25+.1,-.05,.03,-.6,3.12)
            w.steel(x,Z2+.2,1.4,1.5,3,4,0,'gconc','gred');w.steel(x,Z3+.2,1.4,1.5,3,4,0,'gconc','gred')
        for zz in(1.4,Z2+.2,Z3+.2):
            if w.free(xw,zz):w.steel(xw,zz,1.4,1.5,3,4,0,'gconc','gred')
        w.course('gred',top,.18,.12);w.course('gblack',Z3-.42,.12,.05,0,xs-sw/2-.1);w.course('gblack',Z3-.42,.12,.05,xs+1.5,w.L);w.pipe(xs+1.7,top-.05);w.plinth('gconc',.6,.05,gaps);w.done()
    M,L=edge(b,0);R=loc(M,b);g=G();flatroof(g,R,h,'bitumen','zinc',.3,'gred');zr=h-.3
    q0,q1=sorted(R,key=lambda v:v[0])[0:2],sorted(R,key=lambda v:v[0])[2:];yl,yr=max(v[1] for v in q0),max(v[1] for v in q1);dep=lambda x:yl+(yr-yl)*x/L   # the block widens to the north-west
    x,y=L-6.5,6.6;g.box('gred',x-2.2,x+2.2,y-1.9,y+1.9,zr-.1,h+2.5);g.box('zinc',x-2.35,x+2.35,y-2.05,y+2.05,h+2.5,h+2.66);g.box('ggreen',x-.5,x+.5,y-1.94,y-1.85,zr+.02,zr+2.05);g.box('gchan',x-1.9,x-.9,y-1.93,y-1.85,zr+1.2,zr+2.0)
    for i in range(5):X=4.5+i*5.8;lantern(g,X,dep(X)*.56,1.6,3.2,zr,.8)
    for i in range(6):vent(g,3+i*5.8,2.2,zr,.24,.65)
    stack(g,17.5,dep(17.5)-1.3,zr,1.5,1.0,.55,'gred',3);roofmake(c,g,'t29 roof',M)
# ---------------------------------------------------------------- carpet factory t31
def t31(c,b):
    z=b['g']-34;H=18.43;r=b['ring'];F=[0,4.35,7.95,11.55,15.15];BZ=[.75+.42*k for k in range(8)]+[4.95+.52*k+(.12 if k%2 else 0) for k in range(24)]
    def bm(zz):return 'gband' if any(a<=zz<=a+.075 for a in BZ) else 'gred'
    def base(k,nm):
        w=Wall(c,'t31 '+nm,r[(k+1)%4],r[k],z,bm,H);w.cuts=[v for a in BZ for v in(a,a+.075)];return w
    def finish(w,lis,x0=0,x1=None,xc=None):
        x1=w.L if x1 is None else x1
        for x in lis:w.strip(bm,x-.24,x+.24,4.75,17.35,.1)
        for zz,pr in((4.35,.10),(11.3,.05),(14.95,.07)):w.course('gblack',zz,.22,pr,x0 if xc is None else xc,x1)
        w.course('gred',17.35,.18,.12,x0,x1);w.dentils('gred',17.55,.3,.13,.3,.13,x0,x1);w.course('gred',17.85,.16,.17,x0,x1);w.dentils('gblack',18.02,.12,.1,.2,.17,x0,x1);w.course('gred',18.15,.2,.24,x0,x1);w.course('gred',.0,.7,.06,x0,x1)
    def big(w,x,fl):w.steel(x,F[fl]+.85,2.15,2.25,4,4,.3,'gconc','gred',mull=2)
    def attic(w,x):
        for d in(-.56,.56):w.steel(x+d,16.0,.82,1.2,2,2,.14,'gconc','gred')
    # yard side: stair bay on the left, six bays
    w=base(1,'yard side');p=4.5;x0=4.4;L=w.L;U=c.U
    w.op(2.2,0,1.3,2.4,.2,U.gate(1.3,2.4,'gbrown',0,1),None,None,'gred')
    for zz,hh in((3.7,1.5),(7.2,2.0),(10.8,2.0),(14.5,2.3)):w.steel(2.2,zz,1.5,hh,3,4,.22,'gconc','gred')
    for i in range(6):
        x=x0+(i+.5)*p
        for fl in(1,2,3):big(w,x,fl)
        attic(w,x)
        if i==2:w.op(x,1.0,2.3,2.7,0,U.gate(2.3,2.7,'ggrey'))
        elif i in(3,5):w.op(x,.15,2.3,3.35,1.0,U.gate(2.3,3.35,'gbrown',1.1),None,None,'gred',.36)
        else:w.steel(x,.9,2.3,2.6,5,4,1.0,'gconc','gred')
    xd=x0+2.5*p;g=w.g;g.box('gconc',xd-2.6,xd+2.6,-1.9,.0,-.5,.98);[g.box('gox',xd+d*2.5-.05,xd+d*2.5+.05,-1.95,-1.9,.1,.95) for d in(-1,0,1)]
    slab(g,'bitumen',[(xd-3.3,-2.7,3.95),(xd+3.3,-2.7,3.95),(xd+3.3,-.0,4.15),(xd-3.3,-.0,4.15)],.16,'plank')
    for d in(-1,1):g.tube('gsteel',[(xd+d*2.8,-2.4,3.8),(xd+d*2.8,-.1,2.7)],.05,6)
    finish(w,[.26,x0-.05]+[x0+i*p for i in range(1,6)]+[L-.26],xc=x0-.2);[w.course('gblack',zz,.2,.05,.5,x0-.29) for zz in(6.1,9.75,13.4)];w.pipe(x0+.3,18.1,.1,-.2);w.pipe(L-.65,18.1,.1,-.2);w.lamp(x0-.6,5.6);w.done()
    # north-west side
    w=base(3,'garden side');p=w.L/6
    for i in range(6):
        x=(i+.5)*p
        for fl in(1,2,3):big(w,x,fl)
        attic(w,x);w.steel(x,1.1,1.9,2.2,4,4,.45,'gconc','gred')
    finish(w,[.26]+[i*p for i in range(1,6)]+[w.L-.26]);w.pipe(p+.35,18.1,.1,-.2);w.pipe(5*p-.35,18.1,.1,-.2);w.done()
    # south-west gable towards the railway: one column of windows (photo of May 1991)
    w=base(2,'railway gable');x=w.L*.53
    for fl in(1,2,3):w.steel(x,F[fl]+.9,1.4,1.9,3,4,.2,'gconc','gred')
    w.steel(x,1.2,1.4,1.9,3,4,.2,'gconc','gred');finish(w,[.26,w.L*.3,w.L*.76,w.L-.26])
    for a,e in((w.L*.3,w.L*.76),(.26,w.L*.3),(w.L*.76,w.L-.26)):w.course('gred',16.2,.14,.06,a+.24,e-.24)
    w.done()
    # street gable with the rendered stair tower
    w=base(0,'street gable');L=w.L
    for x in(7.7,9.9,12.1):w.steel(x,1.1,1.15,1.9,3,4,.4,'gconc','gred')
    for fl in(1,2):w.steel(6.7,F[fl]+1.0,.8,1.5,2,4,.3,'gconc','gred')
    for fl in(1,2,3):w.steel(11.2,F[fl]+.85,1.9,2.2,4,4,.28,'gconc','gred')
    attic(w,11.2);finish(w,[5.75,8.6,L-.26],5.5);w.done()
    a,bb=.12,5.4;P=[(a,.02),(a,-1.62),(bb,-1.62),(bb,.02)];M=w.M
    pt=lambda p:tuple((M@Vector((*p,0)))[:2])
    for k in range(3):
        t=Wall(c,f't31 stair tower {k}',pt(P[k]),pt(P[k+1]),z,'grend',18.9)
        if k==1:
            for zz in(3.0,6.6,10.2,13.8):t.steel(t.L*.35,zz,.95,1.25,2,3)
            t.op(3.6,0,1.1,2.2,0,U.gate(1.1,2.2,'gbrown',0,1))
        elif k==2:
            for zz in(5.0,8.6,12.2,15.8):t.steel(.85,zz,.6,1.0,2,3,hop=False)
        t.course('grend',9.6,.16,.04);t.done()
    M,L=edge(b,1);R=loc(M,b);g=G();flatroof(g,R,18.5,'bitumen','zinc',.3,'gred');zr=18.2;I=M.inverted()
    T=[tuple((I@w.M@Vector((*p,0)))[:2]) for p in P];T=T[::-1] if sum(T[k][0]*T[k-3][1]-T[k-3][0]*T[k][1] for k in range(4))<0 else T;g.poly('bitumen',[(*p,18.86) for p in T]);ringband(g,'zinc',off(T,-.06),off(T,.2),18.88,18.97)
    hx,hy=2.6,3.4;g.box('gpale',hx-1.5,hx+1.5,hy-1.7,hy+1.7,zr-.1,zr+2.5);g.box('gconc',hx-1.8,hx+1.8,hy-2.0,hy+2.0,zr+2.5,zr+2.66);g.box('room',hx-.55,hx+.55,hy-1.72,hy-1.69,zr+1.2,zr+1.95);g.box('gox',hx-.6,hx+.6,hy-1.75,hy-1.7,zr+1.13,zr+1.2)
    for zz in(.5,1.0):g.tube('iron',[(.6,.6,zr+zz),(.6,8,zr+zz)],.02,5)
    for y in(.6,3,5.5,8):g.tube('iron',[(.6,y,zr),(.6,y,zr+1.0)],.02,5)
    for x in(9,15,21,27):vent(g,x,7.2,zr,.2,.7)
    stack(g,18,10.5,zr,1.5,.9,.5,'gred',2);stack(g,26,3.2,zr,1.2,.6,.5,'gred',1);roofmake(c,g,'t31 roof',M)
# ---------------------------------------------------------------- old workshop t2
def t2(c,b):
    z=b['g']-34;H=11.85;r=b['ring'];U=c.U;p=5.1
    def grid(w,x0,n,rows=((5.0,.16),(7.95,.16),(8.95,.14))):
        """steel frame showing in the brickwork: posts and flat rails"""
        for i in range(n+1):x=x0+i*p;w.g.box('gconc' if i%2==0 else 'gsteel',x-.13,x+.13,-.045,.03,4.6,H-.1)
        for zz,t in rows:w.g.box('gsteel',x0-.1,x0+n*p+.1,-.028,.03,zz,zz+t)
    # --- east side: gallery, two bridge stubs, near-continuous glazing
    w=Wall(c,'t2 east',r[2],r[1],z,'gwork',H);g=w.g;xs=6.6;n=12;grid(w,xs,n)
    for zz in(1.5,5.45,9.05):w.op(3.6,zz,1.7,2.3,0,U.steel(1.7,2.3,4,5,0,'gox'),None,'gconc','gwork') if zz>2 else w.steel(3.6,zz,1.7,2.0,4,4)
    for i in range(n):
        x=xs+(i+.5)*p;br=i in(4,11);st=i==8
        if st:w.steel(x,9.3,1.5,1.9,3,4,0,'gconc','gwork');w.op(x,5.12,1.2,2.4,0,U.gate(1.2,2.4,'gbrown',0,1))
        elif i==0:
            for d in(-1,1):w.steel(x+d*1.0,9.35,1.6,1.6,4,4)
            w.op(xs+.85,5.12,1.05,2.2,0,U.gate(1.05,2.2,'gcream',0,1));w.steel(x+.75,5.5,3.1,2.4,8,5,mull=4)
        else:
            for d in(-1,0,1):w.steel(x+d*1.6,9.3,1.5,1.7,4,4,sill=None,paint='gcream' if (i*3+d)%4==0 else 'gsteel')
            g.box('gconc',x-2.4,x+2.4,-.05,.05,9.2,9.3)
            if br:w.op(x,5.12,1.8,2.4,0,U.gate(1.8,2.4,'gbrown'))
            else:w.steel(x,5.45,4.5,2.5,12,5,mull=4)
        # ground floor: gates, windows, rendered panels between concrete columns
        g.box('gconc',x-p/2-.2,x-p/2+.2,-.07,.03,-.6,4.55)
        if i==4:continue                                      # track opening
        if i in(1,3,7,10):w.op(x,0,3.4,3.7,0,U.gate(3.4,3.7,['ggreen','gbrown','ggrey'][i%3],.7,4 if i==7 else 2))
        elif i in(6,):w.op(x,0,1.2,2.3,0,U.gate(1.2,2.3,'ggreen',0,1));w.steel(x+1.5,1.5,1.3,1.8,3,4)
        else:w.steel(x,1.4,3.2,2.2,8,4,mull=4)
    g.box('gconc',xs+n*p-.2,xs+n*p+.2,-.07,.03,-.6,4.55);g.box('gconc',0,w.L,-.075,.03,4.55,4.95);x=xs+4.5*p;TE=(x-2.2,x+2.2);w.holes.append((x,-.02,4.4,4.3,0))
    G0=[(5.6,xs+4*p+.3),(xs+5*p-.3,xs+11*p+.3)]
    for a,e in G0:                                            # gallery on brackets
        g.box('gconc',a,e,-1.45,-.08,4.98,5.08);g.box('gox',a,e,-1.55,-1.45,4.84,5.12)
        for zz in(5.6,6.1):g.tube('gox',[(a,-1.5,zz),(e,-1.5,zz)],.022,5)
        k=int((e-a)/(.5 if c.lite else .14));[g.box('gox',a+(e-a)*i/k-.008,a+(e-a)*i/k+.008,-1.51,-1.495,5.12,6.1) for i in range(k+1)]
        k=round((e-a)/p*2)
        for i in range(k+1):xx=min(max(a+(e-a)*i/k,a+.05),e-.05);g.box('gox',xx-.04,xx+.04,-1.54,-1.46,5.1,6.12);g.tube('gox',[(xx,-1.45,4.86),(xx,-.08,3.9)],.045,4);g.box('gox',xx-.04,xx+.04,-1.45,-.07,4.86,4.97)
    for zz in(5.6,6.1):g.tube('gox',[(5.6,-1.5,zz),(5.6,-.02,zz)],.022,5)
    w.gutter(H+.0,-.44)
    for x in(xs-.35,xs+2*p,xs+5*p,xs+7*p,xs+10*p):w.pipe(x,H,.1,-.12,-.44)
    for i in range(int(w.L/(2.4 if c.lite else 1.2))):x=.6+i*(2.4 if c.lite else 1.2);g.box('plank',x-.05,x+.05,-.36,0,H-.16,H-.0)
    w.lamp(xs+1.2*p,4.2) if False else None;w.done()
    # bridges: brick box on a brick pier with a glazed side
    for i,(xm,ww,out,hh) in enumerate(((xs+4.5*p,4.6,6.6,3.0),(xs+11.4*p,3.6,6.6,2.6))):
        pt=lambda x,y:tuple((w.M@Vector((x,y,0)))[:2]);x0,x1=xm-ww/2,xm+ww/2;Q=[(x0,0),(x0,-out),(x1,-out),(x1,0)];zb=4.95;zt=zb+hh
        for k in range(3):
            v=Wall(c,f't2 bridge {i} {k}',pt(*Q[k]),pt(*Q[k+1]),z,'gwork',zt)
            if k!=1:
                for d in(-1,0,1):v.steel(v.L*.48+d*1.5,zb+.95,1.4,1.45,4,4,sill=None)
                v.g.box('gsteel',0,v.L,-.03,.03,zb+.8,zb+.93)
                for x in(.12,v.L*.24,v.L*.72,v.L-.12):v.g.box('gsteel',x-.08,x+.08,-.035,.03,zb,zt)
            else:
                for x in(.12,v.L-.12):v.g.box('gsteel',x-.12,x+.12,-.035,.03,zb,zt)
                if hh>2.8:v.tri('gwork',[(0,zt),(v.L,zt),(v.L/2,zt+.95)])
                elif True:v.tri('gwork',[(0,zt),(v.L,zt),(v.L/2,zt+.4)])
            v.g.box('gplate',0,v.L,-.05,.05,zb-.45,zb);v.done(z0=zb)
        g=G();g.poly('gconc',[(x0,-out,zb-.3),(x1,-out,zb-.3),(x1,-.0,zb-.3),(x0,-.0,zb-.3)][::-1])
        rs=.95 if hh>2.8 else .4
        for s in(-1,1):slab(g,'bitumen',[(xm+s*(ww/2+.3),-out-.3,zt-.1+.05),(xm+s*(ww/2+.3),-.02,zt-.1+.05),(xm,-.02,zt+rs+.12),(xm,-out-.3,zt+rs+.12)],.1,'plank')
        for x in(x0+.45,x1-.45):g.box('gred',x-.45,x+.45,-out+.02,-out+.9,-.6,zb-.45);g.box('gconc',x-.5,x+.5,-out-.02,-out+.95,zb-.75,zb-.46)
        if i==0:g.box('gred',x0+.9,x1-.9,-out+.25,-out+.6,-.6,zb-.45)
        roofmake(c,g,f't2 bridge {i} frame',w.M)
    # --- west side
    w=Wall(c,'t2 west',r[0],r[3],z,'gwork',H);g=w.g;xs=2.6;n=12;grid(w,xs,n);kinds='111D1111D11W';L=w.L
    for i in range(n):
        x=xs+(i+.5)*p;k=kinds[i]
        if k=='1':w.steel(x,9.15,1.35,1.9,2,4,paint='gcream' if i%3 else 'gsteel',hop=False)
        elif k=='D':w.steel(x,9.15,3.2,1.9,6,4,paint='gcream',mull=3)
        else:w.steel(x,9.15,4.5,1.9,9,4,paint='gcream',mull=3)
        w.steel(x,5.5,4.5,2.45,10,5,mull=5)
    xo0,xo1=xs+4*p+.1,xs+7.2*p
    g.box('gplate',xo0-.4,xs+n*p,-.12,-.02,4.3,5.42)           # riveted plate girder over the open bays
    for zz in(4.3,5.36):g.box('gplate',xo0-.4,xs+n*p,-.24,-.12,zz,zz+.06)
    m=int((xs+n*p-xo0)/(2.5 if c.lite else 1.25))
    for i in range(m+1):
        x=xo0-.3+(xs+n*p-xo0+.2)*i/m;g.box('gplate',x-.05,x+.05,-.22,-.12,4.36,5.36)
        if not c.lite:
            for k in range(6):
                for d in(-.09,.09):g.ball('gplate',(x+d,-.12,4.5+k*.15),.018,.014,.018,6,3)
    for i in range(n+1):
        x=xs+i*p
        if xo0+.5<x<xo1-.5:continue
        g.box('gconc',x-.22,x+.22,-.08,.03,-.6,4.3 if x>xo0-.5 else 5.0)
    for i in(0,1,2,3,8,9,10,11):
        x=xs+(i+.5)*p
        if i in(1,9):w.op(x,0,3.2,3.6,0,U.gate(3.2,3.6,'ggreen' if i==1 else 'gbrown',.7))
        elif i in(3,11):w.op(x,0,1.2,2.3,0,U.gate(1.2,2.3,'ggrey',0,1))
        else:w.steel(x,1.5,3.0,2.0,7,4,mull=0)
    w.holes.append(((xo0+xo1)/2,-.02,xo1-xo0,4.32,0));w.steel(L-2.2,5.6,1.5,1.7,3,4,0,'gconc','gwork');w.steel(L-2.2,9.2,1.5,1.7,3,4,0,'gconc','gwork');w.gutter(H,-.44)
    for x in(xs-.3,xs+4*p-.4,xs+8*p,L-3.6):w.pipe(x,H,.1 if x<xo0 or x>xo1 else 5.5,-.16,-.44)
    for i in range(int(L/(2.4 if c.lite else 1.2))):x=.6+i*(2.4 if c.lite else 1.2);g.box('plank',x-.05,x+.05,-.36,0,H-.16,H)
    w.done(rev=.2)
    # open ground floor: track passage running diagonally through the building, loading platform beside it
    eM=fr(r[2],r[1],z)[0];wI=w.M.inverted();e2=lambda x:tuple((wI@eM@Vector((x,0,0)))[:2]);P0,P1=(xo0,.2),(xo1,.2);E1,E0=e2(TE[0]),e2(TE[1]);y1=E0[1];g=G()
    E0=(E0[0],E0[1]-.2);E1=(E1[0],E1[1]-.2);Zc=4.28;RM=(E1[0]+.02,.2)
    V=[P0,P1,RM,E1,E0];ab=lambda v:(w.M@Vector((*v,0)))[:2];lerp=lambda a,b_,t:(a[0]+(b_[0]-a[0])*t,a[1]+(b_[1]-a[1])*t);nn_=8;zf=lambda v:max(.0,ground(c,*ab(v))-z)+.05          # floor follows the yard, which rises to the east
    A_=[(lerp(P0,E0,k/nn_),lerp(RM,E1,k/nn_)) for k in range(nn_+1)];zr_=[max(zf(lerp(a,b_,t/6)) for t in range(7)) for a,b_ in A_]
    for k in range(nn_):g.poly('gsett',[(*A_[k][0],zr_[k]),(*A_[k][1],zr_[k]),(*A_[k+1][1],zr_[k+1]),(*A_[k+1][0],zr_[k+1])]);g.poly('gconc',[(*v,Zc) for v in(E0,E1,RM,P0)])
    for a,e in((P0,E0),(RM,P1)):g.poly('gwash',[(*a,.0),(*e,.0),(*e,Zc),(*a,Zc)])
    a,e=E1,RM;g.poly('gwash',[(*a,.0),(*e,.0),(*e,Zc),(*a,Zc)])
    pf=[(P0[0]+5.6,1.7),(RM[0]-.02,1.7),(RM[0]-.02,E1[1]-1.0)]
    g.poly('gconc',[(*v,1.12) for v in pf]);n_=3
    for k in range(n_):a,e=pf[k-1],pf[k];g.poly('gwash',[(*a,0),(*e,0),(*e,1.0),(*a,1.0)]);g.poly('gconc',[(*a,1.0),(*e,1.0),(*e,1.12),(*a,1.12)])
    for k in range(6):x=pf[0][0]+1.2+k*2.1;g.tube('gox',[(x,1.68,.95),(x,1.62,.1)],.06,4) if x<RM[0]-.3 else None
    u=(Vector(E0)-Vector(P0)).normalized()
    for s in(1.75,3.2):                                       # rails, gauge 1.435
        a=Vector(P0)+Vector((s,-.1));e=Vector(E0)+Vector((s,.1));t=(e-a).normalized();nn=Vector((t.y,-t.x))*.035;g.add('iron',[(*(p_+k*nn),zz+(zr_[0] if p_ is a else zr_[-1])) for zz in(-.02,.07) for p_,k in((a,-1),(e,-1),(e,1),(a,1))],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
    for k in range(5):                                        # ceiling beams and riveted posts
        y=1.9+k*3.5;xa=P0[0]+(E0[0]-P0[0])*(y-.2)/(E0[1]-.2)+.05;g.box('gplate',xa,RM[0]-.05,y-.12,y+.12,Zc-.42,Zc-.01)
        for xx in(xa+6.6,xa+11.5):
            if xx<RM[0]-.8 and k<4:
                for d in(-.09,.09):g.box('gplate',xx-.11,xx+.11,y+d-.012,y+d+.012,1.12,Zc-.42)
                g.box('gplate',xx-.012,xx+.012,y-.08,y+.08,1.12,Zc-.42);g.box('black',xx-.115,xx+.115,y-.106,y+.106,1.5,1.75);g.box('gsign',xx-.115,xx+.115,y-.106,y+.106,1.75,2.0)
    roofmake(c,g,'t2 passage',w.M)
    # --- end walls: shallow gables with grouped small windows
    for k,nm in((2,'south'),(0,'north')):
        w=Wall(c,'t2 '+nm,r[(k+1)%4],r[k],z,lambda zz:'gwash' if nm=='south' and zz<6.2 else 'gwork',H);w.cuts=[6.2];L=w.L;m=L/2;w.tri('gwork',[(0,H),(L,H),(m,13.87)])
        for d in(-1,0,1):w.steel(m+d*1.05,9.2,.85,1.9,2,4,0,'gconc','gwork',hop=False);w.steel(m+d*1.05,5.7,.85,1.9,2,4,0,'gconc','gwork',hop=False)
        for x in(3.2,L-3.2,L-1.6) if k==2 else(3,L-3):w.steel(x,9.3,.9,1.6,2,4,0,'gconc','gwork',hop=False);w.steel(x,5.8,.9,1.6,2,4,0,'gconc','gwork',hop=False)
        w.op(m-2,0,3.0,3.3,0,U.gate(3.0,3.3,'ggreen' if k else 'gbrown'));w.steel(m+3,1.4,2.2,1.9,5,4);w.steel(m-5.6,1.4,2.2,1.9,5,4);w.course('gwork',8.4,.14,.04);w.course('gwork',4.6,.16,.05)
        for s in(-1,1):A,B=(m+s*(m+.02),H+.02),(m,13.9);prism(w.g,'gwork',[A,B,(B[0],B[1]+.24),(A[0],A[1]+.24)][::s],-.05,.36)
        w.lamp(m-.1,3.5);w.done()
    M,L=edge(b,1);R=loc(M,b);P=[R[2],R[1],R[0],R[3]];g=G();gable(g,'bitumen',P,H,13.84,.0,.12);k=(13.84-H)/(17.5/2)
    for (a,e,s) in((P[0],P[1],-1),(P[2],P[3],1)):               # eaves overhang between the raised ends
        A,B=Vector(a),Vector(e);u=(B-A).normalized();o=Vector((u.y,-u.x));A+=u*(6.2 if s<0 else .4);B-=u*(.4 if s<0 else 8.0);q=[(*(A+o*.36),H-.36*k+.12),(*(B+o*.36),H-.36*k+.12),(*B,H+.12),(*A,H+.12)];slab(g,'bitumen',q,.1,'plank')
    zat=lambda y:H+.12+k*min(y,17.6-y);g.box('gwork',.02,6.1,.02,.36,H-.1,H+.75);g.box('zinc',-.03,6.15,-.04,.41,H+.75,H+.82)       # parapet of the southern corner
    x=6.6+8.5*p;g.box('gwork',x-1.7,x+1.7,.02,2.6,H-.1,H+.9);slab(g,'bitumen',[(x-1.9,-.12,H+.92),(x+1.9,-.12,H+.92),(x+1.9,2.8,H+1.12),(x-1.9,2.8,H+1.12)],.08);x=6.6+6.6*p;g.box('gwork',x-1.5,x+1.5,3.4,6.4,H,H+2.5)
    for s in(-1,1):slab(g,'bitumen',[(x+s*1.7,3.2,H+2.45),(x+s*1.7,6.6,H+2.45),(x,6.6,H+2.95),(x,3.2,H+2.95)],.08,'plank')
    lathe(g,'zinc',9.5,4.2,[(.45,zat(4.2)-.2),(.45,zat(4.2)+.9),(.62,zat(4.2)+.95),(.62,zat(4.2)+1.6),(.5,zat(4.2)+1.65),(.02,zat(4.2)+1.7)],10 if c.lite else 20);stack(g,3.4,12.5,zat(12.5),1.5,1.4,.8,'gwork',2);stack(g,20,13.4,zat(13.4),.9,.7,.5,'gwork',1);stack(g,52,12,zat(12),1.1,.7,.5,'gwork',1)
    for x in(26,37,60):vent(g,x,8.8,zat(8.8),.2,.6)
    roofmake(c,g,'t2 roof',M)
# ---------------------------------------------------------------- office s40 + s127
def office(c):
    A,E=(-48.38,1388.93),(-32.34,1380.54);z=.30;M,L=fr(A,E,z);M=M.copy();pt=lambda p:tuple((M@Vector((*p,0)))[:2]);q=random.Random('office');H=8.6;Y='gyel';D='gyeld'
    # plan in the frame of the long front: x along the front, y into the block
    X1=18.1;YB=10.73;XS0,XS1=9.29,12.06;YS=12.7;TX=21.45;TY=2.29;YR=10.96
    def W(id,nm,a,b,mat,h):return Wall(c,f'{id} {nm}',pt(a),pt(b),z,mat,h)
    def deco(w,x0=0,x1=None,axes=(),plain=False):
        """red brick trim of the yellow fronts"""
        w.course('gtrim',4.22,.1,.02,x0,x1);w.course('gtrim',4.36,.08,.035,x0,x1);w.dentils('gtrim',4.62,.13,.1,.2,.05,x0,x1);w.course('gblack',4.76,.07,.075,x0,x1);w.course(Y,4.84,.1,.05,x0,x1)
        w.course('gtrim',7.78,.09,.02,x0,x1);w.course('gtrim',7.98,.09,.03,x0,x1);w.dentils('gtrim',8.12,.14,.1,.2,.06,x0,x1);w.course(Y,8.28,.2,.1,x0,x1)
    def ax(w,x,wd=1.25,cellar=True,up=True,lo=True,m='gtrim'):
        if lo:
            w.op(x,2.0,wd,2.1,.16,None,'std','gconc',Y);w.g.box('gterra',x-wd/2-.05,x+wd/2+.05,-.035,.02,1.32,1.86);n=3;[prism(w.g,'gblack',[(x+(k-1)*wd/3-.17,1.59),(x+(k-1)*wd/3,1.40),(x+(k-1)*wd/3+.17,1.59),(x+(k-1)*wd/3,1.78)],-.06,-.03) for k in range(n)]
            for d in(-1,0,1):w.g.box('gtrim',x+d*(wd/2+.07)-.055,x+d*(wd/2+.07)+.055,-.032,.02,4.0 if d else 4.115,4.22 if d else 4.35)
        if up:w.op(x,5.55,wd-.13,1.95,.16,None,'std','gconc',Y)
        if cellar:w.op(x,.12,.88,.68,.1,None,'cellar',None,Y,.2)
    f=W('s40','long front',(0,0),(X1,0),Y,H);AX=[1.66,4.6,7.55,10.5,13.5,16.45]
    for x in AX:ax(f,x)
    deco(f);f.course(Y,1.0,.12,.06)
    for x in(.32,X1-.32):f.strip('gtrim',x-.12,x+.12,4.95,7.75,.03)
    f.gutter(H+.02,-.40);f.pipe(.12,H,.1,-.14,-.40);f.pipe(X1-.12,H,.1,-.14,-.40);f.lamp(.55,7.0);f.lamp(X1-.55,7.0);f.done()
    w=W('s127','return',(X1,0),(X1,TY),Y,H);ax(w,1.1,1.0,False);deco(w);w.course(Y,1.0,.12,.06);w.gutter(H+.02,-.40,0,TY-.02);w.done()
    # tower with the portal; saddle roof, hipped at the back
    ZT=13.15;ZA=15.7;tw=TX-X1;tm=lambda zz:Y if zz<10.35 else 'grend'
    w=W('s127','tower front',(X1,TY),(TX,TY),tm,ZT);w.cuts=[10.35];m=tw/2;g=w.g;w.tri('grend',[(0,ZT),(tw,ZT),(m,ZA)])
    for d in(-.27,.27):w.op(m+d,12.05,.3,.85,.15,None);g.box('room',m+d-.14,m+d+.14,.2,.22,12.05,12.9);w.sill(m+d,12.05,.3,0,'gconc')
    pts=[(m-1.18,10.45)]+[(m-1.18+ (1.18-1.18*math.cos(t))*1.0,12.3+2.0*math.sin(t)) for t in[i/8*math.pi/2 for i in range(9)]];pts+= [(2*m-x,zz) for x,zz in pts[::-1][1:]];g.tube('grend',[(x,-.0,zz) for x,zz in pts],.03,5)
    for d in(-1,1):
        x=m+d*(tw/2-.27)
        for k,e in enumerate((.0,.05,.1)):g.box(Y,x-.27,x+.27,-.05-e,.02,9.85+k*.15,10.0+k*.15)
    g.box('room',m+1.05,m+1.17,-.004,.05,9.0,9.8);w.course('gconc',10.32,.08,.05)
    # portal
    pw,pd,hw=2.45,.85,.76;x0,x1=m-pw/2,m+pw/2;zs=2.7;R=2*hw;AP=[(m+hw,zs)]+[(m-hw+R*math.cos(t),zs+R*math.sin(t)) for t in[i/7*math.pi/3 for i in range(1,8)]]+[(m+hw-R*math.cos(t),zs+R*math.sin(t)) for t in[(7-i)/7*math.pi/3 for i in range(1,8)]];zt=3.75;za=5.15
    F=lambda pts,mt=Y,y=-pd:g.poly(mt,[(x,y,zz) for x,zz in pts])
    F([(x0,-.6),(m-hw,-.6),(m-hw,zs),(x0,zs)]);F([(m+hw,-.6),(x1,-.6),(x1,zs),(m+hw,zs)]);T=[(x1,zt),(m,za),(x0,zt)];right=[p for p in AP if p[0]>=m-.001];left=[p for p in AP if p[0]<=m+.001]
    def fan(o,P):[F([o,a,b]) for a,b in zip(P,P[1:])]
    fan((x1,zt),right);F([(x1,zs),(x1,zt),(m+hw,zs)]);fan((x0,zt),left[::1]);F([(x0,zs),(m-hw,zs),(x0,zt)]);F([(x1,zt),(m,za),AP[7]]);F([(m,za),(x0,zt),AP[7]])
    for a,b_ in zip([(m+hw,-.6)]+AP,AP+[(m-hw,-.6)]):g.poly(Y,[(a[0],-pd,a[1]),(b_[0],-pd,b_[1]),(b_[0],.12,b_[1]),(a[0],.12,a[1])])
    for x in(x0,x1):g.poly(Y,[(x,-pd,-.6),(x,0,-.6),(x,0,zt),(x,-pd,zt)])
    cz=AP;k=len(AP)
    for a,b_ in zip(AP,AP[1:]):
        v=lambda p,e:(p[0]+(p[0]-(m-hw if p[0]>m or (p[0]==m) else m+hw))*e,p[1]+(p[1]-zs)*e);prism(g,'gconc' if False else Y,[v(a,.01),v(a,.16),v(b_,.16),v(b_,.01)],-pd-.05,-pd+.02)
    for d in(-1,1):
        P,Q=(m+d*(pw/2+.18),zt-.22),(m,za+.03);prism(g,'gconc',[P,Q,(Q[0],Q[1]+.17),(P[0],P[1]+.17)][::d],-pd-.16,.0);prism(g,'gmoss',[(P[0]+d*.03,P[1]+.175),(Q[0],Q[1]+.175),(Q[0],Q[1]+.215),(P[0]+d*.03,P[1]+.215)][::d],-pd-.2,.0);g.box(Y,m+d*(pw/2-.12)-.2,m+d*(pw/2-.12)+.2,-pd-.07,-pd+.02,zs-.1,zs+.12)
    g.box('gconc',m-hw,m+hw,-pd-.45,.12,-.2,.12);g.box('gconc',m-hw-.2,m+hw+.2,-pd-.85,-pd-.4,-.4,-.03)
    w.holes.append((m,.1,2*hw,zs+R*.866-.1,hw*.9));y=.14;P=[(m-hw-.05,.1),(m+hw+.05,.1)]
    for d in(-1,1):
        for j in range(3 if c.lite else 5):n_=3 if c.lite else 5;a=m+d*(.02+(hw-.04)*j/n_);b_=m+d*(.02+(hw-.04)*(j+1)/n_);g.box('door',min(a,b_)+.003,max(a,b_)-.003,y,y+.05,.12,2.75)
        for zz in(.35,1.35,2.45):g.box('door',min(m+d*.03,m+d*hw),max(m+d*.03,m+d*hw),y-.03,y,zz,zz+.14)
    g.box('door',m-hw,m+hw,y-.05,y+.06,2.75,2.9);g.poly('glass',[(m-hw,y+.03,2.9),(m+hw,y+.03,2.9),(m+hw,y+.03,4.3),(m-hw,y+.03,4.3)]);g.poly('room',[(m-hw-.1,.35,0),(m+hw+.1,.35,0),(m+hw+.1,.35,4.4),(m-hw-.1,.35,4.4)])
    for x in(-.3,0,.3):g.box('door',m+x-.02,m+x+.02,y-.0,y+.05,2.9,4.1)
    w.done()
    cu=bpy.data.curves.new('sign','FONT');cu.body='Zentralbüro';cu.size=.34;cu.align_x='CENTER';cu.extrude=.004;o=bpy.data.objects.new('s127 lettering',cu);c.C.objects.link(o);o.data.materials.append(c.M['gsign']);o.matrix_world=w.M@Matrix.Translation((m,-.012,5.75))@Matrix.Rotation(math.pi/2,4,'X')
    w=W('s127','tower side',(TX,TY),(TX,YR),lambda zz:Y if zz<12.3 else 'grend',ZT);w.cuts=[12.3]
    for x in(3.4,5.3,7.2):
        w.op(x,1.7,1.05,2.1,.14,None,'std','gconc',Y);w.op(x,5.6,1.05,2.0,.14,None,'std','gconc',Y);w.op(x,9.5,1.05,2.2,.14,None,'std','gconc',Y);w.op(x,.12,.8,.6,.08,None,'cellar',None,Y,.2)
    for zz in(5.9,9.9):w.op(1.25,zz,.62,1.3,.1,None,'std','gconc',Y)
    w.course('gconc',12.28,.09,.05);w.course(Y,1.0,.12,.06);w.gutter(ZT-.42,-.40);w.pipe(w.L-.3,ZT-.42,.1,-.13,-.40);g=w.g;g.tube('iron',[(.8,.0,5.35),(.8,-.3,5.35)],.03,6);k=16 if c.lite else 28;C_=[(math.cos(j/k*6.2832),math.sin(j/k*6.2832)) for j in range(k)];g.add('gsign',[(x,-.62+.31*a_,5.35+.31*b_) for x in(.77,.83) for a_,b_ in C_],[tuple(range(k)),tuple(range(2*k-1,k-1,-1))]);g.tube('iron',[(.8,-.62+.33*a_,5.35+.33*b_) for a_,b_ in C_+C_[:2]],.045,6);w.done()
    w=W('s127','tower back',(TX,YR),(X1,YR),lambda zz:Y if zz<10.4 else 'grend',ZT);w.cuts=[10.4];w.op(m,5.2,.9,1.7,.1,None,None,'gconc',Y);w.g.box(D,m-.45,m+.45,.08,.12,5.2,6.9);w.course('gconc',10.38,.08,.04);w.gutter(ZT-.42,-.40);w.done()
    w=W('s127','tower west',(X1,YR),(X1,TY),'grend',ZT);w.gutter(ZT-.42,-.40);w.done(z0=H-.4)
    g=G();ov=.42;kx=(ZA-ZT)/(tw/2);e=ZT-ov*kx+.05;xm=X1+tw/2;yr=YR-2.1;a,b_=X1-ov,TX+ov;za=ZA+.1
    tiled(g,'gtile',(a,YR+ov,e),(a,TY-.45,e),(xm,TY-.45,za),(xm,yr,za),q);tiled(g,'gtile',(b_,TY-.45,e),(b_,YR+ov,e),(xm,yr,za),(xm,TY-.45,za),q);tiled(g,'gtile',(b_,YR+ov,e),(a,YR+ov,e),(xm,yr,za),(xm,yr,za),q)
    ridge(g,'gtile',(xm,TY-.45,za+.03),(xm,yr,za+.03));[ridge(g,'gtile',(x,YR+ov,e+.03),(xm,yr,za+.03)) for x in(a,b_)]
    for s in(-1,1):P,Q=(xm+s*(tw/2+ov),e-.03),(xm,za-.03);prism(g,'plank',[P,Q,(Q[0],Q[1]-.24),(P[0],P[1]-.24)][::s],TY-.42,TY-.36);g.poly('plank',[(xm+s*(tw/2+ov),TY-.42,e-.05),(xm,TY-.42,za-.05),(xm,TY,za-.05),(xm+s*(tw/2+ov),TY,e-.05)])
    # rear parts
    w=W('s127','rear',(X1,YR),(XS1,YR),lambda zz:D if zz<8.3 else 'grend',11.1);w.cuts=[8.3]
    for x in(1.7,4.4):
        w.op(x,1.7,1.25,2.1,.16,None,'std','gconc',D);w.op(x,5.3,1.25,2.1,.16,None,'std','gconc',D);w.op(x,8.85,.95,1.65,0,None,'std','gconc')
    w.course('gconc',8.28,.08,.04);w.gutter(11.1,-.36);w.pipe(.3,11.1,.1,-.13,-.36);w.done()
    ZS=11.9;w=W('s127','stair back',(XS1,YS),(XS0,YS),'grend',ZS);x=w.L/2
    w.op(x,.05,1.1,2.2,0,c.U.gate(1.1,2.2,'gbrown',0,1));w.g.box('gconc',x-.9,x+.9,-.9,0,-.5,.03);slab(w.g,'bitumen',[(x-1,-.95,2.6),(x+1,-.95,2.6),(x+1,0,2.75),(x-1,0,2.75)],.08,'gconc')
    for d in(-.72,0,.72):w.op(x+d,3.9,.5,1.7,0,None,'std','gconc')
    w.op(x,7.6,1.3,2.0,0,c.U.steel(1.3,2.0,4,4,0,'gcream'),None,'gconc');w.course(D,10.6,.35,.03);w.gutter(ZS,-.36);w.pipe(w.L-.15,ZS,.1,-.13,-.36);w.done()
    w=W('s127','stair east',(XS1,5.7),(XS1,YS),'grend',ZS);w.done();w=W('s127','stair west',(XS0,YS),(XS0,5.7),'grend',ZS);w.op(1.0,5.6,.5,1.2,0,None,'std','gconc');w.done()
    TF=14.0;TF0=5.45;w=W('s127','turret front',(XS0,TF0),(XS1,TF0),'grend',TF-.55);x=w.L/2;hw_=.55;g2=w.g;tp=[(x-hw_*1.05,11.35),(x-hw_*.85,12.05),(x-.2,12.55),(x,12.72),(x+.2,12.55),(x+hw_*.85,12.05),(x+hw_*1.05,11.35)]       # pointed opening in three lights
    for lo,hi,s in((-.62,-.24,0),(-.17,.17,1),(.24,.62,2)):P=[(x+lo,11.4),(x+hi,11.4)]+([(x+hi,12.3),(x,12.65),(x+lo,12.3)] if s==1 else [(x+hi,12.2),(x+hi-.12,12.05),(x+lo,11.5)] if s==0 else [(x+hi,11.5),(x+lo+.12,12.05),(x+lo,12.2)]);g2.poly('black',[(a_,-.012,zz) for a_,zz in P]);
    g2.tube('grend',[(a_,-.01,zz) for a_,zz in tp],.05,5);g2.box('gconc',x-.75,x+.75,-.09,.02,11.25,11.35);w.course('gconc',TF-.62,.09,.05);w.done(z0=10.2)
    for y0,x0_,x1_ in((8.0,XS1,XS0),):w=W('s127','turret back',(x0_,y0),(x1_,y0),'grend',TF-.55);w.done(z0=ZS-.2)
    for xx in(XS0,XS1):w=W('s127',f'turret side {xx}',(xx,8.0) if xx==XS0 else(xx,TF0),(xx,TF0) if xx==XS0 else(xx,8.0),'grend',TF-.55);w.done(z0=ZS-.1)
    for xx,yy,mt in((XS0+.2,TF0+.2,'gred'),(XS1-.2,TF0+.2,'grend'),(XS0+.2,7.75,'grend'),(XS1-.2,7.75,'grend')):g.box(mt,xx-.4,xx+.4,yy-.4,yy+.4,10.4,TF);g.box(mt,xx-.45,xx+.45,yy-.45,yy+.45,TF,TF+.13);g.box('gconc',xx-.42,xx+.42,yy-.42,yy+.42,TF+.13,TF+.2)
    g.box('bitumen',XS0+.05,XS1-.05,TF0+.05,7.95,TF-.75,TF-.6)
    e=ZS-.12;a,b_=XS0-.35,XS1+.35;xm2=(XS0+XS1)/2;zp=13.35;yt=8.02;yp=10.9
    tiled(g,'gtile',(a,YS+.35,e),(a,yt,e),(xm2,yt,zp),(xm2,yp,zp),q);tiled(g,'gtile',(b_,yt,e),(b_,YS+.35,e),(xm2,yp,zp),(xm2,yt,zp),q);tiled(g,'gtile',(b_,YS+.35,e),(a,YS+.35,e),(xm2,yp,zp),(xm2,yp,zp),q);ridge(g,'gtile',(xm2,yt,zp+.03),(xm2,yp,zp+.03));[ridge(g,'gtile',(v,YS+.35,e+.03),(xm2,yp,zp+.03)) for v in(a,b_)]
    # rendered attic storey beside the tower
    XM,YM=14.8,3.8;ZM=11.35;w=W('s127','attic front',(XM,YM),(X1,YM),'grend',ZM);w.op(1.5,10.45,.85,.75,0,None,'cellar' if False else None);w.g.box('room',1.08,1.92,.1,.14,10.45,11.2);w.g.box('wpaint',1.47,1.53,.05,.1,10.45,11.2);w.gutter(ZM-.02,-.33);w.done(z0=8.7)
    w=W('s127','attic west',(XM,YR),(XM,YM),'grend',ZM);w.done(z0=8.7);w=W('s127','attic back',(X1,YR+.0),(XM,YR+.0),'grend',ZM);w.done(z0=11.1)
    w=W('s127','low attic front',(XS1,8.2),(XM,8.2),'grend',11.05);w.done(z0=9.2);slab(g,'bitumen',[(XS1+.01,8.05,11.3),(XM-.01,8.05,11.3),(XM-.01,YR+.3,11.12),(XS1+.01,YR+.3,11.12)],.1,'plank')
    e=ZM-.1;zp=13.5;yp=(YM+YR)/2;xp=16.7;a=XM-.3;tiled(g,'gtile',(a,YM-.3,e),(X1,YM-.3,e),(X1,yp,zp),(xp,yp,zp),q);tiled(g,'gtile',(X1,YR+.3,e),(a,YR+.3,e),(xp,yp,zp),(X1,yp,zp),q);tiled(g,'gtile',(a,YR+.3,e),(a,YM-.3,e),(xp,yp,zp),(xp,yp,zp),q);ridge(g,'gtile',(xp,yp,zp+.03),(X1,yp,zp+.03));[ridge(g,'gtile',(a,v,e+.03),(xp,yp,zp+.03)) for v in(YM-.3,YR+.3)]
    stack(g,16.1,5.6,12.3,1.7,.75,.55,'grend',1)
    # back and end of the long wing
    w=W('s40','back',(XS0,YB),(0,YB),D,H)
    w.op(1.3,5.4,1.2,1.7,0,None,'std','gconc');w.op(1.3,2.0,1.0,1.7,0,None,'std','gconc')
    for x in(3.4,5.6,7.9):w.op(x,2.0,1.25,2.1,.16,None,'std','gconc',D);w.op(x,5.4,1.2,2.0,.16,None,'std','gconc',D);w.op(x,.12,.88,.68,.1,None,'cellar',None,D,.2)
    w.g.box('grend',.0,2.3,-.03,.01,4.9,5.35);w.course(D,4.62,.12,.05);w.course(D,8.2,.25,.09);w.gutter(H+.02,-.4);w.pipe(w.L-.2,H,.1,-.14,-.4);w.done()
    w=W('s40','west end',(0,YB),(0,0),Y,H);deco(w);w.course(Y,1.0,.12,.06)
    for x in(2.0,3.2):w.op(x,5.7,.5,1.2,.08,None,'std','gconc',Y);w.op(x,2.3,.5,1.2,.08,None,'std','gconc',Y)
    ax(w,4.6,1.0,True);w.op(8.2,5.55,1.1,1.95,.16,None,None,'gconc',Y);w.g.box(D,7.65,8.75,.07,.1,5.55,7.5);w.op(8.2,2.0,1.1,2.1,.16,None,None,'gconc',Y);w.g.box(D,7.65,8.75,.07,.1,2.0,4.1)
    for x in(.3,5.9,w.L-.3):w.strip('gtrim',x-.1,x+.1,4.95,7.75,.03)
    w.gutter(H+.02,-.4);w.done()
    # main roof
    o=.34;ZR=11.0;yy=YB/2;e=H+.02;x0,x1=4.8,13.3;tiled(g,'gmoss',(-o,-o,e),(X1+o,-o,e),(x1,yy,ZR),(x0,yy,ZR),q);tiled(g,'gmoss',(-o,YB+o,e),(-o,-o,e),(x0,yy,ZR),(x0,yy,ZR),q);tiled(g,'gmoss',(XS0,YB+o,e),(-o,YB+o,e),(x0,yy,ZR),(XS0,yy,ZR),q)
    zx=lambda x:e+(ZR-e)*(X1+o-x)/(X1+o-x1);zy=lambda y:e+(ZR-e)*(YB+o-y)/(YB+o-yy);tiled(g,'gmoss',(X1+o,-o,e),(X1+o,YM,e),(XM,YM,zx(XM)),(XM,YM,zx(XM)),q);g.poly('gmoss',[(XM,YM-.05,zx(XM)+.01),(XM,yy,zx(XM)+.01),(x1,yy,ZR+.01)])
    kq=yy+(YB+o-yy)*(ZR-zx(XM))/(ZR-e);g.poly('gmoss',[(x1,yy,ZR),(XM,yy,zx(XM)),(XM,kq,zx(XM))]);g.poly('gmoss',[(XS1,yy,ZR),(x1,yy,ZR),(XM,kq,zx(XM)),(XM,8.2,zy(8.2)),(XS1,8.2,zy(8.2))][::-1])
    ridge(g,'gmoss',(x0,yy,ZR+.03),(x1,yy,ZR+.03));[ridge(g,'gmoss',a,(b_,yy,ZR+.03)) for a,b_ in(((-o,-o,e+.03),x0),((-o,YB+o,e+.03),x0),((X1+o,-o,e+.03),x1))]
    ln=[(-o+.02,-o+.02),(X1+o-.02,-o+.02),(X1+o-.02,TY-.02)];g.sweep('plank',[(.0,H-.1),(.0,H),(-.33,H),(-.33,H-.1)],ln);g.sweep('plank',[(.0,H-.1),(.0,H),(-.33,H),(-.33,H-.1)],[(XS0-.02,YB+o-.02),(-o+.02,YB+o-.02),(-o+.02,-o+.02)])
    for x in(1.2,6.5,9,12.6):                                 # snow guard along the front eaves, two skylights
        pass
    sg=lambda y:e+(ZR-e)*(y+o)/(yy+o);[g.tube('iron',[(.8,.35,sg(.35)+h_),(X1-.6,.35,sg(.35)+h_)],.012,5) for h_ in(.1,.24)];[g.tube('iron',[(x,.35,sg(.35)),(x,.35,sg(.35)+.26)],.012,4) for x in[.8+i*(1.45 if c.lite else .725) for i in range(12 if c.lite else 24)]]
    for x in(8.0,14.0):y0,y1=1.5,2.1;slab(g,'zinc',[(x-.3,y0,sg(y0)+.12),(x+.3,y0,sg(y0)+.12),(x+.3,y1,sg(y1)+.12),(x-.3,y1,sg(y1)+.12)],.14)
    roofmake(c,g,'s40 roof',M)
# ---------------------------------------------------------------- slab t13
def t13(c,b):
    for k,w in enumerate(walls(c,b,12.9,'glight')):
        n=2 if w.L<16 else 6;p=w.L/n;gaps=[]
        for i in range(n):
            x=(i+.5)*p
            for f in range(4):
                zz=1.0+f*3.12
                if not w.free(x,zz+.4):continue
                if f==0 and k==2 and i==0:w.op(x,0,1.3,2.3,0,c.U.gate(1.3,2.3,'gbrown',.5));w.g.box('gconc',x-1.2,x+1.2,-1.2,0,2.55,2.7);gaps.append((x-.67,x+.67));continue
                w.op(x,zz,1.75,1.45,0,None,'std','gconc')
        w.plinth('gconc',.5,.05,gaps);w.course('gconc',12.6,.2,.04)
        if w.free(.3,3):w.pipe(.3,12.8)
        w.done()
    M,L=edge(b,0);r=loc(M,b);g=G();o=off(r,-.6);o=o if sum(o[k][0]*o[k-3][1]-o[k-3][0]*o[k][1] for k in range(4))>0 else o[::-1];n=4
    g.poly('gtar',[(*p,13.12) for p in o]);g.poly('plank',[(*p,12.9) for p in o[::-1]]);ringband(g,'gsteel',off(o,-.02),off(o,.1),12.86,13.16)
    cx,cy=[sum(p[i] for p in r)/4 for i in(0,1)];A=.06;g.box('glight',cx-1.6,cx+1.6,cy-1.9,cy+1.9,13.1,15.2,A);g.box('zinc',cx-1.8,cx+1.8,cy-2.1,cy+2.1,15.2,15.32,A);[vent(g,cx+dx,cy+dy,13.12,.18,.6) for dx,dy in((-3,5),(3,6),(3,-6),(-2.5,-7))];stack(g,cx-3,cy-4,13.12,1.3,.9,.5,'gred',2);roofmake(c,g,'t13 roof',M)
# ---------------------------------------------------------------- Protzen villa t32 and coach house t200
def t32(c,b):
    H=9.12;W=walls(c,b,H,'gvil');rz=dict(sill='gconc')
    def trim(w,ln=True):
        w.plinth('gvil',.38,.05);w.course('trim',1.72,.14,.10);w.course('trim',7.95,.1,.05);w.g.sweep('trim',[(-.03,8.45),(.05,8.45),(.08,8.6),(.2,8.72),(.42,8.82),(.42,9.0),(-.03,9.0)],[(-.0,0),(w.L,0)]);w.gutter(9.14,-.54)
    f,s,g_,n=W
    # street front: 1974 photo; left end is next to the factory
    def pair(w,x,ww=1.35,lo=True,kel=True):
        w.op(x,5.65,ww,1.95,0,None,'std','gconc')
        if lo:w.op(x,2.45,ww,2.15,0,None,'std','gconc')
        if kel:w.op(x,.45,min(ww,.95),.85,0,None,'cellar')
    pair(f,2.6,1.55);pair(f,6.0,1.1);f.op(10.0,5.5,2.6,2.3,0,None,'std','gconc');pair(f,13.6,1.3);pair(f,17.2,1.5);f.strip('gvil',7.9,8.2,1.8,8.4,.08);f.strip('gvil',11.8,12.1,1.8,8.4,.08)
    f.op(10.0,1.0,1.3,2.9,0,c.U.gate(1.3,2.9,'gbrown',.7));g=f.g
    for k in range(5):g.box('gconc',8.9,11.1,-1.1-.3*(4-k),-.0,-.5+.0*k,.2*(k+1)-.02) if False else g.box('gconc',9.0,11.0,-.9-.3*(5-k),-.9-.3*(4-k),-.5,.2*(k+1)-.02)
    g.box('gconc',9.0,11.0,-.9,.0,-.5,.98);slab(g,'bitumen',[(8.7,-1.5,4.15),(11.3,-1.5,4.15),(11.3,0,4.35),(8.7,0,4.35)],.14,'plank')
    for x in(8.95,11.05):g.tube('iron',[(x,-1.35,1.0 if False else -.2),(x,-1.35,4.0)],.045,8);g.tube('iron',[(x,-2.3,1.0),(x,-.95,1.95),(x,-.05,1.95)],.022,6);g.tube('iron',[(x,-2.3,1.0),(x,-2.3,.1)],.022,6)
    prism(g,'gsign',[(10.0,4.55),(10.42,4.97),(10.0,5.39),(9.58,4.97)],-.05,.0);cu=bpy.data.curves.new('sign','FONT');cu.body='WF';cu.size=.34;cu.align_x='CENTER';cu.extrude=.003;o=bpy.data.objects.new('t32 works sign',cu);c.C.objects.link(o);o.data.materials.append(c.M['black']);o.matrix_world=f.M@Matrix.Translation((10.0,-.055,4.86))@Matrix.Rotation(math.pi/2,4,'X')
    # factory side
    for x in(2.4,6.2,10.0):pair(s,x,1.2)
    # garden side with the polygonal bay
    for x in(1.6,3.6):pair(g_,x,1.15)
    for x in(16.5,18.5):pair(g_,x,1.15)
    pair(g_,6.6,.9);pair(g_,14.0,1.1);g_.strip('gvil',5.0,5.35,1.8,8.4,.09);g_.strip('gvil',15.1,15.45,1.8,8.4,.09);g_.op(10.3,5.65,1.9,1.95,0,None,'std','gconc') if False else None
    for x in(9.2,11.4):g_.op(x,5.75,1.0,1.85,0,None,'std','gconc')
    X=10.3;P=[(X-2.9,.0),(X-1.7,-1.9),(X+1.7,-1.9),(X+2.9,.0)];pt=lambda p:tuple((g_.M@Vector((*p,0)))[:2])
    for k in range(3):
        v=Wall(c,f't32 bay {k}',pt(P[k]),pt(P[k+1]),b['g']-34,'gvil',4.95)
        for x in((v.L/2,) if k!=1 else(v.L*.27,v.L*.73)):v.op(x,2.35,1.15,2.2,0,None,'std','gconc');v.op(x,.45,.9,.85,0,None,'cellar')
        v.plinth('gvil',.38,.05);v.course('trim',1.72,.12,.08);v.done()
    q=[(x,y,5.15) for x,y in P];cap=G();cap.sweep('trim',[(-.05,4.9),(.06,4.9),(.18,5.0),(.18,5.12),(-.05,5.12)],P);cap.poly('zinc',[(x,y,5.13) for x,y in[(P[0][0],.0),P[1],P[2],(P[3][0],.0)]]);cap.make('t32 bay roof',g_.M,c.M,0,c.C)
    # north-west side: blind but for two small windows
    for x in(3.4,9.0):n.op(x,5.9,.9,1.5,0,None,'std','gconc');n.op(x,2.6,.9,1.6,0,None,'std','gconc')
    for w in W:trim(w);w.pipe(.25,9.1,.1,-.2,-.54);w.done()
    M,L=edge(b,0);r=loc(M,b);R=[r[1],r[0],r[3],r[2]];O=off(R,-.5);g=G();e=9.05;zr=12.72;q=random.Random('t32');A,B,C,D=O;m0=((A[0]+D[0])/2,(A[1]+D[1])/2);m1=((B[0]+C[0])/2,(B[1]+C[1])/2);l=math.dist(m0,m1);k=5.6/l;p0=(m0[0]+(m1[0]-m0[0])*k,m0[1]+(m1[1]-m0[1])*k,zr);p1=(m1[0]-(m1[0]-m0[0])*k,m1[1]-(m1[1]-m0[1])*k,zr);v=lambda p:(*p,e)
    tiled(g,'gtile',v(A),v(B),p1,p0,q);tiled(g,'gtile',v(B),v(C),p1,p1,q);tiled(g,'gtile',v(C),v(D),p0,p1,q);tiled(g,'gtile',v(D),v(A),p0,p0,q);up=lambda p:(p[0],p[1],p[2]+.04);ridge(g,'gtile',up(p0),up(p1));[ridge(g,'gtile',up(v(a)),up(t)) for a,t in((A,p0),(D,p0),(B,p1),(C,p1))];g.poly('plank',[(*p,e-.05) for p in(D,C,B,A)])
    stack(g,p0[0]+1.2,p0[1]+.9,zr-.6,1.3,1.0,.55,'gred',3);stack(g,p1[0]-.6,p1[1]-.8,zr-.5,1.2,1.2,.55,'gred',3);roofmake(c,g,'t32 roof',M)
def t200(c,b):
    """single-pitch roof falling to the yard, high blind wall on the north-west (1974 and 2018 photos, survey)"""
    z=b['g']-34;r=b['ring'];lo,hi=5.45,8.75;BZ=[.95,1.6,2.05,4.1,4.75,5.6,6.3,7.0,7.75,8.4];bm=lambda zz:'gband' if any(a<=zz<=a+.075 for a in BZ) else 'gred'
    def rake(w,up):
        """wall top rises to the right (up) or to the left"""
        L=w.L;f=(lambda x:lo+(hi-lo)*x/L) if up else (lambda x:hi-(hi-lo)*x/L);Z=[lo]+[v for a in BZ for v in(a,a+.075) if lo<v<hi]+[hi]
        X=lambda zz:(zz-lo)/(hi-lo)*L if up else L-(zz-lo)/(hi-lo)*L;E=L if up else 0
        for a,e in zip(Z,Z[1:]):w.g.poly(bm((a+e)/2),[(X(a),0,a),(E,0,a),(E,0,e)]+([(X(e),0,e)] if e<hi-.01 else []))
        A,B=(0,f(0)),(L,f(L));prism(w.g,'gred',[A,B,(B[0],B[1]+.22),(A[0],A[1]+.22)],-.06,.3)
        a,e=(L*.62,L-.02) if up else(.02,L*.38);y=f(a if up else e);prism(w.g,'gred',[(a,f(a)+.2),(e,f(e)+.2),(e,9.32),(a,9.12)] if up else [(a,f(a)+.2),(e,f(e)+.2),(e,9.12),(a,9.32)],-.0,.34);prism(w.g,'gconc',[(a-.05,9.11 if up else 9.31),(e+.05,9.33 if up else 9.11),(e+.05,9.42 if up else 9.2),(a-.05,9.2 if up else 9.4)],-.06,.4)
    def mk(k,h):w=Wall(c,f't200 wall {k}',r[(k+1)%4],r[k],z,bm,h);w.cuts=[v for a in BZ for v in(a,a+.075)];return w
    w=mk(0,lo);rake(w,True)
    for x in(2.6,4.6):w.op(x,2.2,1.1,1.55,.16,c.U.steel(1.1,1.55,3,4,0,'gbrown'),None,'gconc','gred')
    w.g.box('enamel',1.0,1.25,-.03,-.0,2.45,2.68);w.g.box('enamel',6.6,6.95,-.03,0,2.5,2.7);w.course('gblack',5.1,.08,.03);w.g.tube('black',[(0.3,-.03,1.2),(7.7,-.04,6.6)],.012,5);w.done()
    w=mk(1,lo);w.op(4.6,0,2.8,3.1,.35,c.U.gate(2.8,3.1,'gbrown'),None,None,'gred');w.op(9.0,0,2.8,3.1,.35,c.U.gate(2.8,3.1,'gbrown'),None,None,'gred');w.steel(1.7,1.6,1.1,1.5,3,4,.15,'gconc','gred');w.op(11.9,0,1.1,2.2,.12,c.U.gate(1.1,2.2,'ggreen',0,1),None,None,'gred')
    for x in(4.6,9.0):w.steel(x,3.75,1.0,1.0,3,3,.12,'gconc','gred')
    w.gutter(lo+.05,-.42);w.pipe(.3,lo,.1,-.12,-.42);w.lamp(6.8,3.4);w.done()
    w=mk(2,lo);rake(w,False);w.op(2.9,5.2-.95,.7,.7,0,c.U.steel(.7,.7,2,2,0,hop=False),None,'gconc','gred');w.done()
    w=mk(3,hi);w.course('gblack',5.1,.08,.03);w.g.box('gred',.0,w.L,-.06,.3,hi,9.3);w.g.box('gconc',-.0,w.L,-.1,.36,9.3,9.4)
    for x in(.35,w.L/3,w.L*2/3,w.L-.35):w.strip(bm,x-.3,x+.3,-.6,8.5,.08)
    w.done()
    M,L=edge(b,1);R=loc(M,b);g=G();y=R[0][1];g_=(hi-lo)/y;f=lambda yy:lo+.2+g_*yy;slab(g,'bitumen',[(.31,-.36,f(-.36)),(L-.31,-.36,f(-.36)),(L-.31,y-.3,f(y-.3)),(.31,y-.3,f(y-.3))],.14,'plank');stack(g,9.5,4.6,f(4.6),1.3,.6,.5,'gred',1);roofmake(c,g,'t200 roof',M)
# ---------------------------------------------------------------- chimneys
def chimneys(c):
    G_=c.D['ground'];gz=lambda x,y:G_['z'][int((G_['n1']-y)/G_['step'])*G_['n']+int((x-G_['e0'])/G_['step'])]-34
    for k,(x,y,h) in enumerate(c.D['chimneys']):
        g=G();n=14 if c.lite else 40;r1,r0=(1.15,1.95) if h>40 else(.8,1.25);R=lambda z:r0+(r1-r0)*max(0,z)/h;s=max(1,h/57);zb=4.2 if h>40 else 2.6;m='gchim' if k!=1 else 'gred'
        a=max(8,n//5) if False else 8;lathe(g,m,0,0,[(R(0)+.62,-.8),(R(0)+.62,zb),(R(zb)+.12,zb+.55)],a,math.pi/8);lathe(g,'gconc',0,0,[(R(0)+.72,-.8),(R(0)+.72,.35),(R(0)+.6,.5)],a,math.pi/8)
        zc=h-2.6;P=[(R(zb+.4),zb+.4)]+[(R(zb+.4+(zc-zb-.4)*i/4),zb+.4+(zc-zb-.4)*i/4) for i in range(1,5)];lathe(g,m,0,0,P,n)
        lathe(g,m,0,0,[(R(zc),zc),(R(zc)+.1,zc+.05),(R(zc)+.1,zc+.3),(R(zc)+.02,zc+.35),(R(zc)+.02,h-1.3),(R(h)+.14,h-1.15),(R(h)+.14,h-.8),(R(h)+.26,h-.7),(R(h)+.26,h-.25),(R(h)+.12,h),(R(h)-.3,h),(R(h)-.3,h-2)],n);g.poly('black',[((R(h)-.3)*math.cos(j/n*6.2832),(R(h)-.3)*math.sin(j/n*6.2832),h-1.9) for j in range(n)])
        z=zb+2.2;st=3.4 if k else 2.1
        while z<zc-.5:lathe(g,'iron',0,0,[(R(z)-.01,z),(R(z)+.03,z),(R(z+.1)+.03,z+.1),(R(z+.1)-.01,z+.1)],n);z+=st
        for z in[zb+.6+i*(1.2 if c.lite else .4) for i in range(int((h-zb-1)/(1.2 if c.lite else .4)))]:t=R(z)+.05;g.tube('iron',[(-.2,-t+.05,z),(-.2,-t-.12,z),(.2,-t-.12,z),(.2,-t+.05,z)],.013,4)
        for a_ in(.5,3.6):g.tube('iron',[((R(h)+.2)*math.cos(a_),(R(h)+.2)*math.sin(a_),h-.4),((R(h)+.2)*math.cos(a_),(R(h)+.2)*math.sin(a_),h+1.3)],.018,4)
        t=R(0)+.62;w=t*math.cos(math.pi/8);g.box('gsteel',-.45,.45,-w-.04,-w+.05,.0,1.5);g.make(f'chimney {k}',Matrix.Translation((x,y,gz(x,y))),c.M,0,c.C,smooth=('gchim','gred','iron'))
    x,y=c.D['pale_chimney'];h=34;g=G();n=16 if c.lite else 24;R=lambda z:1.45-.2*z/h;lathe(g,'gpale',0,0,[(1.62,-.8),(1.62,1.0),(1.47,1.15)],n);k=9
    for i in range(k):a,e=1.1+(h-1.9)*i/k,1.1+(h-1.9)*(i+1)/k;lathe(g,'gpale',0,0,[(R(a),a),(R(e),e-.05),(R(e)-.02,e-.03),(R(e)-.02,e)],n)
    lathe(g,'gconc',0,0,[(R(h),h-.85),(R(h)+.14,h-.75),(R(h)+.14,h-.05),(R(h)+.05,h),(R(h)-.2,h),(R(h)-.2,h-1.5)],n);g.poly('black',[((R(h)-.2)*math.cos(j/n*6.2832),(R(h)-.2)*math.sin(j/n*6.2832),h-1.4) for j in range(n)])
    A=math.radians(200);C,S=math.cos(A),math.sin(A);T=lambda r,s,z:(r*C-s*S,r*S+s*C,z)
    for s in(-.2,.2):g.tube('iron',[T(R(0)+.2,s,2.4),T(R(h)+.22,s,h+.6)],.02,4)
    for i in range(int((h-2.6)/(.9 if c.lite else .3))):z=2.6+i*(.9 if c.lite else .3);g.tube('iron',[T(R(z)+.2,-.2,z),T(R(z)+.2,.2,z)],.011,4)
    for i in range(int((h-4)/(2.4 if c.lite else 1.2))):
        z=4+i*(2.4 if c.lite else 1.2);r=R(z)+.2;g.tube('iron',[T(r,-.2,z),T(r+.35,-.36,z),T(r+.68,-.2,z),T(r+.68,.2,z),T(r+.35,.36,z),T(r,.2,z)],.012,4);g.tube('iron',[T(r,0,z),T(r-.25,0,z)],.014,4)
    for s in(-.2,.2):g.tube('iron',[T(R(4)+.88,s,4),T(R(h)+.88,s,h-.4)],.01,4)
    g.tube('iron',[(.3,.9,h-.3),(.3,.9,h+2.6)],.02,4);g.make(f"chimney {len(c.D['chimneys'])}",Matrix.Translation((x,y,gz(x,y))),c.M,0,c.C)
def build(c):
    c.U=Units(c.M);full=set(c.ids)==set(IDS);one=dict(t29=t29,t31=t31,t2=t2,t13=t13,t32=t32,t200=t200)
    for i in c.ids:
        if i in one:one[i](c,c.B[i])
        elif i in HALL:hall(c,c.B[i])
        n=len(c.C.objects);print('NOTE',i,n,'objects')
    if 's40' in c.ids or 's127' in c.ids:office(c)
    if full:chimneys(c)
