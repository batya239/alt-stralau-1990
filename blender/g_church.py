"""Village church (s239-s242), cemetery chapel (s210), school Alt-Stralau 34 (s148) and its gymnasium (s170, s169). Evidence and assumptions: notes/church.md"""
import bpy,math,random
from mathutils import Matrix,Vector
from mathutils.geometry import tessellate_polygon
import geo,mats
from geo import G
IDS=['s239','s240','s241','s242','s210','s148','s170','s169'];CH=IDS[:4]
WEB={}
def materials():
    d={}
    def s(k,name,img,tint,size=1,rough=.85,bd=.008,web=None,**a):
        n='church '+name;d[k]=mats.simple(n,img,tint,size,rough,bd,**a);WEB[n]=dict(k='tex',tex=img,tint=[round(v*.9,3) for v in (web or tint)],size=size,rough=rough,metal=0)
    s('nb','nave brick','church_bricks_03',(.80,.72,.58),1.45,.9,.014,dirt=.75);s('bb','buttress brick','church_bricks_03',(.82,.64,.50),1.4,.9,.014,dirt=.75)
    for i,t in enumerate([(.66,.70,.86),(.92,.70,.70),(.38,.42,.54),(.95,.86,.80)]):s(f'fs{i}',f'fieldstone {i}','grey_plaster_02',t,1.7,.8,.004,rand=.55,dirt=.35)
    s('mo','lime mortar','grey_plaster_02',(.92,.90,.90),1,.95,.004,dirt=.6);s('tb','tower brick','church_bricks_03',(.60,.62,.60),1.5,.9,.010,dirt=.8);s('tt','tower trim brick','church_bricks_03',(.50,.50,.48),1.5,.9,.008,dirt=.6)
    s('nt','nave tiles','clay_roof_tiles_03',(.62,.60,.58),1,.8,.003,web=(.66,.58,.54),rand=.95,dirt=.5,moss=.35);s('hip','hip tiles','clay_roof_tiles_03',(.78,.72,.68),1,.8,.003,rand=.5,moss=.3)
    s('sl','slate','grey_roof_tiles_02',(.20,.20,.22),1,.55,.002,rand=.5,dirt=.3);s('lv','louvre boards','weathered_plank_siding',(1.0,.95,.9),1,.9);s('ct','chapel tiles','grey_roof_tiles_02',(.24,.21,.20),1,.6,.003,rand=.95,moss=.35)
    s('cb','chapel brick','red_bricks_04',(1.15,1.15,1.3),.95,.85,.01);s('sb','school brick','red_bricks_04',(1.2,1.05,1.3),.95,.85,.008,dirt=.22);s('sd','school dark brick','red_bricks_04',(.34,.75,1.7),.95,.6,.008)
    s('gb','gym clinker','red_bricks_04',(.85,.95,1.4),.95,.75,.01,rand=.0,dirt=.22);s('gh','gym clinker heads','red_bricks_04',(.92,1.0,1.4),.95,.75,.004,rand=.7);s('ac','artificial stone','concrete_wall_007',(1.35,1.3,1.35),1,.9,.004,dirt=.6)
    s('gr','gravel roof','gravel_concrete_03',(1.1,1.08,1.0),1,.95,.01)
    for k,n,t,dc in(('cw','chapel render',(1.75,1.72,1.7),.12),('aw','annex render',(1.05,.98,.86),.35),('kl','school lintels',(1.45,1.4,1.3),.0)):
        d[k]=mats.plaster('church '+n,t,dc);WEB['church '+n]=dict(k='plaster',tint=[v*.62 for v in t],decay=dc,tex='grey_plaster_02',size=2.9)
    for k,n,col,r,m in(('cu','copper green',(.13,.27,.21),.7,.2),('gd','spire ball',(.20,.17,.10),.5,.6),('ck','clock face',(.72,.72,.68),.4,0),('dk','dark wood',(.035,.03,.027),.7,0)):
        d[k]=mats.flat('church '+n,col,r,m);WEB['church '+n]=dict(k='flat',col=list(col),rough=r,metal=m,op=1)
    return d
# ---------- helpers
def fr(a,b,z=0):
    l=math.dist(a[:2],b[:2]);u=((b[0]-a[0])/l,(b[1]-a[1])/l);return Matrix(((u[0],-u[1],0,a[0]),(u[1],u[0],0,a[1]),(0,0,1,z),(0,0,0,1))),l
def frn(p,n,z=0):
    l=math.hypot(*n);n=(n[0]/l,n[1]/l);return Matrix(((-n[1],-n[0],0,p[0]),(n[0],-n[1],0,p[1]),(0,0,1,z),(0,0,0,1)))
def ol(kind,w,h,x=0,z=0,n=8):
    """opening outline, counter-clockwise from bottom left"""
    a=w/2
    if geo.LITE:n=max(4,n//2)
    if kind=='circle':return[(x+a*math.cos(t),z+a*math.sin(t)) for t in[i/(n*3)*2*math.pi for i in range(n*3)]]
    P=[(-a,0),(a,0)]
    if kind=='rect':P+=[(a,h),(-a,h)]
    elif kind=='point':
        r=w*.84;R=(a*a+r*r)/(2*a);A=math.asin(min(1,r/R));rt=[(-R+a+R*math.cos(A*i/n),h-r+R*math.sin(A*i/n)) for i in range(n+1)];P+=rt+[(-q,t) for q,t in reversed(rt[:-1])]
    else:
        r=a if kind=='round' else w*.17;R=(a*a+r*r)/(2*r);A=math.asin(min(1,a/R));P+=[(R*math.sin(A-2*A*i/(2*n)),h-R+R*math.cos(A-2*A*i/(2*n))) for i in range(2*n+1)]
    return[(x+q,z+t) for q,t in P]
def topz(P,x):
    m=-9
    for(a,b),(c,e) in zip(P,P[1:]+P[:1]):
        if min(a,c)-1e-6<=x<=max(a,c)+1e-6:m=max(m,max(b,e) if abs(c-a)<1e-6 else b+(e-b)*(x-a)/(c-a))
    return m
def pwall(g,mat,out,holes=(),y=0,rev=.2,revmat=None,back=None):
    """flat wall of any outline with openings of any outline; back fills the openings (blind)"""
    L=[out]+list(holes);F=[p for q in L for p in q];T=tessellate_polygon([[Vector((a,b,0)) for a,b in q] for q in L]);V=[(a,y,b) for a,b in F];tr=[]
    for i,j,k in T:
        A,B,C=F[i],F[j],F[k];c=(B[0]-A[0])*(C[1]-A[1])-(B[1]-A[1])*(C[0]-A[0])
        if abs(c)>1e-9:tr.append((i,j,k) if c>0 else(i,k,j))
    g.add(mat,V,tr)
    for h in holes:
        n=len(h);g.add(revmat or mat,[(a,y,b) for a,b in h]+[(a,y+rev,b) for a,b in h],[(i,n+i,n+(i+1)%n,(i+1)%n) for i in range(n)])
        if back:g.poly(back,[(a,y+rev,b) for a,b in h])
def prism(g,m,P,y0,y1):
    n=len(P);g.add(m,[(x,y0,z) for x,z in P]+[(x,y1,z) for x,z in P],[tuple(range(n)),tuple(reversed(range(n,2*n)))]+[(i,n+i,n+(i+1)%n,(i+1)%n) for i in range(n)])
def ringb(g,m,I,O,y0,y1,skip=1):
    """moulding between two outlines of equal length; the first edge (sill) is left open"""
    n=len(I)
    for i in range(skip,n):
        j=(i+1)%n;p,q,r,s=I[i],I[j],O[j],O[i];g.poly(m,[(*[p[0],y0,p[1]],),(s[0],y0,s[1]),(r[0],y0,r[1]),(q[0],y0,q[1])]);g.poly(m,[(s[0],y0,s[1]),(s[0],y1,s[1]),(r[0],y1,r[1]),(r[0],y0,r[1])]);g.poly(m,[(p[0],y0,p[1]),(q[0],y0,q[1]),(q[0],y1,q[1]),(p[0],y1,p[1])])
def beam(g,m,A,B,w,up,dn,y0,y1):
    """raking box in the wall plane from A to B (x,z), up/dn measured square to it"""
    l=math.dist(A,B);n=(-(B[1]-A[1])/l,(B[0]-A[0])/l);n=n if n[1]>0 else(-n[0],-n[1]);prism(g,m,[(A[0]-n[0]*dn,A[1]-n[1]*dn),(B[0]-n[0]*dn,B[1]-n[1]*dn),(B[0]+n[0]*up,B[1]+n[1]*up),(A[0]+n[0]*up,A[1]+n[1]*up)] if B[0]>A[0] else[(B[0]-n[0]*dn,B[1]-n[1]*dn),(A[0]-n[0]*dn,A[1]-n[1]*dn),(A[0]+n[0]*up,A[1]+n[1]*up),(B[0]+n[0]*up,B[1]+n[1]*up)],y0,y1)
def loop(P):
    m=((P[-1][0]+P[0][0])/2,(P[-1][1]+P[0][1])/2);return[m]+list(P)+[m]
def offs(P,d):
    n=len(P);O=[]
    for i in range(n):
        a,p,b=P[i-1],P[i],P[(i+1)%n];u=Vector((p[0]-a[0],p[1]-a[1])).normalized();v=Vector((b[0]-p[0],b[1]-p[1])).normalized();m=Vector((u.y+v.y,-u.x-v.x));k=2*d/m.length_squared;O.append((p[0]+m.x*k,p[1]+m.y*k))
    return O
class S:
    """one build: parts, shared window units"""
    def __init__(s,c):s.c=c;s.M=c.M;s.U={};s.L=c.lite
    def done(s,g,name,M=None,bev=None,smooth=()):
        o=g.make(name,M or Matrix(),s.M,bev or {},s.c.C,smooth)
        if s.L:
            for q in o:
                if any(q.name.endswith(' '+k) for k in smooth):q.data.polygons.foreach_set('use_smooth',[True]*len(q.data.polygons))
        return o
    def unit(s,key,fn,id,M):
        if key not in s.U:
            g=G();fn(g);me=bpy.data.meshes.new('window '+str(key));V=[];F=[];I=[]
            for i,m in enumerate(g.m):
                n=len(V);V+=g.m[m][0];F+=[tuple(x+n for x in f) for f in g.m[m][1]];I+=[i]*len(g.m[m][1]);me.materials.append(s.M[m])
            me.from_pydata(V,[],F);me.polygons.foreach_set('material_index',I);s.U[key]=me
        o=bpy.data.objects.new(id+' church window',s.U[key]);o.matrix_world=M;s.c.C.objects.link(o);return o
    def win(s,id,M,x,z,w,h,y=.14,kind='rect',nx=2,zs=(.66,),paint='wpaint',bars=0,net=0,t=.055,sub=0):
        """frame, mullions, transoms, glass, dark room; bars = iron bars in front"""
        def f(g):
            O=ol(kind,w,h);I=ol(kind,w-2*t,h-2*t,0,t);ringb(g,paint,I,O,0,.07,0);g.poly('glass',[(a,.045,b) for a,b in I])
            for i in range(1,nx):X=-w/2+w*i/nx;g.box(paint,X-.032,X+.032,-.012,.06,t,topz(I,X))
            for q in zs:
                Z=q*h;hw=max([abs(a) for a,b in I if b>=Z]+[0]) if kind!='rect' and Z>h*.6 else w/2-t;g.box(paint,-hw,hw,-.008,.06,Z-.03,Z+.03)
            if sub and not s.L:
                for i in range(nx):X=-w/2+w*(i+.5)/nx;g.box(paint,X-.012,X+.012,.01,.055,(zs[-1] if zs else 0)*h,topz(I,X))
            if net:g.poly('net',[(-w/2+.02,.3,.02),(w/2-.02,.3,.02),(w/2-.02,.3,h*(.6 if net==2 else .95)),(-w/2+.02,.3,h*(.6 if net==2 else .95))])
            n=len(O);g.add('roomw',[(a,.07,b) for a,b in O]+[(a,.75,b) for a,b in O],[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]);g.poly('room',[(a,.75,b) for a,b in O])
            if bars:
                k=max(3,round(w/.135))
                for i in range(1,k):
                    X=-w/2+w*i/k;Z=topz(O,X)
                    if s.L:g.box('iron',X-.009,X+.009,-.085,-.067,.0,Z)
                    else:g.tube('iron',[(X,-.075,0),(X,-.075,Z)],.009,6)
                for i in range(bars):Z=h*(i+.5)/bars;hw=w/2 if topz(O,w/2-.01)>Z else 0;(hw and g.box('iron',-hw,hw,-.093,-.083,Z-.016,Z+.016))
        s.unit((round(w,3),round(h,3),kind,nx,zs,paint,bars,net,sub),f,id,M@Matrix.Translation((x,y,z)))
    def roofq(s,id,a,b,c,d,mat='nt',w=.18,ex=.165,q=None,under=True):
        a,b,c,d=map(Vector,(a,b,c,d));M,l=fr(a,b);T=M.inverted();a,b,c,d=[T@v for v in(a,b,c,d)];g=G()
        if s.L:
            n=(b-a).cross((c if (d-a).length<.01 else d)-a).normalized();k=max(1,round(((c+d)/2-(a+b)/2).length/max(ex,.16)))
            for i in range(k):f,h=i/k,(i+1)/k;A,B,C,D=a.lerp(d,f),b.lerp(c,f),b.lerp(c,h),a.lerp(d,h);g.add(mat,[A+n*.004,B+n*.004,B+n*.03,A+n*.03,C+n*.006,D+n*.006],[(0,1,2,3),(3,2,4,5) if (C-D).length>.01 else(3,2,4)])
        else:
            g.tiles(mat,a,b,c,d,q or random.Random(id),w,ex,.36)
            if under:n=(b-a).cross((c if (d-a).length<.01 else d)-a).normalized()*.035;P=[v-n for v in((a,b,c) if (c-d).length<.01 else(a,b,c,d))];g.poly('black',P)
        s.done(g,id+' roof',M)
    def hips(s,g,A,B,mat='hip',r=.105):
        A,B=Vector(A),Vector(B);n=max(1,round((B-A).length/(.8 if s.L else .36)));u=(B-A)/n
        for i in range(n):p=A+u*i;g.tube(mat,[p-u*.1,p+u],[r,r*.8],6 if s.L else 12)
    def gutter(s,g,path,z,r=.075,m='zinc'):
        n=4 if s.L else 8;a=[(-r+0-r*math.cos(math.pi*i/n)+r,z-r*math.sin(math.pi*i/n)) for i in range(n+1)];b=[(o*.88,zz+.006) for o,zz in reversed(a)];g.sweep(m,[(o+r,zz) for o,zz in a]+[(o+r,zz) for o,zz in b],path)
    def pipe(s,g,p,n,zt,zb,e=.3,m='zinc'):
        x,y=p;P=[(x+n[0]*(e+.05),y+n[1]*(e+.05),zt),(x+n[0]*(e+.05),y+n[1]*(e+.05),zt-.12),(x+n[0]*.09,y+n[1]*.09,zt-.5),(x+n[0]*.09,y+n[1]*.09,zb)];g.tube(m,P,.05,6 if s.L else 12)
        for z in(zt-1,(zt+zb)/2,zb+.8):g.tube('iron',[(x+n[0]*.09,y+n[1]*.09,z),(x+n[0]*.09,y+n[1]*.09,z+.04)],.06,6 if s.L else 12)
def stones(g,q,L,z0,z1,bad,dens,lite,rmax=.2):
    """rounded fieldstones packed by size, each with a bevelled mortar collar; bad(x,z,r) forbids, dens(x,z) 0..1"""
    A=[];cell={}
    for r0,n in((rmax,26),(rmax*.74,60),(rmax*.52,120),(rmax*.36,130)):
        for _ in range(int(n*L*(z1-z0))):
            x,z,r=q.uniform(0,L),q.uniform(z0,z1),r0*q.uniform(.85,1.12)
            if q.random()>dens(x,z)*1.2 or bad(x,z,r):continue
            k=(int(x/.5),int(z/.5))
            if any(math.hypot((x-a)/1.12,z-b)<(r+c)*.93 for i in(-1,0,1) for j in(-1,0,1) for a,b,c in cell.get((k[0]+i,k[1]+j),())):continue
            A.append((x,z,r));cell.setdefault(k,[]).append((x,z,r))
    n=9 if lite else 15
    for x,z,r in A:
        m=f'fs{q.choice([0,0,1,2,3,3])}';ph=[q.uniform(0,6.28) for _ in range(3)];am=[q.uniform(.02,.12),q.uniform(.02,.09),q.uniform(0,.05)];d=r*q.uniform(.26,.44);ti=q.uniform(-.25,.25);sx=q.uniform(1.0,1.18)
        f=lambda t:1+am[0]*math.cos(2*t+ph[0])+am[1]*math.cos(3*t+ph[1])+am[2]*math.cos(5*t+ph[2]);V=[]
        R=((1,.012),(.93,-.5*d),(.62,-.9*d)) if lite else((1,.012),(.97,-.3*d),(.86,-.62*d),(.6,-.88*d),(.3,-.98*d))
        for k,y in R:
            for i in range(n):t=6.28319*i/n;e=r*f(t)*k;V.append((x+e*sx*math.cos(t),y*(1+ti*math.cos(t)*k),z+e*.95*math.sin(t)))
        V.append((x,-d,z));K=len(R);g.add(m,V,[(a*n+i,a*n+(i+1)%n,(a+1)*n+(i+1)%n,(a+1)*n+i) for a in range(K-1) for i in range(n)]+[((K-1)*n+i,(K-1)*n+(i+1)%n,K*n) for i in range(n)])
        C=[(x+r*f(6.28319*i/n)*k*sx*math.cos(6.28319*i/n),y,z+r*f(6.28319*i/n)*k*.95*math.sin(6.28319*i/n)) for k,y in((1.22,.004),(.95,-.016)) for i in range(n)];g.add('mo',C,[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)])
