"""Build the five blocks. Usage: Blender -b --factory-startup -P 02_build.py -- <project> <out.blend> [ids]"""
import bpy,sys,json,math,time
P,out,*ids=sys.argv[sys.argv.index('--')+1:];sys.path.insert(0,P+'/blender')
from mathutils import Matrix,Vector
import mats,geo,house
geo.LITE='lite' in ids;ids=[i for i in ids if i!='lite']
bpy.ops.wm.read_factory_settings(use_empty=True);mats.setup(P);M=mats.house();W=house.Win(M);D={b['id']:b for b in json.load(open(P+'/web/public/scene.json'))['buildings']};t0=time.time()
C=bpy.data.collections.new('Krachtstrasse');bpy.context.scene.collection.children.link(C)
def fr(a,b,z):
    """frame of a wall seen from outside, a at the viewer's left"""
    l=math.dist(a,b);u=((b[0]-a[0])/l,(b[1]-a[1])/l);return Matrix(((u[0],-u[1],0,a[0]),(u[1],u[0],0,a[1]),(0,0,1,z),(0,0,0,1))),l
CFG={ # street front (left, right seen from the street), options, other walls [(left,right,kind)]
 's878':dict(f=((58.5,1310.8),(73.9,1337.8)),o=dict(pairs=[(0,31.08)],gables=[25.53],num=(['14','13'],[0,0])),w=[((47.3,1317.2),(58.5,1310.8),'fireg'),((62.8,1344.2),(47.3,1317.2),'yard')]),
 's869':dict(f=((73.9,1337.8),(89.3,1364.7)),o=dict(pairs=[(0,31.0)],gables=[5.55],num=(['12','11'],[1,1])),w=[((78.2,1371.1),(62.8,1344.2),'yard')]),
 's895':dict(f=((89.3,1364.7),(105.6,1393.0)),o=dict(pairs=[(0,32.6)],gables=[],plain=True,num=(['10B','10A'],[0,0])),w=[((105.6,1393.0),(94.4,1399.3),'fireg'),((94.4,1399.3),(78.2,1371.1),'yard')]),
 's1040':dict(f=((94.7,1335.8),(79.3,1309.0)),o=dict(pairs=[(0,30.9)],gables=[5.5],num=(['4','3'],[1,0])),w=[((79.3,1309.0),(92.1,1306.5),'fire'),((92.1,1306.5),(106.9,1328.8),'yard')]),
 's945':dict(f=((115.0,1371.2),(94.7,1335.8)),o=dict(pairs=[(10.2,30.6)],gables=[35.2],single=(0,10,1),num=(['6','5'],[0,1])),w=[((134.0,1361.7),(115.0,1371.2),'yard'),((128.4,1350.5),(134.0,1361.7),'fireg'),((118.9,1355.9),(128.4,1350.5),'yard'),((115.0,1348.7),(118.9,1355.9),'yard'),((117.5,1347.3),(115.0,1348.7),'plain'),((106.9,1328.8),(117.5,1347.3),'yard')])}
