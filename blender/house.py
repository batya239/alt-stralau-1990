"""Krachtstrasse 3-6A and 10A-14, about 1990. Evidence: 1990 aerial photos (outline, roof), early 1990s scrapbook p. 67/74, 2008 photo of nos. 14-10.
Layout of the fronts is simplified; nos. 3-6A are assumed to match; ornament is modelled after the photos, not measured."""
import bpy,math,random
from mathutils import Matrix,Vector
import geo
from geo import G
S=[2.45,6.05,9.65,13.3];TOP=17.0;RIDGE=20.1
R=lambda v:round(v,3)
class Win:
    """window units, built once per size and variant and then shared"""
    def __init__(s,mats):s.c={};s.M=mats
    def get(s,w,h,kind,var):
        RD=.6 if kind in('door','lstd') else 1.15;k=(R(w),R(h),kind,var)
        if k in s.c:return s.c[k]
        g=G();q=random.Random(str(k));p='wdark' if kind=='cellar' or(kind!='door' and var%6==5) else 'wpaint';y=.12
        def frame(m,x0,x1,z0,z1,y0,y1,t):
            g.box(m,x0,x0+t,y0,y1,z0,z1);g.box(m,x1-t,x1,y0,y1,z0,z1);g.box(m,x0+t,x1-t,y0,y1,z0,z0+t);g.box(m,x0+t,x1-t,y0,y1,z1-t,z1)
        def pane(x0,x1,z0,z1,yy):
            a,b=q.uniform(-.004,.004),q.uniform(-.004,.004);g.poly('glass',[(x0,yy+a,z0),(x1,yy+b,z0),(x1,yy-a,z1),(x0,yy-b,z1)])
        n=1 if w<.8 else 3 if w>1.5 else 2;zt=h*.67 if h>1.3 else h
        for deep in((0,1) if kind!='cellar' and not geo.LITE else(0,)):
            Y=y+.19*deep;frame(p,-w/2,w/2,0,h,Y,Y+.08,.05);cw=(w-.1)/n
            for i in range(1,n):g.box(p,-w/2+.05+i*cw-.03,-w/2+.05+i*cw+.03,Y-.012,Y+.08,.05,h-.05)
            if zt<h:
                g.box(p,-w/2+.05,w/2-.05,Y-.01,Y+.08,zt-.035,zt+.035)
                if not deep:g.box(p,-w/2+.03,w/2-.03,Y-.045,Y,zt-.02,zt+.022)
            for i in range(n):
                a=-w/2+.05+i*cw+.012;b=a+cw-.024
                for lo,up in(((.055,zt-.04,0),(zt+.04,h-.055,1)) if zt<h else((.055,h-.055,0),)) and [((.055,zt-.04) if zt<h else(.055,h-.055),0)]+([((zt+.04,h-.055),1)] if zt<h else[]):
                    z0,z1=lo;frame(p,a,b,z0,z1,Y+.012,Y+.055,.042);X0,X1=a+.042,b-.042
                    bars=(3 if X1-X0>.3 else 2) if up and not deep else 1
                    if kind=='door' and not up:g.box(p,X0,X1,Y+.022,Y+.045,z0+.04,z0+.62);g.box(p,X0+.05,X1-.05,Y+.01,Y+.03,z0+.12,z0+.54);z0+=.6
                    for j in range(bars):
                        u0=X0+(X1-X0)*j/bars;u1=X0+(X1-X0)*(j+1)/bars;pane(u0,u1,z0+.042,z1-.042,Y+.034)
                        if j:g.box(p,u0-.011,u0+.011,Y+.016,Y+.05,z0+.042,z1-.042)
                    if not up and not deep and n==2 and i==0:g.box('iron',b-.015,b+.0,Y-.0,Y+.012,(z0+z1)/2-.05,(z0+z1)/2+.05)
        if kind=='cellar':
            for i in range(1,8):x=-w/2+w*i/8;g.tube('iron',[(x,.05,-.0),(x,.05,h)],.008,6)
            for z in(h*.25,h*.75):g.box('iron',-w/2,w/2,.043,.057,z-.015,z+.015)
        g.poly('roomw',[(-w/2-.0,.2,0),(-w/2,RD,0),(-w/2,RD,h),(-w/2,.2,h)]);g.poly('roomw',[(w/2,.2,0),(w/2,RD,0),(w/2,RD,h),(w/2,.2,h)]);g.poly('room',[(-w/2,RD,-.0),(w/2,RD,0),(w/2,RD,h),(-w/2,RD,h)]);g.poly('roomw',[(-w/2,.2,h),(w/2,.2,h),(w/2,RD,h),(-w/2,RD,h)]);g.poly('roomw',[(-w/2,.2,0),(w/2,.2,0),(w/2,RD,0),(-w/2,RD,0)])
        def curtain(m,x0,x1,z0,z1,Y,amp=.022,fr=60,gather=0):
            nx=max(8,int((x1-x0)/(.05 if geo.LITE else .012)));ph=q.random()*6;V=[];nz=1 if geo.LITE else 6
            for j in range(nz+1):
                f=j/nz;z=z0+(z1-z0)*f;gx=gather*math.sin((1-f)*math.pi*.5)
                for i in range(nx+1):x=x0+(x1-x0)*i/nx;x=x+(gx*(x1-x) if gx>0 else gx*(x-x0)) ;V.append((x,Y+amp*math.sin(ph+i*(x1-x0)/nx*fr+math.sin(i*.09+ph)*1.4)*(1.1-.35*f),z))
            g.add(m,V,[(j*(nx+1)+i,j*(nx+1)+i+1,(j+1)*(nx+1)+i+1,(j+1)*(nx+1)+i) for j in range(nz) for i in range(nx)])
        v=var%6;a,b=-w/2+.01,w/2-.01
        if kind!='cellar':
            if v in(0,3,5):curtain('net',a,b,.02,h-.05,.44)
            if v in(1,4):curtain('net',a,b,.02,h*.62,.44)
            if v in(1,3):
                for x0,x1,s_ in((a,a+w*.26,-1),(b-w*.26,b,1)):curtain('drape' if var%2 else 'drape2',x0,x1,.0,h-.03,.50,.03,45)
            if v==4:g.box('drape',a,b,.40,.41,h*.72,h-.03)
            if v in(1,2) and h<2.2:
                for i in range(q.randint(1,3)):
                    x=q.uniform(a+.12,b-.12);g.tube('pot',[(x,.27+.0,.0),(x,.27,.1)],[.045,.06],10)
                    for j in range(6 if geo.LITE else 16):t=q.uniform(0,6.28);r=q.uniform(.04,.13);zz=q.uniform(.12,.32);g.poly('green',[(x,.26,.1),(x+r*math.cos(t)-.015,.26+.35*r*math.sin(t),zz),(x+r*math.cos(t)*1.3,.26+.4*r*math.sin(t),zz+.05),(x+r*math.cos(t)+.015,.26+.35*r*math.sin(t),zz)])
        me=bpy.data.meshes.new('window');V=[];F=[];I=[]
        ks=list(g.m)
        for i,m in enumerate(ks):
            n0=len(V);V+=g.m[m][0];F+=[tuple(x+n0 for x in f) for f in g.m[m][1]];I+=[i]*len(g.m[m][1]);me.materials.append(s.M[m])
        me.from_pydata(V,[],F);me.polygons.foreach_set('material_index',I)
        o=bpy.data.objects.new('tmp',me);bpy.context.scene.collection.objects.link(o)
        if geo.LITE:bpy.data.objects.remove(o);s.c[k]=me;return me
        b_=o.modifiers.new('b','BEVEL');b_.width=.003;b_.segments=1;b_.limit_method='ANGLE';b_.angle_limit=math.radians(60);b_.use_clamp_overlap=True
        dg=bpy.context.evaluated_depsgraph_get();m2=bpy.data.meshes.new_from_object(o.evaluated_get(dg));bpy.data.objects.remove(o);m2.name=f'window {kind} {k[0]}x{k[1]} {var}';s.c[k]=m2;return m2
