"""Tenements outside Krachtstrasse, workers' blocks Alt-Stralau 46, Weidner mortar works. Evidence and guesses: notes/tenements.md"""
import bpy,math,random
from mathutils import Matrix,Vector
import geo,mats,house
from geo import G
from house import prism,band
IDS='s736 s845 s755 s894 s610 s690 s220 s233 s193 s181 s223 s156 t201'.split()
N='tenements '
PL=dict(u10=((.44,.45,.45),.75,1),g10=((.38,.38,.37),.8,1),u11=((.66,.64,.58),.45,0),g11=((.30,.43,.56),.5,0),u12=((.66,.545,.385),.5,0),g12=((.46,.45,.42),.7,0),t12=((.52,.45,.35),.1,0),u736=((.60,.55,.48),.3,0),t736=((.50,.44,.36),.1,0),
 u220=((.54,.55,.53),.15,0),t220=((.50,.50,.47),.02,0),u193=((.36,.35,.33),.55,1),t193=((.47,.43,.37),.1,0),u181=((.57,.56,.47),.35,0),t181=((.52,.46,.36),.1,0),u223=((.78,.68,.48),.45,0),y46=((.64,.60,.52),.5,1),
 end46=((.60,.56,.48),.55,1),peel=((.80,.75,.64),1.25,0),field=((.76,.67,.50),.35,0),yard2=((.58,.53,.46),.75,1))
PT=dict(gatep=(.19,.235,.245),doory=(.30,.17,.045),doorb=(.03,.03,.028),doorbr=(.055,.026,.015),doorgr=(.055,.085,.065),wblue=(.15,.21,.255),wwhite=(.62,.60,.54))
TX=dict(br46=('red_bricks_04',(.50,.44,.41),1),brw=('red_bricks_04',(.35,.275,.25),1),slate=('grey_roof_tiles_02',(.95,.94,.92),1),light=('concrete_wall_007',(.80,.79,.76),1.6),u156=('grey_plaster_02',(.86,.80,.70),2.6),u233=('grey_plaster_02',(.74,.77,.78),3.1),e233=('grey_plaster_02',(.50,.50,.49),2.2),base=('concrete_wall_007',(.55,.53,.49),1))
WEB={**{N+k:dict(k='plaster',tint=list(t),decay=d,tex='grey_plaster_02',size=2.9) for k,(t,d,_) in PL.items()},**{N+k:dict(k='flat',col=[v*.85 for v in c],rough=.5,metal=0,op=1) for k,c in PT.items()},**{N+k:dict(k='tex',tex=t,tint=list(c),size=s,rough=.9,metal=0) for k,(t,c,s) in TX.items()},N+'joint':dict(k='flat',col=[.09,.085,.08],rough=.9,metal=0,op=1)}
def materials():
    d={k:mats.plaster(N+k,t,dc,bool(c)) for k,(t,dc,c) in PL.items()};d.update({k:mats.paint(N+k,c,wear=.4) for k,c in PT.items()})
    d.update({k:mats.simple(N+k,t,c,s,.88,.01,dirt=.25 if k in('u156','u233') else .6) for k,(t,c,s) in TX.items()});d['joint']=mats.flat(N+'joint',(.09,.085,.08));return d
BV={k:.006 for k in('trim','plinth','stone','door','t12','t220','t736','t193','t181','base','gatep','doory','doorb','doorbr','doorgr')};BV['brick']=.01
BOX=[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
class Units:
    """windows with plain bars, one mesh per size, kind and variant. kind = old | tri | stair | gdr | attic | cellar | iron, optional ':paint'"""
    def __init__(s,M):s.M=M;s.c={}
    def get(s,w,h,kind,var):
        kind,_,pt=kind.partition(':');kind,_,rs=kind.partition('^');rs=float(rs or 0);kind={'door':'old','lstd':'old','std':'old'}.get(kind,kind);v=var%6;k=(round(w,2),round(h,2),kind,pt,rs,var if kind in('old','tri','gdr') else 0)
        if k in s.c:return s.c[k]
        g=G();q=random.Random(str(k));p=pt or('wdark' if kind=='cellar' or(kind=='old' and v==5) else 'wwhite' if kind=='gdr' else 'iron' if kind=='iron' else 'wpaint');y=.12;a,b=-w/2,w/2;RD=.5 if kind in('cellar','attic','iron') else 1.1
        def frame(x0,x1,z0,z1,y0,y1,t):g.box(p,x0,x0+t,y0,y1,z0,z1);g.box(p,x1-t,x1,y0,y1,z0,z1);g.box(p,x0+t,x1-t,y0,y1,z0,z0+t);g.box(p,x0+t,x1-t,y0,y1,z1-t,z1)
        def pane(x0,x1,z0,z1,yy):e,f=q.uniform(-.004,.004),q.uniform(-.004,.004);g.poly('glass',[(x0,yy+e,z0),(x1,yy+f,z0),(x1,yy-e,z1),(x0,yy-f,z1)])
        def sash(x0,x1,z0,z1,Y,t=.042):frame(x0,x1,z0,z1,Y+.012,Y+.055,t);pane(x0+t,x1-t,z0+t,z1-t,Y+.034)
        F=.05
        if kind in('old','tri'):
            n=1 if w<.75 else 3 if kind=='tri' else 2;zt=h*.68 if h>1.25 else h;cw=(w-.1)/n
            for deep in((0,) if geo.LITE else(0,1)):
                Y=y+.19*deep;frame(a,b,0,h,Y,Y+.08,F)
                for i in range(1,n):x=a+F+i*cw;g.box(p,x-.032,x+.032,Y-.014,Y+.08,F,h-F)
                if zt<h:
                    g.box(p,a+F,b-F,Y-.012,Y+.08,zt-.036,zt+.036)
                    if not deep:g.box(p,a+.03,b-.03,Y-.045,Y-.012,zt-.018,zt+.022)
                for i in range(n):
                    x0=a+F+i*cw+.014;x1=x0+cw-.028;sash(x0,x1,F+.004,(zt if zt<h else h)-.042,Y)
                    if zt<h:sash(x0,x1,zt+.04,h-F-.004,Y)
        elif kind=='gdr':
            m=a+w*(.5 if v%2 or w<1.2 else .62);frame(a,b,0,h,y,y+.09,F)
            if w>.8:g.box(p,m-.03,m+.03,y-.006,y+.09,F,h-F);sash(a+F,m-.03,F,h-F,y,.055);sash(m+.03,b-F,F,h-F,y,.055)
            else:sash(a+F,b-F,F,h-F,y,.055)
        elif kind=='stair':
            frame(a,b,0,h,y,y+.07,F);X=[a+F,a+w*.2,b-w*.2,b-F];Z=[F,h*.45,h*.84,h-F]
            for x in X[1:3]+[0]:g.box(p,x-.016,x+.016,y+.012,y+.05,F,h-F)
            for z in Z[1:3]:g.box(p,a+F,b-F,y+.008,y+.054,z-.018,z+.018)
            pane(a+F,b-F,F,h-F,y+.033)
        elif kind=='iron':
            frame(a,b,0,h,y,y+.05,.035);n=max(2,round(w/.32));m=max(2,round(h/.4));pane(a+.03,b-.03,.03,h-.03,y+.03)
            for i in range(1,n):g.box(p,a+w*i/n-.01,a+w*i/n+.01,y+.01,y+.045,.03,h-.03)
            for i in range(1,m):g.box(p,a+.03,b-.03,y+.012,y+.043,h*i/m-.01,h*i/m+.01)
        else:
            n=2 if w>.6 else 1;frame(a,b,0,h,y,y+.07,.045);cw=(w-.09)/n
            for i in range(n):sash(a+.045+i*cw,a+.045+(i+1)*cw,.045,h-.045,y)
            if kind=='cellar':
                m=max(3,int(w/.12))
                for i in range(1,m):x=a+w*i/m;g.box('iron',x-.008,x+.008,.042,.058,0,h)
                for z in(h*.25,h*.75):g.box('iron',a,b,.038,.062,z-.012,z+.012)
        if rs:R=(w*w/4+rs*rs)/(2*rs);A=math.asin(min(1,w/2/R));band(g,p,0,h-R,R-.075,R,math.pi/2-A,math.pi/2+A,y-.015,y+.005,8)
        g.poly('roomw',[(a,.2,0),(a,RD,0),(a,RD,h),(a,.2,h)]);g.poly('roomw',[(b,.2,0),(b,RD,0),(b,RD,h),(b,.2,h)]);g.poly('room',[(a,RD,0),(b,RD,0),(b,RD,h),(a,RD,h)]);g.poly('roomw',[(a,.2,h),(b,.2,h),(b,RD,h),(a,RD,h)]);g.poly('roomw',[(a,.2,0),(b,.2,0),(b,RD,0),(a,RD,0)])
        def curtain(m,x0,x1,z0,z1,Y,amp,fr):
            nx=max(6,int((x1-x0)/(.07 if geo.LITE else .014)));ph=q.random()*6;nz=1 if geo.LITE else 4
            V=[(x0+(x1-x0)*i/nx,Y+amp*math.sin(ph+(x1-x0)*i/nx*fr+math.sin(i*.09+ph))*(1.1-.35*j/nz),z0+(z1-z0)*j/nz) for j in range(nz+1) for i in range(nx+1)];g.add(m,V,[(j*(nx+1)+i,j*(nx+1)+i+1,(j+1)*(nx+1)+i+1,(j+1)*(nx+1)+i) for j in range(nz) for i in range(nx)])
        if kind in('old','tri','gdr'):
            A,B=a+.01,b-.01
            if v in(0,3,5):curtain('net',A,B,.02,h-.05,.44,.022,60)
            if v in(1,4):curtain('net',A,B,.02,h*.6,.44,.022,60)
            if v in(1,3):
                for x0,x1 in((A,A+w*.25),(B-w*.25,B)):curtain('drape' if var%2 else 'drape2',x0,x1,0,h-.03,.5,.03,45)
            if v==4:g.box('drape',A,B,.40,.41,h*.74,h-.03)
            if v in(1,2) and h<2.2:
                for i in range(q.randint(1,2)):
                    x=q.uniform(A+.12,B-.12);g.tube('pot',[(x,.27,0),(x,.27,.1)],[.045,.06],8)
                    for j in range(5 if geo.LITE else 14):t=q.uniform(0,6.28);r=q.uniform(.04,.13);z=q.uniform(.12,.3);g.poly('green',[(x,.26,.1),(x+r*math.cos(t)-.015,.26+.35*r*math.sin(t),z),(x+r*math.cos(t)*1.3,.26+.4*r*math.sin(t),z+.05),(x+r*math.cos(t)+.015,.26+.35*r*math.sin(t),z)])
        me=bpy.data.meshes.new(f'tn window {k}');V=[];F=[];I=[]
        for i,m in enumerate(g.m):n0=len(V);V+=g.m[m][0];F+=[tuple(x+n0 for x in f) for f in g.m[m][1]];I+=[i]*len(g.m[m][1]);me.materials.append(s.M[m])
        me.from_pydata(V,[],F);me.polygons.foreach_set('material_index',I)
        if not geo.LITE:
            o=bpy.data.objects.new('tmp',me);bpy.context.scene.collection.objects.link(o);b_=o.modifiers.new('b','BEVEL');b_.width=.003;b_.segments=1;b_.limit_method='ANGLE';b_.angle_limit=math.radians(60);b_.use_clamp_overlap=True;m2=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()));bpy.data.objects.remove(o);m2.name=me.name;me=m2
        s.c[k]=me;return me
