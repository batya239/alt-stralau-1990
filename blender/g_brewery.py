"""Engelhardt brewery (bottle tower t177, north wing t176, hall s864, works halls) and the palm kernel oil warehouse s936, 1 May 1990.
Evidence, estimates and inventions are listed in notes/brewery.md."""
import bpy,math,random
from mathutils import Matrix,Vector
import geo,mats,house
from geo import G
IDS=['t177','t176','s936','s864','t140','t141','t150','t149','t142','t143','t144']
WEB={}
def materials():
    d={}
    def tex(k,name,img,tint,size=1,rough=.88,bd=.008,dirt=.5,moss=0,metal=0):
        n='brewery '+name;d[k]=mats.simple(n,img,tint,size,rough,bd,0,dirt,moss,metal);WEB[n]=dict(k='tex',tex=img,tint=list(tint),size=size,rough=rough,metal=metal)
    def paint(k,name,col,under=(.16,.08,.045),wear=.5):
        n='brewery '+name;d[k]=mats.paint(n,col,under,wear,.55);WEB[n]=dict(k='flat',col=list(col),rough=.6,metal=0,op=1)
    def flat(k,name,col,rough=.8,metal=0):
        n='brewery '+name;d[k]=mats.flat(n,col,rough,metal);WEB[n]=dict(k='flat',col=list(col),rough=rough,metal=metal,op=1)
    tex('rb','red clinker','red_bricks_04',(1.75,1.25,1.75),.95);tex('rbd','sooty clinker','red_bricks_04',(1.15,.8,1.05),.95,dirt=.75)
    tex('cop','stone ledges','concrete_wall_007',(.72,.7,.76),1,.85,.005,.7);tex('yb','stock brick','yellow_brick',(.72,.62,.56),1,.9,.01,.65)
    tex('wb','warehouse brick','church_bricks_02',(.5,.37,.34),1,.9,.009,.8);tex('wbt','warehouse brick trim','church_bricks_02',(.6,.38,.32),1,.88,.008,.6)
    tex('sheet','fibre cement sheets','corrugated_iron_02',(1.5,1.45,1.6),1,.92,.02,.6,.3);tex('light','pale roof sheets','corrugated_iron_02',(4.3,4.1,4.4),1,.6,.015,.35);tex('dsheet','rusty sheets','corrugated_iron_02',(1.5,1.0,.75),1,.8,.02,.6)
    tex('conc','concrete','concrete_wall_007',(.8,.82,1.0),1,.9,.006,.6);tex('felt','pale roof felt','bitumen',(3.4,3.35,3.2),.35,.9,.01,.55);tex('tar','dark roof felt','bitumen',(.42,.41,.41),.35,.85,.01,.4)
    n='brewery render';d['rend']=mats.plaster(n,(.62,.56,.47),.7,True);WEB[n]=dict(k='plaster',tint=[.62,.56,.47],decay=.7,tex='grey_plaster_02',size=2.9)
    paint('steel','window steel',(.13,.15,.145));paint('sgreen','steel green',(.055,.10,.075));paint('gate','gate paint',(.075,.115,.115));paint('gateb','gate paint brown',(.07,.032,.02));paint('rust','rusty steel',(.10,.05,.03),(.16,.07,.03),.7)
    flat('gblk','glass blocks',(.17,.20,.19),.28);flat('pale','whitened pane',(.24,.25,.22),.6);flat('dark','missing pane',(.012,.012,.012),.9)
    n='brewery roof glass';d['rglass']=mats.flat(n,(.16,.21,.20),.22);WEB[n]=dict(k='flat',col=[.16,.21,.20],rough=.25,metal=0,op=1)
    return d
def fr(a,b,z):
    l=math.dist(a[:2],b[:2]);u=((b[0]-a[0])/l,(b[1]-a[1])/l);return Matrix(((u[0],-u[1],0,a[0]),(u[1],u[0],0,a[1]),(0,0,1,z),(0,0,0,1))),l
def ccw(r):
    r=[tuple(p[:2]) for p in r];return r if sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(r,r[1:]+r[:1]))>0 else r[::-1]
def inset(r,d):
    O=[]
    for i,p in enumerate(r):
        a,b=r[i-1],r[(i+1)%len(r)];n=lambda s,t:((t[0]-s[0])/math.dist(s,t),(t[1]-s[1])/math.dist(s,t));u,v=n(a,p),n(p,b);k=(1-(u[0]*v[0]+u[1]*v[1]))/(u[0]*v[1]-u[1]*v[0]);O.append((p[0]-u[1]*d-u[0]*d*k,p[1]+u[0]*d-u[1]*d*k))
    return O
def loop(r):
    m=((r[0][0]+r[1][0])/2,(r[0][1]+r[1][1])/2);return [m]+list(r[1:])+[r[0],m]
def inside(x,y,P):
    c=False
    for a,b in zip(P,P[-1:]+P[:-1]):
        if (a[1]>y)!=(b[1]>y) and x<(b[0]-a[0])*(y-a[1])/(b[1]-a[1])+a[0]:c=not c
    return c