FS=('fs0','fs1','fs2','fs3')
def cross(g,x,y,z,h,w,r=.03,both=False,m='iron'):
    g.box(m,x-r,x+r,y-r,y+r,z,z+h);k=z+h*.66;g.box(m,x-r,x+r,y-w/2,y+w/2,k-r,k+r)
    if both:g.box(m,x-w/2,x+w/2,y-r,y+r,k-r,k+r)
# ---------- church
def church(s):
    c=s.c;Z=.35;EV=5.9;P=[(737.77,753.67),(749.84,752.23),(752.40,752.70),(754.49,754.88),(754.94,757.81),(753.68,760.60),(751.22,761.73),(739.20,763.23)];F0,_=fr(P[0],P[1]);I0=F0.inverted();q=random.Random(1464)
    loc=lambda p:(I0@Vector((*p,0))).to_2d();glo=lambda u,v,z=0:F0@Vector((u,v,z))
    SW,NW=(732.81,755.48),(733.86,762.89);e=Vector((737.91-732.81,754.84-755.48)).normalized();SE=tuple(Vector(SW)+e*6.44);NE=tuple(Vector(NW)+e*6.33);tE=min(loc(SE).x,loc(NE).x);vS,vN=loc(SE).y,loc(NE).y
    RZ,RV,RU=12.85,4.84,12.04;ez,eo=5.84,.30;sl=(RZ-ez)/(RV+eo);n_=9.62
    # walls with windows, stones, buttresses
    vest=(7.56,12.13)
    for i in range(7):
        a,b=P[i],P[i+1];M,L=fr(a,b);g=G();id='s241' if i in(0,6) else 's240'
        if i in(1,2,3,4,5):W=[(L/2,1.02)]
        else:W=[(L*k,.92) for k in((.21,.5) if i==0 else(.19,.5,.79))]
        bt=[] if 0<i<6 else([L*.035,L*.355] if i==0 else[L*.965,L*.645,L*.345]);z0,h=Z+1.72,2.4;H=[ol('point',w+.30,h+.62,x,z0-.36) for x,w in W];pwall(g,'nb',[(0,Z-.6),(L,Z-.6),(L,EV),(0,EV)],H,0,.13)
        for x,w in W:
            A=ol('point',w+.30,h+.26,x,z0);B=ol('point',w,h,x,z0);A2=ol('point',w+.30,h+.62,x,z0-.36);ringb(g,'bb',A2,ol('point',w+.52,h+.80,x,z0-.36),-.035,.02);g.box('bb',x-w/2-.15,x+w/2+.15,.14,.44,z0-.45,z0-.09);ringb(g,'bb',ol('point',w,h+.30,x,z0-.30),A2,.13,.42)
            g.add('nt',[(x-w/2-.2,-.10,z0-.34),(x+w/2+.2,-.10,z0-.34),(x+w/2+.2,.40,z0+.10),(x-w/2-.2,.40,z0+.10),(x-w/2-.2,-.10,z0-.40),(x+w/2+.2,-.10,z0-.40),(x+w/2+.2,.1,z0-.40),(x-w/2-.2,.1,z0-.40)],[(0,1,2,3),(4,5,1,0),(5,6,2,1),(7,4,0,3),(7,6,5,4)])
            if not s.L:g.tiles('nt',(x-w/2-.2,-.12,z0-.34),(x+w/2+.2,-.12,z0-.34),(x+w/2+.2,.40,z0+.12),(x-w/2-.2,.40,z0+.12),q,.17,.15,.24)
            def grille(g,w=w,h=h):
                O=ol('point',w,h);g.poly('glass',[(a_,.0,b_) for a_,b_ in O]);n=len(O);g.poly('room',[(a_,.5,b_) for a_,b_ in O]);g.add('roomw',[(a_,.0,b_) for a_,b_ in O]+[(a_,.5,b_) for a_,b_ in O],[(j,(j+1)%n,n+(j+1)%n,n+j) for j in range(n)]);ringb(g,'iron',ol('point',w-.08,h-.08,0,.04),O,-.02,.02,0)
                g.box('iron',-.02,.02,-.015,.02,0,topz(O,0))
                for zz in(.2,.4,.6):g.box('iron',-w/2,w/2,-.012,.015,h*zz-.012,h*zz+.012)
                k=7
                for j in range(1,k):
                    X=-w/2+w*j/k;t=topz(O,X)
                    g.box('iron',X-.007,X+.007,-.167,-.153,.12,t) if s.L else g.tube('iron',[(X,-.16,.12),(X,-.16,t)],.0075,6)
                for j in range(6 if s.L else 11):
                    zz=.2+(h-.55)*j/(5 if s.L else 10);X=w/2
                    while X>.05 and topz(O,X-.005)<zz:X-=.02
                    g.box('iron',-X,X,-.152,-.146,zz-.008,zz+.008)
                if not s.L:
                    for zz in(.55,1.05,1.5):
                        for X in(-w*.215,w*.215):g.tube('iron',[(X+.10*math.cos(t),-.17,zz+.10*math.sin(t)) for t in[v/14*6.2832 for v in range(15)]],.007,5)
            s.unit(('church',round(w,2)),grille,id,M@Matrix.Translation((x,.36,z0)))
        ph=[q.uniform(0,6.28) for _ in range(4)]
        def dens(x,z):
            zz=z-Z;f=.5+.32*math.sin(x*1.7+ph[0]+z)+.25*math.sin(z*2.3+ph[1]+x*.8)
            return max(0,min(1,(.95 if zz>4.45 else .30+f*.55 if zz<1.55 else f*.55)))
        def bad(x,z,r):
            if x<.36+r or x>L-.36-r or z+r>EV-.5 or z-r<Z-.15:return True
            if any(abs(x-v)<.36+r for v in bt):return True
            if i==0 and vest[0]-.05<x+r and x-r<vest[1]+.05 and z<Z+4.7:return True
            if 0<i<6 and z0-.3-r<z<z0+h-.45+r:return True
            if q.random()<.35 and z0-.4<z<z0+h-.6:return True
            return any(abs(x-v)<w/2+.36+r and z0-.5-r<z<z0+h-.55 or math.hypot(x-v,(z-(z0+h-.75))*.72)<w/2+.40+r for v,w in W)
        stones(g,q,L,Z-.1,EV-.45,bad,dens,s.L,.19)
        s.done(g,id+' walls',M,smooth=FS)
        for x in bt:butt(s,id,M@Matrix.Translation((x,0,0)),Z,q)
    for i in range(1,7):
        u=Vector(P[i])-Vector(P[i-1]);v=Vector(P[(i+1)])-Vector(P[i]);u.normalize();v.normalize();butt(s,'s240',frn(P[i],(u.y+v.y,-u.x-v.x)),Z,q,.10)
    # west ends of the nave beside the tower
    up=lambda v:ez+sl*(min(v,n_-v)+eo)-.05
    for v0,v1 in((0,vS),(vN,n_)):
        A,B=glo(.29*v1/n_,v1),glo(.29*v0/n_,v0);M,L=fr(A,B);g=G();pwall(g,'nb',[(0,Z-.6),(L,Z-.6),(L,up(v0)),(0,up(v1))]);g.box('zinc',-.02,L+.02,-.16,-.001,min(up(v0),up(v1))-.02,min(up(v0),up(v1))+.0) if 0 else None;s.done(g,'s241 west end',M)
    # cornice, gutter
    g=G();path=P;prof=[(-.05,EV-.42),(.05,EV-.42),(.05,EV-.34),(.11,EV-.30),(.11,EV-.22),(.19,EV-.13),(.19,EV-.07),(.25,EV-.07),(.25,EV-.02),(-.05,EV+.02)];g.sweep('bb',prof,path);s.gutter(g,offs_open(P,eo-.02),ez-.0)
    for p,n in((P[6],(.12,.99)),(P[1],(-.12,-.99))):s.pipe(g,(p[0]+(-.55 if n[1]>0 else -.45),p[1]+(.07 if n[1]>0 else .05)),n,ez-.05,Z if n[1]>0 else Z+3.1,.3)
    s.pipe(g,(P[0][0]+.25,P[0][1]-.03),(-.12,-.99),ez-.05,Z,.3);s.pipe(g,(P[7][0]+.25,P[7][1]-.03),(.12,.99),ez-.05,Z,.3)
    # roof
    E=offs_open(P,eo);A=glo(tE+.0,RV,RZ);Zp=glo(RU,RV,RZ);ev=lambda k:Vector((*E[k],ez));el=lambda k,u:glo(u,-eo if k==0 else n_+eo,ez);rk=lambda v:ez+sl*(min(v,n_-v)+eo);w0=-.10
    s.roofq('s241',el(0,w0),el(0,tE),glo(tE,vS,rk(vS)),glo(w0,vS,rk(vS)),q=q);s.roofq('s241',el(0,tE),ev(1),Zp,A,q=q)
    s.roofq('s241',ev(6),el(1,tE),A,Zp,q=q);s.roofq('s241',el(1,tE),el(1,w0+.29),glo(w0+.29,vN,rk(vN)),glo(tE,vN,rk(vN)),q=q)
    for i in range(1,6):s.roofq('s240',ev(i),ev(i+1),Zp,Zp,q=q)
    for i in range(1,7):s.hips(g,ev(i)+Vector((0,0,.06)),Zp+Vector((0,0,.05)))
    s.hips(g,Zp+Vector((0,0,.05)),A+Vector((0,0,.05)));g.tube('zinc',[Zp,Zp+Vector((0,0,.5))],[.09,.03],8);cross(g,Zp.x,Zp.y,RZ+.4,1.1,.5,.016)
    for v,k in((-eo,0),(n_+eo,1)):
        for w1,w2,vv in((w0,w0+.03,vS if k==0 else vN),):
            o=.29*k;a,b=glo(w1+o,v,ez),glo(w1+o,vv,rk(vv));g.add('dk',[a,b,b-Vector((0,0,.16)),a-Vector((0,0,.12))],[(0,1,2,3)])
        T=0 if k==0 else n_;lead=[glo(tE+.12,vS-.02 if k==0 else vN+.02,rk(vS if k==0 else vN)+.05)]
        z=rk(vS)+.02;v1,v2=(vS-.16,vS+.0) if k==0 else(vN-.0,vN+.16);Q=[glo(u,v_,z+dz) for dz in(-.12,.07) for u,v_ in((.0,v1),(tE+.12,v1),(tE+.12,v2),(.0,v2))];g.add('zinc',Q,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
    # snow guards
    for a,b,k in((el(0,.2),ev(1),0),(ev(6),el(1,.5),1)):
        up_=(glo(5,RV,RZ)-glo(5,-eo if k==0 else n_+eo,ez)).normalized();o=up_*.42;d=(b-a);n=int(d.length/(.3 if s.L else .1));U=Vector((0,0,1))
        for h in(.05,.24):g.tube('zinc',[a+o+U*h,b+o+U*h],.010,4 if s.L else 6)
        for i in range(n+1):p=a+d*i/n+o;w=d.normalized()*.006;g.add('zinc',[p-w+U*.02,p+w+U*.02,p+w+U*.27,p-w+U*.27],[(0,1,2,3)])
    ch=glo(9.4,RV+1.25,0);g.box('brick',ch.x-.24,ch.x+.24,ch.y-.24,ch.y+.24,RZ-2.2,RZ+.75,-.12);g.box('brick',ch.x-.29,ch.x+.29,ch.y-.29,ch.y+.29,RZ+.75,RZ+.85,-.12);g.box('black',ch.x-.14,ch.x+.14,ch.y-.14,ch.y+.14,RZ+.85,RZ+.86,-.12)
    s.done(g,'s241 details')
    tower(s,[SW,SE,NE,NW],Z,q);annex(s,Z,q);vestry(s,Z,q)
def offs_open(P,d):
    n=len(P);O=[]
    for i,p in enumerate(P):
        u=Vector(P[i])-Vector(P[i-1]) if i else Vector(P[1])-Vector(P[0]);v=Vector(P[i+1])-Vector(P[i]) if i<n-1 else u;u.normalize();v.normalize();m=Vector((u.y+v.y,-u.x-v.x));k=2*d/m.length_squared;O.append((p[0]+m.x*k,p[1]+m.y*k))
    return O
def butt(s,id,M,Z,q,back=.05):
    g=G();w=.31;g.box('bb',-w-.03,w+.03,-.72,back,Z-.6,Z+.75);g.add('bb',[(-w-.03,-.72,Z+.75),(w+.03,-.72,Z+.75),(w,-.6,Z+.87),(-w,-.6,Z+.87),(w+.03,back,Z+.75),(-w-.03,back,Z+.75),(w,back,Z+.87),(-w,back,Z+.87)],[(0,1,2,3),(1,4,6,2),(5,0,3,7)])
    t0,t1=Z+3.55,Z+4.0;g.add('bb',[(x,y,z) for x in(-w,w) for y,z in((-.6,Z+.8),(back,Z+.8),(back,t1),(-.6,t0))],[(0,3,2,1),(4,5,6,7),(0,4,7,3),(3,7,6,2)])
    a,b,c_,d=(-w-.06,-.72,t0-.05),(w+.06,-.72,t0-.05),(w+.06,.0,t1+.10),(-w-.06,.0,t1+.10);V=[a,b,c_,d]+[(x,y,z-.06) for x,y,z in(a,b,c_,d)];g.add('nt',V,[(0,1,2,3),(4,5,1,0),(5,6,2,1),(7,4,0,3),(7,6,5,4)])
    if not s.L:g.tiles('nt',(a[0],a[1]-.02,a[2]+.01),(b[0],b[1]-.02,b[2]+.01),(c_[0],c_[1],c_[2]+.02),(d[0],d[1],d[2]+.02),q,.17,.16,.3)
    s.done(g,id+' buttress',M,{'bb':.012})
def louvre(g,s,x,z,w,h,y=.1,n=None):
    n=n or int(h/.25);g.poly('black',[(x-w/2,y+.35,z),(x+w/2,y+.35,z),(x+w/2,y+.35,z+h),(x-w/2,y+.35,z+h)])
    for a in(-w/2,w/2-.07):g.box('dk',x+a,x+a+.07,y-.02,y+.3,z,z+h)
    for i in range(n):k=z+(i+.1)*h/n;g.add('lv',[(x-w/2+.05,y-.04,k),(x+w/2-.05,y-.04,k),(x+w/2-.05,y+.24,k+.2),(x-w/2+.05,y+.24,k+.2),(x-w/2+.05,y-.04,k+.03),(x+w/2-.05,y-.04,k+.03),(x+w/2-.05,y+.24,k+.23),(x-w/2+.05,y+.24,k+.23)],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(2,3,7,6)])
