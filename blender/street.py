"""Krachtstrasse between the two rows: setts, slabs, kerbs, asphalt, trees, weeds, cars. Frame: u along the street (north-east), v to the right (east)."""
import bpy,math,random,sys,numpy as np
from mathutils import Matrix,Vector
from geo import G
import mats
U=(.497,.868);VV=(.868,-.497);U0,U1=1158.,1278.;VC=-590.8;WF,EF=-600.7,-581.7
XY=lambda u,v:(u*U[0]+v*VV[0],u*U[1]+v*VV[1])
class Street:
    def __init__(s,z,M,coll,seed=4):s.z=z;s.q=random.Random(seed);s.c=coll;s.M=M   # z(u): height of the road crown
    def world(s,name,me,loc=(0,0,0),rot=0,mat=None,sc=1):
        if mat and not me.materials:me.materials.append(mat)
        o=bpy.data.objects.new(name,me);o.location=loc;o.rotation_euler=(0,0,rot);o.scale=(sc,)*3;s.c.objects.link(o);return o
    def mesh(s,name,V,F,mat):me=bpy.data.meshes.new(name);me.from_pydata(V,[],F);me.materials.append(mat);return me
    def setts(s,name,w,l,sx,sy,mat,seed,gap=.008,h=.05,irr=.25):
        """one patch of w x l metres of hand-split stones, with rounded shoulders; edges tile"""
        q=random.Random(seed);V=[];F=[];ny=round(l/sy);dy=l/ny;ph=[q.uniform(0,6.28) for _ in range(ny+1)];wv=lambda x,j:0 if j in(0,ny) else .22*sy*math.sin(x*6.283*2+ph[j])+.16*sy*math.sin(x*6.283*5+ph[j]*3)
        for j in range(ny):
            n=round(w/sx);cut=[0]+sorted((i+q.uniform(-irr,irr))/n*w for i in range(1,n))+[w];e=q.uniform(-.004,.004)
            for i in range(n):
                x0,x1,y0,y1=cut[i]+gap/2,cut[i+1]-gap/2,j*dy+gap/2+wv(i/n,j),(j+1)*dy-gap/2+wv(i/n,j+1);t=q.uniform(-.006,.004);b=len(V);r=min(x1-x0,y1-y0)*.17;c=[(x0,y0),(x1,y0),(x1,y1),(x0,y1)];c=[(x+q.uniform(-.1,.1)*sx*(0<x<w),y+q.uniform(-.09,.09)*sy) for x,y in c];cx,cy=sum(p[0] for p in c)/4,sum(p[1] for p in c)/4;tl=(q.uniform(-.05,.05),q.uniform(-.05,.05))
                for k,(sh,dz) in enumerate(((1,-h),(1,-.011),(1-1.0*r/max(.02,min(x1-x0,y1-y0)),-.002),(.45,.001))):
                    for x,y in c:X,Y=cx+(x-cx)*sh,cy+(y-cy)*sh;V.append((X,Y,t+dz+(X-cx)*tl[0]+(Y-cy)*tl[1]))
                for k in range(3):F+=[(b+k*4+a,b+k*4+(a+1)%4,b+k*4+4+(a+1)%4,b+k*4+4+a) for a in range(4)]
                F.append(tuple(b+12+a for a in range(4)))
        me=s.mesh(name,V,F,mat);me.polygons.foreach_set('use_smooth',[True]*len(me.polygons));return me
    def build(s,root,near=(1160,1262)):
        q=s.q;M=s.M;z=s.z;rot=math.atan2(U[1],U[0])
        # asphalt with sag, patches and potholes
        nu,nv=int((U1-U0)/.12),50;hw=2.78;V=[]
        from mathutils import noise
        for i in range(nu+1):
            u=U0+(U1-U0)*i/nu
            for j in range(nv+1):v=-hw+2*hw*j/nv;x,y=XY(u,VC+v);n=noise.noise((u*.35,v*.5,3))*.022+noise.noise((u*1.7,v*1.7,9))*.006;V.append((x,y,z(u)+.045*(1-(v/hw)**2)+n))
        me=s.mesh('asphalt',V,[(i*(nv+1)+j,i*(nv+1)+j+1,(i+1)*(nv+1)+j+1,(i+1)*(nv+1)+j) for i in range(nu) for j in range(nv)],M['asphalt']);me.polygons.foreach_set('use_smooth',[True]*len(me.polygons));o=s.world('asphalt',me)
        gut=[s.setts('gutter setts',1,.45,.17,.12,M['sett'],i,.012,.08,.2) for i in range(5)];mos=[s.setts('mosaic',1,1,.062,.058,M['mosaic'],10+i,.008,.04,.32) for i in range(8)]
        def patch(L,u,v,w):                                       # patch origin at u, v (towards +v is -y in the patch)
            x,y=XY(u,v);me=q.choice(L);o=s.world(me.name,me,(x,y,s.pz(u,v)),rot);sl=(z(u+1)-z(u));o.rotation_euler=(0,-math.atan(sl),rot);return o
        s.pz=lambda u,v:z(u)-.012 if abs(v-VC)<3.142 else z(u)+.115+.012*(abs(v-VC)-3)
        n=int(U1-U0)
        for i in range(n):
            u=U0+i
            for v in(VC-2.69,VC+3.14):patch(gut,u,v,1)
        # kerbs: granite blocks about a metre long
        for sd in(-1,1):
            u=U0
            while u<U1:
                l=q.uniform(.8,1.25);v=VC+sd*3.14;g=G();w=.15;g.box('kerb',0,l-.012,-w/2,w/2,-.25,0);x,y=XY(u,v+sd*w/2);dz=q.uniform(-.008,.008)
                me=s.mesh('kerb',*g.m['kerb'],M['granite']);o=s.world('kerb',me,(x,y,z(u)+.12+dz),rot+q.uniform(-.004,.004));o.rotation_euler=(0,-math.atan(z(u+1)-z(u))+q.uniform(-.004,.004),o.rotation_euler[2]);b=o.modifiers.new('b','BEVEL');b.width=.018;b.segments=3;u+=l
        # pavement: mosaic, lanes of slabs, mosaic to the wall
        for sd,face in((-1,WF),(1,EF)):
            k0=VC+sd*3.29;tot=abs(face-k0);lanes=[(1.15,1.15+.62),(1.77,2.39),(2.39,3.01)];uu0,uu1=(U0,1262) if sd<0 else(U0+2,1249)
            for i in range(n):
                u=U0+i;d=0
                while d<tot-.05:
                    if d>=1.1 and d<3.0:d=3.01;continue
                    v=k0+sd*d
                    if u<uu0 or u>uu1:break
                    # tree pits
                    if d<1 and any(abs(u-a)<1.0 and b==sd for a,b in s.trees):d+=1.;continue
                    o=patch(mos,u,v-(1 if sd>0 else 0)*0+(0 if sd>0 else 0),1);x,y=XY(u,v+(1 if sd>0 else 0)*0);o.location=(*XY(u,v if sd<0 else v+1.0),s.pz(u,v+sd*.5));d+=1.
                    if q.random()<.5:o.location=(*XY(u+1,(v if sd<0 else v+1.0)-1),o.location[2]);o.rotation_euler=(0,math.atan(z(u+1)-z(u)),rot+math.pi)
            for a,b in lanes:
                u=uu0+q.uniform(-.5,0)
                while u<uu1:
                    l=q.uniform(.92,1.02);g=G();g.box('s',.006,l-.006,.005,b-a-.005,-.07,0);v=k0+sd*(a if sd<0 else b);x,y=XY(u,v if sd>0 else v)
                    dz=q.gauss(0,.005);me=s.mesh('slab',*g.m['s'],M['slab']);o=s.world('slab',me,(*XY(u,k0+b if sd>0 else k0-a),s.pz(u,k0+sd*(a+b)/2)+.012+dz),rot)
                    o.rotation_euler=(q.gauss(0,.006),-math.atan(z(u+1)-z(u))+q.gauss(0,.006),rot);bv=o.modifiers.new('b','BEVEL');bv.width=.007;bv.segments=2;u+=l
        # sand bed below everything
        V=[];
        for u in np.arange(U0,U1+.1,2.):
            for v in(WF-.3,VC-3.16,VC-3.12,VC+3.12,VC+3.16,EF+.3):V.append((*XY(u,v),z(u)+(.085 if abs(v-VC)>3.14 else -.09)+(.03 if abs(v-VC)>5 else 0)))
        k=6;m=len(V)//k;s.world('bed',s.mesh('bed',V,[(i*k+j,i*k+j+1,(i+1)*k+j+1,(i+1)*k+j) for i in range(m-1) for j in range(k-1)],M['sand']))
        for a,b in s.trees:
            v=VC+b*3.29+b*.75;o=s.world('pit',s.mesh('pit',[(x*.72+.05*noise.noise((x*3,y*3,a)),y*.72,.04*noise.noise((x*4,y*4,a))+.02*(1-abs(x))) for x in[i/12-1 for i in range(25)] for y in[i/12-1 for i in range(25)]],[(i*25+j,i*25+j+1,(i+1)*25+j+1,(i+1)*25+j) for i in range(24) for j in range(24)],M['earth']),(*XY(a,v),s.pz(a,v)+.0),rot)