def ledge(z,o=.36,t=.16):return [(-.2,z-t-.08),(.06,z-t-.08),(.08,z-t),(o-.02,z-t+.015),(o,z-.035),(-.2,z)]
class Lib:
    """windows and gates, one mesh for each size, kind and variant"""
    def __init__(s,M):s.c={};s.M=M
    def get(s,w,h,kind,nx,nz,var,mat='steel'):
        k=(round(w,2),round(h,2),kind,nx,nz,var,mat)
        if k in s.c:return s.c[k]
        g=G();q=random.Random(str(k));L=geo.LITE;y=.11;a,b=-w/2,w/2
        def frame(m,x0,x1,z0,z1,y0,y1,t):g.box(m,x0,x0+t,y0,y1,z0,z1);g.box(m,x1-t,x1,y0,y1,z0,z1);g.box(m,x0+t,x1-t,y0,y1,z0,z0+t);g.box(m,x0+t,x1-t,y0,y1,z1-t,z1)
        if kind=='steel':                                       # rolled steel glazing, small panes, tilting vents
            frame(mat,a,b,0,h,y-.01,y+.05,.045);X=[a+.045+(w-.09)*i/nx for i in range(nx+1)];Z=[.045+(h-.09)*i/nz for i in range(nz+1)];t=.013
            for x in X[1:-1]:g.box(mat,x-t,x+t,y,y+.035,.045,h-.045)
            for z in Z[1:-1]:g.box(mat,a+.045,b-.045,y+.003,y+.032,z-t,z+t)
            for i in range(nx):
                for j in range(nz):
                    r=q.random();m='glass' if r<.945 else 'pale' if r<.992 else 'dark';e,f=q.uniform(-.004,.004),q.uniform(-.004,.004);yy=y+.018;g.poly(m,[(X[i],yy+e,Z[j]),(X[i+1],yy+f,Z[j]),(X[i+1],yy-e,Z[j+1]),(X[i],yy-f,Z[j+1])])
            if nx>=3 and nz>=3:                                 # vent frames
                for c in ([nx//2] if nx<6 else [nx//4,nx-1-nx//4]):frame(mat,X[c]-.02,X[c+1]+.02,Z[nz-2]-.02,Z[nz-1]+.02,y-.03,y+.0,.03)
        elif kind=='block':
            g.poly('gblk',[(a,y,0),(b,y,0),(b,y,h),(a,y,h)]);c=.4 if L else .2
            for i in range(1,round(w/c)):x=a+w*i/round(w/c);g.poly('conc',[(x-.009,y-.004,0),(x+.009,y-.004,0),(x+.009,y-.004,h),(x-.009,y-.004,h)])
            for i in range(1,round(h/c)):z=h*i/round(h/c);g.poly('conc',[(a,y-.006,z-.009),(b,y-.006,z-.009),(b,y-.006,z+.009),(a,y-.006,z+.009)])
            return s.done(g,k)
        elif kind=='bricked':
            g.poly('wbt' if mat=='wbt' else 'yb',[(a,y,0),(b,y,0),(b,y,h),(a,y,h)]);return s.done(g,k)
        elif kind=='gate':                                      # double leaf, sheet steel on a frame
            frame(mat,a,b,0,h,y-.03,y+.06,.09)
            for x0,x1 in((a+.09,-.012),(.012,b-.09)):
                g.box(mat,x0,x1,y,y+.03,.03,h-.09);frame(mat,x0,x1,.03,h-.09,y-.03,y,.08)
                for z in(h*.36,h*.68):g.box(mat,x0+.08,x1-.08,y-.028,y,z-.04,z+.04)
                g.box('iron',x0+.02 if x0<0 else x1-.10,x0+.10 if x0<0 else x1-.02,y-.05,y-.03,h*.2,h*.2+.12);g.box('iron',x0+.02 if x0<0 else x1-.10,x0+.10 if x0<0 else x1-.02,y-.05,y-.03,h*.8,h*.8+.12)
            g.box('iron',-.05,.05,y-.07,y-.03,1.0,1.18);g.poly('dark',[(a,y+.07,0),(b,y+.07,0),(b,y+.07,h),(a,y+.07,h)]);return s.done(g,k)
        elif kind=='slide':                                     # sliding gate of ribbed sheets hanging on a rail in front of the wall
            n=int(w/.3)
            for i in range(n):x=a-.1+(w+.2)*i/n;g.box(mat,x,x+(w+.2)/n-.02,-.09,-.05,.03,h+.1)
            g.box(mat,a-.12,b+.12,-.075,-.04,.02,h+.12)
            for z in(.12,h*.5,h-.02):g.box(mat,a-.12,b+.12,-.115,-.09,z-.05,z+.05)
            g.box('iron',a-.3,b+w*.95,-.12,-.02,h+.16,h+.24)
            for x in(a+.3,0,b-.3):g.box('iron',x-.04,x+.04,-.13,-.1,h-.05,h+.2)
            g.poly('dark',[(a,.17,0),(b,.17,0),(b,.17,h),(a,.17,h)]);return s.done(g,k)
        elif kind=='entry':                                     # glazed doors beside the ramp
            frame(mat,a,b,0,h,y,y+.07,.06);n=nx
            for i in range(n):
                x0=a+.06+(w-.12)*i/n+.01;x1=a+.06+(w-.12)*(i+1)/n-.01;frame(mat,x0,x1,.03,h-.75,y+.01,y+.055,.075);g.box(mat,x0+.07,x1-.07,y+.02,y+.045,.1,.75);g.poly('glass',[(x0+.07,y+.03,.75),(x1-.07,y+.03,.75),(x1-.07,y+.03,h-.82),(x0+.07,y+.03,h-.82)]);g.poly('glass',[(x0,y+.03,h-.7),(x1,y+.03,h-.7),(x1,y+.03,h-.06),(x0,y+.03,h-.06)]);g.box(mat,x0-.02,x0+.02,y+.01,y+.05,h-.75,h-.06)
            g.box(mat,a+.05,b-.05,y,y+.06,h-.76,h-.68)
        r=.95;g.poly('room',[(a,r,0),(b,r,0),(b,r,h),(a,r,h)])
        for x in(a,b):g.poly('roomw',[(x,.2,0),(x,r,0),(x,r,h),(x,.2,h)])
        for z in(0,h):g.poly('room',[(a,.2,z),(b,.2,z),(b,r,z),(a,r,z)])
        return s.done(g,k)
    def done(s,g,k):
        me=bpy.data.meshes.new(f'window {k[2]} {k[0]}x{k[1]} {k[5]} {k[6]}');V=[];F=[];I=[]
        for i,m in enumerate(g.m):n0=len(V);V+=g.m[m][0];F+=[tuple(x+n0 for x in f) for f in g.m[m][1]];I+=[i]*len(g.m[m][1]);me.materials.append(s.M[m])
        me.from_pydata(V,[],F);me.polygons.foreach_set('material_index',I);s.c[k]=me;return me
class Face:
    """one wall: collects openings, then builds the plane"""
    def __init__(s,B,a,b,tag):s.B=B;s.M,s.L=fr(a,b,B.z);s.g=G();s.H=[];s.tag=tag;s.q=random.Random(B.i+tag)
    def free(s,x,z,d=2.2):
        if not 0<x<s.L:return False
        for e in(.35,d):
            p=s.M@Vector((x,-e,0))
            for r,top in s.B.near:
                if s.B.z+z<top and inside(p.x,p.y,r):return False
        return True
    def ground(s,x,o=1.2):
        p=s.M@Vector((x,-o,0));G_=s.B.D['ground'];a=(p.x-G_['e0'])/G_['step'];b=(G_['n1']-p.y)/G_['step'];i,j=int(a),int(b);a-=i;b-=j;n,z=G_['n'],G_['z'];return (z[j*n+i]*(1-a)+z[j*n+i+1]*a)*(1-b)+(z[(j+1)*n+i]*(1-a)+z[(j+1)*n+i+1]*a)*b-34-s.B.z
    def win(s,x,z,w,h,kind='steel',nx=2,nz=3,arch=0,mat='steel',y=0,sill='cop',var=3,hole=True):
        if hole and kind in('gate','slide') and z<.3:           # gates stand on the ground, which falls away from the building's reference level
            d=round(max(-1.2,min(0,s.ground(x))),1)
            if d<-.05:z,h=z+d,h-d
        me=s.B.lib.get(w,h,kind,nx,nz,s.q.randrange(var) if kind=='steel' else 0,mat);o=bpy.data.objects.new(f'{s.B.i} {s.tag} window',me);s.B.C.objects.link(o);o.matrix_world=s.M@Matrix.Translation((x,y,z))
        if hole:s.H.append((x,z,w,h,arch))
        if sill:s.g.add(sill,[(x-w/2-.05,y-.09,z-.09),(x+w/2+.05,y-.09,z-.09),(x+w/2+.05,y+.11,z-.09),(x-w/2-.05,y+.11,z-.09),(x-w/2-.05,y-.09,z-.03),(x+w/2+.05,y-.09,z-.03),(x+w/2+.05,y+.11,z+.005),(x-w/2-.05,y+.11,z+.005)],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
    def strip(s,prof,m,x0=0,x1=None,y=0):s.g.sweep(m,prof,[(x0,y),(s.L if x1 is None else x1,y)])
    def pipe(s,x,z1,z0=None,r=.055,m='zinc'):
        z0=s.ground(x,.2)+.05 if z0 is None else z0
        s.g.tube(m,[(x,-.12,z1),(x,-.12,z0)],r,6 if geo.LITE else 10);s.g.box(m,x-.13,x+.13,-.24,-.01,z1-.05,z1+.22)
        for i in range(1,int((z1-z0)/2.6)+1):s.g.box('iron',x-r-.015,x+r+.015,-.19,.0,z0+i*2.5,z0+i*2.5+.04)
    def lamp(s,x,z):s.g.tube('iron',[(x,0,z),(x,-.45,z+.15),(x,-.7,z+.05)],.022,6);s.g.tube('iron',[(x,-.7,z+.06),(x,-.7,z-.08)],[.05,.19],10);s.g.ball('enamel',(x,-.7,z-.09),.07,.07,.06,8,4)
    def done(s,z0,z1,mat,rev=.2,revmat=None,x0=0,x1=None):
        s.g.wall(x0,s.L if x1 is None else x1,z0,z1,s.H,mat,0,rev,revmat);s.make()
    def make(s):s.g.make(f'{s.B.i} {s.tag}',s.M,s.B.M,{k:.008 for k in('cop','wbt','conc')},s.B.C)
class Bld:
    def __init__(s,c,i,lib,ring=None):
        s.i=i;b=s.b=c.B[i];s.z=b['g']-34;s.ring=ccw(ring or b['ring']);s.M=c.M;s.C=c.C;s.D=c.D;s.lib=lib;s.H=b['eaves_h'];s.near=[]
        for o in c.D['buildings']:
            if o['id']!=i:s.near.append((RING.get(o['id'],o['ring']),o['g']-34+o['eaves_h']))
        s.q=random.Random(i);s.g=G();a,e=max(zip(s.ring,s.ring[1:]+s.ring[:1]),key=lambda p:math.dist(*p));s.R,_=fr(a,e,s.z);s.Ri=s.R.inverted()
    def face(s,a,b,tag):return Face(s,a,b,tag)
    def loc(s,p):v=s.Ri@Vector((p[0],p[1],s.z));return (v.x,v.y)
    def flat(s,m,ring,z):s.g.poly(m,[(*s.loc(p),z) for p in ring])
    def quad(s,u,v):                                            # bilinear position in the four-cornered outline, local
        r=s.ring;f=lambda k:(r[0][k]*(1-u)+r[1][k]*u)*(1-v)+(r[3][k]*(1-u)+r[2][k]*u)*v;return s.loc((f(0),f(1)))
    def lantern(s,c,rot,L,W,h,z,vents=0,curb=.45):
        """ridge rooflight: curb, wired glass on steel bars, tin ends, ventilator hats"""
        g=G();a,b=L/2,W/2
        for y0,y1 in((-b-.1,-b+.05),(b-.05,b+.1)):g.box('conc',-a-.1,a+.1,y0,y1,z-.1,z+curb)
        for x0,x1 in((-a-.1,-a+.05),(a-.05,a+.1)):g.box('conc',x0,x1,-b+.05,b-.05,z-.1,z+curb)
        zc=z+curb;zt=zc+h;n=max(2,round(L/(1.2 if geo.LITE else .6)))
        for e in(-1,1):
            for i in range(n):
                x0=-a+L*i/n;x1=-a+L*(i+1)/n;t=s.q.uniform(-.006,.006);V=[(x0,e*(b+.08),zc+.02),(x1,e*(b+.08),zc+.02+t),(x1,0,zt+t),(x0,0,zt)];g.poly('pale' if s.q.random()<.07 else 'rglass',V if e<0 else V[::-1])
            for i in range(n+1):
                x=-a+L*i/n;g.add('steel',[(x+d,e*(b+.1)*k,(zc if k else zt)+.02+q) for q in(0,.045) for k in(1,0) for d in(-.018,.018)],[(4,5,7,6),(0,1,5,4),(0,4,6,2),(1,3,7,5)])
        for x in(-a,a):g.poly('steel',[(x,-b-.05,zc),(x,b+.05,zc),(x,0,zt)])
        g.box('zinc',-a-.05,a+.05,-.09,.09,zt+.02,zt+.07)
        for i in range(vents):x=-a+L*(i+.5)/vents;g.box('zinc',x-.32,x+.32,-.28,.28,zt-.12,zt+.42);g.add('zinc',[(x-.5,-.45,zt+.5),(x+.5,-.45,zt+.5),(x+.5,.45,zt+.5),(x-.5,.45,zt+.5),(x-.5,0,zt+.74),(x+.5,0,zt+.74)],[(3,2,1,0),(0,1,5,4),(2,3,4,5),(1,2,5),(3,0,4)]);[g.box('iron',x+d-.02,x+d+.02,e-.02,e+.02,zt+.4,zt+.52) for d in(-.3,.3) for e in(-.26,.26)]
        g.make(f'{s.i} rooflight',s.R@Matrix.Translation((c[0],c[1],0))@Matrix.Rotation(rot,4,'Z'),s.M,0,s.C)
    def vent(s,c,z,h=.9,r=.16,m='zinc'):x,y=c;s.g.tube(m,[(x,y,z-.1),(x,y,z+h)],r,8);s.g.tube(m,[(x,y,z+h+.08),(x,y,z+h+.26)],[r*1.9,.03],10);[s.g.box('iron',x+d*r-.012,x+d*r+.012,y-.012,y+.012,z+h-.05,z+h+.1) for d in(-.8,.8)]
    def hut(s,c,rot,w,d,h,z,m='rend'):
        x,y=c;s.g.box(m,x-w/2,x+w/2,y-d/2,y+d/2,z-.1,z+h,rot);s.g.box('tar',x-w/2-.15,x+w/2+.15,y-d/2-.15,y+d/2+.15,z+h,z+h+.12,rot)
    def parapet(s,ring,z,o=.1,m='cop',th=.32,wall=None,down=.4):
        P=loop([s.loc(p) for p in ring]);s.g.sweep(m,[(-th-.06,z-.09),(o,z-.09),(o,z-.03),(-th-.06,z)],P)
        if wall:I=inset(ring,th);[s.g.poly(wall,[(*s.loc(b),z-down),(*s.loc(a),z-down),(*s.loc(a),z-.05),(*s.loc(b),z-.05)]) for a,b in zip(I,I[1:]+I[:1])]
    def finish(s):s.g.make(s.i+' roof',s.R,s.M,{'cop':.008,'conc':.01},s.C)
# --- bottle tower ---------------------------------------------------------------------------------------------------
Z1,Z2,Z3=23.8,27.6,30.0;ZW=18.5                                 # main ledge, two setbacks, wing parapet
FLO=[(4.9,2.2),(9.15,2.2),(13.75,2.3)]                          # sill and height of the window bands (photo 242)
def lesenes(f,c,z0,z1,wins,pw=.42,gap=.86):
    """group of three slits between four brick piers with stepped caps; wins=(z,h,kind)"""
    p=pw+gap
    for i in range(4):
        x=c+(i-1.5)*p;f.g.box('rb',x-pw/2,x+pw/2,-.34,.0,z0,z1);f.g.box('rbd',x-pw/2-.05,x+pw/2+.05,-.40,.0,z1,z1+.16);f.g.box('cop',x-pw/2-.03,x+pw/2+.03,-.37,.0,z0-.14,z0)
        f.g.add('rb',[(x-pw/2-.05,-.40,z1+.16),(x+pw/2+.05,-.40,z1+.16),(x+pw/2+.05,0,z1+.16),(x-pw/2-.05,0,z1+.16),(x-pw/2-.05,0,z1+.3),(x+pw/2+.05,0,z1+.3)],[(0,1,5,4),(1,2,5),(0,4,3)])
    for i in range(3):
        x=c+(i-1)*p
        for z,h,k in wins:
            if f.free(x,z+h*.4):f.win(x,z,gap-.06,h,k,2,max(3,round(h/.42)),sill='cop')
def tower(c,lib):
    B=Bld(c,'t177',lib);r=B.ring;i0=min(range(4),key=lambda i:math.dist(r[i],(103.2,1464.72)));r=B.ring=r[i0:]+r[:i0];S,E,N,W=[(r[i],r[(i+1)%4]) for i in range(4)]
    rows=[(19.2,2.35,'steel'),(14.7,2.35,'steel'),(10.2,2.35,'steel'),(6.6,1.9,'steel')]
    f=B.face(*S,'south')
    for k in(.155,.39,.625,.86):lesenes(f,f.L*k,6.3 if k<.5 else 6.1,22.3,rows)
    for x in(f.L*.39+2.55,f.L*.625-2.6):f.win(x,14.9,.95,1.6,'steel',2,4)
    f.pipe(f.L-.7,23.3);f.pipe(f.L*.5,23.3,6.2);f.done(-1.7,Z1-.1,lambda z:'rb')
    f=B.face(*E,'east');lesenes(f,3.9,4.75,22.3,[(4.9,17.2,'steel')]);x0=7.0
    band(f,x0,f.L+.02,[9.75,14.75]);
    for x in(9.7,14.3):lesenes(f,x,18.72,22.3,[(19.1,2.7,'steel')])
    f.strip(ledge(ZW,.26),'cop',x0);f.g.box('rbd',x0-.1,x0+.12,-.10,0,4.6,ZW-.2)
    f.win(3.6,1.25,4.2,2.65,'entry',5,1,mat='gate',sill=None)
    for x in(10,14.9):f.win(x,1.25,2.7,2.5,'slide',mat='gateb',sill=None)
    f.g.sweep('conc',[(-.02,-1.7),(.05,-1.7),(.05,1.1),(-.02,1.15)],[(.0,0),(f.L,0)])
    canopy(f,-.5,f.L+1.0,True);f.done(-1.7,Z1-.1,lambda z:'rb')
    f=B.face(*N,'north')
    for k in(.155,.39,.625,.86):lesenes(f,f.L*k,18.95,22.3,[(19.2,2.5,'steel')])
    f.done(16.5,Z1-.1,lambda z:'rb')
    f=B.face(*W,'west')
    for k in(.2,.53,.84):lesenes(f,f.L*k,18.95,22.3,[(19.2,2.5,'block')])
    for z in(18.8,16.75,14.1):f.strip(ledge(z,.22,.12),'cop')
    f.win(f.L*.2,14.25,4.9,2.25,'block',sill=None);f.H+=[(f.L*k,14.25,2.3,2.25,0) for k in(.5,.67)]
    for k in(.5,.67):f.win(f.L*k,14.25,2.3,2.25,'bricked',sill=None,hole=False,y=-.02,mat='yb')
    f.g.box('conc',.3,3.0,-1.0,0,18.86,18.98);                  # little steel balcony (photo 233)
    for z in(19.45,20.0):f.g.tube('iron',[(.3,0,z),(.3,-1,z),(3.0,-1,z),(3.0,0,z)],.02,6)
    for x in(.3,1.2,2.1,3.0):f.g.tube('iron',[(x,-1,18.9),(x,-1,20)],.018,6)
    f.done(-1.7,Z1-.1,lambda z:'rb')
    # setbacks
    P=[B.loc(p) for p in r];B.g.sweep('cop',ledge(Z1),loop(P));B.flat('tar',r,Z1-.03);R1=inset(r,1.7);R2=inset(r,2.5)
    for k,(n,t) in enumerate(((11,'s'),(7,'e'),(11,'n'),(7,'w'))):
        f=B.face(R1[k],R1[(k+1)%4],'setback '+t);p=(f.L-1.6)/n
        for i in range(n):f.win(.8+(i+.5)*p,Z1+.25,p-.5,1.15,'steel',4,3)
        for i in range(n+1):x=.8+i*p;f.g.box('rb',x-.2,x+.2,-.24,0,Z1-.05,Z1+1.75);f.g.box('rbd',x-.24,x+.24,-.28,0,Z1+1.75,Z1+1.88)
        if t=='w':                                              # steel frame of the roof sign, without letters
            for z in(Z1+1.5,Z1+2.9):f.g.tube('rust',[(.9,-1.0,z),(f.L-.9,-1.0,z)],.045,6)
            for i in range(8):x=1+(f.L-2)*i/7;f.g.tube('rust',[(x,0,Z1+3.2),(x,-1.0,Z1+2.9),(x,-1.0,Z1+1.5),(x,0,Z1+2.2)],.03,5)
        f.done(Z1-.1,Z2-.1,'rb');f=B.face(R2[k],R2[(k+1)%4],'top '+t);f.done(Z2-.1,Z3-.1,'rb')
    for R,z in((R1,Z2),(R2,Z3)):B.g.sweep('cop',ledge(z,.3),loop([B.loc(p) for p in R]));B.flat('tar' if z<Z3 else 'felt',R,z-.03)
    # low roof house seen in both aerial photos
    a,e=B.quad(.3,.5),B.quad(.72,.5);cx,cy=(a[0]+e[0])/2,(a[1]+e[1])/2;rot=math.atan2(e[1]-a[1],e[0]-a[0]);L=math.dist(a,e);B.g.box('dsheet',cx-L/2,cx+L/2,cy-2,cy+2,Z3-.1,Z3+1.0,rot);B.g.box('felt',cx-L/2-.3,cx+L/2+.3,cy-2.3,cy+2.3,Z3+1.0,Z3+1.14,rot)
    x,y=B.quad(.13,.5)                                          # lattice frame above the sign
    for dx in(-.45,.45):
        for dy in(-.45,.45):B.g.tube('iron',[(x+dx,y+dy,Z3-.05),(x+dx,y+dy,Z3+2.6)],.025,5)
    for z in(.9,1.9,2.55):B.g.tube('iron',[(x+dx,y+dy,Z3+z) for dx,dy in((-.45,-.45),(.45,-.45),(.45,.45),(-.45,.45),(-.45,-.45))],.02,5)
    B.vent(B.quad(.86,.3),Z3-.03,.7);B.finish()
def band(f,x0,x1,C,w=4.05,rows=FLO):
    """storeys drawn together by stone ledges; dark brick between the windows"""
    for z,h in rows:
        f.strip(ledge(z,.22,.12),'cop',x0,x1);f.strip(ledge(z+h+.16,.22,.12),'cop',x0,x1);X=[x0]
        for c in C:
            if f.free(c,z+h*.4):f.win(c,z,w,h,'steel',6,3,sill=None);X+=[c-w/2,c+w/2]
        X.append(x1)
        for a,b in zip(X[::2],X[1::2]):
            if b-a>.06:f.g.box('rbd',a+.01,b-.01,-.035,-.0,z+.001,z+h-.04)
def canopy(f,x0,x1,left):
    g=f.g;D=4.4;g.add('conc',[(x0,-D,3.95),(x1,-D,3.95),(x1,0,4.05),(x0,0,4.05),(x0,-D,4.12),(x1,-D,4.12),(x1,0,4.42),(x0,0,4.42)],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]);g.box('zinc',x0-.02,x1+.02,-D-.06,-D,3.93,4.16)
    n=max(2,round((x1-x0)/3.5))
    for i in range(n+1):x=x0+.3+(x1-x0-.6)*i/n;g.add('conc',[(x-.12,-D+.2,3.95),(x+.12,-D+.2,3.95),(x+.12,0,3.5),(x-.12,0,3.5),(x-.12,-D+.2,4.0),(x+.12,-D+.2,4.0),(x+.12,0,4.06),(x-.12,0,4.06)],[(3,2,1,0),(0,1,5,4),(1,2,6,5),(3,0,4,7)])
    a=max(.2,6.3 if left else 0)                                 # loading ramp
    g.box('conc',a,f.L if left else f.L-.5,-3.1,0,-1.7,1.2);g.box('iron',a-.02,f.L if left else f.L-.48,-3.14,-3.0,1.1,1.215)
    if left:
        for i in range(11):g.box('conc',1.0,6.29,-1.0-.3*i,-.7-.3*i if i else 0,-1.7,1.2-.17*i)
    for x in range(int(a)+2,int(f.L),4):g.box('black',x-.12,x+.12,-3.24,-3.1,.55,1.05)
def wing(c,lib):
    B=Bld(c,'t176',lib);r=[(134.26,1468.48),(141.91,1484.55),(111.31,1500.46),(107.49,1481.03)];B.ring=r;st=(110.95,1479.45)
    f=B.face(r[0],r[1],'east');band(f,0,f.L,[3.3,8.9,14.5]);f.win(3.3,1.25,2.7,2.5,'slide',mat='gateb',sill=None);f.win(9.2,1.25,2.7,2.5,'slide',mat='gate',sill=None);f.win(14.6,1.25,2.7,2.5,'slide',mat='gateb',sill=None);canopy(f,-.85,f.L+1.4,False);f.done(-1.7,ZW-.1,'rb')
    f=B.face(r[1],r[2],'north');n=6;p=f.L/n;band(f,0,f.L,[(i+.5)*p for i in range(n)])
    for i in range(n):
        x=(i+.5)*p
        if f.free(x,1.5,3):f.win(x,.2,3.0,3.1,'gate',mat='gate' if i%2 else 'gateb',sill=None) if i in(1,4) else f.win(x,1.3,3.2,1.9,'steel',5,3)
    f.pipe(.5,18);f.pipe(f.L-.5,18);f.lamp(p,4.2);f.lamp(p*4,4.2);f.done(-1.7,ZW-.1,'rb')
    f=B.face(r[2],r[3],'west');n=3;p=f.L/n;band(f,0,f.L,[(i+.5)*p for i in range(n)],rows=FLO[2:]);f.done(-1.7,ZW-.1,'rb')
    f=B.face(r[3],st,'stub');f.done(-1.7,ZW-.1,'rb')
    P=[B.loc(p) for p in(r[0],r[1],r[2],r[3],st)];B.g.sweep('cop',ledge(ZW,.26),P);u=Vector((.4142,-.9102));T=lambda p:(p[0]+.414*.45,p[1]-.91*.45)
    B.flat('felt',[T(r[0]),r[1],r[2],r[3],(110.95,1479.0)],ZW-.03);B.hut(B.quad(.86,.86),0,3.2,2.6,2.0,ZW-.03,'rb')
    for u_,v in((.12,.2),(.12,.35),(.3,.12),(.5,.12),(.8,.5),(.55,.7)):B.vent(B.quad(u_,v),ZW-.03,.8)
    B.finish()
# --- palm kernel oil warehouse ---------------------------------------------------------------------------------------
def warehouse(c,lib):
    B=Bld(c,'s936',lib);A,E,S,W=(472.79,1372.48),(515.14,1345.62),(507.81,1333.08),(465.59,1359.79);B.ring=[W,S,E,A];q=B.q;EA=17.15;g=B.g
    ROW=[(3.75,1.35),(6.45,1.35),(9.4,1.35),(12.15,1.35),(14.45,.85)]
    def pier(f,x,w,z0,z1,p=.14):f.g.box('wb',x-w/2,x+w/2,-p,0,z0,z1);f.g.box('wbt',x-w/2-.05,x+w/2+.05,-p-.05,0,z1-.3,z1-.12);f.g.box('wbt',x-w/2-.09,x+w/2+.09,-p-.09,0,z1-.12,z1)
    def corbel(f,x0,x1,z,d=.12):
        n=max(1,round((x1-x0)/.30))
        for i in range(n):x=x0+(x1-x0)*(i+.5)/n;f.g.box('wbt',x-.075,x+.075,-d,0,z-.26,z)
        f.g.box('wbt',x0,x1,-d,0,z,z+.1)
    def lintel(f,x,z,w,h,a=.16):
        n=5 if geo.LITE else 9;R=(w*w/4+a*a)/(2*a);cz=z+h-R;A_=math.asin(w/2/R)*1.08;house.band(f.g,'wbt',x,cz,R,R+.24,math.pi/2-A_,math.pi/2+A_,-.02,0,n)
    def cast(f,x,z,w,h,blind=False):
        f.win(x,z,w,h,'bricked' if blind else 'steel',2 if w<1.3 else 4,3 if h<1.2 else 4,arch=.16,sill='wbt',mat='wbt' if blind else 'steel');lintel(f,x,z,w,h)
    def gable_step(f,c,x0,x1,z):f.g.box('wb',x0,x1,-.02,.40,z[0],z[1]);f.g.box('cop',x0-.07,x1+.07,-.12,.47,z[1],z[1]+.12)
    def long(a,b,tag,water):
        f=B.face(a,b,tag);L=f.L;c0=L/2;P=(L-3.4-1.6)/8;C=[c0+s*(1.7+P*(k+.5)) for s in(-1,1) for k in range(4)]
        X=sorted([c0+s*(1.7+P*k) for s in(-1,1) for k in range(4)]);D=[.45]+X+[L-.45]
        for x in D:pier(f,x,.9 if x in(D[0],D[-1]) else .62,3.05,EA-.45)
        for j,x in enumerate(sorted(C)):
            for i,(z,h) in enumerate(ROW):
                for s in(-1,1):cast(f,x+s*.78,z,.86,h,q.random()<.05)
            for z in(5.7,11.35):corbel(f,x-P/2+.33,x+P/2-.33,z)
            corbel(f,x-P/2+.33,x+P/2-.33,EA-.75,.14)
            if water:
                for s in(-1,1):cast(f,x+s*.8,.9,.9,1.3)
            elif j%2:f.H.append((x,.05,2.0,2.55,.3));f.win(x,.05,2.0,2.55,'gate',mat='gateb',sill=None,hole=False);lintel(f,x,.05,2.0,2.55,.3)
            else:
                for s in(-1,1):cast(f,x+s*.8,.95,1.0,1.35)
        zz=[.1,3.75,6.45,9.4,12.15,14.75]
        for i,z in enumerate(zz):                               # hoist bay in the middle
            if water:
                f.H.append((c0,z,1.5,2.0,.2));f.win(c0,z,1.5,2.0,'gate',mat='rust' if i%2 else 'gateb',sill=None,hole=False);lintel(f,c0,z,1.5,2.0,.2)
                if i:f.g.box('plank',c0-1.0,c0+1.0,-1.0,0,z-.16,z-.08);[f.g.add('iron',[(c0+d-.03,0,z-.9),(c0+d+.03,0,z-.9),(c0+d+.03,-.95,z-.16),(c0+d-.03,-.95,z-.16),(c0+d-.03,0,z-.8),(c0+d+.03,0,z-.8),(c0+d+.03,-.85,z-.16),(c0+d-.03,-.85,z-.16)],[(0,1,2,3),(4,5,6,7),(0,3,7,4),(1,2,6,5)]) for d in(-.9,.9)]
            elif i==0:f.H.append((c0,.05,2.3,2.65,.35));f.win(c0,.05,2.3,2.65,'gate',mat='gate',sill=None,hole=False);lintel(f,c0,.05,2.3,2.65,.35)
            else:[cast(f,c0+s*.8,z,1.05,1.75) for s in(-1,1)]
        for z,o in((2.9,.17),(8.6,.17)):f.strip([(-.02,z-.12),(.06,z-.12),(o,z),(o,z+.09),(-.02,z+.16)],'wbt')
        f.strip([(-.02,-4 if water else -.6),(.08,-4 if water else -.6),(.08,.42),(-.02,.5)],'conc') if water else None
        for a_,b_ in((0,c0-2.3),(c0+2.3,L)):f.strip([(-.05,EA-.45),(.2,EA-.45),(.24,EA-.3),(.33,EA-.22),(.33,EA-.08),(-.05,EA-.04)],'wbt',a_,b_)
        # stepped gable over the middle
        house.band(f.g,'wbt',c0,EA-1.6,2.0,2.35,.35,math.pi-.35,-.2,0,10 if geo.LITE else 20)
        for w,z0,z1 in((2.3,EA-.2,EA+.75),(1.6,EA+.75,EA+1.45),(.85,EA+1.45,EA+2.1)):f.g.box('wb',c0-w,c0+w,-.08,.42,z0,z1);f.g.box('cop',c0-w-.06,c0+w+.06,-.16,.5,z1,z1+.1)
        for x in(X[1]-.0,X[6]):f.pipe(x+.42,EA-.4,.1 if not water else -.5)
        f.g.tube('zinc',[(.2,-.42,EA-.02),(c0-2.4,-.42,EA-.02)],.07,8);f.g.tube('zinc',[(c0+2.4,-.42,EA-.02),(L-.2,-.42,EA-.02)],.07,8)
        f.done(-4 if water else -.6,EA-.05,'wb');return f
    long(W,S,'land side',False);long(E,A,'water side',True)
    def gable(a,b,tag):
        f=B.face(a,b,tag);L=f.L;c0=L/2;X=[.55,c0-2.35,c0+2.35,L-.55];C=[(X[0]+X[1])/2,c0,(X[2]+X[3])/2];n=len(f.H)
        for i,x in enumerate(X):pier(f,x,1.1 if i in(0,3) else .7,3.05,15.9 if i in(0,3) else 16.9)
        for j,x in enumerate(C):
            for i,z in enumerate((3.75,6.45,9.4,12.15,14.6 if j!=1 else 15.2)):cast(f,x,z,1.0 if i else 1.05,1.75,q.random()<.08)
            if j==0:f.H.append((x,.05,2.4,2.55,.35));f.win(x,.05,2.4,2.55,'gate',mat='gate',sill=None,hole=False);lintel(f,x,.05,2.4,2.55,.35)
            else:cast(f,x,.9,1.5,1.55)
            hw=(X[j+1]-X[j])/2-.1;t=.62;R=hw/math.sin(t+.25);zz=(16.75 if j!=1 else 17.6);house.band(f.g,'wbt',x,zz-R,R,R+.34,math.pi/2-t-.2,math.pi/2+t+.2,-.2,0,8 if geo.LITE else 18)
        for z,o in((2.9,.17),(8.6,.17),(14.1,.1)):f.strip([(-.02,z-.12),(.06,z-.12),(o,z),(o,z+.09),(-.02,z+.16)],'wbt')
        f.done(-.8,EA-.05,'wb',x1=L)
        g=f.g=G();f.H=[]
        # steps
        T=[(0,1.35,18.35),(1.35,2.7,19.2),(2.7,4.0,20.05),(4.0,5.35,20.9)]
        for x0,x1,z in T:
            for s in(0,1):a0,a1=(x0,x1) if not s else(L-x1,L-x0);g.box('wb',a0,a1,.0,.42,EA-.05,z);g.box('cop',a0-.06 if x0 or s else a0-.1,a1+.06,-.1,.5,z,z+.11)
        x0,x1=5.35,L-5.35;zt=22.35;f.H=[(c0+s*.62,20.75,.72,1.15,.14) for s in(-1,1)];[f.win(c0+s*.62,20.75,.72,1.15,'steel',2,3,sill='wbt',hole=False) for s in(-1,1)];g.wall(x0,x1,EA-.05,zt,f.H,'wb',0,.2)
        for x in(x0,x1):g.poly('wb',[(x,0,EA),(x,.8 if zt else 0,EA),(x,.8,zt),(x,0,zt)])
        g.poly('wb',[(x1,.8,EA),(x0,.8,EA),(x0,.8,zt),(x1,.8,zt)]);w=(x1-x0)/2;m=8 if geo.LITE else 16;P=[(c0+w*math.cos(t),zt+.62*math.sin(t)) for t in[math.pi*i/m for i in range(m+1)]];house.prism(g,'wb',P,0,.8);P2=[(c0+(w+.12)*math.cos(t),zt+.74*math.sin(t)) for t in[math.pi*i/m for i in range(m+1)]]
        for i in range(m):house.prism(g,'cop',[P[i],P2[i],P2[i+1],P[i+1]],-.1,.88)
        corbel(f,x0,x1,20.35);corbel(f,x0,x1,zt+.02,.1);f.make();return f
    gs=gable(S,E,'south-east gable');gable(A,W,'north-west gable')
    # roof: two shallow slopes in pale felt and a dark raised middle with its own windows (aerial 1990, undated photo)
    La,Lg=fr(W,S,0)[1],fr(S,E,0)[1];c0,h1,h2=Lg/2,18.75,20.75
    for p,qv in(((0,-.4),(0,c0-2.75)),((0,Lg+.4),(0,c0+2.75))):V=[(.38,p[1],EA-.03),(La-.38,p[1],EA-.03),(La-.38,qv[1],h1),(.38,qv[1],h1)];g.poly('felt',V if p[1]<0 else V[::-1]);V=[(x,y,z-.1) for x,y,z in V];g.poly('plank',V[::-1] if p[1]<0 else V);g.box('zinc',.38,La-.38,p[1]-.02,p[1]+.02,EA-.14,EA+.0)
    for s in(-1,1):
        y=c0+s*2.75;f=B.face(*((W,S) if s<0 else(E,A)),'raised middle '+('land' if s<0 else 'water'));f.M=f.M@Matrix.Translation((0,c0-2.75,0));N=8
        for i in range(N):
            x=3.2+(f.L-6.4)*i/(N-1)
            for d in(-.42,.42):f.win(x+d,19.35,.62,.8,'steel',2,2,sill=None)
        f.g.box('cop',.4,f.L-.4,-.06,.0,18.62,18.92);f.done(18.6,h2,'dsheet',x0=.4,x1=f.L-.4)
        V=[(.3,y+s*.35,h2-.06),(La-.3,y+s*.35,h2-.06),(La-.3,c0,21.1),(.3,c0,21.1)];g.poly('tar',V if s<0 else V[::-1]);V=[(x,yy,z-.09) for x,yy,z in V];g.poly('plank',V[::-1] if s<0 else V);g.box('plank',.3,La-.3,y+s*.35-.02,y+s*.35+.02,h2-.16,h2-.05)
    for x in(9,21,37):B.vent((x,c0+(1.2 if x%2 else -1.2)),20.95,.6,.2)
    B.finish();conveyor(B,gs)
def conveyor(B,f):
    """grain intake at the south-east gable: something bright stands there in the 1990 aerial photo; shape after an undated photo"""
    g=G();x0,x1,y0,y1=1.2,4.4,-5.4,-2.4;zt=9.6;n=5 if geo.LITE else 8
    for x in(x0,x1):
        for y in(y0,y1):g.box('rust',x-.09,x+.09,y-.09,y+.09,-1.6,zt)
    for z in(3.4,6.5,9.5):
        for y in(y0,y1):g.box('rust',x0,x1,y-.06,y+.06,z-.12,z)
        for x in(x0,x1):g.box('rust',x-.06,x+.06,y0,y1,z-.12,z)
        g.box('plank',x0-.5,x1+.5,y0-.5,y1+.1,z,z+.05)
        P=[(x0-.5,y1,z),(x0-.5,y0-.5,z),(x1+.5,y0-.5,z),(x1+.5,y1,z)]
        for h in(.55,1.05):g.tube('rust',[(x,y,zz+h) for x,y,zz in P],.018,n)
        for x,y,_ in P+[((x0+x1)/2,y0-.5,0)]:g.tube('rust',[(x,y,z),(x,y,z+1.05)],.018,n)
    for z in(-.4,3.4,6.5):
        for y in(y0,y1):g.tube('rust',[(x0,y,z),(x1,y,z+3)],.025,n)
        for x in(x0,x1):g.tube('rust',[(x,y0,z),(x,y1,z+3)],.025,n)
    g.box('dsheet',x0+.4,x1-.4,y0+.4,y1-.4,9.55,11.6);g.add('dsheet',[(x0+.4,y0+.4,8.4+1.15),(x1-.4,y0+.4,9.55),(x1-.4,y1-.4,9.55),(x0+.4,y1-.4,9.55),(2.6,-4.1,7.6),(3.0,-4.1,7.6),(3.0,-3.7,7.6),(2.6,-3.7,7.6)],[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)])
    for a,b in(((2.1,-3.2,11.5),(7.2,.1,16.2)),((3.6,-3.4,11.3),(10.2,.1,13.1)),((2.8,-3.9,7.7),(2.8,-3.9,.4))):
        g.tube('rust',[a,b],.17,8 if geo.LITE else 14);P,Q=Vector(a),Vector(b)
        for i in range(1,5):p=P.lerp(Q,i/5);d=(Q-P).normalized()*.05;g.tube('rust',[p-d,p+d],.21,8 if geo.LITE else 14)
    g.make('s936 grain intake',f.M,B.M,0,B.C)
# --- hall s864 --------------------------------------------------------------------------------------------------------
# In 1990 its roof reached the tower and the wing; the gap in today's outline came with the conversion.
R864=[(70.09,1480.21),(82.13,1473.99),(103.2,1464.72),(110.82,1479.21),(107.49,1481.03),(111.31,1500.46),(110.2,1501.22),(87.1,1513.31)]
RING={'s864':R864}
def hall864(c,lib):
    B=Bld(c,'s864',lib,R864);r=R864;B.ring=r;H=13.98-B.z;B.R,_=fr(r[0],r[1],B.z);B.Ri=B.R.inverted()
    def works(a,b,tag,n,gates):
        f=B.face(a,b,tag);p=f.L/n
        for i in range(n+1):x=min(max(i*p,.3),f.L-.3);f.g.box('rbd',x-.3,x+.3,-.13,0,-1.7,H-.75);f.g.box('rbd',x-.36,x+.36,-.18,0,H-.75,H-.6)
        for i in range(n):
            x=(i+.5)*p
            if f.free(x,9):f.win(x,8.2,2.6,2.6,'steel',5,5,arch=.3,sill='rbd')
            if i in gates and f.free(x,1.5,4):f.win(x,.05,3.2,3.6,'gate',mat='gate',sill=None);f.g.box('conc',x-1.9,x+1.9,-.05,0,3.65,3.95);f.lamp(x,4.4)
            elif f.free(x,4):f.win(x,2.6,2.6,3.0,'steel',5,6,arch=.3,sill='rbd')
        f.strip([(-.02,H-.62),(.1,H-.6),(.16,H-.45),(.16,H-.36),(-.02,H-.3)],'rbd');f.g.box('rbd',0,f.L,-.07,0,-1.7,.7);f.strip(ledge(7.1,.16,.12),'rbd');f.pipe(p+.45,H-.8);f.done(-1.7,H-.05,'yb')
    works(r[7],r[0],'west',7,());works(r[6],r[7],'north',5,(1,3))
    for k in(0,1):f=B.face(r[k],r[k+1],f'south {k}');[f.win(x,9.2,1.3,1.6,'steel',3,4,arch=.15,sill='rbd') for x in[3+4.4*i for i in range(int(f.L/4.4))] if f.free(x,9.6)];f.done(-1.7,H-.05,'yb')
    # parapets only where the wall is free
    P=[B.loc(p) for p in(r[6],r[7],r[0],r[1],r[2])];B.g.sweep('cop',[(-.38,H-.09),(.09,H-.09),(.09,H-.03),(-.38,H)],P)
    n=len(P)
    for i in range(n-1):
        a,b=P[i],P[i+1];l=math.dist(a,b);u=((b[0]-a[0])/l,(b[1]-a[1])/l);m=(-u[1]*.34,u[0]*.34);B.g.poly('yb',[(b[0]+m[0],b[1]+m[1],H-.5),(a[0]+m[0],a[1]+m[1],H-.5),(a[0]+m[0],a[1]+m[1],H-.05),(b[0]+m[0],b[1]+m[1],H-.05)])
    T=[(p[0],p[1]) for p in r];T[3]=(111.2,1479.0);T[4]=(107.8,1480.9);T[5]=(111.6,1500.3);T[2]=(103.35,1464.9);B.flat('tar',T,H-.42)
    u=(.886,-.463);v=(-.463,-.886);W=lambda a,b:B.loc((87.1+u[0]*a+v[0]*b,1513.31+u[1]*a+v[1]*b));a,b=W(.3,18.6),W(31.2,18.6);rot=math.atan2(b[1]-a[1],b[0]-a[0]);cx,cy=(a[0]+b[0])/2,(a[1]+b[1])/2;L=math.dist(a,b)
    B.g.box('yb',cx-L/2,cx+L/2,cy-.19,cy+.19,H-.5,H+.25,rot);B.g.box('cop',cx-L/2,cx+L/2,cy-.26,cy+.26,H+.25,H+.33,rot)
    B.lantern(W(13.5,9.6),rot,19,4.2,2.0,H-.42,3);B.lantern(W(14.5,27.6),rot,19,4.2,2.0,H-.42,3)
    for a,b in((27,5),(26,14),(3,16),(28,24),(27,33)):B.vent(W(a,b),H-.42,1.0,.2)
    B.finish()
# --- works halls -------------------------------------------------------------------------------------------------------
def near_edge(r,p):return min(range(len(r)),key=lambda i:math.dist(((r[i][0]+r[(i+1)%len(r)][0])/2,(r[i][1]+r[(i+1)%len(r)][1])/2),p))
def hall(c,lib,i,wall,pil,bay,win,rows,gates=(),yard=None,plinth='rbd',top='cop',roof='tar',gate='gate',gsize=(3.4,3.6),gkind='gate',ground=0,pale=False,trim=True):
    """plain works hall: piers, steel windows, gates on the yard side, felt roof behind a low parapet"""
    B=Bld(c,i,lib);r=B.ring;H=B.H;ye=near_edge(r,yard) if yard else -1
    for k in range(len(r)):
        a,b=r[k],r[(k+1)%len(r)];f=B.face(a,b,f'wall {k}');n=max(1,round(f.L/bay));p=f.L/n
        if pil:
            for j in range(n+1):x=min(max(j*p,.22),f.L-.22);f.g.box(pil,x-.22,x+.22,-.12,0,-1.7,H-.42)
        for j in range(n):
            x=(j+.5)*p
            if k==ye and j in gates:
                if f.free(x,1.6,3):w,h=min(gsize[0],p-.8),gsize[1];f.win(x,.05,w,h,gkind,mat=gate if j%2 else 'gateb',sill=None);f.g.box('conc',x-w/2-.2,x+w/2+.2,-.05,0,h+.3 if gkind=='slide' else h+.05,h+.55 if gkind=='slide' else h+.3);f.lamp(x+w/2+.35,h+.75) if h+1<H-.6 and j%3==1 else None
                if h+.05>rows[0][0]:
                    for z,hh in rows:
                        if z>h+.6 and f.free(x,z+hh*.4):f.win(x,z,min(win,p-.9),hh,'steel',max(3,round(win/.55)),max(2,round(hh/.5)))
                continue
            for z,h in rows:
                if f.free(x,z+h*.4) and p>1.6:w=min(win,p-.9);f.win(x,z,w,h,'steel',max(2,round(w/.55)),max(2,round(h/.5)),mat='sgreen' if pale else 'steel');f.g.box('conc' if trim else wall,x-w/2-.15,x+w/2+.15,-.03,0,z+h+.02,z+h+.24)
        f.strip([(-.02,H-.42),(.05,H-.42),(.13,H-.3),(.13,H-.2),(-.02,H-.16)],pil or 'conc')
        if plinth:f.g.box(plinth,0,f.L,-.05,0,-1.7,.55) if k!=ye else None
        if f.free(f.L*.03+.5,1,1.2):f.pipe(min(p,f.L*.5)+.4,H-.45)
        f.done(-1.7,H-.05,wall)
    B.parapet(r,H,.1,top,.3,wall);B.flat(roof,inset(r,.02),H-.38);return B
def halls(c,lib,i):
    if i=='t140':                                               # long gabled store at the water
        B=Bld(c,i,lib);r=B.ring;k0=max(range(4),key=lambda k:math.dist(r[k],r[(k+1)%4]));r=B.ring=r[k0:]+r[:k0];H=8.0;T=11.5;g=B.g;yd=near_edge(r,(160,1533))
        for k in range(4):
            f=B.face(r[k],r[(k+1)%4],f'wall {k}');side=k%2==0;n=round(f.L/6.1);p=f.L/n
            for j in range(n+1):x=min(max(j*p,.25),f.L-.25);f.g.box('conc',x-.25,x+.25,-.10,0,-1.7,H-.3)
            for j in range(n):
                x=(j+.5)*p;gt=(k==yd and j in(5,7,9) and f.free(x,2,4)) or(not side and j==n//2 and f.free(x,2,4))
                if gt:f.win(x,.05,4.2,4.4,'slide',mat='gate' if j%4 else 'gateb',sill=None);f.lamp(x,5.2)
                if f.free(x,6):f.win(x,5.3 if not gt else 5.45,p-1.0,1.7,'steel',9,3,sill='conc')
                if not gt and side and f.free(x,2.5) and j%2:f.win(x,1.6,2.4,1.5,'steel',4,3,sill='conc')
            f.strip([(-.02,4.75),(.07,4.75),(.07,5.05),(-.02,5.05)],'conc');f.done(-1.7,H,'rbd')
            if not side:
                V=[(0,0,H),(f.L,0,H),(f.L/2,0,T-.1)];g2=G();g2.poly('dsheet',V);g2.box('conc',0,f.L,-.06,0,H-.15,H+.12);[g2.box('steel',f.L/2+x-.5,f.L/2+x+.5,-.05,.0,H+1.0,H+1.9) for x in(-2.2,0,2.2)];g2.make(f'{i} gable {k}',f.M,B.M,0,B.C)
        q=[B.loc(p) for p in r];mid=lambda a,b:((a[0]+b[0])/2,(a[1]+b[1])/2);A,Z=mid(q[3],q[0]),mid(q[1],q[2]);l=math.dist(A,Z);u=((Z[0]-A[0])/l,(Z[1]-A[1])/l);A=(A[0]-u[0]*.35,A[1]-u[1]*.35);Z=(Z[0]+u[0]*.35,Z[1]+u[1]*.35)
        for a,b,A_,Z_ in((q[0],q[1],A,Z),(q[2],q[3],Z,A)):
            e=[]
            for p,m,s in((a,A_,-1),(b,Z_,1)):d=math.dist(p,m);w=((b[0]-a[0])/math.dist(a,b),(b[1]-a[1])/math.dist(a,b));e.append((p[0]+w[0]*.35*s+w[1]*.4,p[1]+w[1]*.35*s-w[0]*.4))
            z=H-.05;V=[(*e[0],z),(*e[1],z),(*Z_,T),(*A_,T)];g.poly('sheet',V);g.poly('sheet',[(x,y,zz-.07) for x,y,zz in V][::-1]);g.tube('zinc',[(e[0][0],e[0][1],z-.04),(e[1][0],e[1][1],z-.04)],.09,8);[g.poly('sheet',[(x,y,zz) for x,y,zz in(P,Q,(Q[0],Q[1],Q[2]-.07),(P[0],P[1],P[2]-.07))]) for P,Q in((V[0],V[3]),(V[1],V[2]))]
        g.tube('sheet',[(*A,T+.0),(*Z,T+.0)],.13,8)
        for k in range(1,9):x=A[0]+(Z[0]-A[0])*k/9,A[1]+(Z[1]-A[1])*k/9;B.vent(x,T,.55,.22)
        B.finish()
    elif i=='t141':                                             # pale sheet roof with a slight ridge
        B=Bld(c,i,lib);r=B.ring;s=near_edge(r,(133,1521));r=B.ring=r[s:]+r[:s];H=8
        for k in range(4):
            f=B.face(r[k],r[(k+1)%4],f'wall {k}');n=round(f.L/6);p=f.L/n
            for j in range(n):
                x=(j+.5)*p
                if k==0 and j in(1,2,4) and f.free(x,2,4):f.win(x,.05,4.0,4.3,'slide',mat='gate' if j!=2 else 'gateb',sill=None);f.lamp(x,5.0)
                elif f.free(x,2.4):f.win(x,1.5,3.2,1.8,'steel',6,3,sill='conc')
                if f.free(x,6):f.win(x,5.6,p-1.1,1.3,'steel',8,2,sill='conc')
            for j in range(n+1):x=min(max(j*p,.2),f.L-.2);f.g.box('conc',x-.2,x+.2,-.09,0,-1.7,H-.35)
            f.strip([(-.02,H-.35),(.14,H-.35),(.14,H-.08),(-.02,H-.08)],'zinc');f.pipe(p+.4,H-.4);f.done(-1.7,H-.1,'rend')
        P=[B.loc(p) for p in inset(r,-.15)];m=lambda a,b:((a[0]+b[0])/2,(a[1]+b[1])/2);A,Z=m(P[1],P[2]),m(P[3],P[0]);z0,z1=H-.07,H+.28
        for V in([(*P[0],z0),(*P[1],z0),(*A,z1),(*Z,z1)],[(*P[2],z0),(*P[3],z0),(*Z,z1),(*A,z1)]):B.g.poly('light',V)
        for a,b,t in((P[1],P[2],A),(P[3],P[0],Z)):B.g.poly('zinc',[(*a,z0),(*b,z0),(*t,z1)])
        B.g.poly('plank',[(*p,z0-.02) for p in P][::-1]);B.g.tube('light',[(*A,z1),(*Z,z1)],.09,6)
        for f_ in(.25,.5,.75):B.vent((A[0]+(Z[0]-A[0])*f_,A[1]+(Z[1]-A[1])*f_),z1,.5,.2)
        B.finish()
    elif i=='t142':
        B=hall(c,lib,i,'yb','rbd',5.2,2.8,[(2.2,2.7)],roof='felt',gates=(1,),yard=(64,1446));a=B.H-.38
        for k in range(6):B.vent(B.loc((84.6-k*2.1,1463.6-k*4.3)),a,.7,.18);B.finish()
    elif i=='t143':
        B=hall(c,lib,i,'yb',None,4.8,2.2,[(2.6,1.7)],gates=(1,),yard=(89,1442));a=B.H-.38;B.vent(B.quad(.3,.3),a,.8);B.vent(B.quad(.7,.35),a,.8);B.vent(B.quad(.5,.75),a,.6);B.finish()
    elif i=='t144':                                             # low filling shed on the yard, gates with a roof over them
        B=hall(c,lib,i,'rend',None,4.5,2.6,[(2.0,1.6)],roof='felt',gates=(1,2,4,6),yard=(110.8,1434.5),gsize=(3.0,3.1),gkind='slide');r=B.ring;k=near_edge(r,(110.8,1434.5));f=B.face(r[k],r[(k+1)%len(r)],'yard roof');L=f.L
        f.g.add('sheet',[(.6,-2.2,3.75),(L-.6,-2.2,3.75),(L-.6,0,4.15),(.6,0,4.15),(.6,-2.2,3.81),(L-.6,-2.2,3.81),(L-.6,0,4.21),(.6,0,4.21)],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(3,0,4,7)]);f.g.box('steel',.6,L-.6,-2.16,-2.06,3.6,3.75)
        for x in[.8+(L-1.6)*j/7 for j in range(8)]:f.g.tube('steel',[(x,-2.1,3.68),(x,0,3.0)],.035,6);f.g.tube('steel',[(x,-2.1,3.68),(x,0,3.98)],.03,6)
        f.make()
        for v in(.2,.5,.8):B.vent(B.loc((112-10*v,1445-20*v)),B.H-.38,.6)
        B.finish()
    elif i=='t149':
        B=hall(c,lib,i,'rb','rbd',5.5,3.6,[(1.5,3.9)],gates=(1,3),yard=(176.2,1482.5));a=B.H-.38;r=B.ring;p,q=B.loc((193.48,1458.32)),B.loc((208.83,1482.13));w=math.atan2(q[1]-p[1],q[0]-p[0]);t=B.loc((184.5,1479));B.lantern(t,w,13,4,1.5,a,2)
        for e in((198,1486),(196,1477),(190,1468)):B.lantern(B.loc(e),w,2.6,1.5,.5,a,0,.3)
        B.finish()
    elif i=='t150':
        B=hall(c,lib,i,'rb','rbd',5.6,3.7,[(1.3,2.5),(5.0,2.6)],gates=(2,4,7,9),yard=(158.4,1437.2),gsize=(3.2,3.3),gkind='slide');a=B.H-.38;r=B.ring;p,q=(192.51,1456.75),(153.38,1401.5);o,e=(175.64,1463.66),(141.1,1410.71);P=lambda s,t:B.loc(tuple((p[k]*(1-s)+q[k]*s)*t+(o[k]*(1-s)+e[k]*s)*(1-t) for k in(0,1)));x,y=P(.4,.02),P(.4,.98);w=math.atan2(y[1]-x[1],y[0]-x[0]);L=math.dist(x,y);cx,cy=(x[0]+y[0])/2,(x[1]+y[1])/2;B.g.box('rbd',cx-L/2,cx+L/2,cy-.18,cy+.18,a-.05,B.H+.25,w);B.g.box('cop',cx-L/2-.03,cx+L/2+.03,cy-.24,cy+.24,B.H+.25,B.H+.33,w)
        for k in range(6):B.lantern(P(.49+.085*k,.42),w,4.2,1.7,.65,a,0,.35)
        B.vent(P(.12,.5),a);B.vent(P(.25,.4),a);B.vent(P(.3,.7),a);B.finish()
def build(c):
    lib=Lib(c.M)
    for i in c.ids:
        n0=len(c.C.objects);{'t177':tower,'t176':wing,'s936':warehouse,'s864':hall864}.get(i,lambda c,l:halls(c,l,i))(c,lib);print('NOTE',i,len(c.C.objects)-n0,'objects')