def tower(s,P,Z,q):
    id='s242';zc=Z+11.3;zt=Z+23.2;U=offs(P,-.22);ST=1.3
    def ocu(x,z,r,slats):
        def f(g):
            O=ol('circle',2*r,0);ringb(g,'dk',ol('circle',2*r-.14,0),O,0,.08,0);g.poly('black' if slats else 'room',[(a,.35 if slats else .3,b) for a,b in O])
            if not slats:g.poly('glass',[(a,.04,b) for a,b in O]);g.box('dk',-.03,.03,-.01,.06,-r,r);g.box('dk',-r,r,-.01,.06,-.03,.03)
            else:
                for i in range(6):zz=-r+(i+.25)*2*r/6;hw=math.sqrt(max(.01,r*r-max(abs(zz),abs(zz+.15))**2));g.add('lv',[(-hw,-.02,zz),(hw,-.02,zz),(hw,.2,zz+.16),(-hw,.2,zz+.16),(-hw,-.02,zz+.03),(hw,-.02,zz+.03),(hw,.2,zz+.19),(-hw,.2,zz+.19)],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(2,3,7,6)])
        return f
    for i in range(4):                                                  # 0 south, 1 east, 2 north, 3 west
        M,L=fr(P[i],P[(i+1)%4]);g=G();H=[]
        if i in(0,2):x=L/2-(.0);H=[ol('circle',1.45,0,x,Z+9.0,10)]
        pwall(g,'tb',[(0,Z-.6),(L,Z-.6),(L,zc),(0,zc)],H,0,.34)
        for h in H:ringb(g,'tt',h,ol('circle',1.85,0,x,Z+9.0,10),-.02,.02,0);s.unit(('ocu',.725,0),ocu(0,0,.725,False),id,M@Matrix.Translation((x,.3,Z+9.0)))
        if i in(0,2):                                                   # small slit low in the base stage
            pass
        s.done(g,id+' base',M)
        M,L=fr(U[i],U[(i+1)%4]);g=G();z0=zc+1.05;z1=zt-.45;zm=z0+5.75;s0,s1=zc+.45,z0
        g.sweep('tt',[(.0,s0),(.14,s0),(.14,s1-.12),(.0,s1+.0)],[(-.14*0,0),(L,0)]) if 0 else None
        for x0 in(0,L-ST):
            H=[ol('point',.27,hh,x0+ST/2+d,zz) for d in(-.24,.24) for zz,hh in((z0+.12,5.35),(zm+.12,z1-zm-.65))];pwall(g,'tb',[(x0,z0),(x0+ST,z0),(x0+ST,z1),(x0,z1)],H,0,.09,back='tb')
        for x,sg in((ST,1),(L-ST,-1)):V=[(x,0,z0),(x,.10,z0),(x,.10,z1-.42),(x,0,z1-.42)];g.poly('tb',V if sg>0 else V[::-1])
        pwall(g,'tb',[(ST,z1-.42),(L-ST,z1-.42),(L-ST,z1),(ST,z1)]);g.poly('tb',[(ST,0,z1-.42),(ST,.1,z1-.42),(L-ST,.1,z1-.42),(L-ST,0,z1-.42)]);g.box('tt',ST,L-ST,.04,.12,z1-.62,z1-.42)
        zo=Z+20.6;H=[];lo=z0+.0;w=1.62 if i==3 else 1.5
        if i!=1:H.append(ol('point',w,4.95,L/2,z0+.15,9))
        if i!=3:H.append(ol('circle',1.2,0,L/2,zo,9))
        pwall(g,'tb',[(ST,z0),(L-ST,z0),(L-ST,z1-.42),(ST,z1-.42)],H,.1,.22)
        if i!=1:
            A=ol('point',w,4.95,L/2,z0+.15,9);ringb(g,'tt',A,ol('point',w+.36,5.2,L/2,z0+.15,9),.06,.12);h=3.45;pwall(g,'tb',A,[[(L/2-.62,z0+.151),(L/2+.62,z0+.151),(L/2+.62,z0+.15+h),(L/2-.62,z0+.15+h)]],.32,.05);louvre(g,s,L/2,z0+.16,1.24,h-.01,.38);g.box('tt',L/2-w/2-.12,L/2+w/2+.12,.0,.36,z0+.03,z0+.15)
        if i!=3:ringb(g,'tt',ol('circle',1.2,0,L/2,zo,9),ol('circle',1.56,0,L/2,zo,9),.065,.12,0);s.unit(('ocu',.6,1),ocu(0,0,.6,True),id,M@Matrix.Translation((L/2,.27,zo)))
        else:
            n=20 if s.L else 48;O=[(L/2+.66*math.cos(t),zo+.66*math.sin(t)) for t in[j/n*6.28319 for j in range(n)]];prism(g,'ck',O,.03,.11);ringb(g,'iron',[(L/2+(a-L/2)*.985,zo+(b-zo)*.985) for a,b in O],[(L/2+(a-L/2)*1.07,zo+(b-zo)*1.07) for a,b in O],.0,.11,0)
            for j in range(12):t=j/12*6.28319;g.box('black',L/2+.54*math.sin(t)-.018,L/2+.54*math.sin(t)+.018,.022,.028,zo+.54*math.cos(t)-.055,zo+.54*math.cos(t)+.055)
            for t,l,r in((-1.05,.34,.022),(.95,.52,.016)):dx,dz=math.sin(t),math.cos(t);prism(g,'black',[(L/2-dx*.1-dz*r,zo-dz*.1+dx*r),(L/2-dx*.1+dz*r,zo-dz*.1-dx*r),(L/2+dx*l+dz*r*.4,zo+dz*l-dx*r*.4),(L/2+dx*l-dz*r*.4,zo+dz*l+dx*r*.4)],.012,.018)
        s.done(g,id+' shaft',M)
    g=G();a=zc;g.sweep('tt',[(-.05,a-.38),(.04,a-.38),(.04,a-.30),(.11,a-.22),(.11,a-.14),(.24,a-.02),(.24,a+.05),(.31,a+.05),(.31,a+.14),(-.05,a+.14)],loop(P),False);g.sweep('zinc',[(-.24,a+.142),(.34,a+.142),(.34,a+.165),(-.24,a+.46)],loop(P),False)
    g.sweep('tt',[(-.05,a+.30),(.15,a+.30),(.15,a+.92),(.0,a+1.06),(-.05,a+1.06)],loop(U),False)
    z=zt-.45;g.sweep('tt',[(-.05,z-.10),(.035,z-.10),(.035,z+.02),(.09,z+.10),(.09,z+.20),(.22,z+.33),(.22,z+.40),(.30,z+.40),(.30,z+.52),(-.05,z+.52)],loop(U),False);g.sweep('zinc',[(-.05,z+.522),(.33,z+.522),(.33,z+.545),(-.05,z+.60)],loop(U),False);g.poly('zinc',[(x,y,z+.575) for x,y in U])
    zt=z+.57;C=sum((Vector(p) for p in U),Vector((0,0)))/4;ex=(Vector(U[1])-Vector(U[0])).normalized();ey=Vector((-ex.y,ex.x));R=lambda a,b,z:Vector((*(C+ex*a+ey*b),z));sq=lambda a,b,z:[R(-a,-b,z),R(a,-b,z),R(a,b,z),R(-a,b,z)]
    def tier(k,a0,b0,z0,a1,b1,z1,mat='sl',cut=False):
        A,B=sq(a0,b0,z0),sq(a1,b1,z1)
        for j in range(4):
            if cut or s.L:g.poly(mat,[A[j],A[(j+1)%4],B[(j+1)%4],B[j]])
            else:s.roofq(id,A[j],A[(j+1)%4],B[(j+1)%4],B[j],mat,.2,.17,q)
    ha,hb=1.62,1.85;tier(0,ha,hb,zt-.02,ha-.06,hb-.06,zt+1.05);path=[v.to_2d()[:] for v in sq(ha-.06,hb-.06,0)];g.sweep('zinc',[(-.1,zt+1.02),(.13,zt+1.02),(.13,zt+1.12),(-.1,zt+1.24)],loop(path),False)
    tier(1,ha-.02,hb-.02,zt+1.14,ha*.80,hb*.80,zt+1.95) ;tier(2,ha*.80,hb*.80,zt+1.95,.24,.24,zt+9.1)
    for a,z0,z1 in((.27,zt+9.05,zt+9.2),(.33,zt+9.2,zt+9.3),(.24,zt+9.3,zt+9.45),(.36,zt+9.45,zt+9.56)):V=sq(a,a,z0)+sq(a,a,z1);g.add('cu',V,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
    T=R(0,0,zt+9.98);g.ball('gd',T,.42,.42,.42,14 if s.L else 32,8 if s.L else 18);g.tube('iron',[T+Vector((0,0,.3)),T+Vector((0,0,2.3))],.045,8)
    for d in(ex,ey):v=Vector((*d,0));k=T+Vector((0,0,1.65));g.tube('iron',[k-v*.6,k+v*.6],.035,6);[g.ball('iron',k+v*.6*t,.06,.06,.06,6,3) for t in(-1,1)]
    g.ball('iron',T+Vector((0,0,2.32)),.06,.06,.06,6,3)
    Ls,Lw=math.dist(U[0],U[1])/2-.42,math.dist(U[1],U[2])/2-.42
    for a in(-1,1):
        for b in(-1,1):
            o=lambda h,z:[R(a*Ls+i*h,b*Lw+j*h,z) for i,j in((-1,-1),(1,-1),(1,1),(-1,1))];K=[(.46,zt-.02),(.46,zt+.42),(.52,zt+.42),(.52,zt+.5),(.33,zt+.95),(.25,zt+1.35),(.10,zt+2.85)]
            for(h0,z0),(h1,z1) in zip(K,K[1:]):
                A,B=o(h0,z0),o(h1,z1)
                for j in range(4):
                    if z1-z0>.39 and not s.L:s.roofq(id,A[j],A[(j+1)%4],B[(j+1)%4],B[j],'sl',.13,.12,q)
                    else:g.poly('sl',[A[j],A[(j+1)%4],B[(j+1)%4],B[j]])
            V=o(.14,zt+2.83)+o(.14,zt+2.95);g.add('cu',V,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]);t=R(a*Ls,b*Lw,zt+3.03);g.ball('cu',t,.1,.1,.1,8,5);g.tube('iron',[t,t+Vector((0,0,.75))],.018,6);v=Vector((*ey,0))*.22;k=t+Vector((0,0,.52));g.tube('iron',[k-v,k+v],.016,6)
    g.tube('iron',[R(ha*.8,.3,zt+1.9),R(.27,.05,zt+9),],.008,4)                                   # lightning conductor
    s.done(g,id+' details',None,{'tt':.01},('gd',))