def surf():
    N=mats.N;d={}
    m=N('asphalt 1990');a=m.img('worn_asphalt',size=1.0);b=m.img('worn_asphalt',size=2.3,rot=(0,0,1.1));c=m.mix(m.ramp(m.noise(.5),.4,.6),a,b);c=m.mix(.75,c,m.bw(c));c=m.mix(1,c,(.80,.79,.77),'MULTIPLY');c=m.mix(m.ramp(m.noise(.18,3),.42,.62,0,.5),c,m.mix(1,c,(1.5,1.45,1.38),'MULTIPLY'));pv=m.n('ShaderNodeTexVoronoi',distance='CHEBYCHEV');pn=m.n('ShaderNodeMapping');m.l(m.co(),pn.inputs[0]);pn.inputs['Rotation'].default_value=(0,0,-1.05);pn.inputs['Scale'].default_value=(.42,.21,1);m.l(pn.outputs[0],pv.inputs['Vector']);pv.inputs['Scale'].default_value=1;pc=m.n('ShaderNodeSeparateColor');m.l(pv.outputs['Color'],pc.inputs[0]);patchy=m.ramp(pc.outputs[0],.80,.801);c=m.mix(patchy,c,m.mix(1,c,(.68,.68,.70),'MULTIPLY'))
    vo=m.n('ShaderNodeTexVoronoi',feature='DISTANCE_TO_EDGE');nn=m.n('ShaderNodeTexNoise');m.l(m.co(),nn.inputs['Vector']);nn.inputs['Scale'].default_value=1.6;vm=m.n('ShaderNodeMix',data_type='VECTOR');vm.inputs[0].default_value=.35;m.l(m.co(),vm.inputs[4]);m.l(nn.outputs[1],vm.inputs[5]);m.l(vm.outputs[1],vo.inputs['Vector']);vo.inputs['Scale'].default_value=.62
    cr=m.math('MULTIPLY',m.ramp(vo.outputs[0],.002,.010,1,0),m.ramp(m.noise(.3),.45,.58));c=m.mix(cr,c,(.012,.011,.01));c=m.mix(m.ramp(m.noise(.9,8,.7),.62,.8,0,.5),c,(.16,.14,.115));nr=m.bump(m.bw(a),.006);nr=m.bump(m.math('SUBTRACT',m.math('MULTIPLY',patchy,.6),cr),.01,1,nr);d['asphalt']=m.pbr(c,m.ramp(m.noise(.4),.3,.7,.62,.9),nr)
    def stone(name,cols,rough,bd=.0025,gr=90,tint=1):
        m=N(name);i=m.island();o=m.n('ShaderNodeObjectInfo').outputs['Random'];i=m.math('FRACT',m.math('ADD',i,m.math('MULTIPLY',o,7.3)));c=cols[0]
        for k,q in enumerate(cols[1:]):c=m.mix(m.ramp(i,(k+.6)/len(cols),(k+1.2)/len(cols)),c,q)
        g=m.noise(gr,3,.8);c=m.mix(m.ramp(g,.35,.65,.0,.55),c,m.mix(1,c,(.45,.45,.45),'MULTIPLY'));ge=m.n('ShaderNodeNewGeometry').outputs['Position'];nw=m.noise(1,6,.6,vec=ge);nw.node.inputs['Scale'].default_value=.6;c=m.mix(m.ramp(nw,.4,.68,0,.65),c,m.mix(1,c,(.45,.41,.35),'MULTIPLY'));nm=m.noise(1,8,.7,vec=ge);nm.node.inputs['Scale'].default_value=1.7;c=m.mix(m.math('MULTIPLY',m.ramp(nm,.56,.7,0,.5),m.ramp(m.ao(.03),.5,1,1,.15)),c,(.045,.055,.02));c=m.mix(m.ramp(m.ao(.025),.3,.9,.9,0),c,(.05,.042,.032));return m.pbr(c,rough,m.bump(m.math('ADD',g,m.noise(14,4)),bd))
    d['mosaic']=stone('mosaic stones',[(.13,.125,.12),(.24,.225,.2),(.31,.30,.28),(.17,.165,.17),(.27,.22,.18)],.75);d['sett']=stone('granite setts',[(.12,.115,.11),(.22,.2,.19),(.28,.255,.24)],.6,.004,60);d['granite']=stone('granite kerb',[(.25,.24,.23),(.33,.31,.29),(.3,.26,.24)],.65,.003,120);d['slab']=stone('pavement slabs',[(.25,.24,.22),(.31,.295,.265),(.21,.205,.195)],.8,.0025,70)
    d['sand']=mats.simple('joint sand','gravel_ground_01',(.42,.36,.27),.5,1,.01);d['earth']=mats.simple('tree pit earth','brown_mud_03',(.7,.62,.52),1,1,.03)
    return d