for i,c in CFG.items():
    if ids and i not in ids:continue
    b=D[i];z=b['g']-34;mm,l=fr(*c['f'],z);h=house.House(i+' front',mm,M,W,i,C);h.front(l,**c['o'])
    if i in('s869','s1040'):                                       # fire wall towards the next house
        for x in((0,l) if i=='s869' else(0,)):Q=[(-.1,house.TOP+.25),(2.6,house.RIDGE+.4),(10.2,house.RIDGE+.4),(12.9,house.TOP+.25),(12.9,house.TOP-.5),(-.1,house.TOP-.5)];n=len(Q);V=[(x+e,y,zz) for e in(-.19,.19) for y,zz in Q];h.g.add('trim',V,[tuple(range(n)),tuple(reversed(range(n,2*n)))]+[(k,(k+1)%n,n+(k+1)%n,n+k) for k in range(n)])
    h.done()
    for k,(a,e,kind) in enumerate(c['w']):
        mm,l=fr(a,e,z);q=house.House(f'{i} wall {k}',mm,M,W,i+str(k),C)
        if kind in('fire','fireg'):q.blank(l,kind)
        elif kind=='plain':q.g.poly('yard',[(0,0,-.6),(l,0,-.6),(l,0,17),(0,0,17)])
        else:q.plainwall(l)
        q.done()
    # roof: flat top, rear slopes, chimneys, aerials
    r=[p[:2] for p in b['ring']];n=len(r);A=sum(r[k][0]*r[(k+1)%n][1]-r[(k+1)%n][0]*r[k][1] for k in range(n));s=1 if A>0 else -1;ends=[tuple(sorted((tuple(a),tuple(e)))) for a,e,kd in c['w'] if kd in('fire','fireg')]
    FW=[((62.8,1344.2),(73.9,1337.8)),((78.2,1371.1),(89.3,1364.7)),((94.7,1335.8),(106.9,1328.8)),((92.1,1306.5),(85.5,1306.4)),((85.5,1306.4),(79.3,1309.0))];ends+=[tuple(sorted(x)) for x in FW]
    wl=[tuple(sorted((tuple(r[k]),tuple(r[(k+1)%n])))) in ends for k in range(n)]
    def off(d):
        O=[]
        for k in range(n):
            a,p,e=r[k-1],r[k],r[(k+1)%n];nn=lambda u,v:((v[0]-u[0])/math.dist(u,v),(v[1]-u[1])/math.dist(u,v));u,v=nn(a,p),nn(p,e);d0=0 if wl[k-1] else d;d1=0 if wl[k] else d;m=(-u[1]*s,u[0]*s);w=(-v[1]*s,v[0]*s);den=u[0]*v[1]-u[1]*v[0];X=(p[0]+m[0]*d0,p[1]+m[1]*d0);Y=(p[0]+w[0]*d1,p[1]+w[1]*d1)
            if abs(den)<.05:O.append(X);continue
            t=((Y[0]-X[0])*v[1]-(Y[1]-X[1])*v[0])/den;O.append((X[0]+u[0]*t,X[1]+u[1]*t))
        return O
    I,E=off(2.6),off(-.35);g=geo.G();T0,T1=house.TOP,house.RIDGE;g.poly('bitumen',[(x,y,T1) for x,y in I]);F=[tuple(c['f'][0]),tuple(c['f'][1])]
    for k in range(n):
        j=(k+1)%n
        if wl[k] or tuple(sorted((tuple(r[k]),tuple(r[j]))))==tuple(sorted(F)):continue
        g.poly('tileflat',[(*E[k],T0-.03),(*E[j],T0-.03),(*I[j],T1),(*I[k],T1)])
    import random;q=random.Random(i);u=(.497,.868);v=(.868,-.497);U=[p[0]*u[0]+p[1]*u[1] for p in r];V=[p[0]*v[0]+p[1]*v[1] for p in r]
    def ins(x,y,P):
        cc=False
        for k in range(len(P)):
            a,e=P[k],P[k-1]
            if (a[1]>y)!=(e[1]>y) and x<(e[0]-a[0])*(y-a[1])/(e[1]-a[1])+a[0]:cc=not cc
        return cc
    x=min(U)+2.4
    while x<max(U)-1.5:
        for o in(4.1,8.7,14.5,21):
            a,e=x+q.uniform(-1,1),min(V)+o+q.uniform(-.4,.4);X,Y=a*u[0]+e*v[0],a*u[1]+e*v[1]
            if q.random()<.15 or not all(ins(X+dx,Y+dy,I) for dx,dy in((0,0),(1,0),(-1,0),(0,1),(0,-1))):continue
            ro=math.atan2(v[1],v[0]);w=q.uniform(.55,.8);hh=q.uniform(.9,1.5);g.box('brick',X-w,X+w,Y-.2,Y+.2,T1-.1,T1+hh,ro);g.box('brick',X-w-.05,X+w+.05,Y-.25,Y+.25,T1+hh,T1+hh+.08,ro)
            for m_ in range(int(w*2/.34)):d=-w+.2+m_*.34;g.tube('pot',[(X+d*v[0],Y+d*v[1],T1+hh+.05),(X+d*v[0],Y+d*v[1],T1+hh+.32)],[.085,.075],10)
            if q.random()<.22:
                h_=q.uniform(2.2,3.6);g.tube('zinc',[(X,Y,T1+hh*.5),(X,Y,T1+hh+h_)],.02,8);aa=q.uniform(0,3)
                for zz,ln,ne in((h_-.1,1.3,7),(h_-.9,.8,5)):
                    dx,dy=math.cos(aa),math.sin(aa);zz+=T1+hh;g.tube('zinc',[(X-dx*ln/2,Y-dy*ln/2,zz),(X+dx*ln/2,Y+dy*ln/2,zz)],.01,6)
                    for m_ in range(ne):t=-ln/2+ln*m_/(ne-1);l_=.5-.02*m_;g.tube('zinc',[(X+dx*t-dy*l_,Y+dy*t+dx*l_,zz),(X+dx*t+dy*l_,Y+dy*t-dx*l_,zz)],.006,5)
        x+=3.6
    g.make(i+' roof',Matrix.Translation((0,0,z)),M,{'brick':.012},C)
    print(i,'built',round(time.time()-t0,1),'s')
tot=sum(len(o.data.polygons) for o in C.objects if o.type=='MESH');print('objects',len(C.objects),'polygons',tot);bpy.ops.wm.save_as_mainfile(filepath=out)