def hiproof(s,id,E,ez,rA,rB,mat,q):pass
def annex(s,Z,q):
    id='s239';P=[(728.1,756.06),(732.81,755.48),(733.86,762.89),(729.02,763.49)];zt=Z+3.25
    for i in(0,2,3):                                                     # south, north, west
        M,L=fr(P[i],P[(i+1)%4]);g=G();H=[];W=[]
        if i==0:W=[('win',1.75,1.35,.62,.95),('door',3.55,.0,.85,1.75)]
        if i==2:W=[('win',2.4,1.35,.62,.95)]
        if i==3:W=[('big',4.7,.02,1.55,2.2)]
        H=[ol('seg',w,h,x,Z+z) for k,x,z,w,h in W];pwall(g,'aw',[(0,Z-.6),(L,Z-.6),(L,zt),(0,zt)],H,0,.22);g.box('bb',0,L,-.03,.0,Z-.6,Z+.28) if i!=3 else [g.box('bb',a,b,-.03,.0,Z-.6,Z+.28) for a,b in((0,3.9),(5.5,L))]
        for k,x,z,w,h in W:
            if k=='win':s.win(id,M,x,Z+z,w,h,.12,'seg',2,(.6,),'dk',3);g.box('bb',x-w/2-.06,x+w/2+.06,-.06,.05,Z+z-.07,Z+z)
            else:
                O=ol('seg',w,h,x,Z+z);g.poly('dk',[(a,.2,b) for a,b in O]);n=int(w/.14)
                for j in range(n+1):X=x-w/2+w*j/n;g.box('dk',X-.012,X+.012,.17,.2,Z+z,topz(O,min(max(X,x-w/2+.01),x+w/2-.01)))
                for zz in(.4,h-.55):g.box('iron',x-w/2+.04,x+w/2-.04,.16,.175,Z+z+zz,Z+z+zz+.05)
                g.box('stone',x-w/2-.1,x+w/2+.1,-.35,.2,Z-.2,Z+z+.03)
        if i==3:g.box('enamel',2.2,2.75,-.03,.0,Z+1.3,Z+1.9);g.box('iron',3.42,3.46,-.22,0,Z+2.35,Z+2.38);g.box('iron',3.36,3.52,-.3,-.14,Z+2.05,Z+2.34)
        s.done(g,id+' walls',M)
    g=G();C=[P[1],P[2]];open_=[P[2],P[3],P[0],P[1]];ez=zt-.02;g.sweep('aw',[(-.03,zt-.24),(.05,zt-.2),(.12,zt-.06),(.12,zt+.0),(-.03,zt+.03)],open_);E=offs_open(open_,.22);s.gutter(g,E,ez,.06)
    r0=Vector((730.82,759.43,Z+8.55));tm=(Vector((*P[1],0))+Vector((*P[2],0)))/2;r1=Vector((tm.x,tm.y,Z+8.55));v=lambda k:Vector((*E[k],ez))
    s.roofq(id,v(2),v(3),r1,r0,'nt',q=q);s.roofq(id,v(0),v(1),r0,r1,'nt',q=q);s.roofq(id,v(1),v(2),r0,r0,'nt',q=q)
    for a,b in((v(1),r0),(v(2),r0),(r0,r1)):s.hips(g,a+Vector((0,0,.05)),b+Vector((0,0,.05)))
    # eyebrow window in the west hip
    m=(v(1)+v(2))/2;d=(r0-m);p=m+d*.40;t=(v(2)-v(1)).normalized();f=Vector((-d.x,-d.y,0)).normalized();n=9;w=.95;fr_=[p+t*(w*(i/n*2-1))+Vector((0,0,.42*math.cos((i/n*2-1)*math.pi/2)**1.3))+f*.12 for i in range(n+1)];slope=d.z/math.hypot(d.x,d.y);bk=[a-f*((a.z-p.z)/slope+.25)+Vector((0,0,.05)) for a in fr_]
    g.add('nt',fr_+bk,[(i,i+1,n+2+i,n+1+i) for i in range(n)]);g.add('black',[a+Vector((0,0,-.05))-f*.05 for a in fr_]+[p+t*w-f*.05-Vector((0,0,.12)),p-t*w-f*.05-Vector((0,0,.12))],[tuple(range(n+3))]);g.tube('nt',fr_,.035,5);s.done(g,id+' details')
def vestry(s,Z,q):
    id='s240';A,B,C,D=(745.28,752.73),(744.91,749.72),(749.45,749.16),(749.84,752.23);zt=Z+2.95;zr=Z+4.6
    for a,b,k in((A,B,0),(B,C,1),(C,D,2)):
        M,L=fr(a,b);g=G();H=[]
        if k==0:H=[('door',L*.55,.05,.9,2.0)]
        if k==1:H=[('win',L*.62,1.2,.85,1.05)]
        pwall(g,'aw',[(0,Z-.6),(L,Z-.6),(L,zt),(0,zt)],[ol('rect',w,h,x,Z+z) for _,x,z,w,h in H],0,.16)
        for t,x,z,w,h in H:
            if t=='win':s.win(id,M,x,Z+z,w,h,.1,'rect',2,(.68,),'wpaint',4);g.box('aw',x-w/2-.06,x+w/2+.06,-.06,.04,Z+z-.07,Z+z-.0)
            else:g.box('door',x-w/2,x+w/2,.12,.17,Z+z,Z+z+h);[g.box('door',x-w/2+.1,x+w/2-.1,.10,.13,Z+z+u,Z+z+v) for u,v in((.15,.9),(1.05,1.85))];g.box('stone',x-w/2-.1,x+w/2+.1,-.4,.12,Z-.2,Z+z)
        s.done(g,id+' vestry',M)
    g=G();E=offs_open([A,B,C,D],.2);ez=zt+.0;g.sweep('aw',[(-.03,zt-.12),(.10,zt-.08),(.10,zt+.0),(-.03,zt+.04)],[A,B,C,D]);s.gutter(g,E,ez,.05);v=lambda k:Vector((*E[k],ez+.02));u=(Vector(D)-Vector(A)).normalized();r=lambda t,zz=zr:Vector((*(Vector(A)+(Vector(D)-Vector(A))*t),zz));r0,r1=r(.3),r(.7)
    s.roofq(id,v(1),v(2),r1,r0,'nt',q=q);s.roofq(id,v(0),v(1),r0,r0,'nt',q=q);s.roofq(id,v(2),v(3),r1,r1,'nt',q=q)
    for a,b in((v(1),r0),(v(2),r1)):s.hips(g,a+Vector((0,0,.05)),b+Vector((0,0,.05)),r=.09)
    g.tube('zinc',[r0+Vector((0,-.03,.04)),r1+Vector((0,-.03,.04))],.05,6);s.done(g,id+' vestry details')