def leafmat(name,c1,c2):
    m=mats.N(name);i=m.island();c=m.mix(i,c1,c2);a=m.n('ShaderNodeBsdfPrincipled');m.l(c,a.inputs['Base Color']);a.inputs['Roughness'].default_value=.45;b=m.n('ShaderNodeBsdfTranslucent');m.l(m.mix(1,c,(1.5,1.7,.7),'MULTIPLY'),b.inputs[0]);x=m.n('ShaderNodeMixShader');x.inputs[0].default_value=.42;m.l(a.outputs[0],x.inputs[1]);m.l(b.outputs[0],x.inputs[2]);m.l(x.outputs[0],m.out.inputs[0]);return m.m
def tree(name,seed,H,crown,bark,leaf,leaves=26000,size=.055,clear=.3,pin=False):
    """space colonisation: branches grow towards random points in the crown, thickness follows the pipe model; leaves sit on the thin twigs"""
    q=np.random.default_rng(seed);R=crown;N=1500;P=q.normal(size=(N*3,3));P/=np.linalg.norm(P,axis=1)[:,None];P*=q.random(N*3)[:,None]**(1/2.4);cz=H*(clear+1)/2;hz=H*(1-clear)/2;P=P*[R,R,hz]+[0,0,cz];P[:,:2]*=(1-.35*np.clip((P[:,2:]-cz)/hz,0,1));lump=np.sin(P[:,0]*1.9+seed)*np.sin(P[:,1]*1.7+seed*2)*np.sin(P[:,2]*1.5)>-.42;A=P[lump][:N]
    nodes=[np.array([0,0,0.])];par=[-1];h=0;d=np.array([0,0,1.]);st=.22
    while h<H*clear:d=d+q.normal(size=3)*[.05,.05,0];d/=np.linalg.norm(d);nodes.append(nodes[-1]+d*st);par.append(len(nodes)-2);h+=st
    from mathutils.kdtree import KDTree
    alive=np.ones(len(A),bool)
    for it in range(150):
        k=KDTree(len(nodes));[k.insert(n,i) for i,n in enumerate(nodes)];k.balance();g={}
        for i in np.nonzero(alive)[0]:
            c,j,ds=k.find(A[i])
            if ds<.42:alive[i]=False;continue
            if ds<5.5:g.setdefault(j,[]).append((A[i]-nodes[j])/ds)
        if not g:break
        new=0
        for j,v in g.items():
            m=np.mean(v,0)+q.normal(size=3)*.16+[0,0,.06];l=np.linalg.norm(m)
            if l<.05:continue
            pt=nodes[j]+m/l*st
            if k.find(pt)[2]<st*.45:continue
            nodes.append(pt);par.append(j);new+=1
        if not new:break
    n=len(nodes);w=np.zeros(n);ch=[[] for _ in range(n)]
    for i in range(n-1,0,-1):
        w[i]=max(w[i],.0042**2.35);w[par[i]]+=w[i];ch[par[i]].append(i)
    w/=.0042**2.35;w=np.maximum(w,1);r=.0042*w**(math.log(.0125*H/.0042)/math.log(max(w[1],2)));print(name,'nodes',n,'tips',int(w[1]),flush=True);g=G()
    st_=[(0,[0])];
    while st_:
        s0,chain=st_.pop();i=chain[-1]
        while ch[i]:
            c=sorted(ch[i],key=lambda a:-r[a]);st_+=[(i,[i,a]) for a in c[1:]];i=c[0];chain.append(i)
        if len(chain)<2:continue
        pts=[tuple(nodes[a]) for a in chain];rr=[float(r[a]) for a in chain]
        if chain[0]!=0:rr[0]=rr[1]
        else:rr[0]*=1.55;rr[1]*=1.15
        g.tube('bark',pts,rr,12 if rr[0]>.06 else 6 if rr[0]>.015 else 4)
    tw=np.array([i for i in range(1,n) if r[i]<.012]);V=[];F=[];k=q.choice(tw,leaves);
    shape=[(0,0),(.32,.28),(.36,.62),(0,1.05),(-.36,.62),(-.32,.28)] if not pin else[(0,0),(.2,.2),(.2,.75),(0,1),(-.2,.75),(-.2,.2)]
    if not pin:shape=[(0,0),(.22,.12),(.55,.22),(.36,.45),(.52,.75),(.2,.72),(0,1.08),(-.2,.72),(-.52,.75),(-.36,.45),(-.55,.22),(-.22,.12)]
    N0=np.array(nodes)
    for j in k:
        p=N0[j]+(N0[par[j]]-N0[j])*q.random()+q.normal(size=3)*.07;a=q.normal(size=3)+[0,0,-.35];a/=np.linalg.norm(a);b=np.cross(a,q.normal(size=3)+[0,0,1.2]);b/=np.linalg.norm(b)+1e-9;up=np.cross(b,a);sz=size*q.uniform(.6,1.25);o=len(V)
        for x,y in shape:V.append(tuple(p+b*x*sz+a*y*sz+up*(abs(x)*.25-.18*y*y)*sz))
        F.append(tuple(o+i for i in range(len(shape))))
    objs=[]
    for nm,(vv,ff),m in((name+' wood',g.m['bark'],bark),(name+' leaves',(V,F),leaf)):
        me=bpy.data.meshes.new(nm);me.from_pydata(vv,[],ff);me.materials.append(m)
        if 'wood' in nm:me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
        objs.append(me)
    return objs