def prism(g,m,P,y0,y1):
    n=len(P);g.add(m,[(x,y0,z) for x,z in P]+[(x,y1,z) for x,z in P],[tuple(range(n)),tuple(reversed(range(n,2*n)))]+[(i,n+i,n+(i+1)%n,(i+1)%n) for i in range(n)])
def band(g,m,cx,cz,r1,r2,a0,a1,y0,y1,n=20):
    for i in range(n):
        p,q=a0+(a1-a0)*i/n,a0+(a1-a0)*(i+1)/n;prism(g,m,[(cx+r1*math.cos(p),cz+r1*math.sin(p)),(cx+r2*math.cos(p),cz+r2*math.sin(p)),(cx+r2*math.cos(q),cz+r2*math.sin(q)),(cx+r1*math.cos(q),cz+r1*math.sin(q))],y0,y1)
def roof(g,a,b,c,d,q):g.poly('tileflat',[a,b,c,d]) if geo.LITE else g.tiles('tile',a,b,c,d,q)
class House:
    def __init__(s,name,M,mats,win,seed,coll):s.n=name;s.M=M;s.mats=mats;s.W=win;s.q=random.Random(seed);s.g=G();s.c=coll;s.k=0
    def put(s,w,h,x,y,z,kind='std',T=None):
        me=s.W.get(w,h,kind,s.q.randrange(6 if geo.LITE else 12));o=bpy.data.objects.new(f'{s.n} window',me);s.c.objects.link(o)
        L=Matrix.Translation((x,y,z)) if T is None else T@Matrix.Translation((x,y,z));o.matrix_world=s.M@L;return o
    def sill(s,x,z,w,y=0,m='trim'):
        s.g.add(m,[(x-w/2-.09,y-.13,z-.09),(x+w/2+.09,y-.13,z-.09),(x+w/2+.09,y+.1,z-.09),(x-w/2-.09,y+.1,z-.09),(x-w/2-.09,y-.13,z-.035),(x+w/2+.09,y-.13,z-.035),(x+w/2+.09,y+.1,z),(x-w/2-.09,y+.1,z)],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]);s.g.box('zinc',x-w/2-.1,x+w/2+.1,y-.145,y+.1,z-.034,z-.03)
    def pillar(s,x,y,z0,z1,w=.22,m='trim'):
        for a,b,e in((z0,z0+.1,.04),(z0+.1,z0+.16,.02),(z0+.16,z1-.26,0),(z1-.26,z1-.22,.025),(z1-.22,z1-.12,.01),(z1-.12,z1-.06,.04),(z1-.06,z1,.07)):s.g.box(m,x-w/2-e,x+w/2+e,y-w/2-e,y+w/2+e,a,b)
    def parapet(s,path,z,m='trim',orn=True):
        s.g.sweep(m,[(-.13,z),(0,z),(.045,z+.03),(.045,z+.1),(.01,z+.14),(.01,z+.8),(.03,z+.83),(.06,z+.87),(.06,z+.93),(-.17,z+.93),(-.17,z+.86),(-.13,z+.83)],path);s.g.sweep('zinc',[(-.18,z+.931),(.075,z+.931),(.075,z+.938),(-.18,z+.945)],path)
        if not orn:return
        for a,b in zip(path,path[1:]):
            l=math.dist(a,b)
            if l<.4:continue
            u=((b[0]-a[0])/l,(b[1]-a[1])/l);n=(u[1],-u[0]);wn=24 if geo.LITE else 90;P=lambda t,o,zz:(a[0]+u[0]*t+n[0]*o,a[1]+u[1]*t+n[1]*o,zz)
            if l>1:s.g.tube(m,[P(.12+(l-.24)*i/wn,.014,z+.60+.035*math.sin((l-.24)*i/wn*2*math.pi/.34)) for i in range(wn+1)],.014,3 if geo.LITE else 6);s.g.tube(m,[P(.12+(l-.24)*i/wn,.012,z+.52+.035*math.sin((l-.24)*i/wn*2*math.pi/.34)) for i in range(wn+1)],.009,3 if geo.LITE else 6)
            k=max(1,int(l/.19))
            for i in range(k):
                t=(i+.5)*l/k;p=[P(t-.05,.0,0),P(t+.05,.0,0),P(t+.05,.045,0),P(t-.05,.045,0)];s.g.add(m,[(v[0],v[1],zz) for zz in(z+.16,z+.27) for v in p],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
    def flowers(s,x0,x1,y,z):
        g=s.g;q=s.q;g.box('pot',x0,x1,y-.17,y,z-.02,z+.15);g.box('soil',x0+.01,x1-.01,y-.16,y-.01,z+.14,z+.152)
        for i in range(int((x1-x0)*70)):
            x,yy=q.uniform(x0+.03,x1-.03),y-q.uniform(.02,.15);t=q.uniform(0,6.28);l=q.uniform(.06,.22);dx,dy=math.cos(t)*l*.6,math.sin(t)*l*.5;zz=z+.15;g.poly('green',[(x,yy,zz),(x+dx*.6-.018,yy+dy*.6,zz+l*.7),(x+dx,yy+dy,zz+l*(.9 if q.random()<.7 else .1)),(x+dx*.6+.018,yy+dy*.6,zz+l*.7)])
    def recess(s,x0,x1,z0,z1,doors,col,d=1.35):
        """inside of a loggia: back wall with a door and a window, painted by the tenant"""
        g=s.g;H=[];w=x1-x0
        if doors==2:H=[(x0+w*.27,z0+.06,.92,2.42,0),(x0+w*.72,z0+.8,1.08,1.68,0)]
        else:H=[(x0+w*.5,z0+.06,.98,2.42,0)]
        g.wall(x0,x1,z0,z1,H,col,y=d,rev=.14)
        for a,z,W_,h,_ in H:s.put(W_,h,a,d,z,'door' if h>2 else 'lstd')
        if len(H)>1:s.sill(H[1][0],H[1][1],1.08,d,col)
        g.poly(col,[(x0,0,z0),(x0,d,z0),(x0,d,z1),(x0,0,z1)]);g.poly(col,[(x1,0,z0),(x1,0,z1),(x1,d,z1),(x1,d,z0)]);g.poly(col,[(x0,0,z1),(x0,d,z1),(x1,d,z1),(x1,0,z1)]);g.box('concrete',x0-.02,x1+.02,0.02,d,z0-.12,z0+.02)
    def loggia(s,c,z,w,jut):
        q=s.q;col=f'log{q.randrange(5)}' if q.random()<.62 else 'trim';x0,x1=c-w/2,c+w/2;h=3.12;s.holes.append((c,z,w,h,0));s.recess(x0,x1,z,z+h,2 if w>2.6 else 1,col)
        P=[(x0-.12,0),(x0-.12,-jut),(x1+.12,-jut),(x1+.12,0)];s.g.box('trim',x0-.08,x1+.08,-jut+.03,.0,z-.2,z+.02);s.g.sweep('trim',[(0,z-.24),(.05,z-.2),(.09,z-.1),(.045,z+.0),(-.1,z+.0),(-.1,z-.24)],P);s.parapet(P,z)
        for x in((x0-.02,x1+.02) if w>2.6 else(x0-.0,x1+.0)):s.pillar(x,-jut+.13,z+.94,z+h-.12)
        if w>2.6 and q.random()<.5:s.pillar(c,-jut+.13,z+.94,z+h-.12,.18)
        s.g.box('trim',x0-.10,x1+.10,-jut+.03,.0,z+h-.12,z+h+.3);s.g.sweep('trim',[(0,z+h-.14),(.03,z+h-.1),(.03,z+h+.05),(.07,z+h+.13),(-.1,z+h+.13),(-.1,z+h-.14)],P)
        if q.random()<.6:l=q.uniform(.8,min(2,w-.3));a=q.uniform(x0+.05,x1-l-.05);s.flowers(a,a+l,-jut-.075 if q.random()<.5 else -jut+.33,z+.72)
        if q.random()<.35:                                    # washing on a line
            yy=.35;zz=z+2.1;s.g.tube('black',[(x0,yy,zz),(c,yy,zz-.05),(x1,yy,zz)],.003,5);x=x0+.25
            while x<x1-.6:l=q.uniform(.3,.7);t=q.uniform(.5,.95);m=q.choice(['net','drape','drape2','net']);s.g.add(m,[(x+l*i/8,yy+.02*math.sin(i*1.7+j),zz-.03-t*j/3) for j in range(4) for i in range(9)],[(j*9+i,j*9+i+1,j*9+i+10,j*9+i+9) for j in range(3) for i in range(8)]);x+=l+q.uniform(.05,.3)
    def skirt(s,x0,x1,jut,z,rise=.85):
        g=s.g;e=jut+.36;a,b=x0-.42,x1+.42;i0,i1=x0+.12,x1-.12;zt=z+rise
        g.tiles('tile',(a,-e,z),(b,-e,z),(i1,-.02,zt),(i0,-.02,zt),s.q);g.tiles('tile',(a,0,z),(a,-e,z),(i0+.01,-.03,zt),(i0,-.0,zt),s.q);g.tiles('tile',(b,-e,z),(b,0,z),(i1,-.0,zt),(i1-.01,-.03,zt),s.q)
        for p,t in(((a,-e,z),(i0,0,zt)),((b,-e,z),(i1,0,zt))):
            P=[Vector(p).lerp(Vector(t),k/6)+Vector((0,0,.035)) for k in range(7)]
            for u,v in zip(P,P[1:]):g.tube('tile',[u,v.lerp(u,-.12)],[.075,.06],8)
        g.box('plank',a+.05,b-.05,-e+.04,0,z-.045,z-.005);g.sweep('trim',[(0,z-.06),(.0,z+.0),(-.03,z+.0),(-.03,z-.06)],[(a,0),(a,-e),(b,-e),(b,0)]);g.box('zinc',i0-.05,i1+.05,-.03,.01,zt-.02,zt+.06)
    def rail(s,path,z,h=.42):
        for k in(.05,h*.5,h):s.g.tube('iron',[(x,y,z+k) for x,y in path],.012,6)
        for a,b in zip(path,path[1:]):
            n=max(1,int(math.dist(a,b)/.9))
            for i in range(n+1):x,y=a[0]+(b[0]-a[0])*i/n,a[1]+(b[1]-a[1])*i/n;s.g.tube('iron',[(x,y,z-.1),(x,y,z+h)],.011,6)
    def oriel(s,c,z0,z1,plain):
        g=s.g;Q=[(c-1.85,0),(c-1.1,-1.0),(c+1.1,-1.0),(c+1.85,0)];s.solid=getattr(s,'solid',[])
        for i in range(3):
            p,q=Q[i],Q[i+1];l=math.dist(p,q);u=((q[0]-p[0])/l,(q[1]-p[1])/l);n=(u[1],-u[0]);T=lambda x,y,z,p=p,u=u,n=n:(p[0]+u[0]*x-n[0]*y,p[1]+u[1]*x-n[1]*y,z)
            w=1.62 if i==1 else .64;H=[(l/2,f+.86,w,2.02,0) for f in S[1:3]];g.wall(0,l,z0,z1,H,'up',rev=.2,frame=T)
            m4=Matrix(((u[0],-n[0],0,p[0]),(u[1],-n[1],0,p[1]),(0,0,1,0),(0,0,0,1)))
            for a,z,w_,h,_ in H:
                s.put(w_,h,a,0,z,'std',m4);V=[T(a+dx,y,zz) for zz in(z-.09,z-.02) for dx,y in((-w_/2-.08,-.11),(w_/2+.08,-.11),(w_/2+.08,.1),(-w_/2-.08,.1))];g.add('trim',V,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
                # surround
                for dx in(-w_/2-.075,w_/2+.075):V=[T(dx+ex,y,zz) for zz in(z,z+h+.1) for ex,y in((-.045,-.028),(.045,-.028),(.045,.02),(-.045,.02))];g.add('trim',V,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
        if not plain:
            for x in(c-1.02,c+1.02):                          # bead chains on the corner strips
                g.box('up',x-.075,x+.075,-1.035,-1.0,z0+.3,z1-.2)
                for k in range(int((z1-z0-1.3)/.09)):g.ball('trim',(x,-1.04,z0+.55+k*.09),.026,.026,.034,*((5,2) if geo.LITE else(8,4)))
                g.box('trim',x-.11,x+.11,-1.075,-1.0,z1-.62,z1-.2);g.ball('trim',(x,-1.08,z1-.4),.06,.045,.09)
            zc=S[2]+.33;P=[(c+.24*math.cos(t),-1.02,zc+.30*math.sin(t)) for t in[i/28*6.2832 for i in range(29)]];g.tube('trim',P,.034,8);g.ball('up',(c,-1.0,zc),.2,.045,.26,14,8)
            for d in(-1,1):                                   # garlands
                A=[(c+d*(.27+.52*t),-1.035,zc+.22-.30*math.sin(t*math.pi)*.9+.02) for t in[i/12 for i in range(13)]];g.tube('trim',A,[.022+.03*math.sin(i/12*math.pi) for i in range(13)],8);x=c+d*.8;g.tube('trim',[(x,-1.03,zc+.26),(x+d*.015,-1.035,zc+.02),(x-d*.01,-1.03,zc-.26)],[.028,.045,.016],8)
        for z,o in((z0,.09),(S[2]-.18,.05)):g.sweep('trim',[(-.05,z-.1),(.02,z-.1),(.03,z-.02),(o,z+.04),(o,z+.12),(.0,z+.17),(-.05,z+.17)],Q)
        n=9;ring=lambda f:[(c+(x-c)*(1-.62*f),y*(1-f)**.55*(1 if f<1 else 0),z0-.1-.95*(1-(1-f)**1.7)) for x,y in Q];V=[v for i in range(n+1) for v in ring(i/n)];g.add('up',V,[(i*4+j,i*4+j+1,(i+1)*4+j+1,(i+1)*4+j) for i in range(n) for j in range(3)])
        s.skirt(c-1.72,c+1.72,1.0,z1-.02,.8)
    def door(s,c,typ):
        g=s.g;w,h,r=1.56,3.3,.62;s.holes.append((c,.12,w,h,r));y=.34;top=h+.12;zt=2.52
        def fr(m,x0,x1,z0,z1,d0,d1):g.box(m,x0,x1,d0,d1,z0,z1)
        for x0,x1 in((-.78,-.70),(.70,.78),(-.47,-.41),(.41,.47)):fr('door',c+x0,c+x1,.12,zt,y-.02,y+.08)
        fr('door',c-.78,c+.78,zt-.07,zt+.07,y-.05,y+.08);fr('door',c-.8,c+.8,zt+.03,zt+.09,y-.09,y)
        for a,b in((-.70,-.47),(-.41,.41),(.47,.70)):
            fr('door',c+a,c+b,.14,zt-.07,y+.02,y+.06);W_=b-a
            for z0,z1 in((.26,.78),(.88,1.45)):fr('door',c+a+.05,c+b-.05,z0,z1,y-.004,y+.03);fr('door',c+a+.085,c+b-.085,z0+.04,z1-.04,y-.022,y+.0)
            k=2 if W_<.3 else 4
            for j in range(k):
                u0=a+.05+(W_-.1)*j/k;u1=a+.05+(W_-.1)*(j+1)/k-.02;g.poly('glass',[(c+u0,y+.012,1.6),(c+u1,y+.012,1.6),(c+u1,y+.012,2.32),(c+u0,y+.012,2.32)]);fr('black',c+u0,c+u1,1.6,2.32,y+.016,y+.019)
        fr('zinc',c-.38,c+.38,.16,.34,y+.0,y+.02);fr('iron',c+.30,c+.345,1.1,1.32,y-.01,y+.02);g.tube('iron',[(c+.32,y-.02,1.24),(c+.32,y-.06,1.24),(c+.21,y-.06,1.24)],.01,6)
        g.poly('room',[(c-.9,1.6,0),(c+.9,1.6,0),(c+.9,1.6,3.5),(c-.9,1.6,3.5)]);[g.poly('room',[(c+e,.42,0),(c+e,1.6,0),(c+e,1.6,3.5),(c+e,.42,3.5)]) for e in(-.8,.8)];g.poly('room',[(c-.9,.35,3.45),(c+.9,.35,3.45),(c+.9,1.6,3.45),(c-.9,1.6,3.45)]);g.poly('room',[(c-.9,.35,.05),(c+.9,.35,.05),(c+.9,1.6,.05),(c-.9,1.6,.05)])
        rad=(w*w/4+r*r)/(2*r);A=math.asin(w/2/rad);cz=top-rad;arc=lambda q_,n=16:[(c+(rad-q_)*math.sin(-A+2*A*i/n),cz+(rad-q_)*math.cos(-A+2*A*i/n)) for i in range(n+1)]
        P=arc(.05);g.poly('glass',[(x,y+.03,z) for x,z in P]+[(c+w/2-.05,y+.03,zt+.07),(c-w/2+.05,y+.03,zt+.07)]);g.poly('room',[(x,y+.35,z) for x,z in P]+[(c+w/2-.05,y+.35,zt+.07),(c-w/2+.05,y+.35,zt+.07)])
        for x in(-.45,-.15,.15,.45):fr('door',c+x-.013,c+x+.013,zt+.07,cz+math.sqrt(rad**2-x*x)-.03,y+.0,y+.05)
        band(g,'door',c,cz,rad-.06,rad+.01,math.pi/2-A,math.pi/2+A,y-.01,y+.07)
        # surround
        for d in(-1,1):
            x=c+d*1.0;g.box('plinth',x-.24,x+.24,-.2,.0,-.1,.62);g.box('trim',x-.2,x+.2,-.15,.0,.62,.7);g.box('trim',x-.16,x+.16,-.11,.0,.7,2.55);g.box('up',x-.1,x+.1,-.125,-.1,.85,2.4)
            for z,e in((2.55,.03),(2.62,.0),(2.72,.05),(2.8,.09)):g.box('trim',x-.16-e,x+.16+e,-.12-e,.0,z,z+.09)
        band(g,'trim',c,cz,rad+.02,rad+.2,math.pi/2-A,math.pi/2+A,-.1,.0);band(g,'trim',c,cz,rad+.16,rad+.25,math.pi/2-A,math.pi/2+A,-.15,.0)
        if typ:                                               # gabled hood with a face in a ring (no. 12)
            zb=3.0
            for d in(-1,1):
                a,b=(c+d*1.42,zb+.18),(c+d*.2,zb+1.12);dx,dz=b[0]-a[0],b[1]-a[1];l=math.hypot(dx,dz);n=(-dz/l*d,dx/l*d)
                for o0,o1,yy in((-.02,.1,.22),(.1,.17,.3)):prism(g,'trim',[(a[0]+n[0]*o0*-1*-1,a[1]+n[1]*o0),(b[0]+n[0]*o0,b[1]+n[1]*o0),(b[0]+n[0]*o1,b[1]+n[1]*o1),(a[0]+n[0]*o1,a[1]+n[1]*o1)],-yy,0)
                g.box('trim',c+d*1.2-.12,c+d*1.2+.12,-.2,0,2.88,3.2);g.ball('trim',(c+d*1.02,-.17,3.32),.07,.07,.09);g.ball('trim',(c+d*1.02,-.15,3.12),.08,.07,.15)
            prism(g,'trim',[(c-1.2,zb+.2),(c+1.2,zb+.2),(c,zb+1.15)],-.05,0)
            for x in(-.62,-.42,.42,.62):g.box('trim',c+x-.035,c+x+.035,-.09,0,top+.1,zb+1.05-abs(x)*.76)
            band(g,'trim',c,zb+1.28,.2,.31,0,6.2832,-.2,0,28);band(g,'trim',c,zb+1.28,.0001,.2,0,6.2832,-.1,0,20);f=(c,-.14,zb+1.26);g.ball('sculpt',f,.105,.075,.13,14,9);g.ball('sculpt',(c,-.213,zb+1.25),.02,.025,.04);g.ball('sculpt',(c,-.2,zb+1.185),.035,.02,.014);[g.ball('sculpt',(c+e*.045,-.2,zb+1.30),.03,.02,.012) for e in(-1,1)]
            for a in range(11):t=a/10*math.pi;g.ball('sculpt',(c+.12*math.cos(t),-.14,zb+1.31+.1*math.sin(t)),.05,.05,.05,8,5)
        else:                                                 # putti beside a scrolled shield (nos. 13, 14)
            for d in(-1,1):
                x=c+d*1.0;g.box('trim',x-.2,x+.2,-.24,0,2.89,2.97)
                for (dx,yy,z,a,b_,e) in((0,-.15,3.2,.1,.085,.17),(0,-.17,3.02,.12,.1,.09),(-.02*d,-.17,3.46,.075,.078,.088),(.1*d,-.14,3.24,.035,.04,.14),(-.1*d,-.17,3.27,.033,.04,.13),(-.06*d,-.22,3.02,.045,.075,.055),(.06*d,-.21,3.0,.045,.075,.055),(-.03*d,-.23,3.48,.02,.02,.02),(-.12*d,-.2,3.17,.03,.05,.04),(-.05*d,-.29,2.99,.04,.05,.04),(.07*d,-.28,2.98,.04,.05,.04),(0,-.12,3.51,.085,.08,.07)):g.ball('sculpt',(x+dx,yy,z),a,b_,e,12,8)
            zc=top+.42;P=[(c+.7*math.sin(-1.2+2.4*i/20),-.08,zc-.25+.62*math.cos(-1.2+2.4*i/20)) for i in range(21)];g.tube('trim',P,.055,8);g.ball('trim',(c,-.06,zc+.05),.2,.08,.25,14,8)
            for d in(-1,1):g.tube('trim',[(c+d*(.66+.12*math.cos(t)*(1-t/9)),-.09,zc-.05+.12*math.sin(t)*(1-t/9)) for t in[i*.45 for i in range(17)]],.028,7)
        g.box('stone',c-.86,c+.86,-.32,.36,-.12,.1);g.box('stone',c-.98,c+.98,-.58,-.3,-.2,-.02)
        x=c+1.36;g.box('enamel',x-.14,x+.14,-.03,-.005,2.1,2.32);g.box('black',c-1.42,c-1.28,-.035,0,1.35,1.75);s.numbers.append((x,2.14))
        g.box('black',x-.1,x+.1,-.1,0,2.44,2.5);g.ball('enamel',(x,-.12,2.42),.07,.07,.07)
    def gable(s,c,w,rise):
        g=s.g;y=-.13;b=TOP+.5;hw=w/2;hz=lambda z:hw*(1-(z-b)/rise);z0,z1=b+.25,b+1.62;T=b+rise;P=lambda q:g.poly('up',[(c+x,y,z) for x,z in q])
        P([(-hw,TOP-.6),(hw,TOP-.6),(hw,b),(-hw,b)]);h1=hz(z1);P([(-hw,b),(-.93,b),(-.93,z1),(-h1,z1)]);P([(.93,b),(hw,b),(h1,z1),(.93,z1)]);P([(-.93,b),(.93,b),(.93,z0),(-.93,z0)]);P([(-.17,z0),(.17,z0),(.17,z1),(-.17,z1)]);P([(-h1,z1),(h1,z1),(0,T)])
        for d in(-1,1):
            x=c+d*.55;s.put(.76,z1-z0,x,y,z0);s.sill(x,z0,.76,y)
            for e in(-.38,.38):g.poly('up',[(x+e,y,z0),(x+e,y+.2,z0),(x+e,y+.2,z1),(x+e,y,z1)])
            g.poly('up',[(x-.38,y,z1),(x-.38,y+.2,z1),(x+.38,y+.2,z1),(x+.38,y,z1)]);g.poly('up',[(c+d*hw,y,TOP-.6),(c+d*hw,.6,TOP-.6),(c+d*hw,.6,b),(c+d*hw,y,b)])
            a,e_=(c+d*(hw+.1),b-.06),(c,T+.08);l=math.dist(a,e_);n=((e_[1]-a[1])/l*d*1,-(e_[0]-a[0])/l*d*1);prism(g,'trim',[a,e_,(e_[0],e_[1]-.24),(a[0]-d*.14,a[1]-.05)],y-.12,y+.05)
            E0,E1=(c+d*(hw+.3),b-.22),(c,T+.16);A,B=(E0[0],-.42),(E0[0],3.4)
            if d<0:A,B=B,A
            g.tiles('tile',(A[0],A[1],E0[1]),(B[0],B[1],E0[1]),(E1[0],B[1],E1[1]),(E1[0],A[1],E1[1]),s.q)
        for x in(-.75,-.45,-.15,.15,.45,.75):g.box('trim',c+x-.045,c+x+.045,y-.05,y,z1+.2,min(z1+1.05,b+rise*(1-abs(x)/hw)-.45))
        g.sweep('trim',[(-.02,z1+.06),(.05,z1+.08),(.07,z1+.16),(-.02,z1+.18)],[(c-h1+.1,y),(c+h1-.1,y)]);g.ball('trim',(c,y-.05,T+.28),.1,.1,.13);n=10
        for i in range(n):g.tube('tile',[(c,-.44+3.8*i/n,T+.17),(c,-.44+3.8*(i+1.12)/n,T+.17)],[.1,.085],9)
    def front(s,L,pairs,gables,single=None,plain=False,num=()):
        g=s.g;g.zcut=[S[1]-.42];s.holes=[];s.numbers=[];q=s.q;W=[];C=[];OR=[]
        def win(x,z,w,h):W.append((x,z,w,h))
        def half(a,m,k,full=True):
            T=lambda d:a+m*d*k;wA,wC=3*k,2.1*k
            s.holes.append((T(2),S[0]+.95,wA,2.25,0));s.recess(T(2)-wA/2,T(2)+wA/2,S[0]+.1,S[0]+3.2,2,q.choice(['log0','log2','log3','trim']));g.sweep('trim',[(-.25,S[0]+.9),(.06,S[0]+.9),(.09,S[0]+.96),(-.25,S[0]+1.)],[(T(2)-wA/2-.05,0),(T(2)+wA/2+.05,0)]);g.box('up',T(2)-wA/2,T(2)+wA/2,.0,.22,S[0]+.0,S[0]+.93)
            s.loggia(T(2),S[1],wA,.55);s.loggia(T(2),S[2],wA,.55)
            for d in(1.3,2.8):win(T(d),S[3]+.75,1.02,1.65)
            for d in(-1.05,0,1.05):s.holes.append((T(5.55)+d,S[0]+.85,.66 if d else .9,1.85 if d else 2.35,0 if d else .42));s.put(.66 if d else .9,1.85 if d else 2.35,T(5.55)+d,0,S[0]+.85);s.sill(T(5.55)+d,S[0]+.85,.66 if d else .9)
            win(T(5.55),S[3]+.75,1.75,1.65);OR.append(T(5.55))
            win(T(8.7),S[0]+.85,1.08,1.95);s.loggia(T(8.7),S[1],wC,.75);s.loggia(T(8.7),S[2],wC,.75);win(T(8.7),S[3]+.75,1.02,1.65)
            s.skirt(T(2)-wA/2-.05,T(2)+wA/2+.05,.55,S[3]-.47);s.skirt(T(8.7)-wC/2-.05,T(8.7)+wC/2+.05,.75,S[3]-.47)
            s.rail([(T(2)-wA/2+.2,-.02),(T(2)-wA/2+.2,-.2),(T(2)+wA/2-.2,-.2),(T(2)+wA/2-.2,-.02)],S[3]+.42);s.rail([(T(5.55)-1.3,-.02),(T(5.55)-.9,-.4),(T(5.55)+.9,-.4),(T(5.55)+1.3,-.02)],S[3]+.42)
            for d in(1.3,2.8,5,6.1):C.append(T(d))
            if full:
                s.door(T(11),q_door.pop(0) if q_door else 0)
                for z in S[1:3]:win(T(11),z+.75,1.08,1.95)
                win(T(11),S[3]+.75,.95,1.55)
                for z in S:win(T(12.8),z+.8,1.08,1.6 if z==S[3] else 2.0)
                C.append(T(12.8));C.append(T(8.7))
        def middle(c,k):
            w=3.7*k
            for d in(-1,1):
                x=c+d*w*.27;win(x,S[0]+.8,1.08,2.0);C.append(x);win(x,S[3]+.75,1.02,1.65)
                for z in S[1:3]:s.holes.append((x,z+.1,1.0,2.6,0));s.put(1.0,2.6,x,0,z+.1,'door')
            P=[(c-w/2,0),(c-w/2,-1.22),(c+w/2,-1.22),(c+w/2,0)]
            for z in S[1:3]:
                g.box('trim',c-w/2+.04,c+w/2-.04,-1.18,0,z-.2,z);g.sweep('trim',[(-.05,z-.26),(.02,z-.24),(.08,z-.12),(.04,z),(-.1,z),(-.1,z-.26)],P);s.parapet(P,z)
                for d in(-1,0,1):s.pillar(c+d*(w/2-.13),-1.09,z+.94,z+3.0)
                g.box('trim',c-w/2+.03,c+w/2-.03,-1.17,0,z+3.0,z+3.42)
                if q.random()<.8:l=q.uniform(1,1.7);a=c-w/2+q.uniform(.2,w-l-.2);s.flowers(a,a+l,-1.30,z+.72)
                for d in(-1,1):g.tube('zinc',[(c+d*.05,-.06,z-.2),(c+d*.05,-.06,z-.35)],.03,8)
            s.skirt(c-w/2,c+w/2,1.22,S[3]-.44);s.rail([(c-w/2+.2,-.02),(c-w/2+.2,-.5),(c+w/2-.2,-.5),(c+w/2-.2,-.02)],S[3]+.42)
        q_door=list(num and num[1] or [])
        for a,w in pairs:k=w/31.1;half(a,1,k);half(a+w,-1,k);middle(a+w/2,k)
        if single:half(single[0],single[2],single[1]/10,False)
        for x,z,w,h in W:s.holes.append((x,z,w,h,0));s.put(w,h,x,0,z);s.sill(x,z,w)
        for x in C:s.holes.append((x,.72,.95,1.18,0));s.put(.95,1.18,x,0,.72,'cellar');s.sill(x,.72,.95)
        g.wall(0,L,-.6,TOP,s.holes,lambda z:'gnd' if z<S[1]-.42 else 'up');del g.zcut
        for c in OR:s.oriel(c,S[1]-.12,S[3]-.42,plain)
        for c in gables:s.gable(c,5.2,3.9)
        # plinth, string courses, main cornice, gutter, pipes
        D=sorted(h[0] for h in s.holes if h[1]<.2);e=0
        for d in D+[L+1.24]:
            if d-1.24-e>.1:g.sweep('plinth',[(-.05,-.6),(.05,-.6),(.05,.5),(.0,.57),(-.05,.57)],[(e,0),(d-1.24,0)])
            e=d+1.24
        cut=sorted((h[0]-h[2]/2-.12,h[0]+h[2]/2+.12) for h in s.holes if h[1]<S[1]-.4<h[1]+h[3] or abs(h[1]-S[1])<.2)+[(L,L)];e=0
        for a,b in cut:
            if a-e>.05:g.sweep('trim',[(-.03,S[1]-.5),(.03,S[1]-.48),(.05,S[1]-.4),(.1,S[1]-.34),(.1,S[1]-.28),(-.03,S[1]-.2)],[(e,0),(a,0)])
            e=max(e,b)
        for z in(S[3]+.3,):g.sweep('trim',[(-.02,z),(.05,z+.02),(.05,z+.07),(-.02,z+.1)],[(0,0),(L,0)])
        g.sweep('trim',[(-.05,TOP-.62),(.03,TOP-.62),(.05,TOP-.52),(.05,TOP-.4),(.14,TOP-.34),(.2,TOP-.22),(.36,TOP-.16),(.36,TOP-.06),(.4,TOP),(-.05,TOP)],[(0,0),(L,0)])
        for i in range(int(L/.42)):x=.21+i*.42;g.box('trim',x-.07,x+.07,-.19,0,TOP-.36,TOP-.22)
        gx=sorted((c-2.75,c+2.75) for c in gables)+[(L,L)];e=0
        for a,b in gx:
            if a-e>.3:
                n=8;V=[(x,-.47-.075*math.cos(t),TOP+.06-.075*math.sin(t)) for x in(e+.02,a-.02) for t in[j/n*math.pi for j in range(n+1)]];g.add('zinc',V,[(j,j+1,n+2+j,n+1+j) for j in range(n)]);g.tube('zinc',[(e+.02,-.555,TOP+.065),(a-.02,-.555,TOP+.065)],.012,6)
                roof(g,(e,-.43,TOP-.0),(a,-.43,TOP-.0),(a,2.6,RIDGE),(e,2.6,RIDGE),q) if b-a or not gables else roof(g,(e,-.43,TOP),(a,-.43,TOP),(a,2.6,RIDGE),(e,2.6,RIDGE),q)
            if b>a:roof(g,(a,1.25,18.62),(b,1.25,18.62),(b,2.6,RIDGE),(a,2.6,RIDGE),q)
            e=b
        for x in(.22,L/2+2.35,L-.22):
            j=[(x,-.47,TOP),(x,-.47,TOP-.12),(x,-.12,TOP-.75),(x,-.1,TOP-1.0),(x,-.1,.55),(x,-.1,.1)];
            if any(abs(x-c)<2.75 for c in gables):continue
            g.tube('zinc',j,.052,12);g.tube('iron',[(x,-.1,1.6),(x,-.1,.05)],.06,12)
            for z in(2.6,5.2,8.2,11.2,14.2,15.8):g.tube('zinc',[(x,-.1,z),(x,-.1,z+.035)],.066,12);g.box('iron',x-.012,x+.012,-.1,.02,z+.005,z+.03)
        # loose cables along the string course, as on most old fronts
        for z in(S[1]-.55,):g.tube('black',[(L*i/60,-.025-.01*(i%2),z-.03*math.sin(i*1.9)**2) for i in range(61)],.007,5)
        for (x,z),t in zip(s.numbers,num[0] if num else()):
            cu=bpy.data.curves.new('no','FONT');cu.body=t;cu.size=.19;cu.align_x='CENTER';cu.extrude=.001;o=bpy.data.objects.new('house number '+t,cu);s.c.objects.link(o);o.data.materials.append(s.mats['black']);o.matrix_world=s.M@Matrix.Translation((x,-.034,z+.0))@Matrix.Rotation(math.pi/2,4,'X')
    def plainwall(s,L,m='yard'):
        g=s.g;n=max(1,int(L/2.75));H=[];b=L/n
        for i in range(n):
            x=(i+.5)*b
            for z in S:H.append((x,z+.8,1.1,1.9 if z<13 else 1.6,0))
            H.append((x,.75,.9,1.0,0))
        for x,z,w,h,_ in H:s.put(w,h,x,0,z,'cellar' if z<1 else 'std');s.sill(x,z,w)
        g.wall(0,L,-.6,TOP,H,m);g.sweep('trim',[(-.03,TOP-.4),(.04,TOP-.4),(.14,TOP-.16),(.3,TOP-.1),(.3,TOP),(-.03,TOP)],[(0,0),(L,0)]);g.sweep('plinth',[(-.05,-.6),(.04,-.6),(.04,.45),(-.05,.5)],[(0,0),(L,0)])
        g.tube('zinc',[(0,-.38,TOP+.03),(L,-.38,TOP+.03)],.07,10);g.tube('zinc',[(.3,-.3,TOP),(.3,-.1,TOP-.6),(.3,-.1,.1)],.05,10)
    def blank(s,L,m,i0=2.6,i1=2.6):
        g=s.g;g.poly(m,[(0,0,-.6),(L,0,-.6),(L,0,TOP+.3),(L-i1,0,RIDGE+.4),(i0,0,RIDGE+.4),(0,0,TOP+.3)]);Q=[(-.0,TOP+.28),(i0,RIDGE+.38),(L-i1,RIDGE+.38),(L,TOP+.28)]
        for a,b in zip(Q,Q[1:]):prism(g,'brick',[a,b,(b[0],b[1]+.09),(a[0],a[1]+.09)],-.04,.42)
        g.poly(m,[(L,.38,TOP-.4),(0,.38,TOP-.4),(0,.38,TOP+.3),(i0,.38,RIDGE+.4),(L-i1,.38,RIDGE+.4),(L,.38,TOP+.3)])
    def done(s):
        bv={k:.007 for k in('trim','plinth','stone','door','wpaint')};bv.update(brick=.01)
        return s.g.make(s.n,s.M,s.mats,bv,s.c)