# ---------- chapel
def chapel(s):
    id='s210';Z=.1;q=random.Random(1912);SW,E_,N_,W_=(685.13,776.18),(690.6,780.18),(683.11,790.4),(678.27,785.54);dv=(Vector(N_)-Vector(E_)).normalized();B=6.78;mid=B/2;ML=9.6;ez=7.38;rz=10.75;pl=Z+1.45
    M,_=fr(SW,E_);loc=lambda x,y,z:M@Vector((x,y,z));k_=(rz-ez)/mid
    # front gable
    g=G();z0=pl+.05;D=ol('point',1.45,3.0,mid,z0);R=ol('circle',1.25,0,mid,Z+7.55,9);up=[(B,-.5),(B,ez+.35),(mid+.55,rz+.05),(mid+.55,rz+.75),(mid+.22,rz+.75),(mid+.22,rz+1.15),(mid-.22,rz+1.15),(mid-.22,rz+.75),(mid-.55,rz+.75),(mid-.55,rz+.05),(0,ez+.35),(0,-.5)]
    SL=[[(mid+d-.045,rz-.25),(mid+d+.045,rz-.25),(mid+d+.045,rz+.55),(mid+d-.045,rz+.55)] for d in(-.24,0,.24)]
    pwall(g,'cw',up[::-1][0:1]+up[0:1]+up[1:-1],[D,R]+SL,0,.3,'cb');[g.poly('dk',[(a,.12,b) for a,b in h]) for h in SL]
    g.poly('cw',[(x,.36,z) for x,z in([(0,ez-.6),(B,ez-.6)]+up[1:-1])[::-1]])
    ys=(-.0,.36)
    for w0,w1,z in((-.62,-.2,rz+.75),(.2,.62,rz+.75),(-.29,.29,rz+1.15)):g.box('cb',mid+w0,mid+w1,-.07,.43,z,z+.1);c0=(w0+w1)/2+mid;prism(g,'dk',[(mid+w0-.02,z+.1),(mid+w1+.02,z+.1),(c0,z+.36)],-.09,.45)
    for a,b in(((0,ez+.35),(mid-.55,rz+.05)),((B,ez+.35),(mid+.55,rz+.05))):beam(g,'cb',a,b,0,.12,.30,-.06,.0);beam(g,'cb',a,b,0,.12,.0,.0,.42);beam(g,'cb',a,b,0,.04,.12,-.10,.0) ;beam(g,'dk',a,b,0,.17,-.12,-.12,.46)
    def corner(g,x0,x1,zb,zt):
        g.box('cb',x0,x1,-.10,.02,zb,zt);n=int((zt-zb)/.15);sd=1 if x0<1 else -1;X=x1 if sd>0 else x0
        for i in range(0,n,2):g.box('cb',min(X,X+sd*.07),max(X,X+sd*.07),-.045,.01,zb+i*.15,zb+i*.15+.15)
    for x0,x1 in((0,.36),(B-.36,B)):corner(g,x0,x1,pl,ez+.25);g.box('cb',x0-.03,x1+.03,-.16,.44,ez+.25,ez+.45);prism(g,'dk',[(x0-.06,ez+.45),(x1+.06,ez+.45),((x0+x1)/2,ez+.72)],-.18,.46)
    g.box('cb',-.03,B+.03,-.06,.02,Z-.6,pl);g.sweep('cb',[(.06,pl-.0),(.09,pl+.0),(.0,pl+.08),(0,pl)],[(0,0),(B,0)])
    # rose
    for a,b,y in((1.25,1.75,-.05),(1.05,1.25,.03)):ringb(g,'cb',ol('circle',a,0,mid,Z+7.55,9),ol('circle',b,0,mid,Z+7.55,9),y,.28,0)
    def disc(a,b,r):return[(a+r*math.cos(t),b+r*math.sin(t)) for t in[i/(6 if s.L else 12)*6.28319 for i in range(6 if s.L else 12)]]
    zz=Z+7.55;pwall(g,'cb',ol('circle',1.05,0,mid,zz,9),[disc(mid,zz,.1)]+[disc(mid+.3*math.cos(t),zz+.3*math.sin(t),.125) for t in[i*math.pi/3+.52 for i in range(6)]],.10,.1,'cw');g.poly('glass',[(a,.21,b) for a,b in ol('circle',1.06,0,mid,zz,9)]);g.poly('room',[(a,.28,b) for a,b in ol('circle',1.24,0,mid,zz,9)])
    # portal, canopy, steps
    ringb(g,'cb',D,ol('point',1.95,3.3,mid,z0),-.05,.02);ringb(g,'cw',ol('point',1.95,3.3,mid,z0),ol('point',2.1,3.4,mid,z0),-.02,.02);n=10;O=ol('point',1.45,3.0,mid,z0);g.poly('dk',[(a,.26,b) for a,b in O])
    for i in range(1,n):X=mid-.725+1.45*i/n;g.box('dk',X-.014,X+.014,.235,.26,z0,topz(O,X))
    g.box('dk',mid-.725,mid+.725,.20,.26,z0+1.78,z0+1.88);g.box('dk',mid-.03,mid+.03,.205,.26,z0,z0+1.8)
    for sx in(-1,1):
        for zz in(.35,1.4):g.box('iron',mid+sx*.68-(.5 if sx>0 else 0),mid+sx*.68+(.5 if sx<0 else 0),.222,.236,z0+zz,z0+zz+.05)
        a=mid+sx*1.15;g.box('cb',a-.2,a+.2,-.62,.0,pl,pl+2.0);g.box('ac',a-.24,a+.24,-.66,.0,pl+2.0,pl+2.1);x0,x1=sorted((mid+sx*.95,mid+sx*1.5));g.box('cb',x0,x1,-1.55,-.06,Z-.6,pl+.45);g.box('dk',x0-.05,x1+.05,-1.6,-.06,pl+.45,pl+.54);x0,x1=sorted((mid+sx*1.0,mid+sx*1.5));g.box('cb',x0,x1,-2.25,-1.55,Z-.6,Z+.95);g.box('dk',x0-.05,x1+.05,-2.3,-1.55,Z+.95,Z+1.04)
        A,T=(mid+sx*1.62,pl+2.0),(mid,pl+4.35);V=[A,T];l=math.dist(A,T);nx,nz=(T[1]-A[1])/l*sx,abs(T[0]-A[0])/l;t=.09
        V=[(A[0],y,A[1]) for y in(-1.0,.0)]+[(T[0],y,T[1]) for y in(.0,-1.0)];Q=V+[(x+nx*t,y,z+nz*t) for x,y,z in V[:2]]+[(T[0],y,T[1]+t/nz) for y in(.0,-1.0)];g.add('dk',Q,[(0,1,2,3),(7,6,5,4),(0,4,5,1),(3,7,4,0),(2,6,7,3)] if sx>0 else[(3,2,1,0),(4,5,6,7),(1,5,4,0),(0,4,7,3),(3,7,6,2)])
        g.box('dk',mid+sx*1.15-.06,mid+sx*1.15+.06,-.95,-.0,pl+2.1,pl+2.25);beam(g,'dk',(mid+sx*1.45,pl+2.12),(mid,pl+4.2),0,.0,.14,-.92,-.82);beam(g,'dk',(mid+sx*1.15,pl+2.2),(mid+sx*.35,pl+3.2),0,.05,.05,-.90,-.84)
        g.tube('iron',[(mid+sx*.88,-.2,pl+.95),(mid+sx*.88,-1.5,pl+.95),(mid+sx*.88,-2.6,Z+.95),(mid+sx*.88,-2.6,Z)],.016,6)
    g.box('dk',mid-1.05,mid+1.05,-.91,-.83,pl+2.72,pl+2.84);g.box('dk',mid-.05,mid+.05,-.91,-.83,pl+2.84,pl+4.1);g.tube('iron',[(mid,-.03,pl+4.3),(mid,-.03,pl+5.2)],.016,6);g.box('iron',mid-.2,mid+.2,-.045,-.02,pl+4.9,pl+4.93)
    g.box('ac',mid-.95,mid+.95,-1.1,.3,pl-.12,pl+.05);nst=8
    for i in range(1,nst):y=-1.1-(i-1)*.27;g.box('ac',mid-.95 if i<4 else mid-1.0,mid+.95 if i<4 else mid+1.0,y-.27-.02,y+.1,Z-.5,pl-.12-(i-1)*(pl-.12-Z)/nst-.02-(.0))
    g.box('iron',.75,1.0,-.10,-.0,pl+.9,pl+1.2);s.done(g,id+' front',M,{'dk':.006,'ac':.01})
    # long sides
    for side in(0,1):
        a,b=(E_,N_) if side==0 else(W_,SW);M2,L=fr(a,b);g=G();X=(lambda u:u) if side==0 else(lambda u:L-u);bx=lambda m,u0,u1,y0,y1,z0,z1:g.box(m,min(X(u0),X(u1)),max(X(u0),X(u1)),y0,y1,z0,z1);rc=lambda u0,u1,z0,z1:[(min(X(u0),X(u1)),z0),(max(X(u0),X(u1)),z0),(max(X(u0),X(u1)),z1),(min(X(u0),X(u1)),z1)]
        c0,c1=2.65,6.95;cm=(c0+c1)/2;ca=9.45;ze=ez-.03
        BW=[(1.6,Z+.25,1.2,1.05),(5.15,Z+.25,1.2,1.05),(8.2,Z+.25,1.1,1.05)]
        pwall(g,'cb',rc(0,L,-.5,pl),[ol('seg',w,h,X(u),z) for u,z,w,h in BW],-.06,.2);g.sweep('cb',[(.06,pl),(.09,pl),(.0,pl+.08),(0,pl)],[(0,0),(L,0)])
        for u,z,w,h in BW:s.win(id,M2,X(u),z,w,h,.08,'seg',2,(),'dk',3);ringb(g,'sb',ol('seg',w,h,X(u),z),ol('seg',w+.3,h+.2,X(u),z),-.075,-.05)
        for u0,u1 in((0,c0),(c1,ML)):
            pwall(g,'cw',rc(u0,u1,pl,ze));bx('cb',u0,u1,-.05,.02,ze-1.0,ze-.68);bx('cb',u0,u1,-.05,.02,ze-.32,ze-.16);bx('cb',u0,u1,-.12,.02,ze-.16,ze)
            n=int((u1-u0)/(.3 if s.L else .15))
            for i in range(n):t=u0+(i+.5)*(u1-u0)/n;bx('sb',t-.035,t+.035,-.085,-.05,ze-.93,ze-.75);bx('cb',t-.035,t+.035,-.10,-.05,ze-.30,ze-.16)
        w,h=1.75,3.95;zw=pl+1.25;O=ol('point',w+.36,h+.3,X(cm),zw);G_=rc(c0,c1,pl,ez+.1);pwall(g,'cw',G_[:3]+[(X(cm),ca+.1)]+G_[3:],[O],-.06,.16,'cb');I=ol('point',w,h,X(cm),zw);ringb(g,'cb',I,O,.10,.40);ringb(g,'cb',O,ol('point',w+.56,h+.46,X(cm),zw),-.10,-.05)
        Zt=zw+h
        n=int(h/.3)
        for i in range(n):
            for sx in(-1,1):g.box('cb',X(cm)+sx*(w/2+.31)-.04,X(cm)+sx*(w/2+.31)+.04,-.085,-.055,zw+.1+i*.3,zw+.25+i*.3) if zw+.25+i*.3<zw+h-w*.75 else None
        bx('dk',cm-w/2-.25,cm+w/2+.25,-.16,.12,zw-.12,zw)
        for i in range(8):t=cm-w/2+(i+.5)*w/8;bx('cb',t-.055,t+.055,-.09,-.05,pl+.1,zw-.12)
        def big(g,w=w,h=h):
            O=ol('point',w,h);g.poly('glass',[(a_,.06,b_) for a_,b_ in O]);g.poly('room',[(a_,.6,b_) for a_,b_ in O]);n=len(O);g.add('roomw',[(a_,.06,b_) for a_,b_ in O]+[(a_,.6,b_) for a_,b_ in O],[(j,(j+1)%n,n+(j+1)%n,n+j) for j in range(n)]);ringb(g,'cb',ol('point',w-.16,h-.14,0,.08),O,-.04,.08,0)
            zs=h-1.62;g.box('cb',-.06,.06,-.05,.08,.05,zs+.5);[g.box('dk',-w/2+.08,w/2-.08,.02,.06,zs*k/4-.015,zs*k/4+.015) for k in(1,2,3)]
            for sx in(-1,1):J=ol('point',w/2-.14,.75,sx*w/4,zs);ringb(g,'cb',J,ol('point',w/2-.02,.84,sx*w/4,zs),-.035,.06)
            C=(0,h-.82);r=.36;k=10 if s.L else 24;ringb(g,'cb',[(C[0]+(r-.07)*math.cos(t),C[1]+(r-.07)*math.sin(t)) for t in[i/k*6.28319 for i in range(k)]],[(C[0]+(r+.03)*math.cos(t),C[1]+(r+.03)*math.sin(t)) for t in[i/k*6.28319 for i in range(k)]],-.035,.06,0)
            for i in range(6):t=i*math.pi/3;g.box('cb',C[0]+.17*math.cos(t)-.02,C[0]+.17*math.cos(t)+.02,-.02,.05,C[1]+.17*math.sin(t)-.12,C[1]+.17*math.sin(t)+.12)
            # wire screen
            for i in range(1,5 if s.L else 12):
                k=5 if s.L else 12;x=-w/2+w*i/k;g.box('iron',x-.004,x+.004,-.09,-.082,0,topz(O,x))
            for i in range(1,5 if s.L else 20):zz=h*i/(5 if s.L else 20)*.78;g.box('iron',-w/2+.02,w/2-.02,-.09,-.082,zz-.004,zz+.004)
        s.unit(('chapel big',),big,id,M2@Matrix.Translation((X(cm),.22,zw)))
        for u0,u1 in((c0,c0+.3),(c1-.3,c1)):
            bx('cb',u0,u1,-.16,.02,pl,ez+.05);bx('cb',u0-.03,u1+.03,-.22,.3,ez+.05,ez+.25);x0,x1=sorted((X(u0-.05),X(u1+.05)));prism(g,'dk',[(x0,ez+.25),(x1,ez+.25),((x0+x1)/2,ez+.5)],-.24,.32)
            sd=1 if u0==c0 else -1;e=u1 if sd>0 else u0
            for i in range(0,int((ez-pl)/.15),2):bx('cb',*(sorted((e,e+sd*.07))),-.10,-.05,pl+i*.15,pl+i*.15+.15)
        for u in(c0,c1):beam(g,'cb',(X(u),ez+.12),(X(cm),ca+.12),0,.12,.22,-.12,-.06);beam(g,'cb',(X(u),ez+.12),(X(cm),ca+.12),0,.12,.04,-.06,.25);beam(g,'dk',(X(u),ez+.12),(X(cm),ca+.12),0,.17,-.12,-.16,.29)
        bx('cw',cm-.15,cm+.15,-.10,.28,ca-.35,ca+.42);bx('ac',cm-.2,cm+.2,-.15,.33,ca+.42,ca+.52)
        corn=[(0,.36),(ML-.18,ML+.18)]
        for u0,u1 in corn:
            bx('cb',u0,u1,-.10,.02,pl,ez+(.25 if u0==0 else .1))
            for e,sd in(((u1,1),) if u0==0 else((u0,-1),(u1,1))):
                for i in range(0,int(((5.7 if (sd>0 and u0>0) else ze-1)-pl)/.15),2):bx('cb',*sorted((e,e+sd*.07)),-.045,.01,pl+i*.15,pl+i*.15+.15)
        bx('cb',ML-.2,ML+.2,-.2,.4,ez+.1,ez+.45);x0,x1=sorted((X(ML-.24),X(ML+.24)));prism(g,'dk',[(x0,ez+.45),(x1,ez+.45),((x0+x1)/2,ez+.7)],-.22,.42)
        # low rear part
        az=5.85;H=[]
        if side==0:H=[(ML+.95,pl+.02,.85,1.95,'door'),(ML+2.15,pl+1.1,.55,.9,'win')]
        else:H=[(ML+1.05,pl+1.1,.55,.9,'win')]
        pwall(g,'cw',rc(ML,L,pl,az),[ol('seg',w_,h_,X(u),z) for u,z,w_,h_,_ in H],0,.2);bx('cb',ML,L,-.05,.02,az-.32,az-.12);bx('cb',ML,L,-.10,.02,az-.12,az);bx('cb',L-.03,L,-.03,.0,pl,az-.3)
        for u,z,w_,h_,t in H:
            ringb(g,'cb',ol('seg',w_,h_,X(u),z),ol('seg',w_+.26,h_+.17,X(u),z),-.035,.02)
            if t=='win':s.win(id,M2,X(u),z,w_,h_,.12,'seg',2,(.6,),'dk',3);bx('cb',u-w_/2-.1,u+w_/2+.1,-.08,.05,z-.1,z)
            else:
                g.poly('dk',[(a_,.18,b_) for a_,b_ in ol('seg',w_,h_,X(u),z)]);bx('ac',u-.7,u+1.1,-1.15,-.06,pl-.14,pl);bx('cb',u-.65,u+1.05,-1.1,-.06,-.5,pl-.14)
                for i in range(7):bx('ac',u+1.1+i*.27,u+1.4+i*.27,-1.1,-.12,pl-.14-(i+1)*.17-.06,pl-.14-(i+1)*.17+.0)
                bx('cb',u+1.05,u+2.7,-1.05,-.2,-.5,Z+.12)
                for y in(-1.1,):
                    P=[(X(u-.65),y,pl+.9),(X(u+1.1),y,pl+.9),(X(u+3.0),y,Z+.95)];g.tube('iron',P,.018,6)
                    for uu,zb in((u-.65,pl),(u+.2,pl),(u+1.1,pl),(u+2.05,pl-.75),(u+3.0,Z-.2)):g.tube('iron',[(X(uu),y,zb-.1),(X(uu),y,zb+.92)],.014,6)
        s.gutter(g,[(min(X(-.0+.4),X(c0-.05)),-.17),(max(X(.4),X(c0-.05)),-.17)],ez-.02,.055);s.gutter(g,[(min(X(c1+.05),X(ML-.2)),-.17),(max(X(c1+.05),X(ML-.2)),-.17)],ez-.02,.055);s.gutter(g,[(min(X(ML+.2),X(L)),-.17),(max(X(ML+.2),X(L)),-.17)],az,.055)
        for u,zt in((.62,ez-.05),(ML-.45,ez-.05),(L-.2,az-.05)):s.pipe(g,(X(u),0),(0,-1),zt,Z,.16)
        s.done(g,id+' side',M2,{'ac':.01})
        # roofs of this side
        ov=.18;at=lambda u,y,z:M2@Vector((X(u),y,z));mc=[(.40,ez,rz,ML-.18)]
        nb=lambda u,y:None
        ridge=lambda u,z:M@Vector((mid,u,z))
        for u0,u1,e_,r_ in((.40,ML-.16,ez-.02,rz),(ML+.18,None,az,az+k_*mid)):
            if u1 is None:u1=L-.33;ru=(12.67+11.6)/2-.33
            else:ru=u1
            A,B_=at(u0,-ov,e_),at(u1,-ov,e_);T0,T1=ridge(u0,r_),ridge(ru,r_)
            cuts=[(u0,c0-.0,0),(c0,c1,1),(c1,u1,0)] if e_>7 else[(u0,u1,0)]
            for w0,w1,mid_ in cuts:
                y=.10 if mid_ else -ov;e2=e_+(k_*(ov+.10) if mid_ else 0);f=lambda w:w0 if False else w
                A,B_=at(w0,y,e2),at(w1,y,e2);T0,T1=ridge(w0,r_),ridge(ru if w1==u1 else w1,r_)
                if side==0:s.roofq(id,A,B_,T1,T0,'ct',q=q)
                else:s.roofq(id,B_,A,T0,T1,'ct',q=q)
        # small roof behind the cross gable
        g=G();d=(ca-ez)/k_;V0,V1,Tf,Tb=at(c0+.05,.0,ez+.06),at(c1-.05,.0,ez+.06),at(cm,.2,ca+.05),at(cm,d+.05,ca+.05);iv=(Tb-Tf).normalized()*.02
        for v_ in(V0,V1):
            a_,b_,c__,d_=v_,v_+iv,Tb,Tf
            if (b_-a_).cross(d_-a_).z<0:a_,b_,c__,d_=b_,a_,d_,c__
            s.roofq(id,a_,b_,c__,d_,'ct',q=q)
        s.hips(g,Tf+Vector((0,0,.03)),Tb+Vector((0,0,.03)),'ct',.08);s.done(g,id+' cross roof')
    # rear gables: between nave and low part, and the end wall
    g=G();p=M.inverted()@Vector((*W_,0));r=M.inverted()@Vector((*N_,0))
    y=ML;P=[(0,5.2),(B,5.2),(B,ez+.33),(mid+.35,rz+.25),(mid+.35,rz+.85),(mid-.35,rz+.85),(mid-.35,rz+.25),(0,ez+.33)];prism(g,'cw',P,y-.17,y+.17)
    for sx in(0,B):beam(g,'cb',(sx,ez+.33),(mid+(-.35 if sx==0 else .35),rz+.25),0,.1,.0,y-.22,y+.22);beam(g,'dk',(sx,ez+.33),(mid+(-.35 if sx==0 else .35),rz+.25),0,.15,-.10,y-.26,y+.26)
    prism(g,'cb',[(mid-.4,rz+.85),(mid+.4,rz+.85),(mid+.4,rz+.95),(mid-.4,rz+.95)],y-.22,y+.22);prism(g,'dk',[(mid-.42,rz+.95),(mid+.42,rz+.95),(mid,rz+1.3)],y-.24,y+.24);g.box('cw',mid-1.5,mid-1.05,.75,1.2,rz-1.6,rz+1.55);g.box('cb',mid-1.55,mid-1.0,.7,1.25,rz+1.55,rz+1.65);g.box('black',mid-1.4,mid-1.15,.85,1.1,rz+1.65,rz+1.66)
    s.hips(g,(mid,.4,rz+.04),(mid,ML-.18,rz+.04),'ct',.09);s.hips(g,(mid,ML+.18,5.85+k_*mid+.04),(mid,(12.67+11.6)/2-.35,5.85+k_*mid+.04),'ct',.09);s.done(g,id+' gables',M,{'cb':.008})
    M3,L=fr(N_,W_);g=G();az=5.85;t=az+k_*mid;H=[ol('seg',.7,1.1,L*.5,pl+1.2)];pwall(g,'cw',[(0,pl),(L,pl),(L,az+.25),(L/2,t+.25),(0,az+.25)],H,0,.2);pwall(g,'cb',[(0,-.5),(L,-.5),(L,pl),(0,pl)],(),-.06);g.sweep('cb',[(.06,pl),(.09,pl),(.0,pl+.08),(0,pl)],[(0,0),(L,0)]);s.win(id,M3,L*.5,pl+1.2,.7,1.1,.12,'seg',2,(.6,),'dk',3);ringb(g,'cb',H[0],ol('seg',.96,1.27,L*.5,pl+1.2),-.035,.02)
    g.poly('cw',[(0,.3,az-.6),(0,.3,az+.25),(L/2,.3,t+.25),(L,.3,az+.25),(L,.3,az-.6)])
    for sx in(0,L):beam(g,'cb',(sx,az+.25),(L/2,t+.25),0,.1,.25,-.06,.0);beam(g,'cb',(sx,az+.25),(L/2,t+.25),0,.1,.0,.0,.34);beam(g,'dk',(sx,az+.25),(L/2,t+.25),0,.15,-.1,-.1,.38)
    for x0,x1 in((0,.3),(L-.3,L)):corner(g,x0,x1,pl,az+.0)
    for x0,x1 in((-.03,.32),(L-.32,L+.03)):g.box('cb',x0,x1,-.12,.40,az-.12,az+.30)
    s.done(g,id+' rear',M3)