class W(house.House):
    """one wall seen from outside. T: outline of the top [(x,z)]; H: openings; X: rectangles kept free of relief"""
    def __init__(s,c,id,part,a,b,T,mat,out=0):
        l=math.dist(a,b);u=((b[0]-a[0])/l,(b[1]-a[1])/l);z=c.B[id]['g']-34;M=Matrix(((u[0],-u[1],0,a[0]+u[1]*out),(u[1],u[0],0,a[1]-u[0]*out),(0,0,1,z),(0,0,0,1)))
        super().__init__(f'{id} {part}',M,c.M,c.U,f'{id}{part}',c.C);s.L=l;s.T=T or [(0,3),(l,3)];s.top=min(t for _,t in s.T);s.m=mat;s.H=[];s.X=[]
    def win(s,x,z,w,h,kind='old',rise=0,sill='trim',y=0):
        s.H.append((x,z,w,h,rise,y));s.put(w,h,x,y,z,kind+(f'^{rise}' if rise else ''))                                 # ^ = curved head piece behind the brick arch
        if sill:s.sill(x,z,w,y,sill)
    def walls(s,mat=None,y=0,x0=0,x1=None,rev=.2):
        """the wall itself, with the sloping part on top"""
        x1=s.L if x1 is None else x1;m=mat or s.m;s.g.wall(x0,x1,-.6,s.top,[h[:5] for h in s.H if x0<h[0]<x1],m,y=y,rev=rev);T=[t for t in s.T if x0-.01<=t[0]<=x1+.01]
        if max(t for _,t in T)>s.top+.01:s.g.poly(m(s.top+.1) if callable(m) else m,[(T[0][0],y,s.top)]+[(T[-1][0],y,s.top)]+[(x,y,z) for x,z in reversed(T) if z>s.top+.004])
    def free(s,z0,z1,x0=0,x1=None,pad=0):
        x1=s.L if x1 is None else x1;e=x0;R=[]
        for a,b in sorted([(h[0]-h[2]/2-pad,h[0]+h[2]/2+pad) for h in s.H if h[1]<z1-.002 and h[1]+h[3]>z0+.002]+[(q[0],q[1]) for q in s.X if q[2]<z1-.002 and q[3]>z0+.002])+[(x1,x1)]:
            if min(a,x1)-e>.06:R.append((e,min(a,x1)))
            e=max(e,b)
        return R
    def slab(s,m,x0,x1,z0,z1,d,y=0):s.g.add(m,[(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1),(x0,y-d,z0),(x1,y-d,z0),(x1,y-d,z1),(x0,y-d,z1)],[(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
    def rust(s,m,z0,z1,n,d=.03,gap=.03,bw=0,x0=0,x1=None,y=0,pad=0):
        """grooved render: n courses; bw = block width for a stone pattern"""
        h=(z1-z0)/n
        for i in range(n):
            a=z0+i*h;b=a+h-gap
            for p,q in s.free(a,b,x0,x1,pad):
                if not bw:s.slab(m,p,q,a,b,d,y);continue
                t=(math.floor(p/bw)+(.5 if i%2 else 0))*bw
                while t<q:
                    u,v=max(p,t),min(q,t+bw-gap)
                    if v-u>.05:s.slab(m,u,v,a,b,d,y)
                    t+=bw
    def course(s,z,m='trim',o=.1,h=.2,x0=0,x1=None,y=0,cut=True):
        """projecting string course with a sloping top, interrupted by openings"""
        for a,b in(s.free(z,z+h,x0,x1) if cut else [(x0,s.L if x1 is None else x1)]):s.g.sweep(m,[(-.03,z),(o*.3,z),(o*.45,z+h*.35),(o,z+h*.55),(o,z+h*.8),(-.03,z+h)],[(a,y),(b,y)])
    def cornice(s,z,m='trim',o=.36,h=.6,step=0,big=0,x0=0,x1=None,y=0):
        x1=s.L if x1 is None else x1;s.g.sweep(m,[(-.05,z-h),(.03,z-h),(.05,z-h*.85),(.05,z-h*.6),(o*.4,z-h*.52),(o*.5,z-h*.33),(o*.9,z-h*.25),(o*.9,z-h*.1),(o,z-.02),(o,z),(-.05,z)],[(x0,y),(x1,y)])
        if step:
            n=max(2,round((x1-x0)/step))
            for i in range(n):
                x=x0+(i+.5)*(x1-x0)/n
                if big:
                    for a,b,d in((z-h*.27,z-h*.55,o*.82),(z-h*.55,z-h*.55-big*.5,o*.6),(z-h*.55-big*.5,z-h*.55-big,o*.3)):s.slab(m,x-.09,x+.09,b,a,d,y)
                else:s.slab(m,x-.06,x+.06,z-h*.53,z-h*.27,o*.78,y)
    def surround(s,x,z,w,h,m='trim',t=.14,d=.045,ears=0,y=0):
        for e in(-1,1):s.slab(m,x+e*(w/2+t/2)-t/2,x+e*(w/2+t/2)+t/2,z-.02,z+h+t,d,y)
        s.slab(m,x-w/2,x+w/2,z+h,z+h+t,d,y);s.X.append((x-w/2-t-.02,x+w/2+t+.02,z-.1,z+h+t))
        if ears:
            for e in(-1,1):s.slab(m,x+e*(w/2+t+.035)-.035,x+e*(w/2+t+.035)+.035,z+h-.18,z+h+t,d,y)
    def hood(s,x,z,w,typ='flat',m='trim',o=.18,rise=.45,y=0):
        a,b=x-w/2,x+w/2;g=s.g;g.sweep(m,[(-.05,z),(o*.35,z),(o*.45,z+.05),(o,z+.08),(o,z+.14),(-.05,z+.17)],[(a,y),(b,y)]);s.X.append((a-.1,b+.1,z,z+.17+(rise if typ!='flat' else 0)))
        for e in(-1,1):
            for z0,z1,d in((z-.12,z,o*.7),(z-.26,z-.12,o*.4)):s.slab(m,x+e*(w/2-.09)-.055,x+e*(w/2-.09)+.055,z0,z1,d,y)
        if typ=='tri':
            zb=z+.15;prism(g,m,[(a+.1,zb),(b-.1,zb),(x,zb+rise-.08)],y-.03,y+.01);l=math.hypot(w/2,rise)
            for e in(-1,1):
                P=[(x+e*w/2,zb),(x,zb+rise),(x,zb+rise-.1*l/(w/2)),(x+e*(w/2-.1*l/rise),zb)]
                if e>0:P.reverse()
                prism(g,m,P,y-o,y+.01)
            band(g,m,x,zb+.13,0.001,.09,0,6.283,y-.07,y,10)
        if typ=='seg':
            zb=z+.15;R=(w*w/4+rise*rise)/(2*rise);A=math.asin(min(1,w/2/R));cz=zb+rise-R;n=8 if geo.LITE else 16;band(g,m,x,cz,R-.1,R,math.pi/2-A,math.pi/2+A,y-o,y+.01,n);Q=[(x+(R-.1)*math.cos(math.pi/2+A-2*A*i/n),cz+(R-.1)*math.sin(math.pi/2+A-2*A*i/n)) for i in range(n+1)];prism(g,m,[(px,pz) for px,pz in Q if pz>zb]or Q,y-.03,y+.01)
            for k in range(5):t=math.pi*(.15+.175*k);g.tube(m,[(x,y-.05,zb+.05),(x+.26*math.cos(t),y-.05,zb+.05+.22*math.sin(t))],[.02,.035],6)
    def fan(s,x,z,w,h,m,n=5,d=.05):
        """splayed stones over a window head"""
        a,b=x-w/2-.12,x+w/2+.12;A,B=a-.2,b+.2;s.X.append((A-.02,B+.02,z,z+h));P=lambda t:(a+(b-a)*t,A+(B-A)*t)
        for i in range(n):
            (p0,q0),(p1,q1)=P(i/n+.012),P((i+1)/n-.012);k=.08 if i==n//2 else 0;prism(s.g,m,[(p0,z),(p1,z),(q1,z+h+k),(q0,z+h+k)],-d-k*.5,.01)
    def jamb(s,x,z,w,h,y0,y1,m):
        a,b=x-w/2,x+w/2
        for P in([(a,z),(a,z+h)],[(b,z),(b,z+h)],[(a,z+h),(b,z+h)],[(a,z),(b,z)]):s.g.poly(m if P!=[(a,z),(b,z)] else 'stone',[(P[0][0],y0,P[0][1]),(P[1][0],y0,P[1][1]),(P[1][0],y1,P[1][1]),(P[0][0],y1,P[0][1])])
    def door(s,x,z,w,h,m='doorbr',fan=.5,glazed=False,deep=.2,y=0,gate=False,step=.0):
        """opening with a panelled door (two leaves when wide) and a fanlight"""
        g=s.g;s.H.append((x,z,w,h,0,y));jm=s.m if not callable(s.m) else s.m(z+.5)
        if deep>.2:s.jamb(x,z,w,h,y+.2,y+deep,jm)
        Y=y+deep-.1;a,b=x-w/2,x+w/2;zt=z+h-fan;F=.07;g.box(m,a,a+F,Y,Y+.1,z,z+h);g.box(m,b-F,b,Y,Y+.1,z,z+h);g.box(m,a+F,b-F,Y,Y+.1,z+h-F,z+h)
        g.poly('room',[(a,Y+.4,z),(b,Y+.4,z),(b,Y+.4,z+h),(a,Y+.4,z+h)])
        for P in([(a,z),(a,z+h)],[(b,z),(b,z+h)],[(a,z+h),(b,z+h)]):g.poly('room',[(P[0][0],Y+.1,P[0][1]),(P[1][0],Y+.1,P[1][1]),(P[1][0],Y+.4,P[1][1]),(P[0][0],Y+.4,P[0][1])])
        if fan:
            g.box(m,a+F,b-F,Y-.03,Y+.1,zt-.05,zt+.05);n=max(1,round((w-.14)/(.55 if gate else .42)));g.poly('glass',[(a+F,Y+.05,zt+.05),(b-F,Y+.05,zt+.05),(b-F,Y+.05,z+h-F),(a+F,Y+.05,z+h-F)])
            for i in range(1,n):q=a+F+(w-2*F)*i/n;g.box(m,q-.015,q+.015,Y+.02,Y+.08,zt+.05,z+h-F)
        else:zt=z+h-F+.05
        k=2 if w>1.25 else 1;lw=(w-2*F)/k;H=zt-.05-z
        for i in range(k):
            p,q=a+F+i*lw+.004,a+F+(i+1)*lw-.004;gz=z+H*(.56 if glazed else 2)
            if glazed:                                        # frame with panes above, panels below
                g.box(m,p,q,Y+.03,Y+.075,z+.015,gz);[g.box(m,r,r+.09,Y+.03,Y+.075,gz,z+H) for r in(p,q-.09)];g.box(m,p+.09,q-.09,Y+.03,Y+.075,z+H-.1,z+H);nb=2 if lw>.7 else 1;g.poly('glass',[(p+.09,Y+.055,gz),(q-.09,Y+.055,gz),(q-.09,Y+.055,z+H-.1),(p+.09,Y+.055,z+H-.1)])
                for j in range(1,nb):r=p+.09+(q-p-.18)*j/nb;g.box(m,r-.014,r+.014,Y+.036,Y+.07,gz,z+H-.1)
                Z=[(z+.14,gz-.1)]
            else:g.box(m,p,q,Y+.03,Y+.075,z+.015,z+H);Z=[(z+.14,z+H*.32),(z+H*.38,z+H*.62),(z+H*.68,z+H-.12)]
            for z0,z1 in Z:g.box(m,p+.1,q-.1,Y+.012,Y+.031,z0,z1);g.box(m,p+.16,q-.16,Y-.004,Y+.013,z0+.06,z1-.06)
        if k==2:g.box(m,x-.03,x+.03,Y+.005,Y+.031,z+.02,z+H)
        hx=x+(.09 if k==2 else w/2-.17);g.box('iron',hx-.02,hx+.02,Y-.0,Y+.03,z+.95,z+1.17);g.tube('iron',[(hx,Y-.005,z+1.09),(hx,Y-.05,z+1.09),(hx+.1,Y-.05,z+1.09)],.009,6)
        if not step and z>.2:s.g.box('stone',a-.06,b+.06,y-.07,y+.12,-.6,z-.004)
        if step:                                              # steps down to the ground
            n=max(1,round(step/.17));r=step/n
            for i in range(n):g.box('stone',a-.12,b+.12,y-.32*(i+1)-(.35 if n>1 else 0),y+(.12 if not i else -.32*i-(.35 if n>1 else 0)),-.3,z-.02-r*i)
        return Y
    def rails(s,x,w,z,run,y0=-.35):
        for e in(-1,1):
            X=x+e*(w/2+.1);s.g.tube('iron',[(X,-.02,z+.9),(X,y0,z+.9),(X,y0-run,.95)],.02,8);s.g.tube('iron',[(X,-.02,z+.45),(X,y0,z+.45),(X,y0-run,.5)],.012,6)
            for t in(0,.5,1):s.g.tube('iron',[(X,y0-run*t,-.1),(X,y0-run*t,z+.9+(.95-z-.9)*t)],.016,6)
    def plinth(s,h=.5,m='plinth',d=.05,x0=0,x1=None,y=0):
        Z=sorted({-.6,h}|{v for q in s.H for v in(q[1],q[1]+q[3]) if -.6<v<h-.1})
        for z0,z1 in zip(Z,Z[1:]):
            for a,b in s.free(z0,z1,x0,x1):s.g.sweep(m,[(-.05,z0),(d,z0),(d,h-.07),(.004,h),(-.05,h)] if z1==h else[(-.05,z0),(d,z0),(d,z1),(-.05,z1)],[(a,y),(b,y)])
    def gutter(s,z,o=.42,xs=(),x0=0,x1=None,y=0,foot=.1):
        x1=s.L if x1 is None else x1;n=6 if geo.LITE else 9;r=.075;g=s.g
        V=[(x,y-o-r*math.cos(j/(n-1)*math.pi),z-r*math.sin(j/(n-1)*math.pi)) for x in(x0,x1) for j in range(n)];g.add('zinc',V,[(j,j+1,n+1+j,n+j) for j in range(n-1)]+[tuple(range(n)),tuple(range(n,2*n))])
        k=6 if geo.LITE else 12
        for x in xs:
            g.tube('zinc',[(x,y-o,z-.05),(x,y-o,z-.2),(x,y-.11,z-.2-max(.3,o)*1.1),(x,y-.11,foot)],.05,k);g.tube('iron',[(x,y-.11,min(1.6,z/3)),(x,y-.11,foot-.05)],.058,k)
            for i in range(int((z-2)/2.8)):g.tube('zinc',[(x,y-.11,2.4+i*2.8),(x,y-.11,2.44+i*2.8)],.064,k);g.box('iron',x-.012,x+.012,y-.11,y+.02,2.4+i*2.8,2.43+i*2.8)
    def cable(s,z,x0=.1,x1=None,y=0):x1=x1 or s.L-.1;n=int((x1-x0)*(1 if geo.LITE else 3));s.g.tube('black',[(x0+(x1-x0)*i/n,y-.02-.008*(i%2),z-.03*math.sin(i*1.9)**2) for i in range(n+1)],.007,4)
    def done(s):return s.g.make(s.n,s.M,s.mats,BV,s.c)
class B:
    """outline, survey roof and wall frames of one building"""
    def __init__(s,c,id):
        b=c.B[id];s.c=c;s.id=id;s.b=b;s.z=b['g']-34;r=[tuple(p) for p in b['ring']];n=len(r)
        if sum(r[k-1][0]*r[k][1]-r[k][0]*r[k-1][1] for k in range(n))<0:r=r[::-1]
        s.r=r;s.n=n;s.R=[[(p[0],p[1],p[2]-34) for p in (q[:-1] if q[0]==q[-1] else q)] for q in(b.get('roofs') or [])];s.rand=random.Random(id);s.over=[.3]*n
    def seg(s,ks):return s.r[ks[0]],s.r[(ks[-1]+1)%s.n]
    def seglen(s,ks):return math.dist(*s.seg(ks))
    def tops(s,a,e):
        l=math.dist(a,e);u=((e[0]-a[0])/l,(e[1]-a[1])/l);D={}
        if not s.R:return[(0,s.b['eaves_h']),(l,s.b['eaves_h'])]
        for q in s.R:
            for x,y,z in q:
                t=(x-a[0])*u[0]+(y-a[1])*u[1];d=abs(-(x-a[0])*u[1]+(y-a[1])*u[0])
                if d<.12 and -.05<t<l+.05:t=min(l,max(0,round(t,2)));D[t]=max(D.get(t,-9),z-s.z)
        T=sorted(D.items());T[0]=(0,T[0][1]);T[-1]=(l,T[-1][1]);return T
    def wall(s,ks,part,mat,out=0,over=None):
        a,e=s.seg(ks)
        if over is not None:
            for k in ks:s.over[k]=over
        return W(s.c,s.id,part,a,e,s.tops(a,e),mat,out)
    def blank(s,ks,part,mat,over=.05,plinth=None):
        w=s.wall(ks,part,mat,over=over);w.walls()
        if plinth:w.plinth(.45,plinth,.03)
        w.done();return w
    def plane(s,q):
        m=Vector((0,0,0));P=[Vector(p) for p in q]
        for i in range(len(P)):m+=(P[i-1]-P[0]).cross(P[i]-P[0])
        m.normalize();m=m if m.z>0 else -m;return lambda x,y:P[0].z-(m.x*(x-P[0].x)+m.y*(y-P[0].y))/m.z
    def height(s,x,y):
        def ins(q):
            f=False
            for k in range(len(q)):
                a,e=q[k],q[k-1]
                if(a[1]>y)!=(e[1]>y) and x<(e[0]-a[0])*(y-a[1])/(e[1]-a[1])+a[0]:f=not f
            return f
        for q in s.R:
            if ins(q):return s.plane(q)(x,y)
        return s.z+getattr(s,'flat',s.b['ridge_h'])
    def off(s,Q,D):
        """ring Q with edge i (from i to i+1) moved outwards by D[i]"""
        n=len(Q);O=[]
        if sum(Q[k-1][0]*Q[k][1]-Q[k][0]*Q[k-1][1] for k in range(n))<0:raise ValueError('clockwise')
        for k in range(n):
            a,p,e=Q[k-1],Q[k],Q[(k+1)%n];l0=math.dist(a[:2],p[:2]);l1=math.dist(p[:2],e[:2]);u=((p[0]-a[0])/l0,(p[1]-a[1])/l0);v=((e[0]-p[0])/l1,(e[1]-p[1])/l1);d0,d1=D[k-1],D[k];X=(p[0]+u[1]*d0,p[1]-u[0]*d0);Y=(p[0]+v[1]*d1,p[1]-v[0]*d1);den=u[0]*v[1]-u[1]*v[0]
            if abs(den)<.08:O.append(((X[0]+Y[0])/2,(X[1]+Y[1])/2));continue
            t=((Y[0]-X[0])*v[1]-(Y[1]-X[1])*v[0])/den;O.append((X[0]+u[0]*t,X[1]+u[1]*t))
        return O
    def roof(s,mat,th=.09,lay=False):
        """survey roof planes as thin slabs, pushed out over the walls by s.over"""
        g=G()
        for q in s.R:
            if sum(q[k-1][0]*q[k][1]-q[k][0]*q[k-1][1] for k in range(len(q)))<0:q=q[::-1]
            P=[]
            for p in q:
                if not P or math.dist(p[:2],P[-1][:2])>.05:P.append(p)
            if math.dist(P[0][:2],P[-1][:2])<.05:P.pop()
            f=s.plane(P);D=[]
            for i in range(len(P)):
                m=((P[i][0]+P[(i+1)%len(P)][0])/2,(P[i][1]+P[(i+1)%len(P)][1])/2);d=0
                for k in range(s.n):
                    a,e=s.r[k],s.r[(k+1)%s.n];l=math.dist(a,e)
                    if l<.02:continue
                    t=((m[0]-a[0])*(e[0]-a[0])+(m[1]-a[1])*(e[1]-a[1]))/l/l
                    if -.1<t<1.1 and abs((m[0]-a[0])*(e[1]-a[1])-(m[1]-a[1])*(e[0]-a[0]))/l<.1:d=max(d,s.over[k])
                D.append(d)
            O=s.off(P,D);n=len(O);V=[(x,y,f(x,y)+.05) for x,y in O]
            if lay and n==4 and not geo.LITE:
                i=min(range(4),key=lambda i:V[i][2]+V[(i+1)%4][2]);A=[V[(i+j)%4] for j in range(4)];g.tiles('tile',*A,s.rand);V=[(x,y,z-.035) for x,y,z in V]
            g.poly(mat,V);U=[(x,y,z-th) for x,y,z in V];g.poly('plank',U[::-1]);s.edge=mat
            for i in range(n):
                if D[i]>0:g.poly('zinc',[U[i],U[(i+1)%n],V[(i+1)%n],V[i]])
        s.g=g;return g
    def ringband(s,m,d0,d1,z0,z1,ks=None,r=None):
        """a strip following the outline, from d0 (outer) to d1 (inner)"""
        r=r or s.r;O,I=s.off(r,[d0]*s.n),s.off(r,[d1]*s.n)
        for k in range(s.n):
            if ks and k not in ks:continue
            a,b,c,d=O[k],O[(k+1)%s.n],I[(k+1)%s.n],I[k];s.g.add(m,[(*p,z) for z in(z0,z1) for p in(a,b,c,d)],BOX)
    def flatroof(s,h,par,mat,cop='zinc',wall='concrete'):
        """h: top of the parapet above ground; par: parapet height"""
        s.g=G();s.flat=h-par;I=s.off(s.r,[-.28]*s.n);s.g.poly(mat,[(x,y,s.z+h-par) for x,y in I]);z=s.z+h
        for k in range(s.n):a,b=I[k],I[(k+1)%s.n];s.g.poly(wall,[(*a,z-par),(*b,z-par),(*b,z-.0),(*a,z-.0)])
        s.ringband(cop,.05,-.32,z-.005,z+.06)
    def party(s,ks,m='brick',up=.28,t=.15):
        """fire wall between two roofs"""
        a,e=s.seg(ks);T=s.tops(a,e);w=W(s.c,s.id,f'party {ks[0]}',a,e,T,m);P=[(x,z+up) for x,z in T];Q=[(x,z-.7) for x,z in T];g=w.g
        for i in range(len(T)-1):prism(g,m,[Q[i],Q[i+1],P[i+1],P[i]],-t,t);prism(g,'zinc',[P[i],P[i+1],(P[i+1][0],P[i+1][1]+.03),(P[i][0],P[i][1]+.03)],-t-.04,t+.04)
        w.done()
    def chim(s,x,y,w=.7,d=.22,up=1.0,ang=None,ref=None,m='brick'):
        """stack at (x along, y into) the reference wall"""
        a,e=s.seg(ref or s.ref);l=math.dist(a,e);u=((e[0]-a[0])/l,(e[1]-a[1])/l);X,Y=a[0]+u[0]*x-u[1]*y,a[1]+u[1]*x+u[0]*y;z=s.height(X,Y);ro=math.atan2(u[1],u[0])+(math.pi/2 if ang is None else ang);g=s.g;C,S=math.cos(ro),math.sin(ro);lo=min(s.height(X+C*k,Y+S*k) for k in(-w,w));hi=max(z,*(s.height(X+C*k,Y+S*k) for k in(-w,w)))
        T=hi+up;g.box(m,X-w,X+w,Y-d,Y+d,lo-.25,T,ro);g.box(m,X-w-.05,X+w+.05,Y-d-.05,Y+d+.05,T-.22,T-.12,ro);g.box('concrete',X-w-.06,X+w+.06,Y-d-.06,Y+d+.06,T,T+.07,ro);n=max(1,int(w*2/.36))
        for i in range(n):t=(i+.5)/n*2*w-w;g.tube('pot',[(X+t*C,Y+t*S,T+.05),(X+t*C,Y+t*S,T+.3)],[.09,.075],6 if geo.LITE else 10)
        return X,Y,T
    def aerial(s,X,Y,z,h=2.6,a=.6):
        g=s.g;g.tube('zinc',[(X,Y,z-.3),(X,Y,z+h)],.02,6)
        for zz,ln,ne in((h-.1,1.2,6),(h-.8,.8,5)):
            C,S=math.cos(a),math.sin(a);zz+=z;g.tube('zinc',[(X-C*ln/2,Y-S*ln/2,zz),(X+C*ln/2,Y+S*ln/2,zz)],.01,4)
            for i in range(ne):t=-ln/2+ln*i/(ne-1);k=.45-.02*i;g.tube('zinc',[(X+C*t-S*k,Y+S*t+C*k,zz),(X+C*t+S*k,Y+S*t-C*k,zz)],.006,4)
    def fin(s,smooth=()):s.g.make(s.id+' roof',Matrix.Identity(4),s.c.M,{'brick':.01},s.c.C)
    def yard(s,ks,mat,F,kind='auto',n=0,sm='trim',base=True,cellar=True,gut=True,o=.42,door=None,win=(1.05,1.75),over=.3,wk='old'):
        """plain rear wall. F: sill heights. auto: by length; stair: windows between the floors and a yard door"""
        w=s.wall(ks,f'rear {ks[0]}',mat,over=.04 if kind=='bare' or s.seglen(ks)<1.35 else over);L=w.L;cs=[]
        if kind=='auto':kind='bare' if L<1.1 else 'small' if L<1.9 else 'win'
        if kind=='stair':
            x=L/2;w.door(x,.12,1.0,2.15,'doorbr',0,step=.12)
            for a,b in zip(F,F[1:]):w.win(x,(a+b)/2,1.05,1.55,'stair',sill=sm)
        elif kind=='small':
            for f in F:w.win(L/2,f+.55,.5,.8,'attic',sill=sm)
        elif kind=='win':
            n=n or max(1,round(L/2.5));X=[(i+.5)*L/n for i in range(n)]
            for i,x in enumerate(X):
                for j,f in enumerate(F):
                    if j==0 and door==i:w.door(x,.12,1.05,2.3,'doorbr',.35,step=.12);continue
                    w.win(x,f,win[0],win[1] if f+win[1]<w.top-.35 else w.top-.35-f,wk,sill=sm)
                if cellar and door!=i:w.win(x,.18,.75,.42,'cellar',sill=None)
        w.walls()
        if base:w.plinth(.14 if cellar else .4,'base',.03)
        gut=gut and max(t for _,t in w.T)-w.top<.25
        if gut and L>1.35:w.cornice(w.top-.07,sm if sm!='zinc' else 'trim',.2,.3)
        if gut and L>1.35:w.gutter(w.top-.0,o-.02,[L-.2] if L>2.8 else ())
        w.done();return w
def cel(w,xs,z=.2,h=.45,wd=.8,m=None):
    for x in xs:w.win(x,z,wd,h,'cellar',sill=m)
# ------------------------------------------------------------------ the houses
def s736(c):
    """Bahrfeldtstrasse 2: high basement with paired openings, portal axis with an oval window, loggias left and right (photo of 2011)"""
    b=B(c,'s736');w=b.wall([3],'front','u736',over=.42);L=w.L;g=w.g;q=w.q;w.m=lambda z:'g10' if z<2.05 else 'u736';F=[2.35,5.7,9.05,12.4];m='t736'
    ax=[L-2.9,L-6.1,L/2,6.1,2.9]
    for x in(ax[0],ax[1],ax[3],ax[4]):
        for d in(-.52,.52):w.win(x+d,.42,.68,1.35,'cellar',sill=m)
    for x in(ax[1],ax[3]):
        for f in F:w.win(x,f+.8,1.15,1.95 if f<12 else 1.75,sill=m);w.surround(x,f+.8,1.15,1.95 if f<12 else 1.75,m,.1,.03)
    for x in(ax[0],ax[4]):
        for i,f in enumerate(F):                              # recessed loggias; the parapet stands out as a panelled box
            W_,h=2.5,2.75;w.H.append((x,f,W_,h,0,0));w.recess(x-W_/2,x+W_/2,f,f+h,2,q.choice(['log0','log2','log3','u736']),1.2);P=[(x-1.42,.0),(x-1.42,-.34),(x+1.42,-.34),(x+1.42,.0)]
            g.box(m,x-1.38,x+1.38,-.30,.0,f-.1,f+.03);g.sweep(m,[(-.14,f-.16),(-.02,f-.16),(.0,f-.06),(.0,f+.8),(.05,f+.86),(.05,f+.94),(-.14,f+.94)],P);g.sweep(m,[(-.2,f-.36),(-.12,f-.36),(-.05,f-.24),(.03,f-.2),(.03,f-.14),(-.2,f-.14)],P)
            for d in(-.92,0,.92):w.slab('u736',x+d-.36,x+d+.36,f+.18,f+.66,.02,-.34)
            if q.random()<.6:a=x-1.15+q.uniform(0,.8);w.flowers(a,a+q.uniform(.8,1.4),-.40,f+.72)
    x=ax[2];w.door(x,.12,1.3,2.75,'doorbr',.55,deep=.5,step=.12)
    for e in(-1,1):
        g.sweep(m,[(-.05,-.6),(.3,-.6),(.3,.7),(.2,1.15),(.15,1.4),(.15,4.55),(-.05,4.55)],[(x+e*.93-.2,0),(x+e*.93+.2,0)])
    w.slab(m,x-.73,x+.73,3.05,3.2,.1);O=[(x+.27*math.cos(i/24*6.2832),3.92+.42*math.sin(i/24*6.2832)) for i in range(25)];g.tube(m,[(a,-.03,z) for a,z in O],.06,8);g.poly('black',[(a,-.004,z) for a,z in O[:-1]]);g.poly('glass',[(a,-.022,z) for a,z in O[:-1]]);g.box('wpaint',x-.012,x+.012,-.03,-.01,3.5,4.34);g.box('wpaint',x-.27,x+.27,-.03,-.01,3.91,3.935);w.hood(x,4.55,2.5,'flat',m,.34)
    for f in F[1:]:w.win(x,f+.35,1.1,1.75,'stair',sill=m)
    w.X.append((x-1.2,x+1.2,-1,4.8));w.X+=[(a-1.5,a+1.5,f-.4,f+1) for a in(ax[0],ax[4]) for f in F]
    for i in range(7):
        for a in ax:
            pass
    for a in ax:w.win(a,15.75,.8,.5,'attic',sill=None)
    w.walls();w.plinth(.32,'base',.06);w.course(2.02,m,.08,.16);w.course(15.35,m,.09,.18);w.cornice(w.top-.08,m,.38,.6,.55);w.gutter(w.top,.42,(.2,L/2+1.7,L-.2));w.cable(5.0,.3,ax[4]-1.5);w.done()
    b.blank([4,5,6,7,8],'west','fireg',.05,'base');b.blank([14,15,0,1,2],'east','fire',.05,'base');Y=[2.9,6.2,9.5,12.8]
    for k in(9,11,13):b.yard([k],'yard',[f+.3 for f in Y],n={9:2,11:4,13:2}[k],door=1 if k==11 else None)
    for k in(10,12):b.yard([k],'yard',Y)
    b.ref=[3];b.roof('bitumen')
    for i,(x,y) in enumerate(((4.4,6.6),(7.4,7.6),(9.6,5.2),(12.8,7.2),(15.0,6.0))):
        X,Y_,T=b.chim(x,y,.62,.22,.95,0 if i%2 else None)
        if i in(1,4):b.aerial(X,Y_,T,2.8,i)
    b.fin()
def gate(w,x,wd,y=0,z=.3,top=3.25,m='gatep'):w.door(x,z,wd,top-z,m,.85,True,.42,y,True)
def s845(c):
    """No. 10: gateway in a slightly projecting left bay, house door at the right end; the plainest front, stucco knocked off"""
    b=B(c,'s845');a,e=b.r[18],b.r[1];u=Vector((e[0]-a[0],e[1]-a[1])).normalized();o=b.r[14];t=(Vector(o)-Vector(a)).dot(u);a0=(a[0]+u.x*t,a[1]+u.y*t);T=b.tops(a,e)[0][1]
    for k in(14,15,16,17,18,19,20,0):b.over[k]=.42
    w=W(c,'s845','front',a0,e,[(0,T),(math.dist(a0,e),T)],lambda z:'g10' if z<4.15 else 'u10');L=w.L;J=-t-.03;y=-.18;X=[1.62,4.45,6.35,8.2,10.45];G_=[(4.45,1.1),(6.3,1.1),(8.1,1.1),(9.75,.95)]
    gate(w,X[0],2.4,y);w.jamb(X[0],.3,2.4,2.95,y,y+.02,'g10')
    for x,wd in G_:w.win(x,1.35,wd,1.5,'old')
    w.door(10.98,.3,1.0,2.55,'doorbr',.4,step=.0)
    for i,(f,h) in enumerate(((5.05,2.0),(8.65,1.95),(12.2,1.8))):
        for j,x in enumerate(X):w.win(x,f,1.35 if j==0 else 1.05,h,'tri' if j==0 else 'old',y=y if j==0 else 0)
    for j,x in enumerate(X):w.win(x,14.75,.7,.42,'attic',sill=None,y=y if j==0 else 0)
    w.walls(y=y,x1=J);w.walls(x0=J);w.g.poly('g10',[(J,y,-.6),(J,0,-.6),(J,0,4.15),(J,y,4.15)]);w.g.poly('u10',[(J,y,4.15),(J,0,4.15),(J,0,T),(J,y,T)])
    for x0,x1,yy in((0,J,y),(J,L,0)):
        w.course(4.12,'trim',.1,.2,x0,x1,yy,False);w.cornice(T-.07,'trim',.34,.55,0,0,x0,x1,yy)
        if yy:w.plinth(.42,'plinth',.04,x0,x1,yy)
        else:w.plinth(1.05,'plinth',.04,x0,x1,yy)
        w.gutter(T,.42,(L-.16,) if not yy else (J-.15,),x0,x1,yy,.3)
    w.course(11.7,'trim',.05,.12,J,L);w.cable(4.4,J+.1);w.done()
    b.blank([1,2],'west','fireg');Y=[1.5,5.0,8.6,12.1]
    b.yard([3],'yard',Y);b.yard([4],'yard',Y);b.yard([5],'yard',Y,n=2);b.yard([6],'yard',Y);b.yard([7],'yard',Y);b.yard([8],'yard',Y);b.yard([9],'yard',Y,n=1,door=0);b.yard([10,11],'yard',Y,n=1)
    b.over[12]=b.over[13]=0;b.ref=[18,19,20,0];b.roof('bitumen')
    for x,y_ in((-.6,6.2),(2.6,6.6),(5.6,5.6)):X_,Y_,Z=b.chim(x,y_,.6,.22,.9)
    b.aerial(X_,Y_,Z,3.0,1.0);b.fin()
def s755(c):
    """No. 11: ground floor painted blue-grey, black shop door; flat hoods left on the first and second floor"""
    b=B(c,'s755');w=b.wall([4,5,6,7,8,9,10],'front',lambda z:'u11',out=.03,over=.42);L=w.L;T=w.top;w.m=lambda z:'g11' if z<4.1 else 'u11';X=[1.75,4.4,6.5,8.4,10.35]
    gate(w,X[0],2.3)
    for x in(X[1],X[3],X[4]):w.win(x,1.35,1.12,1.5,'old')
    w.door(X[2],.3,1.05,2.55,'doorb',.45)
    for i,(f,h) in enumerate(((5.05,2.05),(8.6,1.95),(12.05,1.75))):
        for x in X:
            w.win(x,f,1.08,h)
            if i<2:w.surround(x,f,1.08,h,'trim',.13,.04,1-i);w.hood(x,f+h+.2,1.6,'flat','trim',.16)
            if not i:w.slab('trim',x-.5,x+.5,f-.55,f-.16,.03)
    w.walls();w.plinth(1.0,'plinth',.04);w.course(4.08,'trim',.12,.24);w.course(7.95,'trim',.07,.14);w.course(14.6,'trim',.08,.15);w.cornice(T-.07,'trim',.36,.62,.5);w.gutter(T,.42,(.2,L-.2),foot=.3);w.cable(4.45);w.done()
    Y=[1.5,5.0,8.6,12.0]
    for k in(12,13,0,1,2):b.yard([k],'yard2',Y,n={12:2,2:2}.get(k,0),door=0 if k==12 else None)
    for k in(3,11):b.over[k]=0
    b.ref=[4,5,6,7,8,9,10];b.roof('bitumen');b.party([3]);b.party([11])
    for x,y in((1.9,5.6),(5.4,6.4),(9.2,5.4)):b.chim(x,y,.6,.22,.9)
    b.fin()
def s894(c):
    """No. 12: pub "Alt Stralau": gateway, yellow-brown door, three pub windows with blue-grey frames; pediments kept on the first floor"""
    b=B(c,'s894');w=b.wall([3,4,5,6,7,8,9,10,11],'front','u12',out=.02,over=.42);L=w.L;T=w.top;w.m=lambda z:'g12' if z<4.12 else 'u12';X=[1.7,4.3,6.7,8.6,10.5];m='t12'
    gate(w,X[0],2.3);w.door(X[1],.3,1.1,2.55,'doory',.42)
    for x in X[2:]:w.win(x,1.35,1.2,1.45,'old:wblue')
    for i,(f,h) in enumerate(((5.15,2.05),(8.8,1.95),(12.4,1.8))):
        for j,x in enumerate(X):
            w.win(x,f,1.08,h,sill=m);w.surround(x,f,1.08,h,m,.13,.045 if i<2 else .025)
            if i==0:w.hood(x,f+h+.22,1.66,'tri' if j%2==0 else 'flat',m,.18,.42)
            if i==1:w.hood(x,f+h+.2,1.6,'flat',m,.13)
    for x in X:w.win(x,15.02,.75,.42,'attic',sill=None)
    for i in range(5):                                        # grooves of the ground floor; the band under the pub board stays flat
        z=1.05+i*.4
        for p,q in w.free(z,z+.37):w.slab('g12',p,q,z,z+.37,.022)
    w.walls();w.plinth(1.02,'plinth',.05);w.course(4.12,m,.13,.26);w.course(8.3,m,.08,.15);w.course(14.65,m,.07,.13);w.cornice(T-.07,m,.38,.66,.62,.28);w.gutter(T,.43,(.2,L-.2),foot=.3);w.cable(4.52);w.done()
    b.blank([2],'east','fire',.05,'base');Y=[1.5,5.1,8.75,12.3]
    for k in([14,15,16],[17],[18],[0],[1]):b.yard(k,'yard',Y,n={14:2,1:3}.get(k[0],0),door=1 if k[0]==1 else None)
    for k in(12,13):b.over[k]=0
    b.ref=[3,4,5,6,7,8,9,10,11];b.roof('bitumen')
    for x,y in((3.4,5.4),(6.6,6.6),(9.6,5.6)):X_,Y_,Z=b.chim(x,y,.6,.22,.9)
    b.aerial(X_,Y_,Z,2.6,.2);b.fin()
def block46(c,id,S,Nn,E1,E2,front):
    """Alt-Stralau 46: brick long sides with segmental heads, stair windows at half height between slits (old photo of the rear building), blank rendered gables"""
    b=B(c,id);F=[1.05,4.45,7.9,11.35,14.8]
    for part,ks,st in(('south',S,front),('north',Nn,not front)):
        w=b.wall(ks,part,lambda z:'y46' if z<3.55 else 'br46',over=.32);L=w.L;n=10;p=(L-1.0)/n;X=[.5+(i+.5)*p for i in range(n)];stairs=(2,7) if st else ()
        w.g.zcut=[3.55]
        for i,x in enumerate(X):
            for j,f in enumerate(F):
                if i in stairs:
                    if not j:w.door(x,.12,1.15,2.45,'doorbr',.4,step=.12)
                    if j<4:
                        z=f+2.15+(.35 if not j else 0);w.win(x,z,1.12,1.5,'stair',.13,'plinth')
                        for e in(-.86,.86):w.H.append((x+e,z+.45,.13,.62,0,0));w.g.poly('black',[(x+e-.065,.19,z+.45),(x+e+.065,.19,z+.45),(x+e+.065,.19,z+1.07),(x+e-.065,.19,z+1.07)])
                else:w.win(x,f,1.0,1.75,'old',.12,'plinth' if j else 'trim')
            if i not in stairs:w.win(x,.2,.7,.4,'cellar',sill=None)
        for h in list(w.H):                                   # soldier course over the openings
            if h[4]:
                x,z,wd,hh,r,_=h;R=(wd*wd/4+r*r)/(2*r);A=math.asin(wd/2/R);cz=z+hh-R;k=9 if geo.LITE else 17
                for i in range(k):
                    t=math.pi/2-A*1.12+2.24*A*i/k;t1=t+2.24*A/k*.86;prism(w.g,'plinth' if z>3 else 'y46',[(x+(R+.002)*math.cos(t),cz+(R+.002)*math.sin(t)),(x+(R+.24)*math.cos(t),cz+(R+.24)*math.sin(t)),(x+(R+.24)*math.cos(t1),cz+(R+.24)*math.sin(t1)),(x+(R+.002)*math.cos(t1),cz+(R+.002)*math.sin(t1))],-.012,.01)
        w.walls();w.plinth(.14,'base',.03);T=w.top
        for a,x1 in w.free(3.5,3.66):w.slab('plinth',a,x1,3.52,3.64,.035)
        for i,(z,d) in enumerate(((T-.62,.04),(T-.54,.08),(T-.38,.12))):w.slab('br46',0,L,z,z+(.08 if i<2 else .1),d)
        k=round(L/.42)
        for i in range(k):x=(i+.5)*L/k;w.slab('br46',x-.065,x+.065,T-.46,T-.38,.115)
        w.gutter(T-.27,.40,(.25,L/2,L-.25));w.cable(3.75);w.done()
    for k in(E1,E2):b.blank([k],f'gable {k}','end46',.07,'base')
    b.ref=S;b.roof('tileflat',.1,True);L=math.dist(*b.seg(S));a,e=b.seg(S);u=Vector((e[0]-a[0],e[1]-a[1])).normalized();P=[(a[0]+u.x*x-u.y*6.03,a[1]+u.y*x+u.x*6.03) for x in(-.05,L+.05)];h=b.b['ridge_h']+b.z+.1;n=24 if geo.LITE else 64
    for i in range(n):p=[tuple(P[0][k]+(P[1][k]-P[0][k])*t/n for k in(0,1)) for t in(i,i+1.1)];b.g.tube('tile',[(*p[0],h-.0),(*p[1],h-.02)],[.12,.1],6 if geo.LITE else 9)
    for x in((5.6,12.4,16.2,20.4) if id=='s610' else(4.6,8.4,13.0,19.0)):
        X_,Y_,Z=b.chim(x,5.4+b.rand.uniform(0,1.2),.95,.24,.55)
    b.aerial(X_,Y_,Z,3.0,.9)
    for x,y in((9.4,3.2),(17.8,3.4)):                          # iron roof lights
        X=a[0]+u.x*x-u.y*y;Y=a[1]+u.y*x+u.x*y;z=b.height(X,Y);b.g.box('iron',X-.28,X+.28,Y-.35,Y+.35,z-.3,z+.42,math.atan2(u.y,u.x))
    b.fin()
def s610(c):block46(c,'s610',[0,1,2],[4,5,6],3,7,False)
def s690(c):block46(c,'s690',[2],[0],1,3,False)
def s220(c):
    """No. 32: the stucco front in the photo of 2012, in its grey state before repair. Ten axes, two houses; gateway and door at the right end"""
    b=B(c,'s220');w=b.wall([3,4,5],'front','u220',over=.5);L=w.L;T=w.top;g=w.g;m='t220';p=(L-.7)/10;X=[L-.35-(i+.5)*p for i in range(10)];X[0]+=-.05;P2='TTSSTTSSTT'
    for i,x in enumerate(X):
        if i==0:w.door(x,.12,2.0,3.2,'doorgr',.95,True,.6,0,True,.12)
        elif i in(1,7):w.door(x,.95,1.15,2.5,'doorgr',.5,step=.95);w.rails(x,1.15,.95,1.5,-.6)
        else:w.win(x,1.3,1.02,1.95,sill=m)
        w.win(x,5.05,1.05,2.05,sill=m);w.fan(x,7.12,1.05,.5,m)
        w.win(x,8.7,1.02,1.9,sill=m);w.surround(x,8.7,1.02,1.9,m,.12,.05,1);w.hood(x,10.72,1.7,'tri' if P2[i]=='T' else 'seg',m,.2,.4)
        w.win(x,12.05,1.0,1.65,sill=m);w.surround(x,12.05,1.0,1.65,m,.12,.05,1);w.hood(x,13.85,1.55,'flat',m,.14)
        w.win(x,14.45,.72,.34,'attic',sill=None)
        for z,h in((4.42,.34),(8.02,.36)):w.slab(m,x-.52,x+.52,z,z+h,.03);
        if i:
            for z,h in((4.42,.34),(8.02,.36)):w.slab(m,x+p/2-.38,x+p/2+.38,z,z+h,.03)
        if i<9:                                               # consoles under the eaves, in pairs beside the small windows
            pass
    gt=(X[0]-1.12,X[0]+1.12,0,3.5);w.X.append(gt);w.slab(m,X[0]-1.12,X[0]+1.12,3.34,3.5,.05);w.X+=[(X[i]-.72,X[i]+.72,.9,3.62) for i in(1,7)]
    for i in(1,7):w.surround(X[i],.95,1.15,2.5,m,.13,.05)
    w.rust('u220',.62,4.02,9,.035,.035);w.rust('u220',5.0,7.62,7,.035,.035,.78);w.rust('u220',8.62,11.0,4,.022,.02);w.rust('u220',11.98,14.2,4,.022,.02)
    w.walls();w.plinth(.6,'base',.06);w.course(4.06,m,.16,.28,cut=False);w.course(4.82,m,.07,.12);w.course(7.68,m,.16,.28,cut=False);w.course(8.44,m,.07,.12);w.course(11.62,m,.1,.18);w.course(14.24,m,.05,.1)
    w.cornice(T-.08,m,.44,.34)
    for i in range(11):
        x=X[0]+p*(.5-i);x=min(L-.12,max(.12,x))
        for d in((-.24,.24) if 0<i<10 else(0,)):
            for z0,z1,o in((T-.36,T-.24,.36),(T-.62,T-.36,.26),(T-.8,T-.62,.15),(T-.92,T-.8,.09)):w.slab(m,x+d-.09,x+d+.09,z0,z1,o)
    w.gutter(T-.03,.5,(.18,L/2,L-.18));w.cable(4.72);w.done()
    b.blank([6,7],'west','fireg',.05,'base');b.blank([1,2],'east','fireg',.05,'base');Y=[1.4,5.0,8.6,12.0]
    for ks,k,n,d in(([0],'win',2,None),([8,9,10],'win',2,None),([11],'auto',0,None),([12],'stair',0,None),([13],'auto',0,None),([14],'win',4,None),([15],'auto',0,None),([16],'stair',0,None),([17],'auto',0,None)):b.yard(ks,'yard',Y if k!='auto' else [],k if k!='auto' else 'bare',n,door=d)
    b.ref=[3,4,5];b.roof('light');a=b.seg([3,4,5]);u=(Vector(a[1])-Vector(a[0])).normalized()       # fire wall in the middle (aerial photo)
    for y0,y1 in((.05,6.0),(6.0,11.6)):
        q=[]
        for y in(y0,y1):x=L/2+.3;X_,Y_=a[0][0]+u.x*x-u.y*y,a[0][1]+u.y*x+u.x*y;q.append((X_,Y_,b.height(X_,Y_)))
        n=(u.x*.14,u.y*.14);V=[(x+s*n[0],yy+s*n[1],z+dz) for dz in(-.3,.32) for x,yy,z,s in((*q[0],-1),(*q[0],1),(*q[1],1),(*q[1],-1))];b.g.add('brick',V,BOX)
    for x,y in((4.2,7.2),(8.4,7.4),(10.8,5.0),(16.4,7.2),(20.6,6.8)):b.chim(x,y,.6,.22,.85)
    b.fin()
def s193(c):
    """No. 23: three storeys, dark rough render, thin string courses, barred cellar windows (type of an unlocated 1968 photo)"""
    b=B(c,'s193');w=b.wall([12,13,0],'front','u193',over=.4);L=w.L;T=w.top;p=L/6;X=[(i+.5)*p for i in range(6)];m='t193'
    for i,x in enumerate(X):
        if i==3:w.door(x,.75,1.2,2.75,'doorbr',.5,step=.75);w.rails(x,1.2,.75,1.3,-.6)
        else:w.win(x,1.55,1.05,1.85,sill=m);w.win(x,.28,.8,.5,'cellar',sill=None)
        for f,h in((5.1,1.95),(8.6,1.8)):
            w.win(x,f,1.05,h,sill=m);w.surround(x,f,1.05,h,m,.11,.03)
        w.hood(x,7.25,1.5,'flat',m,.13);w.win(x,11.15,.62,.42,'attic',sill=None)
    w.surround(X[3],.75,1.2,2.75,m,.15,.05);w.hood(X[3],3.72,1.9,'flat',m,.22);w.walls();w.plinth(.95,'g10',.05);w.course(4.3,m,.1,.2);w.course(8.05,m,.06,.13);w.course(10.75,m,.06,.13);w.cornice(T-.2,m,.32,.5,.48);w.gutter(T-.2,.42,(.2,L-.2));w.cable(4.65);w.done()
    b.blank([1,2],'west','fireg',.06,'base');b.blank([10,11],'east','fireg',.06,'base');Y=[1.5,5.0,8.5]
    b.yard([3],'yard2',Y,n=3);b.yard([4],'yard2',[]);b.yard([5],'yard2',Y+[11.6],'stair');b.yard([6],'yard2',[]);b.yard([7,8,9],'yard2',Y,n=2)
    b.ref=[12,13,0];b.roof('slate')
    for x,y in((3.0,5.2),(6.6,7.4),(9.2,7.8),(13.4,5.4)):b.chim(x,y,.6,.22,.75)
    b.fin()
def s233(c):
    """Nos. 37-39: six low storeys, flat pale roof without chimneys: taken as GDR panel housing with three stairs"""
    b=B(c,'s233');FL=[1.15+2.8*i for i in range(6)];b.over=[0]*4
    for ks,part in(([3],'front'),([1],'rear')):
        w=b.wall(ks,part,lambda z:'e233' if z<1.05 else 'u233');L=w.L;S=L/3;g=w.g
        for k in range(3):
            o=k*S;st=o+S/2
            for d in(1.35,3.6,S-3.6,S-1.35):
                for f in FL:w.win(o+d,f+.85,1.5 if d in(1.35,S-1.35) else 1.15,1.35,'gdr',sill='zinc')
                w.win(o+d,.35,.8,.4,'cellar:iron',sill=None)
            if part=='front':
                w.door(st,.15,1.5,2.2,'wblue',0,True,step=.15);g.box('concrete',st-.85,st+.85,-1.15,0,2.55,2.7);g.box('zinc',st-.87,st+.87,-1.17,.0,2.7,2.73)
                for f in FL[1:]:w.win(st,f-.45,1.2,1.1,'gdr',sill='zinc')
            else:
                for f in FL:w.win(st,f+.95,.75,1.25,'gdr',sill='zinc')
        w.walls();x=S/2
        J=[S*k/2 for k in range(1,6) if part=='rear' or k%2==0]+([S*k+S/2+e for k in range(3) for e in(-1.2,1.2)] if part=='front' else [])
        for x in J:
            for a,z in[(f-.03,2.77) for f in FL]:w.slab('joint',x-.012,x+.012,a+.03,a+z,.004)
        for f in FL+[17.95]:
            for a,z in w.free(f-.015,f+.015):w.slab('joint',a,z,f-.012,f+.012,.005)
        w.done()
    for ks,part in(([0],'east'),([2],'west')):
        w=b.wall(ks,part,lambda z:'e233' if z<1.05 else 'u233');L=w.L
        for f in FL:w.win(L/2,f+.95,.75,1.25,'gdr',sill='zinc')
        w.walls()
        for f in FL+[17.95]:
            for a,z in w.free(f-.015,f+.015):w.slab('joint',a,z,f-.012,f+.012,.005)
        for x in(L/4,L*3/4):w.slab('joint',x-.012,x+.012,1.15,17.95,.004)
        w.done()
    b.ref=[3];b.flatroof(19.2,.45,'light');a,e=b.seg([3]);u=(Vector(e)-Vector(a)).normalized()
    for k in range(3):
        for x,y,s_,h in((5.06+10.12*k,7.4,1.1,1.5),(2.4+10.12*k,6.0,.3,.7),(7.8+10.12*k,8.6,.3,.7)):X,Y=a[0]+u.x*x-u.y*y,a[1]+u.y*x+u.x*y;z=b.z+b.flat;ro=math.atan2(u.y,u.x);b.g.box('concrete',X-s_,X+s_,Y-s_,Y+s_,z-.02,z+h,ro);b.g.box('zinc',X-s_-.08,X+s_+.08,Y-s_-.08,Y+s_+.08,z+h,z+h+.08,ro)
        b.aerial(X,Y,z+.8,3.2,k)
    b.fin()
def s181(c):
    """Tunnelstrasse 37/38: about 1910, plain reform style: wide windows, flat strips between the axes, mansard roof on three sides (aerial photo)"""
    b=B(c,'s181');T=17.3;m='t181';F=[1.6,4.95,8.1,11.25,14.3]
    w=b.wall([3],'street','u181');L=w.L;p=L/7;X=[(i+.5)*p for i in range(7)]
    for i,x in enumerate(X):
        tri=i in(1,5)
        for j,f in enumerate(F):
            if i==3 and j==0:w.door(x,.12,1.5,2.9,'doorbr',.6,True,.45,step=.12);continue
            w.win(x,f,1.65 if tri else 1.02,(1.75 if j else 1.7) if j<4 else 1.6,'tri' if tri else 'old',sill=m)
        if i!=3:w.win(x,.3,.8,.5,'cellar',sill=None)
        if i in(1,5):
            for f in F[1:4]:w.slab(m,x-.8,x+.8,f-.72,f-.2,.03)
    w.slab(m,X[3]-1.12,X[3]-.8,.1,3.3,.12);w.slab(m,X[3]+.8,X[3]+1.12,.1,3.3,.12);w.X.append((X[3]-1.15,X[3]+1.15,0,3.6));w.hood(X[3],3.3,2.5,'flat',m,.3)
    w.rust('u181',1.0,3.9,6,.03,.035)
    for x in(0,2*p,3*p,4*p,5*p,L):
        a,z=max(0,x-.2),min(L,x+.2);w.slab('u181',a,z,4.3,16.2,.06)
    w.walls();w.plinth(.95,'base',.06);w.course(4.02,m,.12,.24);w.course(13.75,m,.08,.15);w.cornice(T-.05,m,.42,.62);w.gutter(T,.46,(.22,L-.22));w.done()
    w=b.wall([2],'north','u181')
    for i in range(5):
        x=(i+.5)*w.L/5
        for j,f in enumerate(F):w.win(x,f,1.02,1.7 if j<4 else 1.6,sill=m)
        w.win(x,.3,.8,.5,'cellar',sill=None)
    w.rust('u181',1.0,3.9,6,.03,.035);w.walls();w.plinth(.95,'base',.06);w.course(4.02,m,.12,.24);w.course(13.75,m,.08,.15);w.cornice(T-.05,m,.42,.62);w.gutter(T,.46,(w.L-.22,));w.done()
    b.yard([1],'yard',F,n=8,door=4,win=(1.0,1.65));w=b.wall([0],'south','fireg');w.walls();w.done()
    I=b.off(b.r,[-.3,-1.9,-1.9,-1.9]);O=b.off(b.r,[.0,.4,.46,.46]);g=b.g=G();z0,z1=b.z+T,b.z+19.4;b.flat=19.4
    for k in(1,2,3):
        j=(k+1)%4;V=[(*O[k],z0+.02),(*O[j],z0+.02),(*I[j],z1),(*I[k],z1)]
        if geo.LITE:g.poly('tileflat',V)
        else:g.poly('tileflat',[(x,y,z-.03) for x,y,z in V]);g.tiles('tile',*V,b.rand)
        a,e=b.r[k],b.r[j];g.poly('plank',[(*a,z0+.01),(*O[k],z0-.01),(*O[j],z0-.01),(*e,z0+.01)])
    g.poly('bitumen',[(*p,z1+.01) for p in I]);f0,f1=b.r[0],b.r[1];w=W(c,'s181','fire parapet',f0,f1,[(0,T),(math.dist(f0,f1),T)],'fireg');l=w.L;Q=[(0,T),(l,T),(l,T+.3),(l-2.1,19.75),(2.1,19.75),(0,T+.3)];prism(w.g,'fireg',Q,0,.32);prism(w.g,'zinc',[(2.05,19.75),(l-2.05,19.75),(l-2.05,19.79),(2.05,19.79)],-.04,.36)
    for e in(0,1):P=[(0,T+.3),(2.1,19.75),(2.1,19.79),(0,T+.34)];P=P if not e else[(l-x,z) for x,z in P][::-1];prism(w.g,'zinc',P,-.04,.36)
    w.done();b.ref=[3]
    for x,y in((4.0,5.6),(8.6,5.0),(9.4,9.8),(14.8,6.0)):X_,Y_,Z=b.chim(x,y,.62,.22,1.0)
    b.aerial(X_,Y_,Z,2.8,.4);b.fin()
def s223(c):
    """Tunnelstrasse 39: two-storey house on a cellar"""
    b=B(c,'s223');w=b.wall([1],'street','u223',over=.4);L=w.L;T=w.top;p=L/5;m='trim'
    for i in range(5):
        x=(i+.5)*p
        if i==2:w.door(x,.85,1.15,2.6,'doorgr',.45,step=.85);w.rails(x,1.15,.85,1.35,-.6);w.surround(x,.85,1.15,2.6,m,.14,.05)
        else:w.win(x,1.75,1.05,1.75,sill=m);w.surround(x,1.75,1.05,1.75,m,.12,.035);w.win(x,.3,.8,.5,'cellar',sill=None)
        w.win(x,5.15,1.05,1.65,sill=m);w.surround(x,5.15,1.05,1.65,m,.12,.035)
    w.walls();w.plinth(1.0,'plinth',.05);w.course(4.3,m,.09,.18);w.cornice(T-.24,m,.3,.42);w.gutter(T-.2,.44,(.2,L-.2));w.done();Y=[1.75,5.15]
    for ks,n in(([2],2),([4,5],3),([6],2),([8],3)):b.yard(ks,'u223',Y,n=n,win=(1.0,1.55),door=1 if ks==[8] else None,over=.3)
    for k in(3,7):b.yard([k],'u223',[],'bare')
    w=b.wall([9,0],'north','u223',over=.08);L=w.L
    for x in(L*.25,L*.5,L*.78):
        for f in Y:w.win(x,f,.95,1.5)
    w.walls();w.plinth(.4,'base',.03);w.done()
    b.ref=[1];b.roof('tileflat')
    for x,y in((4.2,5.8),(7.4,7.2)):b.chim(x,y,.5,.22,.7)
    b.fin()
def s156(c):
    """Tunnelstrasse 12: small two-storey flat-roofed house, plain render"""
    b=B(c,'s156');b.over=[0]*4
    for k,X in((3,(1.6,4.3,7.0,9.9)),(1,(1.7,4.4,7.1,9.8)),(2,(2.2,6.6)),(0,())):
        w=b.wall([k],f'wall {k}','u156');w.X=[]
        for i,x in enumerate(X):
            if k==3 and i==2:w.door(x,.45,1.05,2.35,'doorbr',.35,step=.45);w.g.box('concrete',x-.95,x+.95,-.9,0,2.95,3.07)
            else:w.win(x,1.35,1.25,1.35,'gdr',sill='zinc')
            w.win(x,4.2,1.25,1.35,'gdr',sill='zinc')
            if not(k==3 and i==2):w.win(x,.22,.7,.32,'cellar:iron',sill=None)
        if not X:w.win(w.L*.7,4.45,.6,.7,'attic')
        w.walls();w.plinth(.16,'base',.03);w.course(6.3,'trim',.06,.12)
        if k in(1,3):w.g.tube('zinc',[(.25,-.08,6.2),(.25,-.08,.1)],.045,8)
        w.done()
    b.ref=[3];b.flatroof(6.8,.3,'bitumen');b.chim(4.2,4.4,.4,.22,1.0);b.fin()
def t201(c):
    """Gustav Weidner: dark brick street gable, three rendered recesses, plaster band for the name, corbelled frieze (photos p. 53 and of 1997)"""
    b=B(c,'t201');w=b.wall([2],'front','brw');L=w.L;g=w.g;T=7.6;D=.11;X=[2.2,4.65,7.1];wd=1.95
    H=[(x,1.0,wd,3.85,0) for x in X];g.wall(0,L,-.6,T,H,'brw',rev=D)
    for i,x in enumerate(X):                                  # back of each recess, with its openings
        O=[(x-.05,4.25,.36,.36,0,D)];lo=1.0
        if i==0:w.win(x+.05,1.15,1.05,1.7,'old',0,'plinth',D)
        if i==1:[w.win(x+d,1.4,.56,1.35,'old',0,'plinth',D) for d in(-.42,.46)]
        if i==2:lo=2.2;w.slab('brw',x-wd/2,x+wd/2,1.0,2.2,.05,D)
        g.wall(x-wd/2,x+wd/2,lo,4.85,[h[:5] for h in w.H if h[5]==D and abs(h[0]-x)<1]+[O[0][:5]],'field',y=D,rev=.2);g.poly('black',[(x-.23,D+.19,4.25),(x+.13,D+.19,4.25),(x+.13,D+.19,4.61),(x-.23,D+.19,4.61)])
        for k in range(3):g.box('iron',x-.17+k*.1,x-.155+k*.1,D+.05,D+.065,4.25,4.61)
        for k in range(9):w.slab('brw',x-wd/2+k*wd/9+.02,x-wd/2+(k+1)*wd/9-.02,4.85,5.0,.03)
        w.slab('plinth',x-wd/2-.03,x+wd/2+.03,.9,1.0,.05)
    w.slab('field',.95,L-.95,5.3,6.45,.025);[w.slab('brw',.85,L-.85,z,z+.08,.05) for z in(5.21,6.46)]
    for e in(.0,L-.62):w.slab('brw',e,e+.62,.35,6.72,.06)
    w.plinth(.35,'plinth',.09);n=22                           # frieze: stepped corbels under the parapet
    for i in range(n):
        x=(i+.5)*L/n;w.slab('brw',x-.1,x+.1,6.86,6.98,.05);w.slab('brw',x-.13,x+.13,6.98,7.1,.09)
    w.slab('brw',0,L,6.72,6.8,.07);w.slab('brw',0,L,7.1,7.32,.12);w.slab('brw',0,L,7.32,7.42,.16);w.slab('brw',0,L,7.42,7.598,.13);w.done()
    w=b.wall([3],'west','peel');L=w.L
    for x in(3.4,7.6):w.win(x,4.9,.75,1.0,'iron',.12,'plinth')
    w.door(9.9,.12,1.3,2.3,'doorbr',0,step=.12);w.walls();w.plinth(.4,'plinth',.03);w.gutter(7.28,.16,(L-.35,));w.done()
    w=b.wall([1],'east','peel');w.walls();w.done();w=b.wall([0],'rear','brw')
    w.door(2.6,.12,2.5,2.9,'doorbr',0,step=0)
    for x in(5.6,7.7):w.win(x,1.5,1.2,1.5,'iron',.12,'plinth')
    for x in(2.6,5.6,7.7):w.win(x,4.7,1.2,1.4,'iron',.12,'plinth')
    w.walls();w.plinth(.4,'plinth',.03);w.course(6.9,'brw',.1,.2);w.done();b.ref=[2];b.flatroof(7.6,.35,'bitumen','concrete','brw');b.chim(6.6,7.4,.45,.3,1.1);b.fin()
def build(c):
    c.U=Units(c.M)
    for i in c.ids:globals()[i](c)