# ---------- school
def school(s):
    id='s148';Z=.66;SW,SE,NE,NW=(515.64,951.19),(541.67,944.89),(546.03,962.72),(519.92,969.03);ze=15.5;pl=Z+2.62;bz=Z+7.2;q=random.Random(34)
    ax=[1.75+j*3.0-(0 if j<3 else 0)+0 for j in range(0)]
    def axes(L):
        d,m=2.62,1.75;D=(L-6*d-2*m)/2;x=m;O=[]
        for i in range(9):O.append(x);x+=D if i in(2,5) else d
        return O
    def bands(g,L,Hs,zs):
        for z in zs:
            x=0
            for a,b in sorted([(h[0]-.12,h[1]+.12) for h in Hs if h[2]-.02<z+.15 and h[3]>z]):
                if a-x>.1:g.box('sd',x,a,-.007,.01,z,z+.15)
                x=max(x,b)
            if L-x>.05:g.box('sd',x,L,-.007,.01,z,z+.15)
    def lintel(g,x,z,w,h=.62):
        a,b=w/2+.12,w/2+.32;prism(g,'kl',[(x-a,z),(x-.2,z),(x-.26,z+h),(x-b,z+h)],-.05,.02);prism(g,'kl',[(x+.2,z),(x+a,z),(x+b,z+h),(x+.26,z+h)],-.05,.02);prism(g,'kl',[(x-.2,z-.03),(x+.2,z-.03),(x+.28,z+h+.12),(x-.28,z+h+.12)],-.085,.02)
    def mould(g,path,L,cut=None):
        g.sweep('sb',[(-.02,pl-.12),(.05,pl-.12),(.09,pl-.03),(.09,pl+.05),(.0,pl+.14),(-.02,pl+.14)],path)
        for pp in([path] if not cut else[[path[0],(cut[0],0)],[(cut[1],0),path[1]]]):g.sweep('sb',[(-.02,bz),(.05,bz),(.05,bz+.08),(-.02,bz+.08)],pp);g.sweep('sb',[(-.02,bz+.30),(.09,bz+.30),(.14,bz+.40),(.14,bz+.48),(.0,bz+.60),(-.02,bz+.60)],pp)
        z=ze-1.0;g.sweep('sb',[(-.02,z),(.05,z),(.05,z+.1),(-.02,z+.1)],path);g.sweep('sb',[(-.02,z+.36),(.10,z+.36),(.10,z+.52),(.17,z+.60),(.17,z+.72),(.24,z+.80),(.24,z+.98),(-.02,z+.98)],path)
        n=int(L/(.42 if s.L else .26))
        for i in range(n):
            x=(i+.5)*L/n;y=.07
            g.box('sb',x-.065,x+.065,-.09,.0,z+.1,z+.36);(cut and cut[0]-.07<x<cut[1]+.07) or g.box('sb',x-.065,x+.065,-.08,.0,bz+.08,bz+.30)
    def window(g,M,x,z,w,h,k,bars,v):
        s.win(id,M,x,z,w,h,.17,'seg' if k==0 else 'rect',2,(.68,),'wpaint',bars,v,sub=k>0);g.add('sb',[(x-w/2-.08,-.09,z-.14),(x+w/2+.08,-.09,z-.14),(x+w/2+.08,.17,z-.14),(x-w/2-.08,.17,z-.14),(x-w/2-.08,-.09,z-.07),(x+w/2+.08,-.09,z-.07),(x+w/2+.08,.17,z+.0),(x-w/2-.08,.17,z+.0)],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(3,0,4,7)])
    FL=[(Z+3.5,2.1),(Z+7.95,2.05),(Z+11.2,2.05)];BZ=[Z+1.0,Z+4.1,Z+5.1,Z+6.4,Z+8.5,Z+9.5,Z+10.7,Z+11.8,Z+12.8]
    for a,b,front in((SW,SE,1),(NE,NW,0)):
        M,L=fr(a,b);g=G();H=[];W=[]
        for x in axes(L):
            W.append((x,Z+.28,.95,1.5,0))
            for z,h in FL:W.append((x,z,1.22,h,1))
        door=None
        if not front:W=[w for w in W if not(w[0]==axes(L)[4] and w[1]<Z+4)];xd=axes(L)[4];door=ol('seg',1.5,2.7,xd,Z+.12)
        pwall(g,'sb',[(0,Z-.6),(L,Z-.6),(L,ze),(0,ze)],[ol('seg' if k==0 else 'rect',w,h,x,z) for x,z,w,h,k in W]+([door] if door else []),0,.22)
        for x,z,w,h,k in W:
            window(g,M,x,z,w,h,k,4 if k else 3,q.choice([0,0,0,1,2]) if k else 0)
            if k and front:lintel(g,x,z+h,w)
            elif k:prism(g,'sb',[(x-w/2-.1,z+h),(x+w/2+.1,z+h),(x+w/2+.2,z+h+.36),(x-w/2-.2,z+h+.36)],-.035,.02)
            else:ringb(g,'sb',ol('seg',w,h,x,z),ol('seg',w+.36,h+.24,x,z),-.03,.02)
            if k and z<Z+4:g.box('sb',x-w/2-.08,x-w/2+.04,-.05,.0,pl+.14,z-.14);g.box('sb',x+w/2-.04,x+w/2+.08,-.05,.0,pl+.14,z-.14)
        if door:
            n=8;g.poly('door',[(p,.2,r) for p,r in door]);[g.box('door',xd-.75+1.5*i/n-.015,xd-.75+1.5*i/n+.015,.17,.2,Z+.12,topz(door,xd-.75+1.5*min(max(i/n,.01),.99))) for i in range(n+1)];g.box('stone',xd-1,xd+1,-.7,.2,Z-.6,Z+.12);ringb(g,'sb',door,ol('seg',1.9,2.95,xd,Z+.12),-.04,.02)
        A=axes(L)
        for i in(2,5):
            m=(A[i]+A[i+1])/2
        bands(g,L,[(x-w/2-(.2 if k else .1),x+w/2+(.2 if k else .1),z-.15,z+h+(.75 if k else .25)) for x,z,w,h,k in W],[z for z in BZ if z>pl+.3 and not bz-.2<z<bz+.6]);mould(g,[(0,0),(L,0)],L)
        g.box('sb',-.0,L,-.045,.0,Z-.6,Z+.22);s.pipe(g,(.3,0),(0,-1),ze-.05,Z,.28);s.pipe(g,(L-.25,0),(0,-1),ze-.05,Z,.28);s.done(g,id+' front' if front else id+' rear',M,{'kl':.012})
    # west gable side with stair windows and porch; east side blank above the gymnasium
    for a,b,k in((NW,SW,0),(SE,NE,1)):
        M,L=fr(a,b);g=G();c=9.05;W=[] if k else[(c,Z+6.1,1.7,2.1,1),(c,Z+10.0,1.7,2.1,1),(c-.42,Z+13.05,.5,.8,0),(c+.42,Z+13.05,.5,.8,0)]
        pwall(g,'sb',[(0,Z-.6),(L,Z-.6),(L,ze),(0,ze)],[ol('rect' if t else 'seg',w,h,x,z) for x,z,w,h,t in W],0,.22)
        if not k:
            for x0,x1 in((c-1.95,c-1.45),(c+1.45,c+1.95)):g.box('sb',x0,x1,-.06,.0,Z+4.6,ze-1.05)
            for x,z,w,h,t in W:
                s.win(id,M,x,z,w,h,.17,'rect' if t else 'seg',3 if t else 1,(.68,) if t else(),'wpaint',4 if t else 0,0,sub=0);g.box('sb',x-w/2-.08,x+w/2+.08,-.08,.17,z-.1,z)
                if t:lintel(g,x,z+h,w)
        bands(g,L,[(x-w/2-.25,x+w/2+.25,z-.15,z+h+.75) for x,z,w,h,t in W],[z for z in BZ if z>pl+.3 and not bz-.2<z<bz+.6]);
        if k:                                                                    # mouldings only where the gymnasium does not stand
            z=ze-1.0;p=[(0,0),(L,0)];g.sweep('sb',[(-.02,z),(.05,z),(.05,z+.1),(-.02,z+.1)],p);g.sweep('sb',[(-.02,z+.36),(.10,z+.36),(.10,z+.52),(.17,z+.60),(.17,z+.72),(.24,z+.80),(.24,z+.98),(-.02,z+.98)],p)
            for i in range(int(L/.42)):x=(i+.5)*.42;g.box('sb',x-.065,x+.065,-.09,.0,z+.1,z+.36)
        else:mould(g,[(0,0),(L,0)],L,(c-1.3,c+1.3))
        if not k:
            s.pipe(g,(.3,0),(0,-1),ze-.05,Z,.28);w=1.3;D=1.62;t=Z+3.3;ap=Z+5.0;dr=ol('seg',1.35,2.45,c,Z+.3)
            pwall(g,'sb',[(c-w,Z-.6),(c+w,Z-.6),(c+w,t),(c,ap),(c-w,t)],[dr],-D,.2);[g.poly('sb',V) for V in([(c-w,-D,Z-.6),(c-w,-D,t),(c-w,0,t),(c-w,0,Z-.6)],[(c+w,-D,Z-.6),(c+w,0,Z-.6),(c+w,0,t),(c+w,-D,t)])];ringb(g,'sb',dr,ol('seg',1.75,2.7,c,Z+.3),-D-.05,-D+.02)
            g.poly('door',[(p,-D+.18,r) for p,r in dr]);[g.box('door',c-.675+1.35*i/8-.015,c-.675+1.35*i/8+.015,-D+.15,-D+.18,Z+.3,topz(dr,c+.66*(i/4-1))) for i in range(9)]
            for i in(0,1):g.box('stone',c-1.1+.0*i,c+1.1,-D-.75+.35*i,-D+.18,Z-.6,Z+.13+.17*i)
            for sx in(-1,1):
                a_,b_=(c+sx*(w+.12),t-.1),(c,ap+.03);n=6
                V=[(a_[0],-D+.3,a_[1]),(a_[0],0,a_[1]),(b_[0],0,b_[1]),(b_[0],-D+.3,b_[1])];V=V if sx<0 else V[::-1]
                if s.L:g.poly('hip',V)
                else:g.tiles('hip',*((V[1],V[0],V[3],V[2]) if False else ((a_[0],0,a_[1]),(a_[0],-D+.3,a_[1]),(b_[0],-D+.3,b_[1]),(b_[0],0,b_[1])) if sx<0 else((a_[0],-D+.3,a_[1]),(a_[0],0,a_[1]),(b_[0],0,b_[1]),(b_[0],-D+.3,b_[1]))),q)
                for i in range(n):                                              # stepped parapet
                    f0,f1=i/n,(i+1)/n;x0,x1=sorted((c+sx*w*(1-f0),c+sx*w*(1-f1)));g.box('sb',x0,x1,-D,-D+.3,t-.25+(ap-t)*f0,t+.22+(ap-t)*f1);g.box('sd',x0-.02,x1+.02,-D-.03,-D+.33,t+.22+(ap-t)*f1,t+.28+(ap-t)*f1)
            g.box('enamel',c+2.3,c+2.95,-.03,.0,Z+1.7,Z+2.15)
        s.done(g,id+(' east' if k else ' west'),M,{'kl':.012})
    # roof
    P=[SW,SE,NE,NW];E=offs(P,.32);r0,r1=Vector((526.04,957.7,17.28)),Vector((535.79,955.35,17.28));v=lambda k:Vector((*E[k],ze+.0));g=G()
    for Q in([v(0),v(1),r1,r0],[v(1),v(2),r1],[v(2),v(3),r0,r1],[v(3),v(0),r0]):g.poly('bitumen',Q)
    g.sweep('plank',[(-.33,ze-.03),(.0,ze-.03),(.0,ze-.002),(-.33,ze-.002)],loop(E),False);s.gutter(g,loop(E),ze-.0,.08)
    for a,b in((v(0),r0),(v(1),r1),(v(2),r1),(v(3),r0),(r0,r1)):g.tube('zinc',[a+Vector((0,0,.01)),b+Vector((0,0,.01))],.035,6)
    rot=math.atan2(SE[1]-SW[1],SE[0]-SW[0]);rz=lambda x,y:min(17.28,ze+max(0,min(((Matrix.Rotation(-rot,3,'Z')@Vector((x-SW[0],y-SW[1],0)))+Vector((0,.32,0))).y,18.7-(Matrix.Rotation(-rot,3,'Z')@Vector((x-SW[0],y-SW[1],0))).y,(Matrix.Rotation(-rot,3,'Z')@Vector((x-SW[0],y-SW[1],0))).x*.9+.3,(27.1-(Matrix.Rotation(-rot,3,'Z')@Vector((x-SW[0],y-SW[1],0))).x)*.9))*(1.78/9.5))
    for x,y,w,d,h in((532.6,954.4,.95,.35,1.5),(526.6,959.6,.6,.35,1.3),(537.2,957.6,.6,.35,1.3)):
        z=rz(x,y);g.box('brick',x-w,x+w,y-d,y+d,z-.35,z+h,rot);g.box('brick',x-w-.06,x+w+.06,y-d-.06,y+d+.06,z+h,z+h+.1,rot)
        for j in range(int(w*2/.42)):t=-w+.25+j*.42;X,Y=x+t*math.cos(rot),y+t*math.sin(rot);g.tube('pot',[(X,Y,z+h+.05),(X,Y,z+h+.38)],[.1,.085],8)
    for x,y in((528.2,963.0),(536.4,959.2),(541.0,957.5),(523.0,953.6),(538.6,950.4)):                 # roof lights
        z=rz(x,y);g.box('zinc',x-.45,x+.45,y-.55,y+.55,z-.15,z+.22,rot);g.box('glass',x-.38,x+.38,y-.48,y+.48,z+.221,z+.235,rot)
    s.done(g,id+' roof')
# ---------- gymnasium
def gym(s,ids):
    A,B,C,D=(541.67,944.89),(568.08,938.5),(570.79,949.6),(544.41,956.09);SE,NE=(572.76,937.36),(575.47,948.45);J=7.2;Z=.79;zj=Z+10.0;zm=Z+13.15
    M,L=fr(A,B);Mb,Lb=fr(C,D)
    def frieze(g,x0,x1,z1,rows):
        p=.30 if s.L else .27;h=.10;rp=.17 if s.L else .15;rows=int(rows*.15/rp)
        g.box('gb',x0,x1,-.05,.0,z1-.30,z1-.15) ;g.box('gb',x0,x1,-.09,.0,z1-.15,z1);n=int((x1-x0)/p);w=(x1-x0)/n
        for r in range(rows):
            z=z1-.45-r*rp
            for i in range(n):
                x=x0+(i+(.25 if r%2 else .75))*w;V=[(x+a,y,zz) for zz in(z,z+h) for a,y in((-.055,-.055),(.055,-.055),(.055,0),(-.055,0))];g.add('gh',V,[(4,5,6,7),(3,2,1,0),(0,1,5,4),(1,2,6,5),(3,0,4,7)])
        g.box('gb',x0,x1,-.03,.0,z1-.45-rows*rp+.02,z1-.45-rows*rp+.09)
    def cop(g,x0,x1,z1):g.box('gb',x0,x1,-.11,.36,z1,z1+.09);g.box('zinc',x0-.0,x1+.0,-.13,.38,z1+.09,z1+.115)
    def teeth(g,x0,x1,z1):
        n=max(1,round((x1-x0)/.98));w=(x1-x0)/n;h=.62;z=z1+.10
        for i in range(n):
            a,b=x0+i*w+.06,x0+(i+1)*w-.06;m=(a+b)/2;prism(g,'gb',[(a,z),(b,z),(m,z+h)],-.07,.02);prism(g,'gh',[(a+.2,z+.06),(b-.2,z+.06),(m,z+h-.16)],-.10,-.07)
            g.add('zinc',[(a-.03,-.10,z),(m,-.10,z+h+.05),(b+.03,-.10,z),(m,.75,z)],[(0,1,3),(1,2,3)])
    def band(g,id,M,x0,z0,z1):
        n=6;pw,ww=.72,1.58;W=n*ww+(n+1)*pw;h=z1-z0;pts=[]
        for i in range(n+1):
            c=x0+i*(pw+ww)+pw/2;ed=i in(0,n)
            f=-.10 if ed else -.24;V=[(c-pw/2,.26),(c-pw/2,-.03),(c,f),(c+pw/2,-.03),(c+pw/2,.26)];k=5;g.add('ac',[(x,y,z0) for x,y in V]+[(x,y,z1) for x,y in V],[(i_,i_+1,k+i_+1,k+i_) for i_ in range(4)])
            for zz in(.25,.5,.75):g.sweep('dk',[(.001,z0+h*zz),(.003,z0+h*zz),(.003,z0+h*zz+.012),(.001,z0+h*zz+.012)],V[1:4],False) if not s.L else None
            pts+=[(c-pw/2,-.12),(c,-.12 if ed else -.36),(c+pw/2,-.12)]
        for za,zb,o in((z0-.22,z0,.0),(z1,z1+.16,.14)):
            F=[(x0-.15,.0)]+[(x,y-o) for x,y in pts]+[(x0+W+.15,.0)];F[0]=(x0-.15,-.10-o);F[-1]=(x0+W+.15,-.10-o)
            for(p,y),(r,yy) in zip(F,F[1:]):g.add('ac',[(p,y,za),(r,yy,za),(r,.02,za),(p,.02,za),(p,y,zb),(r,yy,zb),(r,.02,zb),(p,.02,zb)],[(3,2,1,0),(4,5,6,7),(0,1,5,4)])
            for p,y,sg in((*F[0],1),(*F[-1],-1)):V=[(p,y,za),(p,y,zb),(p,.02,zb),(p,.02,za)];g.poly('ac',V if sg>0 else V[::-1])
            if o:
                for(p,y),(r,yy) in zip(F,F[1:]):g.add('zinc',[(p,y-.03,zb+.005),(r,yy-.03,zb+.005),(r,.0,zb+.07),(p,.0,zb+.07)],[(0,1,2,3)])
        for i in range(1,n):c=x0+i*(pw+ww)+pw/2;g.box('gb',c-.12,c+.12,-.16,.0,z0-.34,z0-.22);g.box('gb',c-.07,c+.07,-.10,.0,z0-.46,z0-.34)
        for i in range(n):s.win(id,M,x0+pw+ww/2+i*(pw+ww),z0,ww,h,.18,'rect',1,(.24,.52,.78),'wpaint',0,0)
        g.box('ac',x0,x0+W,.2,.3,z1-.02,z1+.0) if 0 else None
        return[(x0,z0),(x0+W,z0),(x0+W,z1),(x0,z1)]
    def small(g,id,M,x,z,w,h,bars=0,nx=2,zs=(.36,.68)):
        s.win(id,M,x,z,w,h,.14,'rect',nx,zs,'wpaint',bars);g.box('ac',x-w/2-.06,x+w/2+.06,-.07,.14,z-.09,z)
        n=int((w+.3)/.09)
        for i in range(n if not s.L else 0):X=x-w/2-.15+(i+.5)*(w+.3)/n;g.box('gh',X-.034,X+.034,-.012,.0,z+h,z+h+.24)
        if s.L:g.box('gh',x-w/2-.15,x+w/2+.15,-.012,.0,z+h,z+h+.24)
    if 's170' in ids:
        id='s170';g=G();W3=[(x,z,1.3,1.25) for z in(Z+4.5,Z+7.0) for x in(1.75,3.85,5.95)];H=[ol('rect',w,h,x,z) for x,z,w,h in W3]+[ol('rect',.62,.85,x,Z+1.55) for x in(4.0,6.0)]+[ol('rect',1.5,2.75,1.45,Z+.1)];W=6*1.58+7*.72;x0=J+3.0;b1,b2=(Z+3.1,Z+5.75),(Z+8.65,Z+11.25);R=lambda b:[(x0,b[0]),(x0+W,b[0]),(x0+W,b[1]),(x0,b[1])]
        pwall(g,'gb',[(0,Z-.6),(L,Z-.6),(L,zm),(J,zm),(J,zj),(0,zj)],H+[R(b1),R(b2)],0,.26)
        for b in(b1,b2):band(g,id,M,x0,*b)
        for x,z,w,h in W3:small(g,id,M,x,z,w,h)
        for x in(4.0,6.0):small(g,id,M,x,Z+1.55,.62,.85,3,2,(.5,))
        g.box('gb',2.45,2.75,-.42,.0,Z-.6,Z+2.95);g.box('ac',-.0,J+1.0,-.78,.0,Z+2.95,Z+3.12);g.box('zinc',-.0,J+1.03,-.81,.0,Z+3.12,Z+3.145);g.box('gb',.1,J+.6,-.12,.0,Z+3.145,Z+3.5)
        g.box('stone',.5,2.4,-.5,.2,Z-.6,Z+.1);g.poly('room',[(.7,.255,Z+.1),(2.2,.255,Z+.1),(2.2,.255,Z+2.85),(.7,.255,Z+2.85)])
        for x in(.7,1.41,2.12):g.box('dk',x,x+.08,.12,.2,Z+.1,Z+2.85)
        for z in(.1,.75,1.45,2.1,2.77):g.box('dk',.7,2.2,.13,.19,Z+z,Z+z+.07)
        g.poly('glass',[(.7,.16,Z+.1),(2.2,.16,Z+.1),(2.2,.16,Z+2.85),(.7,.16,Z+2.85)])
        frieze(g,J,L,zm,9);cop(g,J-.11,L+.11,zm);teeth(g,J-.0,L+.0,zm);frieze(g,0,J,zj,5);cop(g,0,J,zj);g.box('gb',J,L+.0,-.025,.0,Z-.6,Z+.45);s.pipe(g,(J+.35,0),(0,-1),zm-1.9,Z,.0) ;s.done(g,id+' street',M,{'ac':.012})
        # yard side (assumed: same bands, plainer)
        g=G();x1=Lb-J;x0=2.6;H=[ol('rect',w,h,Lb-x,z) for x,z,w,h in W3];Q=[(x0+.8+i*2.3,b[0],1.58,b[1]-b[0]) for b in(b1,b2) for i in range(6)]
        pwall(g,'gb',[(0,Z-.6),(Lb,Z-.6),(Lb,zj),(x1,zj),(x1,zm),(0,zm)],H+[ol('rect',w,h,x,z) for x,z,w,h in Q],0,.26)
        for x,z,w,h in W3:small(g,id,Mb,Lb-x,z,w,h)
        for x,z,w,h in Q:s.win(id,Mb,x,z,w,h,.18,'rect',1,(.24,.52,.78),'wpaint',0,0);g.box('ac',x-w/2-.08,x+w/2+.08,-.09,.18,z-.12,z)
        frieze(g,0,x1,zm,9);cop(g,-.11,x1+.11,zm);teeth(g,0,x1,zm);frieze(g,x1,Lb,zj,5);cop(g,x1,Lb,zj);s.pipe(g,(.4,0),(0,-1),zm-1.9,Z,.0);s.done(g,id+' yard',Mb,{'ac':.012})
        # ends of the high part above the low ones, roofs
        T=lambda x,y,z=0:M@Vector((x,y,z));dep=math.dist(B,C);j0=T(J,0);j1=Mb@Vector((x1,0,0))
        for a,b,z0 in((j1,j0,zj-.9),((*B,0),(*C,0),zj-.9)):
            M2,l=fr(a,b);g=G();pwall(g,'gb',[(0,z0),(l,z0),(l,zm),(0,zm)]);frieze(g,0,l,zm,9);cop(g,.36,l-.36,zm);teeth(g,.0,l-.0,zm);s.done(g,id+' end',M2)
        g=G();pr=[tuple(j0)[:2],B,C,tuple(j1)[:2]];I=offs(pr,-.36);g.poly('gr',[(x,y,zm-.55) for x,y in I]);[g.poly('gb',[(*I[i],zm-.56),(*I[i],zm+.09),(*I[(i+1)%4],zm+.09),(*I[(i+1)%4],zm-.56)]) for i in range(4)]
        jr=[A,tuple(j0)[:2],tuple(j1)[:2],D];g.poly('bitumen',[(x,y,zj-.45) for x,y in jr]);n=(Vector(D)-Vector(A)).normalized()
        for a,b,sg in((A,tuple(j0)[:2],1),(D,tuple(j1)[:2],-1)):p,r=Vector(a)+n*.36*sg,Vector(b)+n*.36*sg;V=[(*p,zj-.46),(*p,zj+.09),(*r,zj+.09),(*r,zj-.46)];g.poly('gb',V if sg>0 else V[::-1])
        c=(Vector(I[0])+Vector(I[2]))/2
        for t in(-6,-2,2,6):p=c+Vector((L/L*(B[0]-A[0])/L,(B[1]-A[1])/L))*t;g.tube('zinc',[(p.x,p.y,zm-.6),(p.x,p.y,zm-.05)],.14,8);g.tube('zinc',[(p.x,p.y,zm-.05),(p.x,p.y,zm+.05)],[.24,.05],8)
        s.done(g,id+' roof')
    if 's169' in ids:
        id='s169';ze=Z+9.95
        for a,b,k in((B,SE,0),(SE,NE,1),(NE,C,2)):
            M2,l=fr(a,b);g=G();H=[];W=[];nic=None
            if k!=1:W=[(l*.5,Z+z,.92,h) for z,h in((2.05,1.0),(4.95,1.15),(7.35,1.15))] if k==0 else[(l*.5,Z+z,.92,1.15) for z in(4.95,7.35)]
            H=[ol('rect',w,h,x,z) for x,z,w,h in W]
            if k==1:nic=ol('rect',.8,2.1,1.35,Z+6.4);dr=ol('rect',1.15,2.75,4.0,Z+.1);H=[nic,dr]
            pwall(g,'gb',[(0,Z-.6),(l,Z-.6),(l,ze),(0,ze)],H,0,.3)
            for x,z,w,h in W:small(g,id,M2,x,z,w,h)
            if k==1:
                g.poly('gb',[(p,.299,r) for p,r in nic]);g.poly('door',[(p,.28,r) for p,r in dr]);[g.box('door',3.55+i*.48,3.95+i*.48,.25,.285,Z+u,Z+v) for i in(0,1) for u,v in((.3,1.2),(1.35,2.0))];g.box('iron',4.45,4.48,.2,.25,Z+1.1,Z+1.25);g.box('ac',3.3,4.7,-.45,.28,Z-.6,Z+.1);g.box('enamel',4.6,4.8,-.14,.0,Z+3.05,Z+3.25)
            frieze(g,0,l,ze,5);cop(g,0 if k==0 else -.11,l if k==2 else l+.11,ze) if k!=1 else cop(g,.36,l-.36,ze);teeth(g,0,l,ze);g.box('gb',0,l,-.025,.0,Z-.6,Z+.45) if k!=1 else [g.box('gb',a_,b_,-.025,.0,Z-.6,Z+.45) for a_,b_ in((0,3.42),(4.58,l))];s.done(g,id+' walls',M2,{'ac':.012})
        g=G();n=(Vector(C)-Vector(B)).normalized();u=Vector((n.y,-n.x));P=[Vector(B)+n*.36,Vector(SE)+n*.36-u*.36,Vector(NE)-n*.36-u*.36,Vector(C)-n*.36];g.poly('bitumen',[(*p,ze-.45) for p in P]);[g.poly('gb',[(*P[i],ze-.46),(*P[i],ze+.09),(*P[i+1],ze+.09),(*P[i+1],ze-.46)]) for i in range(3)];s.done(g,id+' roof')
def build(c):
    s=S(c)
    if any(i in CH for i in c.ids):church(s)
    if 's210' in c.ids:chapel(s)
    if 's148' in c.ids:school(s)
    if {'s170','s169'}&set(c.ids):gym(s,c.ids)
