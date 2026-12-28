"""Setting of the whole peninsula: ground, water, streets, planting, lamps, fences, boats, railway, light, cameras.
Usage: Blender -b --factory-startup -P 20_setting.py -- <project> <out.blend>"""
import bpy,sys,json,math,random,re,time,numpy as np
P,out=sys.argv[sys.argv.index('--')+1:][:2];sys.path.insert(0,P+'/blender')
from mathutils import Matrix,Vector
import mats,street,geo,setting_lib as L
from setting_lib import *
T0=time.time();say=lambda *a:print(f'[{time.time()-T0:5.1f}s]',*a,flush=True)
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;mats.setup(P);D=json.load(open(P+'/web/public/scene.json'));B0=34.;WL=D['water']-B0
C=bpy.data.collections.new('setting');S.collection.children.link(C);rg=np.random.default_rng(1990);rd=random.Random(1990)
# ================================================================ heights and distance fields
gd=D['ground'];N=gd['n'];E0,N1,SZ=gd['e0'],gd['n1'],gd['size'];BL=D['buildings'];z4=np.array(gd['z'],float).reshape(N,N);keep=np.zeros((N,N),bool)
for b in BL:
    x=[p[0] for p in b['ring']];y=[p[1] for p in b['ring']];i0,i1=int((min(x)-5-E0)/4),int((max(x)+5-E0)/4)+1;j0,j1=int((N1-max(y)-5)/4),int((N1-min(y)+5)/4)+1;keep[max(0,j0):j1+1,max(0,i0):i1+1]=True
z4=bank(z4,D['water']+.05,D['water'],keep)-B0;G4=Grid(E0,N1,4.,z4);h=.5;n5=int(SZ/h)+1;X5=E0+np.arange(n5)*h;Y5=N1-np.arange(n5)*h
def win(x0,x1,y0,y1,pad,h=h,n=n5):
    i0,i1=max(0,int((x0-pad-E0)/h)),min(n,int((x1+pad-E0)/h)+2);j0,j1=max(0,int((N1-y1-pad)/h)),min(n,int((N1-y0+pad)/h)+2);return slice(j0,j1),slice(i0,i1)
R12=20.;ST=[dict(k='Alt-Stralau',w=8.,surface='asphalt',pave=3.5,L=D['street'],gut=.65,kerb=.2)]
for k,l in D['sides'].items():
    q=D['sideInfo'][k];kr=k=='Krachtstrasse';ST.append(dict(k=k,w=6.28 if kr else q['w'],surface=q['surface'],pave=4.2 if kr else q['pave'],L=l,gut=.45 if kr else 0,kerb=.15 if kr else .18))
for q in ST:q['E']=strip(q['L'],G4.at)
MAIN=ST[0]['E'];BY={q['k']:q for q in ST};KR=BY['Krachtstrasse'];SDG=strip(D['railway']['siding'],G4.at)
done=[MAIN]                                                       # side streets start and end at the height of the street they meet
for q in sorted(ST[1:],key=lambda q:dline(MAIN,*q['L'][0])[0]>5):
    E=q['E']
    for end in(0,1):
        p=E['p'][-1 if end else 0];z=None
        for M in done:
            d=np.hypot(*(M['p']-p).T);i=d.argmin()
            if d[i]<5:z=M['z'][i];break
        if z is None:continue
        i=np.arange(len(E['z']));i=i[::-1] if end else i;E['z']+=(z-E['z'][-1 if end else 0])*np.where(i<4,1,np.maximum(0,1-(i-4)/10));q['join']=q.get('join',())+(end,)
    for w in ST[1:]:                                              # an earlier side street may end on this one
        for e in(0,1):
            if w is q or e in w.get('join',()) or not any(w['E'] is M for M in done):continue
            p=w['E']['p'][-1 if e else 0];d=np.hypot(*(E['p']-p).T);i=d.argmin()
            if d[i]<5:n=np.arange(len(w['E']['z']));n=n[::-1] if e else n;w['E']['z']+=(E['z'][i]-w['E']['z'][-1 if e else 0])*np.where(n<4,1,np.maximum(0,1-(n-4)/10));w['join']=w.get('join',())+(e,)
    done.append(E)
KZ=np.polyfit(uv(*KR['E']['p'].T)[0],KR['E']['z'],3);zu=lambda u:float(np.polyval(KZ,min(max(u,1156),1269)))+.056
k=uv(*KR['E']['p'].T)[0];f=SM(1140,1156,k);KR['E']['z']=KR['E']['z']*(1-f)+(np.polyval(KZ,np.clip(k,1156,1269)))*f
k=BY['Factory lane']['E'];k['z']+=.14*np.clip(1-k['d']/14,0,1)     # crosses the kerb of Krachtstrasse
INF=1e3;D5=[];Fs=np.full((n5,n5),INF,np.float32);who=np.full((n5,n5),-1,np.int8);best=np.full((n5,n5),INF,np.float32);side=np.zeros((n5,n5),np.int8);ZW=np.zeros((n5,n5),np.float32);WW=np.zeros((n5,n5),np.float32);dead=np.zeros((n5,n5),bool);asp=np.full((n5,n5),INF,np.float32);MD=np.full((n5,n5),INF,np.float32)
def smin(a,b,k):f=np.clip(1-np.abs(a-b)/k,0,1);return np.minimum(a,b)-f*f*k/4
for i,q in enumerate(ST):
    E=q['E'];d=np.full((n5,n5),INF,np.float32);zz=np.zeros((n5,n5),np.float32);sg=np.zeros((n5,n5),np.int8);pz=np.zeros((n5,n5),np.int8);p=E['p'];m=len(p)-1
    for a in range(m):
        w=win(min(p[a,0],p[a+1,0]),max(p[a,0],p[a+1,0]),min(p[a,1],p[a+1,1]),max(p[a,1],p[a+1,1]),R12);x,y=X5[w[1]][None,:],Y5[w[0]][:,None];v=p[a+1]-p[a];t=((x-p[a,0])*v[0]+(y-p[a,1])*v[1])/(v@v);tc=np.clip(t,0,1);dx,dy=x-p[a,0]-tc*v[0],y-p[a,1]-tc*v[1];e=np.hypot(dx,dy);k=e<d[w]
        d[w]=np.where(k,e,d[w]);zz[w]=np.where(k,E['z'][a]+tc*(E['z'][a+1]-E['z'][a]),zz[w]);sg[w]=np.where(k,np.sign(-dx*v[1]+dy*v[0]),sg[w]);pz[w]=np.where(k,np.where((a==0)&(t<0),1,np.where((a==m-1)&(t>1),2,0)),pz[w])
    f=d-q['w']/2;jn=q.get('join',());f=np.where(((pz==1)&(0 not in jn))|((pz==2)&((1 not in jn)|(q['k']=='Friedrich-Junge-Strasse'))),INF,f);q['f']=f
    if i==0:MD=d.copy()
    k=f<best;best=np.where(k,f,best);who=np.where(k,i,who);side=np.where(k,sg,side);w_=np.where(d<R12,(np.clip(1-d/R12,0,1)**2)/(np.maximum(d-q['w']/2,0)+.4)**3,0);ZW+=w_*zz;WW+=w_
    for e in(0,1):
        if e not in q.get('join',()):x,y=p[-1 if e else 0];w=win(x,x,y,y,q['w']/2+q['pave']+2);dead[w]|=(np.hypot(X5[w[1]][None,:]-x,Y5[w[0]][:,None]-y)<q['w']/2+q['pave']+1.5)&(pz[w]==e+1)
    soft=q['pave']==0 and i!=0;ff=f+(.45*(vnoise(X5[None,:]*.55,Y5[:,None]*.55,3)-.5)+.25*(vnoise(X5[None,:]*1.9,Y5[:,None]*1.9,4)-.5) if soft else 0)
    Fs=np.where((f<INF)&(Fs<INF),smin(Fs,f,5.),np.minimum(Fs,f)) if i else f
    if q['surface']=='asphalt':a_=ff+q['gut'];asp=np.where((a_<INF/2)&(asp<INF/2),smin(asp,a_,5.),np.minimum(asp,a_))
ZR=np.where(WW>0,ZW/np.maximum(WW,1e-12),0);pav=np.array([q['pave'] for q in ST]+[0.],np.float32)[who];say('distance fields',sum(len(q['E']['p']) for q in ST),'street points')
xx,yy=np.meshgrid(X5.astype(np.float32),Y5.astype(np.float32));uu,vv=uv(xx,yy);strip_=(uu>U0)&(uu<U1)&(np.abs(vv-VC)<9.4);ks=(uu>U0+.05)&(uu<U1-.05)&(np.abs(vv-VC)<3.25)
sdg=np.full((n5,n5),INF,np.float32)
for p,q in zip(SDG['p'],SDG['p'][1:]):
    w=win(min(p[0],q[0]),max(p[0],q[0]),min(p[1],q[1]),max(p[1],q[1]),6);v=q-p;x,y=xx[w]-p[0],yy[w]-p[1];t=np.clip((x*v[0]+y*v[1])/(v@v),0,1);sdg[w]=np.minimum(sdg[w],np.hypot(x-t*v[0],y-t*v[1]))
K5=contour(np.minimum(Fs,50),Grid(E0,N1,h,Fs),0.);DK=np.full((n5,n5),30.,np.float32)            # true distance from the kerb line, outside positive
for c in K5:
    for a,b in zip(c,c[1:]):
        w=win(min(a[0],b[0]),max(a[0],b[0]),min(a[1],b[1]),max(a[1],b[1]),9);v=b-a;l=v@v
        if l<1e-9:continue
        x,y=xx[w]-a[0],yy[w]-a[1];t=np.clip((x*v[0]+y*v[1])/l,0,1);DK[w]=np.minimum(DK[w],np.hypot(x-t*v[0],y-t*v[1]))
DK=np.where(Fs<0,-DK,DK);g=lambda a:Grid(E0,N1,h,a);gDK,gZ,gW,gP,gS,gDead,gStrip,gSd,gF,gAsp=map(g,(DK,ZR,who,pav,side,dead,strip_,sdg,Fs,asp));say('kerb line',len(K5),'lines')
# buildings: outline raster, distance, ground level
BI=np.full((n5,n5),-1,np.int16);BD=np.full((n5,n5),30.,np.float32);BG=np.zeros((n5,n5),np.float32);FR=np.zeros((n5,n5),bool);FRONT=('s845','s755','s894','t201')
for i,b in enumerate(BL):
    r=np.array([p[:2] for p in b['ring']],float);w=win(r[:,0].min(),r[:,0].max(),r[:,1].min(),r[:,1].max(),6);x,y=xx[w].astype(float),yy[w].astype(float);n=inring(x,y,r);d=dring(x,y,r);BI[w]=np.where(n,i,BI[w]);k=np.where(n,-d,d);m=k<BD[w];BD[w]=np.where(m,k,BD[w]);BG[w]=np.where(m,b['g']-B0,BG[w]);FR[w]=np.where(m,b['id'] in FRONT,FR[w])
gy_,gx_=np.gradient(DK);gy_=-gy_;l=np.hypot(gx_,gy_)+1e-6;gx_/=l;gy_/=l;fore=np.zeros((n5,n5),bool);k=FR&(BD>-.4)&(BD<6)&(DK-pav>-.2)&(DK-pav<6.5)&(who==0);J,I=np.nonzero(k);ok=np.zeros(len(J),bool)
for t in np.arange(0,7,.5):a=np.clip(I+np.round(gx_[J,I]*t/h).astype(int),0,n5-1);b=np.clip(J-np.round(gy_[J,I]*t/h).astype(int),0,n5-1);ok|=(BI[b,a]>=0)&FR[b,a]
fore[J[ok],I[ok]]=True;ro=np.maximum(DK-pav,0);t=ro/(ro+np.maximum(BD,0)+.01);FZ=(ZR+.196)*(1-t)+np.minimum(ZR+.45,BG+.03)*t;
for _ in range(6):o=FZ.copy();o[1:-1,1:-1]=(FZ[1:-1,1:-1]*2+FZ[:-2,1:-1]+FZ[2:,1:-1]+FZ[1:-1,:-2]+FZ[1:-1,2:])/6;FZ=np.where(fore&(BD>.6),o,FZ)
gFore,gFZ=g(fore),g(FZ)          # pavement surface, sloping to the house base
gBD,gBI=g(BD),g(BI);RO=lambda x,y:np.asarray(gDK.at(x,y))-gP.near(x,y)            # distance behind the pavement
# ---------------------------------------------------------------- ground at 1 m
s1=(slice(None,None,2),slice(None,None,2));x1,y1=xx[s1].astype(float),yy[s1].astype(float);n1=x1.shape[0];z=G4.at(x1.ravel(),y1.ravel()).reshape(n1,n1)
for _ in range(3):o=np.pad(z,1,'edge');z=(o[1:-1,1:-1]*4+(o[1:-1,:-2]+o[1:-1,2:]+o[:-2,1:-1]+o[2:,1:-1])*2+o[:-2,:-2]+o[:-2,2:]+o[2:,:-2]+o[2:,2:])/16
z+=.07*(vnoise(x1*.21,y1*.21,1)-.5)+.05*(vnoise(x1*.63,y1*.63,2)-.5)
rl=strip(D['railway']['line'],G4.at);rl['z']=40.55-B0+np.maximum(0,rl['p'][:,1]-1456)/240*1.5
bd,bg=BD[s1],BG[s1];f=1-SM(.8,5,bd);z=z*(1-f)+(bg-.03)*f;z=np.where(bd<-1.6,bg-.35,z)
dk,pv,zr,wh=DK[s1],pav[s1],ZR[s1],who[s1];r=dk-pv;hi=np.where(pv>0,.165,.0);T=zr+hi;near=(wh>=0)&(r<7);f=np.where(near,1-SM(.2,5,r),0)*(1-SM(16,20,dk));f*=1-(1-SM(.6,3.5,bd))*SM(.2,1.2,r);z=z*(1-f)+T*f
low=np.where(pv>0,r<-1.05,r<-.95)&(wh>=0)&~dead[s1];z=np.where(low,np.minimum(z,zr-.32),z)
u1,v1=uv(x1,y1);k=(u1>U0-.2)&(u1<U1)&(np.abs(v1-VC)<9.6);z=np.where(k,np.array([zu(q)-.3 for q in np.arange(1156,1282)])[np.clip((u1-1156).astype(int),0,125)],z)
k=fore[s1]&(bd>-1.2);z=np.where(k,FZ[s1]-.05,z);G1=Grid(E0,N1,1.,z);gz=G1.at
# works siding height
for i,p in enumerate(SDG['p']):SDG['z'][i]=float(gZ.at(*p))+.03 if gF.at(*p)<.3 and gW.near(*p)>=0 else float(gz(*p))+.03
for _ in range(4):SDG['z'][1:-1]=np.maximum(SDG['z'][1:-1],(SDG['z'][:-2]+SDG['z'][2:])/2)
sd1=sdg[s1];k=sd1<2.3
if k.any():
    t=np.array([SDG['z'][np.hypot(*(SDG['p']-[a,b]).T).argmin()] for a,b in zip(x1[k],y1[k])]);z[k]=np.minimum(z[k],t-np.where(sd1[k]<1.9,.15,.0))
z[(dline(rl,x1.ravel(),y1.ravel()).reshape(n1,n1)<13.4)&(y1>1462)]-=.25
land=z4>WL;lab=np.zeros((N,N),bool);lab[N-3,3]=True               # flood fill from the south-west corner = Treptow side
while True:
    e=lab.copy();e[1:]|=lab[:-1];e[:-1]|=lab[1:];e[:,1:]|=lab[:,:-1];e[:,:-1]|=lab[:,1:];e&=land|lab
    if e.sum()==lab.sum():break
    lab=e
gPark=Grid(E0,N1,4.,lab.astype(float));say('park cells',int(lab.sum()))
wet=z<WL-.75;w4=wet[:-1,:-1]&wet[1:,:-1]&wet[:-1,1:]&wet[1:,1:]
id1=np.arange(n1*n1).reshape(n1,n1);J,I=np.nonzero(~w4);F=np.stack([id1[J+1,I],id1[J+1,I+1],id1[J,I+1],id1[J,I]],1);us=np.unique(F);re_=np.zeros(n1*n1,int);re_[us]=np.arange(len(us))
# ================================================================ materials
SU=street.surf();MT=mats
def ground_mat():
    m=mats.N('setting ground');mp=m.n('ShaderNodeMapping');m.l(m.co(),mp.inputs[0]);mp.inputs['Scale'].default_value=(1/SZ,1/SZ,1);mp.inputs['Location'].default_value=(-E0/SZ,1-N1/SZ,0)
    def im(f,cs):x=m.n('ShaderNodeTexImage');x.image=bpy.data.images.load(P+'/web/public/'+f,check_existing=True);x.image.colorspace_settings.name=cs;x.extension='EXTEND';m.l(mp.outputs[0],x.inputs[0]);s=m.n('ShaderNodeSeparateColor');m.l(x.outputs[0],s.inputs[0]);return s.outputs
    mk=list(im('mask.jpg','Non-Color'));pk=m.n('ShaderNodeAttribute',attribute_name='park').outputs['Fac'];mk[0]=m.math('MAXIMUM',mk[0],pk);mk[2]=m.math('MULTIPLY',mk[2],m.math('SUBTRACT',1,m.math('MULTIPLY',pk,.45)));n1,n3,n4,n5_,n6=m.noise(.35),m.noise(1.9),m.noise(.06),m.noise(.13,4),m.noise(.9);mul=lambda a,c:m.mix(1,a,c,'MULTIPLY');two=lambda i,s:m.mix(m.ramp(n6,.35,.65),m.img(i,size=s),m.img(i,size=s*1.37,rot=(0,0,.64)))
    gr=m.ramp(m.math('ADD',m.math('MULTIPLY',mk[0],.85),m.math('ADD',m.math('MULTIPLY',m.math('SUBTRACT',n1,.5),.9),m.math('MULTIPLY',m.math('SUBTRACT',n3,.5),.5))),.34,.66)
    gc=mul(two('leafy_grass',1),m.mix(m.ramp(n1,.35,.7),(.18,.37,.20),(.34,.52,.27)));gc=m.mix(m.ramp(m.noise(.8,8,.7),.56,.72,0,.75),gc,mul(two('brown_mud_03',1.6),(.95,.88,.72)))               # worn turf shows earth
    mud=mul(two('brown_mud_03',1.6),(.92,.88,.80));dg=mul(two('gravel_ground_01',.87),(.50,.49,.455));sand=mul(two('gravel_ground_01',1.6),(.60,.56,.475));rb=mul(two('rubble',1.2),(.48,.46,.43));conc=mul(m.img('gravel_concrete_03',size=1.3),(1.4,1.37,1.30))
    dc=m.mix(m.ramp(n5_,.42,.58),mud,dg);dc=m.mix(m.ramp(m.math('ADD',mk[2],m.math('MULTIPLY',m.math('SUBTRACT',n1,.5),.5)),.45,.72),dc,sand);dc=m.mix(m.ramp(m.noise(.17,4,.6),.56,.66,0,.6),dc,conc);dc=m.mix(m.ramp(m.math('ADD',m.math('MULTIPLY',m.noise(.21,4),.75),m.math('MULTIPLY',n6,.25)),.60,.70,0,.8),dc,rb)
    bk=m.n('ShaderNodeTexBrick',offset=0.);m.l(m.map(1,(0,0,.70)),bk.inputs['Vector']);[setattr(bk.inputs[k],'default_value',v) for k,v in(('Color1',(.20,.195,.18,1)),('Color2',(.145,.142,.132,1)),('Mortar',(.035,.045,.018,1)),('Scale',1.),('Mortar Size',.022),('Mortar Smooth',.3),('Brick Width',3.),('Row Height',2.))]
    slabs=m.ramp(m.math('ADD',m.noise(.028,2,.4),m.math('MULTIPLY',m.math('SUBTRACT',n3,.5),.02)),.55,.556);nz=m.n('ShaderNodeSeparateXYZ');m.l(m.n('ShaderNodeNewGeometry').outputs['True Normal'],nz.inputs[0]);slabs=m.math('MULTIPLY',slabs,m.ramp(nz.outputs[2],.9965,.9985));sc=m.mix(1,mul(bk.outputs[0],m.mix(m.ramp(m.noise(.5,8,.7),.35,.7),(1.15,1.15,1.13),(.62,.58,.52))),m.mix(1,m.img('concrete_wall_007',size=1.2),(2.1,2.1,2.05),'MULTIPLY'),'MULTIPLY');sc=m.mix(m.ramp(m.noise(.8,6,.7),.55,.72,0,.8),sc,dg);dc=m.mix(slabs,dc,sc)                         # yards of large cast slabs, weeds in the joints
    dc=mul(dc,m.mix(m.ramp(m.noise(.022,4),.35,.65),(.72,.70,.68),(1.05,1.05,1.05)))
    wet=m.math('MULTIPLY',m.ramp(m.noise(.085,5),.58,.68),m.math('SUBTRACT',1,gr));dc=m.mix(m.math('MULTIPLY',wet,.6),dc,mul(dc,(.45,.42,.4)));c=m.mix(gr,dc,gc);c=mul(c,m.mix(m.ramp(mk[2],.1,.85),(.42,.43,.44),(.98,.97,.95)))
    shore=m.ramp(m.math('ADD',m.z(),m.math('MULTIPLY',n3,.25)),WL+.12,WL+.5,.85,0);c=m.mix(shore,c,mul(mud,(.45,.42,.35)));rough=m.ramp(wet,0,1,.96,.6);h=m.math('ADD',m.bw(c),m.math('MULTIPLY',n3,.25));return m.pbr(c,rough,m.bump(h,.05))
def water_mat():
    m=mats.N('river water');h=None
    for sc,am,rt in((.32,.55,0),(.9,.28,.64),(2.3,.13,2.2),(6.,.05,1.1)):x=m.noise(1,2,.5,vec=m.map((sc,sc*1.35,sc),(0,0,rt)));x=m.math('MULTIPLY',x,am);h=x if h is None else m.math('ADD',h,x)
    calm=m.ramp(m.noise(.02,3),.35,.65,.35,1);return m.pbr(m.mix(m.noise(.01),(.012,.020,.012),(.020,.027,.016)),.05,m.bump(m.math('MULTIPLY',h,calm),.16),IOR=1.33)
def stonebed():return mats.simple('setts bed','gravel_ground_01',(.30,.27,.22),.4,1,.01)
def rust(n,c=(.10,.05,.03)):m=mats.N(n);return m.pbr(m.mix(m.noise(9,6,.7),c,tuple(v*2.1 for v in c)),.62,m.bump(m.noise(40),.001),metal=.35)
def shiny():m=mats.N('rail head');return m.pbr(m.mix(m.ramp(m.noise(3),.4,.6),(.30,.27,.24),(.16,.10,.07)),.33,None,.85)
M=dict(ground=ground_mat(),water=water_mat(),bed=stonebed(),**{k:SU[k] for k in SU},conc=mats.simple('cast concrete','concrete_wall_007',(.95,.92,.86),.9,.9,.006,dirt=.7,moss=.25),plas=mats.plaster('yard wall render',(.74,.68,.58),.75,True),brick=mats.simple('yard wall brick','red_bricks_04',(.80,.62,.55),1,.9,.012,dirt=.6,moss=.2),cope=mats.simple('coping','concrete_wall_007',(.62,.58,.52),.7,.95,.006,dirt=.6,moss=.5),wood=mats.simple('fence boards','weathered_plank_siding',(1.35,1.27,1.15),.9,.9,.006,rand=.5),gwood=mats.simple('fence boards green','green_rough_planks',(.80,.85,.68),.9,.85,.006,rand=.4),pole=mats.simple('tarred pole','weathered_plank_siding',(.30,.24,.19),1,.9,.01),post=mats.paint('steel green',(.075,.105,.07),(.16,.07,.03),.6),steel=mats.paint('lamp paint',(.19,.2,.18),(.2,.09,.04),.4),lampglass=mats.flat('lamp glass',(.5,.5,.45),.25),white=mats.flat('insulator',(.7,.69,.64),.25),wire=mats.flat('wire',(.02,.02,.018),.6),
 ballast=mats.simple('ballast','tarred_gravel',(.95,.80,.68),.8,.95,.03),rust=rust('rail web'),head=shiny(),sleeper=mats.simple('sleepers','weathered_plank_siding',(.36,.29,.23),1,.95,.01,rand=.4),bridge=mats.paint('bridge paint',(.075,.078,.072),(.15,.065,.03),.8,.6),felt=mats.simple('hut roof felt','bitumen',(.75,.72,.68),.3,.9,.01,moss=.3),dark=mats.flat('dark opening',(.012,.012,.012),.4),sandstone=mats.simple('memorial sandstone','concrete_wall_007',(.62,.36,.27),1.3,.85,.006),
 hull=mats.paint('barge hull',(.022,.022,.024),(.16,.065,.03),.95,.55),deck=mats.paint('barge deck',(.075,.034,.026),(.13,.06,.035),.8,.7),hatch=mats.paint('barge hatch',(.15,.15,.13),(.17,.08,.04),.7,.6),cabin=mats.paint('barge cabin',(.62,.60,.53),(.2,.1,.05),.35,.45),bwhite=mats.paint('boat white',(.66,.65,.60),(.25,.22,.18),.2,.3),bwood=mats.simple('boat wood','weathered_plank_siding',(.75,.5,.32),.6,.45,.003))
say('materials')
# ================================================================ ground and water objects
me=fastmesh('ground',np.stack([x1.ravel()[us],y1.ravel()[us],z.ravel()[us]],1),re_[F],M['ground']);me.attributes.new('park','FLOAT','POINT').data.foreach_set('value',gPark.at(x1.ravel()[us],y1.ravel()[us]).astype(np.float32));link(C,'ground',me)
link(C,'water',fastmesh('water',[(-9000,-9000,WL),(10000,-9000,WL),(10000,11000,WL),(-9000,11000,WL)],np.array([[0,1,2,3]]),M['water'],False));say('ground',len(F),'faces')
# ================================================================ streets
h2=.25
def up(a):b=np.empty((a.shape[0]*2-1,a.shape[1]*2-1),np.float32);b[::2,::2]=a;b[1::2,::2]=(a[1:]+a[:-1])/2;b[:,1::2]=(b[:,:-1:2]+b[:,2::2])/2;return b
A=np.where(asp>INF/4,3.,asp).astype(np.float32);A=np.where((pav>0)&(who>0)&(who!=1),A-.12,A);A=np.where(((who==0)|(who==1))&(DK>-3)&(DK<3)&(A<1.2),DK+np.where(who==1,.45,.65),A);A=np.maximum(A,1.33-sdg);A=np.maximum(A,np.where(ks,1.,-9));A=np.where(dead&(Fs>0),3,A);A2=up(np.clip(A,-3,3));xy,F=isomesh(A2,Grid(E0,N1,h2,A2));x,y=xy.T;hw=np.array([q['w']/2-q['gut'] for q in ST]+[3.])[gW.near(x,y)];e=np.clip(-Grid(E0,N1,h2,np.maximum(A2,-6)).at(x,y)/hw,0,1);e=np.clip(-np.maximum(gAsp.at(x,y),-9)/hw,0,1)
sag=(vnoise(x*.36,y*.36,5)-.5)*.034+(vnoise(x*1.3,y*1.3,6)-.5)*.012;za=gZ.at(x,y)+.056+.045*(1-(1-e)**2)+sag*np.clip(e*4,.15,1)
e=np.concatenate([np.stack([f,np.roll(f,-1,1)],2).reshape(-1,2) for f in F]);k=np.sort(e,1);_,i,c=np.unique(k[:,0].astype(np.int64)*len(x)+k[:,1],return_index=True,return_counts=True);e=e[i[c==1]];V=np.stack([x,y,za],1);n=len(e);o=len(x)          # broken edge goes down into the ground
link(C,'asphalt',fastmesh('asphalt',np.concatenate([V,V[e[:,1]],V[e[:,0]],V[e[:,0]]-[0,0,.35],V[e[:,1]]-[0,0,.35]]),F+[o+np.arange(n)[:,None]+n*np.arange(4)[None]],M['asphalt']));say('asphalt',sum(map(len,F)),'faces')
def bed(name,A,dz,mat):xy,F=isomesh(A,Grid(E0,N1,h,A));link(C,name,fastmesh(name,np.column_stack([xy,gZ.at(*xy.T)+dz]),F,mat))
stp=(uu>U0+.3)&(uu<U1-.3)&(np.abs(vv-VC)<9.);A=np.where((who>=0)&(pav>0)&~stp&~dead&(BD>-.3),np.maximum(.1-DK,DK-pav-.05),1.);bed('pavement bed',A,.135,SU['sand']);A=np.where((who>=0)&~ks&~dead&(pav>0),Fs-.1,1.);bed('road bed',A,-.035,M['bed'])
ROW={}                                                            # kind -> rows of x y z yaw pitch roll sx
def put(kind,x,y,z,yaw,pitch=0,roll=0,s=1.):n=len(x);f=lambda v:np.broadcast_to(np.asarray(v,float),(n,));ROW.setdefault(kind,[]).append(np.stack([*map(f,(x,y,z,yaw,pitch,roll,s))],1))
TR=[]                                                             # trees that may stand in a pavement
opening=[]
for c,o,r in(((407,999),7.7,4.6),((95,1160),8.2,3.4)):i=np.hypot(*(MAIN['p']-c).T).argmin();nn=MAIN['n'][i]*(1 if MAIN['n'][i][1]>0 else -1);opening.append((*(MAIN['p'][i]+nn*o),r))
tr=np.array(D['trees'],float);k=(dline(MAIN,tr[:,0],tr[:,1])>tr[:,2]*.3+4.2)&(gBD.at(tr[:,0],tr[:,1])>.6)&(np.hypot(tr[:,0]-122,tr[:,1]-1399)>7)&(gz(tr[:,0],tr[:,1])>WL+.05)
for q in ST[1:]:k&=dline(q['E'],tr[:,0],tr[:,1])>max(3.6,q['w']/2+.75)
for x,y,r in opening:k&=np.hypot(tr[:,0]-x,tr[:,1]-y)>r+1
u,v=uv(tr[:,0],tr[:,1]);k&=~((v>-606)&(v<-576)&(u>1150)&(u<1290))&(dline(SDG,tr[:,0],tr[:,1])>2.6);k&=(np.abs(gDK.at(tr[:,0],tr[:,1]))>.75)|(gW.near(tr[:,0],tr[:,1])<0);k&=~((dline(rl,tr[:,0],tr[:,1])<13.5));tr=tr[k];say('trees kept',len(tr),'of',len(k))
pit=tr[(RO(tr[:,0],tr[:,1])<.4)&(gDK.at(tr[:,0],tr[:,1])>0)&(gW.near(tr[:,0],tr[:,1])>=0)]
def free(x,y,r=.05,road=False):
    """pavement piece allowed here?"""
    k=(gBD.at(x,y)>r)&~gDead.near(x,y)&(gSd.at(x,y)>1.6)&~((gW.near(x,y)<0))
    if not road:k&=~gStrip.near(x,y)
    if len(pit) and not road:k&=np.array([np.hypot(pit[:,0]-a,pit[:,1]-b).min() for a,b in zip(x,y)])>.95 if len(x) else True
    return k
def rows(off,step,fn,var=0,mask=None):
    """fn(x,y,yaw,length) for pieces along the line at distance off from the kerb line"""
    for c in contour(np.clip(DK,-20,20),gDK,off,(np.abs(DK-off)<2)):
        w=walk(c,step,rg,var)
        if len(w):fn(*w.T)
def lay(kind,dz,x,y,yaw,l,k,unit=1.,cross=0):
    x,y,yaw,l=x[k],y[k],yaw[k],l[k]
    if len(x):c,s=np.cos(yaw)*.5,np.sin(yaw)*.5;a,b=gZ.at(x-c,y-s),gZ.at(x+c,y+s);put(kind,x,y,(a+b)/2+dz,yaw,-np.arctan(b-a),cross,l/unit)
def kerb(x,y,yaw,l):
    w=gW.near(x,y);k=free(x,y,0)&(gP.near(x,y)>0);u,v=uv(x,y)
    for i,q in enumerate(ST):lay(f"kerb{int(q['kerb']*100)}",.18+rg.uniform(-.006,.006,int((k&(w==i)).sum())),x,y,yaw+rg.normal(0,.003,len(x)),l,k&(w==i))
rows(.09,1.,kerb,.22)
for g_,i in((.65,0),(.45,1)):
    def f(x,y,yaw,l,i=i,g_=g_):u,v=uv(x,y);lay(f'gut{int(g_*100)}',.047,x,y,yaw,l,(gW.near(x,y)==i)&~gDead.near(x,y)&~((u>U0)&(u<U1)&(np.abs(v-VC)<4)))
    rows(-g_/2,1.,f)
# pavements: bands from the kerb outwards as in main.js; (street, side) -> list of (inner, width, kind)
def bands(q,sd):
    if q['k']=='Alt-Stralau':return[(.2,.75,'mos'),(.95,.75,'slab'),(1.70,.75,'slab'),(2.45,.93,'mos')]
    if q['k']=='Krachtstrasse':return[(.15,1.,'mos'),(1.15,.62,'slab'),(1.77,.62,'slab'),(2.39,.62,'slab'),(3.01,1.,'mos')]
    w=q['pave']-.18;n=round(w/(.95 if sd>0 else .62));return[(.18+w*i/n,w/n,'mos' if sd>0 else 'slab') for i in range(n)]
W_={'mos':set(),'slab':set()};todo={}
for i,q in enumerate(ST):
    if q['pave']:
        for sd in(1,-1):
            for a,w,k in bands(q,sd):w=round(w,2);W_[k].add(w);todo.setdefault((round(a+w/2,3),w,k),[]).append((i,sd))
for (o,w,kd),who_ in todo.items():
    def f(x,y,yaw,l):
        W=gW.near(x,y);sg=gS.near(x,y);k=np.zeros(len(x),bool)
        for i,sd in who_:k|=(W==i)&((sg>=0)==(sd>0))
        k&=free(x,y,.12)
        if kd=='slab':n=int(k.sum());lay(f'slab{w}',.196+rg.normal(0,.0045,n),x,y,yaw,l,k,1.,rg.normal(0,.005,n))
        else:lay(f'mos{w}',.186,x,y,yaw,l,k)
    rows(o,.98 if kd=='slab' else 1.,f,.06 if kd=='slab' else 0)
for i in range(7):                                                # small stones up to the walls
    def f(x,y,yaw,l):
        c,s=np.cos(yaw)*.6,np.sin(yaw)*.6;k=gFore.near(x,y)&gFore.near(x-c,y-s)&gFore.near(x+c,y+s)&(gBD.at(x,y)>.12);x,y,yaw,l=x[k],y[k],yaw[k],l[k];c,s=np.cos(yaw)*.5,np.sin(yaw)*.5
        if len(x):a,b=gFZ.at(x-c,y-s),gFZ.at(x+c,y+s);p,q=gFZ.at(x-s*.8,y+c*.8),gFZ.at(x+s*.8,y-c*.8);put('mos1.0',x,y,(a+b)/2,yaw,-np.arctan(np.clip(b-a,-.3,.3)),np.arctan(np.clip((p-q)/1.6,-.3,.3)),l)
    rows(3.38+.5+i,1.,f)
# whole carriageways of setts, courses across the road; and the strip of setts round the works rails
for q in ST[1:]:
    if q['surface']!='sett':continue
    E=q['E'];n=math.ceil((q['w']+3)/1.)
    for a in range(n):
        o=-n/2+a+.5;w=walk(E['p']+E['n']*o,1.)
        if len(w):x,y,yaw,l=w.T;k=(gF.at(x,y)<.35)&(gAsp.at(x,y)>-.1)&(gW.near(x,y)>=0)&~ks[tuple(np.clip(np.round((N1-y)/h).astype(int),0,n5-1)[None]),tuple(np.clip(np.round((x-E0)/h).astype(int),0,n5-1)[None])][0]&(gBD.at(x,y)>.1);e=o/(q['w']/2);lay('road',.045+.045*(1-min(1,e*e)),x,y,yaw,l,k,1.,-.09*o/(q['w']/2)**2 if abs(e)<1 else 0)
for o,kd in((0,'rail136'),(-1.09,'rail50'),(1.09,'rail50')):
    x,y,yaw,l=walk(SDG['p']+SDG['n']*o,1.).T;i=np.array([np.hypot(*(SDG['p']-[a,b]).T).argmin() for a,b in zip(x,y)]);put(kd,x,y,SDG['z'][i]+.012,yaw,0,0,l)
put('pit',pit[:,0],pit[:,1],gZ.at(pit[:,0],pit[:,1])+.165,rg.uniform(0,6.3,len(pit)))
KC=bpy.data.collections.new('Krachtstrasse street');C.children.link(KC);sst=street.Street(zu,SU,KC);sst.trees=[(1170,-1),(1199,-1),(1186,1),(1214,1)];sst.build(P)
for o in list(KC.objects):                                        # leave the mouth of Bahrfeldtstrasse open
    u,v=uv(*o.location[:2])
    if o.name.startswith('kerb') and v>VC and u<U0+1.4:bpy.data.objects.remove(o)
say('Krachtstrasse',len(KC.objects),'objects')
LIB={}
def patchset(kind,l,sx,sy,mat,n,gap,h_,irr,seed):
    r=[]
    for i in range(n):me=sst.setts(f'{kind} {i}',1.,l,sx,sy,mat,seed+i,gap,h_,irr);me.transform(Matrix.Translation((-.5,-l/2,0)));r.append(me)
    LIB[kind]=libcoll(kind,r)
for w in sorted(W_['mos']):patchset(f'mos{w}',w,.062,.058,SU['mosaic'],6,.008,.04,.32,int(w*1000))
patchset('gut65',.65,.17,.12,SU['sett'],5,.012,.08,.2,1);patchset('gut45',.45,.17,.12,SU['sett'],5,.012,.08,.2,1);patchset('rail136',1.33,.17,.12,SU['sett'],4,.012,.08,.2,40);patchset('rail50',.62,.17,.12,SU['sett'],4,.012,.08,.2,50)
r=[]
for i in range(7):me=sst.setts(f'road setts {i}',1.,1.,.17,.125,SU['sett'],70+i,.012,.08,.2);me.transform(Matrix.Rotation(math.pi/2,4,'Z')@Matrix.Translation((-.5,-.5,0)));r.append(me)
LIB['road']=libcoll('road',r)
def slab(name,w,th,mat,l=1.,bv=.007,sd=0):g=G();g.box('s',-l/2+.004,l/2-.004,-w/2+.004,w/2-.004,-th,0);me=bpy.data.meshes.new(name);me.from_pydata(*[g.m['s'][0],[],g.m['s'][1]]);me.materials.append(mat);return bevelled(me,bv)
for w in sorted(W_['slab']):LIB[f'slab{w}']=libcoll(f'slab{w}',[slab(f'slab {w}',w,.07,SU['slab'])])
for w in(20,18,15):LIB[f'kerb{w}']=libcoll(f'kerb{w}',[slab(f'kerb {w}',w/100,.27,SU['granite'],1.,.018)])
i=np.linspace(-1,1,25);px,py=np.meshgrid(i,i);LIB['pit']=libcoll('pit',[fastmesh('tree pit',np.stack([px.ravel()*.8+.05*(vnoise(px.ravel()*3,py.ravel()*3,s)-.5),py.ravel()*.8,.06*vnoise(px.ravel()*4,py.ravel()*4,s)-.015],1),np.array([[a*25+b,a*25+b+1,a*25+b+26,a*25+b+25] for a in range(24) for b in range(24)]),SU['earth']) for s in range(3)])
for kd,v in ROW.items():
    a=np.concatenate(v);n=len(a);k=rg.integers(0,len(LIB[kd].objects),n);flip=(rg.random(n)<.5)&(kd[:3] in('mos','gut','rai'));a[:,3]+=np.pi*flip;a[:,4]*=np.where(flip,-1,1);a[:,5]*=np.where(flip,-1,1);s=np.ones((n,3));s[:,0]=a[:,6]*1.004;scatter(C,'paving '+kd,LIB[kd],a[:,:3],a[:,[5,4,3]],s,k)
say('paving')
# ================================================================ railway: embankment top, tracks, bridge, walls, signal tower
bx=Boxes()
def rib(E,o1,z1,o2,z2,mat):
    a=np.column_stack([E['p']+E['n']*o1,E['z']+z1]);b=np.column_stack([E['p']+E['n']*o2,E['z']+z2]);n=len(a);i=np.arange(n-1);bx.g.add(mat,np.concatenate([a,b]).tolist(),np.stack([i,i+1,i+1+n,i+n],1).tolist())
rib(rl,12.5,.02,-12.5,.02,'ballast')
for s in(-1,1):rib(rl,s*12.5,.02,s*14.5,-1.4,'ballast')
SL=[];tk=(-9,-4.5,1,5.5,10)
def rail(E,o,z,emb=False):
    for g_ in(-.75,.75):
        for a,b,c,d,mt in((-.035,z,.035,z,'head'),(-.035,z,-.035,z-.04,'rust'),(.035,z-.04,.035,z,'rust'))+(() if emb else((-.035,z-.04,-.01,z-.05,'rust'),(-.01,z-.05,-.01,z-.13,'rust'),(.01,z-.13,.01,z-.05,'rust'),(.01,z-.05,.035,z-.04,'rust'),(-.07,z-.12,.07,z-.12,'rust'))):rib(E,o+g_+a,b,o+g_+c,d,mt)
for o in tk:rail(rl,o,.29);w=walk(rl['p']+rl['n']*o,.7);SL.append(np.column_stack([w[:,:2],np.interp(w[:,1],np.sort(rl['p'][:,1]),rl['z'][np.argsort(rl['p'][:,1])])+.13,w[:,2]]))
SL=np.concatenate(SL);n=len(SL);LIB['sleeper']=libcoll('sleeper',[slab('sleeper',2.5,.16,M['sleeper'],.25,.012)]);scatter(C,'sleepers',LIB['sleeper'],SL[:,:3],np.column_stack([np.zeros((n,2)),SL[:,3]+rg.normal(0,.012,n)]),np.ones(n),np.zeros(n))
rail(SDG,0,.03,True)
gg=G4.at(*rl['p'].T);gap=[i for i in range(len(gg)) if gg[i]<rl['z'][i]-2.6 and rl['p'][i,1]<1462];ang=lambda E,i:math.atan2(-E['n'][i][0],E['n'][i][1])
for i in gap:
    p,nn,zc=rl['p'][i],rl['n'][i],rl['z'][i];a=ang(rl,i);bx.box(*p,zc-.42,2.9,26,.8,a,'bridge')
    for s in(-1,1):bx.box(*(p+nn*13*s),zc+.05,2.9,.1,2.1,a,'bridge');bx.box(*(p+nn*13*s),zc+1.12,2.9,.4,.05,a,'bridge');bx.box(*(p+nn*13*s),zc-.98,2.9,.4,.05,a,'bridge');bx.box(*(p+nn*13.1*s),zc+.05,.12,.16,2.05,a,'bridge')
if gap:
    for i in(gap[0],gap[-1]):bx.box(*rl['p'][i],rl['z'][i]-4.2,1.6,28,7,ang(rl,i),'brick')
    i=np.array([dline(rl,*p)[0] for p in MAIN['p']]).argmin();p,nn,zc=MAIN['p'][i],MAIN['n'][i],MAIN['z'][i];t=np.array([nn[1],-nn[0]])
    for s in(-1,1):
        for a in np.arange(-14,14.1,4.6):
            q=p+nn*4.75*s+t*a
            if min(np.hypot(*(rl['p'][g_]-q)) for g_ in gap)<13:H=rl['z'][gap[0]]-.8-zc;bx.cyl(*q,zc+H/2,.3,H,'bridge',14);bx.box(*q,zc+H-.2,.7,.7,.4,0,'bridge');bx.box(*q,zc+.3,.5,.5,.3,0,'bridge')
RE=strip(D['railway']['edge'],G4.at)
for i in range(1,len(RE['p'])):
    p,q=RE['p'][i],RE['p'][i-1];nn=RE['n'][i];X=(p+q)/2+np.abs(nn)*[3,-3]-nn*1.5;b=float(gz(X[0]+3,X[1]-3))-.5;t=41.3-B0;a=math.atan2(*(p-q)[::-1]);l=math.dist(p,q)+.05;bx.box(*X,(b+t)/2,l,.6,t-b,a,'conc');bx.box(*X,t+.05,l,.75,.12,a,'cope');bx.box(*X,t+.55,.06,.06,1,a,'post');bx.box(*X,t+1.05,l,.05,.05,a,'post');bx.box(*X,t+.6,l,.04,.04,a,'post')
KY=BY['Kynaststrasse']['E']
for i in range(1,len(KY['p'])):
    if KY['p'][i,1]<1466:continue
    x,y=KY['p'][i]+KY['n'][i]*6.6;a=ang(KY,i);zz=float(gz(x,y));bx.box(x,y,zz+.6,2.6,.36,2.0,a,'brick');bx.box(x,y,zz+1.64,2.62,.46,.09,a,'cope')
x,y=-173.,1419.;zz=float(G4.at(x,y));a=1.04;bx.box(x,y,zz+3.4,5,5,9.2,a,'brick');bx.box(x,y,zz+7,5.12,5.12,1.5,a,'dark');bx.box(x,y,zz+8.1,6.4,6.4,.2,a,'cope');g_=[(4.5,8.2),(2.9,9.2),(.12,12.8)];R_=lambda r,k:(x+r*math.cos(a+math.pi/4+k*math.pi/2),y+r*math.sin(a+math.pi/4+k*math.pi/2))
for (r0,h0),(r1,h1) in zip(g_,g_[1:]):
    for k in range(4):bx.g.poly('felt',[(*R_(r0,k),zz+h0),(*R_(r0,k+1),zz+h0),(*R_(r1,k+1),zz+h1),(*R_(r1,k),zz+h1)])
for i in range(1,len(rl['p'])):                                   # side walls where the ground lies below the edge of the embankment
    if i in gap and i-1 in gap:continue
    for s in(-1,1):
        a,b=[rl['p'][j]+rl['n'][j]*14.45*s for j in(i-1,i)];za,zb=rl['z'][i-1]-1.38,rl['z'][i]-1.38
        if min(float(G4.at(*a)),float(G4.at(*b)))<max(za,zb):V=[(*a,za-6.5),(*b,zb-6.5),(*b,zb),(*a,za)];bx.g.poly('brick',V if s<0 else V[::-1])
bx.done('railway',C,M);say('railway')
# ================================================================ frontage: walls, fences, gates, poles, lamps (main.js)
bx=Boxes();FL=[];ringd=lambda ids,x,y:min(float(dring(np.array([x]),np.array([y]),[p[:2] for p in b['ring']])[0]) for b in BL if b['id'] in ids);SE=[q['E'] for q in ST[1:]];dside=lambda x,y:min(dline(e,x,y)[0] for e in SE);E=MAIN;gate=0
for i in range(2,len(E['p'])-2):
    nn,zc,d=E['n'][i],E['z'][i],E['d'][i];a=ang(E,i);tx,ty=nn[1],-nn[0]
    for s in(-1,1):
        x,y=E['p'][i]+nn*7.62*s;j=i+1;
        q=E['p'][i+1]+E['n'][i+1]*7.62*s;q0=E['p'][i-1]+E['n'][i-1]*7.62*s;w=math.dist(q,q0)/2+.03
        if dside(x,y)<7.4 or gBD.at(x,y)<2.0 or any(math.hypot(o[0]-x,o[1]-y)<o[2] for o in opening) or ringd(('s845','s755','s894','t201'),x,y)<9 or ringd(('t200',),x,y)<8 or np.hypot(tr[:,0]-x,tr[:,1]-y).min()<.35:continue
        FL.append((x,y,a,s*nn[0],s*nn[1]));zz=zc+.17
        if ringd(('t29',),x,y)<24 or ringd(('t32','t200'),x,y)<16:
            bx.box(x,y,zz+.2,w,.24,.6,a,'conc');bx.box(x-tx*w/2,y-ty*w/2,zz+1.2,.06,.06,1.7,a,'post');bx.box(x,y,zz+1.98,w,.035,.035,a,'post');bx.box(x,y,zz+.56,w,.02,.02,a,'post');c,s_=math.cos(a),math.sin(a);H=1.4;st_=.075;n=int((w+H)/st_)
            for dr in(-1,1):                                      # woven wire
                for k in range(n):
                    t0=-w/2-H+k*st_;l0=max(t0,-w/2);l1=min(t0+H,w/2)
                    if l1-l0<.02:continue
                    h0,h1=l0-t0,l1-t0;A_,B_=((l0,h0),(l1,h1)) if dr>0 else((-l0,h0),(-l1,h1));bx.g.add('wire',[(x+c*u-s_*o,y+s_*u+c*o,zz+.56+v+e) for u,v in(A_,B_) for o,e in((-.0018,0),(.0018,0),(0,.003))],[(0,1,4,3),(1,2,5,4),(2,0,3,5)])
            continue
        sec=int(d/42)+(50 if s>0 else 0);k=(sec*7919)%5
        if (int(d/2.6)+sec)%17==3:                                # a gate in every seventeenth field
            gate+=1
            for e in(-1,1):
                bx.box(x+tx*w/2*e,y+ty*w/2*e,zz+.85,.26,.26,2.3,a,'conc' if k==2 else 'brick' if k<2 else 'post');bx.box(x+tx*w/2*e,y+ty*w/2*e,zz+2.03,.32,.32,.07,a,'cope')
                for v in(.18,1.0,1.72):bx.box(x+tx*w*.235*e,y+ty*w*.235*e,zz+v,w*.44,.035,.045,a,'post')
                for v in np.linspace(.03,.455,8):bx.box(x+tx*w*v*e,y+ty*w*v*e,zz+.95,.022,.022,1.56,a,'post')
            continue
        dz=float(gz(x+s*nn[0],y+s*nn[1]))-zz
        if k<2:m_='brick' if k else 'plas';bx.box(x,y,zz+.75,w,.28,2.5,a,m_);bx.box(x,y,zz+2.03,w+.005,.40,.09,a,'cope')
        elif k==2:
            for j in range(4):bx.box(x,y,zz+.17+j*.475,w-.08,.06,.465,a,'conc')
            bx.box(x-tx*w/2,y-ty*w/2,zz+.95,.14,.16,2.3,a,'conc')
        else:
            m_='wood' if k==3 else 'gwood';n=max(2,round(w/.105))
            for j in range(n):o=-w/2+(j+.5)*w/n;r=rd.uniform(-.012,.012);H=1.3+rd.uniform(-.02,.02);X,Y=x+tx*o-nn[0]*s*.035,y+ty*o-nn[1]*s*.035;c,s_=math.cos(a),math.sin(a);W=.042;Q=[(-W,.06),(W,.06),(W+r,H-.05),(r,H),(-W+r,H-.05)];V=[(X+c*u-s_*t,Y+s_*u+c*t,zz+v) for t in(-.011,.011) for u,v in Q];bx.g.add(m_,V,[(0,1,2,3,4),(9,8,7,6,5)]+[(j_,j_+5,(j_+1)%5+5,(j_+1)%5) for j_ in range(5)])
            for v in(.32,1.02):bx.box(x,y,zz+v,w,.045,.08,a,m_)
            bx.box(x-tx*w/2+nn[0]*s*.06,y-ty*w/2+nn[1]*s*.06,zz+.5,.10,.10,1.5,a,'pole')
bx.done('frontage',C,M);say('frontage',len(FL),'fields',gate,'gates')
def lamp(name,H,arm,head):
    g=G();g.tube('steel',[(0,0,-.3),(0,0,1.15)],.095,16);g.tube('steel',[(0,0,1.15),(0,0,1.22),(0,0,H-.25)],[.095,.066,.048],16);g.tube('steel',[(0,0,H-.27),(0,-.22,H-.06),(0,-arm+head/2,H)],.03,10);g.box('steel',-.13,.13,-arm-head/2,-arm+head/2,H-.05,H+.09);g.box('lampglass',-.11,.11,-arm-head/2+.05,-arm+head/2-.05,H-.11,H-.05);g.box('steel',-.05,.05,-.103,-.09,.35,.78);return gmesh(g,name,M)
LA,LB=lamp('lamp main street',7.05,1.6,.75),lamp('lamp side street',5.75,.75,.7);last=0;nl=0;LP=[]
for i in range(2,len(E['p'])-2):
    if E['d'][i]-last>32:
        x,y=E['p'][i]+E['n'][i]*4.62
        if gBD.at(x,y)<.5 or gDK.at(x,y)<.35 or gDK.at(x,y)>1.5 or (len(pit) and np.hypot(pit[:,0]-x,pit[:,1]-y).min()<1.):continue
        last=E['d'][i];LP.append((x,y,E['z'][i]+.18,math.atan2(E['n'][i][1],E['n'][i][0])-math.pi/2,LA))
for q in ST[1:]:
    e=q['E']
    if not q['pave']:continue
    for i in range(3,len(e['p']),12):
        p=e['p'][i];x,y=p+e['n'][i]*(q['w']/2+.5);u,v=uv(x,y)
        if dline(MAIN,*p)[0]<13 or(1150<u<1285 and q is KR) or gBD.at(x,y)<.3 or gDK.at(x,y)<.2 or gSd.near(x,y)<1.6:continue
        LP.append((x,y,e['z'][i]+.18,math.atan2(e['n'][i][1],e['n'][i][0])-math.pi/2,LB))
for x,y,zz,a,me in LP:link(C,'lamp',me,(x,y,zz),(0,0,a))
for a,s in((1163.5,-1),(1196,1),(1229,-1),(1259,1)):               # the four of the finished Krachtstrasse scene
    g=geo.G();g.tube('steel',[(0,0,-.2),(0,0,1.1)],.085,16);g.tube('steel',[(0,0,1.1),(0,0,1.16),(0,0,6.4)],[.085,.06,.045],16);g.tube('steel',[(0,0,6.38),(0,-.25,6.55),(0,-.9,6.62)],.03,10);g.box('steel',-.13,.13,-1.45,-.75,6.56,6.70);g.box('lampglass',-.11,.11,-1.42,-.8,6.50,6.56);g.box('steel',-.05,.05,-.092,-.08,.35,.75)
    o=link(C,'lamp',gmesh(g,'lamp Krachtstrasse',M),(*street.XY(a,VC+s*3.75),sst.pz(a,VC+s*3.7)),(0,0,math.atan2(U[1],U[0])+(math.pi if s<0 else 0)))
bx=Boxes();PO=[];last=-20                                          # wooden poles with four wires along the south side
for i in range(4,len(E['p'])):
    if E['d'][i]-last<36 or E['d'][i]<8:continue
    nn=E['n'][i];x,y=E['p'][i]-nn*7.0
    if gBD.at(x,y)<1 or dside(x,y)<6 or np.hypot(tr[:,0]-x,tr[:,1]-y).min()<1.6:continue
    last=E['d'][i];zc=E['z'][i];PO.append((x,y,zc,nn));bx.g.tube('pole',[(x,y,zc-.3),(x,y,zc+8.3)],[.13,.085],12);a=math.atan2(nn[1],nn[0]);bx.box(x,y,zc+7.7,1.7,.1,.12,a,'pole')
    for o in(-.7,-.25,.25,.7):bx.cyl(x+nn[0]*o,y+nn[1]*o,zc+7.84,.065,.15,'white',8)
for a,b in zip(PO,PO[1:]):
    l=math.dist(a[:2],b[:2])
    if l>75:continue
    for o in(-.7,-.25,.25,.7):bx.g.tube('wire',[(a[0]+a[3][0]*o+(b[0]+b[3][0]*o-a[0]-a[3][0]*o)*t,a[1]+a[3][1]*o+(b[1]+b[3][1]*o-a[1]-a[3][1]*o)*t,a[2]+7.93+(b[2]-a[2])*t-l*.028*4*t*(1-t)) for t in np.linspace(0,1,15)],.007,4)
x,y=218.,1037.;zz=float(gz(x,y));bx.box(x,y,zz+.02,15.5,3.6,.24,-.5,'cope')                       # memorial: plain blocks, reliefs left out
for k in(-1,1):bx.box(x+k*5.4*math.cos(-.5),y+k*5.4*math.sin(-.5),zz+1.4,3.62,.92,2.6,-.5,'sandstone')
bx.box(x+.1,y-.1,zz+.6,1.7,.3,.9,-.5,'cope');x,y=722.,788.;zz=float(gz(x,y));bx.box(x,y,zz+1.1,2.2,2.2,2.8,.2,'brick');bx.box(x,y,zz+2.8,1.5,1.5,.7,.2,'brick');bx.box(x,y,zz+2.54,2.4,2.4,.1,.2,'cope');bx.box(x,y,zz+3.19,1.7,1.7,.1,.2,'cope');bx.done('street furniture',C,M);say('lamps',len(LP)+4,'poles',len(PO))
# ================================================================ huts and boats
def hut(i):
    g=G();m_=('wood','gwood','wood')[i%3];w,d=1.8,1.4;h0,h1=2.05,2.45;V=lambda x,y,z:(x,y,z);n=22
    for a,b in(((-w,-d),(w,-d)),((w,-d),(w,d)),((w,d),(-w,d)),((-w,d),(-w,-d))):
        L_=math.dist(a,b);k=round(L_/.16);ux,uy=(b[0]-a[0])/L_,(b[1]-a[1])/L_
        for j in range(k):
            p,q=j/k*L_+.004,(j+1)/k*L_-.004;X=lambda t,o:(a[0]+ux*t+uy*o,a[1]+uy*t-ux*o);H=lambda y:h1+(h0-h1)*(y+d)/(2*d);c=[X(p,0),X(q,0),X(q,-.02),X(p,-.02)];g.add(m_,[(*v,-.1) for v in c]+[(*v,H(v[1])) for v in c],[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
    g.poly('dark',[(-w+.02,-d+.02,0),(w-.02,-d+.02,0),(w-.02,d-.02,0),(-w+.02,d-.02,0)]);R=[(-2,-1.65,h1+.03),(2,-1.65,h1+.03),(2,1.65,h0-.05),(-2,1.65,h0-.05)];g.add('felt',R+[(x,y,z+.07) for x,y,z in R],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
    g.box('gwood' if i%2 else 'pole',-1.35,-.6,-d-.05,-d,.02,1.95);g.box('dark',.2,1.1,-d-.02,-d+.01,1.0,1.7)
    for a in((.12,1.18,.93,1.0),(.12,1.18,1.7,1.77),(.12,.2,.93,1.77),(1.1,1.18,.93,1.77),(.63,.67,1.,1.7)):g.box('white',a[0],a[1],-d-.045,-d,a[2],a[3])
    return gmesh(g,f'garden hut {i}',M)
HU=[hut(i) for i in range(3)];hp=[]
for x,y in D['huts']:
    if gBD.at(x,y)>2.4:zz=min(float(gz(x+a,y+b)) for a in(-1,1) for b in(-1,1));link(C,'garden hut',HU[int(x)%3],(x,y,zz+.08),(0,0,rd.uniform(0,3)));hp.append((x,y))
def barge(l,w,i):
    g=G();n=26;H=1.25+.2*(i%3);T_=[]
    for k in range(n+1):
        t=k/n;b=min(1,(max(0,t)/.05)**.5*.35+.65 if t<.05 else 1,((1-t)/.085)**.55 if t>.915 else 1);sh=H+.55*max(0,(t-.86)/.14)**2+.15*max(0,(.08-t)/.08);T_.append((-l/2+l*t,max(.02,b)*w/2,sh))
    for s in(-1,1):
        V=[(x,s*b*(.93 if z_ is None else 1),-.5 if z_ is None else z_*h_) for x,b,h_ in T_ for z_ in(None,.55,.93,1)];g.add('hull',V,[(k*4+j,(k+1)*4+j,(k+1)*4+j+1,k*4+j+1) for k in range(n) for j in range(3)])
        g.tube('hull',[(x,s*b,h_*.93) for x,b,h_ in T_],.045,6)
    g.add('deck',[(x,s*b,h_-.06) for x,b,h_ in T_ for s in(-1,1)],[(k*2,(k+1)*2,(k+1)*2+1,k*2+1) for k in range(n)]);g.poly('hull',[(T_[0][0],T_[0][1],-.5),(T_[0][0],-T_[0][1],-.5),(T_[0][0],-T_[0][1],H+.15),(T_[0][0],T_[0][1],H+.15)])
    x0,x1=-l*.5+max(3.6,l*.12),l*.5-l*.13;ww=w*.38;top=H+.55;g.box('hull',x0,x1,-ww,ww,H-.1,top);k=max(3,round((x1-x0)/2.4))
    if i%4:
        for j in range(k):a=x0+(x1-x0)*j/k;b=x0+(x1-x0)*(j+1)/k;p=.22;g.add('hatch',[(e,y,z_) for e in(a+.02,b-.02) for y,z_ in((-ww-.08,top-.05),(-ww-.08,top+.05),(-ww*.5,top+p),(ww*.5,top+p),(ww+.08,top+.05),(ww+.08,top-.05))],[(0,1,2,3,4,5),(11,10,9,8,7,6)]+[(c,c+6,(c+1)%6+6,(c+1)%6) for c in range(6)])
    else:g.box('dark',x0+.12,x1-.12,-ww+.12,ww-.12,top-.02,top+.005)
    c=-l/2+1.9;cw=w*.27;g.box('cabin',c-1.2,c+1.2,-cw,cw,H-.1,H+1.75);g.box('deck',c-1.35,c+1.35,-cw-.12,cw+.12,H+1.75,H+1.83)
    for y in(-1,1):
        for q in(-.6,.5):g.box('dark',c+q-.35,c+q+.35,y*cw-.012,y*cw+.012,H+.95,H+1.5)
    for y in(-.5,.5):g.box('dark',c+1.19,c+1.212,y*cw-.35,y*cw+.35,H+.95,H+1.5)
    for x in(-l*.42,l*.40,l*.46):
        for s in(-1,1):g.tube('hull',[(x,s*w*.36*(1 if x<l*.43 else .6),H-.1),(x,s*w*.36*(1 if x<l*.43 else .6),H+.32)],.08,8)
    return gmesh(g,f'barge {i}',M)
def boat(l,w,i):
    g=G();n=14;S_=[]
    for k in range(n+1):t=k/n;S_.append((-l/2+l*t,w/2*(1-max(0,(t-.45)/.55)**2.2)*(.86+.14*min(1,t/.3))+.01,.55+.28*t*t))
    c='bwood' if i%3==0 else 'bwhite'
    for s in(-1,1):g.add(c,[p for x,b,h_ in S_ for p in((x,s*b*.72,-.15),(x,s*b*.94,.25),(x,s*b,h_))],[(k*3+j,k*3+3+j,k*3+4+j,k*3+1+j) for k in range(n) for j in range(2)]);g.tube('bwood',[(x,s*b,h_) for x,b,h_ in S_],.025,5)
    g.add('bwood',[(x,s*b,h_-.10) for x,b,h_ in S_ for s in(-1,1)],[(k*2,k*2+2,k*2+3,k*2+1) for k in range(n)]);b=S_[0];g.poly(c,[(b[0],b[1]*.72,-.15),(b[0],-b[1]*.72,-.15),(b[0],-b[1],b[2]),(b[0],b[1],b[2])])
    if l>5.5:g.box('bwhite',-l*.12,l*.2,-w*.3,w*.3,.5,1.25);g.box('dark',-l*.10,l*.18,-w*.303,w*.303,.85,1.12);g.box('dark',l*.199,l*.203,-w*.25,w*.25,.85,1.12);g.box('bwood',-l*.15,l*.22,-w*.34,w*.34,1.25,1.30)
    else:
        for t in(-.25,.1):g.box('bwood',l*t-.12,l*t+.12,-w*.42,w*.42,.36,.40)
    return gmesh(g,f'boat {i}',M)
nb=0
for i,(x,y,l,w,a) in enumerate(D['boats']):
    if l>72:continue
    r=math.radians(a);me=barge(l,w,i) if l>18 else boat(l,w*.6,i);k=[bool(gBD.at(x+math.cos(r)*t*l,y+math.sin(r)*t*l)<0) for t in(-.4,0,.4)]
    if any(k) or max(float(gz(x+math.cos(r)*t*l,y+math.sin(r)*t*l)) for t in(-.45,-.2,.2,.45))>WL-.25:continue
    link(C,'barge' if l>18 else 'boat',me,(x,y,WL),(0,rd.uniform(-.004,.004),r+(math.pi if i%2 and l>18 else 0)));nb+=1
ft=Boxes();nf=0                                                   # foundations where the ground falls away from a house
for b in BL:
    p=[q[:2] for q in b['ring']];zb=b['g']-B0
    for a,c in zip(p,p[1:]+p[:1]):
        l=math.dist(a,c)
        if l<.05:continue
        t=np.linspace(0,1,max(2,int(l/2)));e=np.array(a)+(np.array(c)-a)*t[:,None];nn=np.array([c[1]-a[1],a[0]-c[0]])/l
        if gBD.at(*((np.array(a)+c)/2+nn*.5))<0:nn=-nn
        if gz(*(e+nn*.5).T).min()<zb-.5:A_,B_=np.array(a)-nn*.04,np.array(c)-nn*.04;ft.g.poly('conc',[(*A_,zb-.55-1.2),(*B_,zb-.55-1.2),(*B_,zb-.4),(*A_,zb-.4)]);nf+=1
if nf:ft.done('foundations',C,M)
say('foundations',nf,'huts',len(hp),'boats',nb)
# ================================================================ trees
bark=mats.simple('bark','brown_mud_03',(.34,.30,.26),.5,.95,.03,dirt=.4);lf=[street.leafmat('leaf r',(.10,.17,.03),(.17,.25,.05)),street.leafmat('leaf m',(.09,.16,.025),(.18,.24,.05)),street.leafmat('leaf fresh',(.12,.20,.035),(.21,.29,.06)),street.leafmat('leaf dark',(.065,.125,.025),(.13,.20,.04))]
# name, seed, height, crown radius, leaf material, leaves, leaf size, clear trunk, narrow leaf
SP=[('linden small',3,6.6,2.3,2,52000,.066,.28,True),('maple',8,9.0,2.9,1,70000,.070,.30,False),('robinia',3,10.8,3.3,0,95000,.058,.34,True),('linden',14,8.6,3.7,2,110000,.074,.24,True),('ash',33,12.2,4.2,1,130000,.076,.28,True),('oak',27,11.0,4.9,3,130000,.078,.22,False),('linden tall',41,14.2,4.9,2,170000,.082,.22,True),('poplar',52,15.8,3.4,3,130000,.074,.16,True)]
TM=[];dimT=[]
for nm,sd,H,R_,m_,nl_,sz,cl,pin in SP:
    a=street.tree(nm,sd,H,R_,bark,lf[m_],nl_,sz,cl,pin);TM.append(joined('tree '+nm,a));c=np.empty(len(a[1].vertices)*3,np.float32);a[1].vertices.foreach_get('co',c);c=c.reshape(-1,3);dimT.append((float(c[:,2].max()),float(np.percentile(np.hypot(c[:,0],c[:,1]),97))));[bpy.data.meshes.remove(q) for q in a]
say('tree models',[tuple(round(v,1) for v in d) for d in dimT]);LIB['tree']=libcoll('tree',TM);dimT=np.array(dimT)
def plant(name,x,y,z,r,hh,seed):
    q=np.random.default_rng(seed);n=len(x);f=hh[:,None]/dimT[None,:,0];e=np.abs(np.log(f))*1.2+np.abs(np.log(r[:,None]/(dimT[None,:,1]*f)))+q.random((n,len(dimT)))*.5;k=e.argmin(1);f=hh/dimT[k,0];w=np.clip(r/(dimT[k,1]*f),.72,1.45);return scatter(C,name,LIB['tree'],np.column_stack([x,y,z]),np.column_stack([q.normal(0,.025,n),q.normal(0,.025,n),q.uniform(0,6.283,n)]),np.column_stack([f*w,f*w,f]),k)
im=bpy.data.images.load(P+'/web/public/mask.jpg',check_existing=True);w,h_=im.size;px=np.empty(w*h_*4,np.float32);im.pixels.foreach_get(px);px=px.reshape(h_,w,4)[::-1];gR0=gR=Grid(E0,N1,SZ/w,px[:,:,0].copy());gBr=Grid(E0,N1,SZ/w,px[:,:,2].copy())
jx,jy=np.meshgrid(np.arange(E0,E0+SZ,7.),np.arange(N1-SZ,N1,7.));jx=(jx+rg.uniform(-3,3,jx.shape)).ravel();jy=(jy+rg.uniform(-3,3,jy.shape)).ravel();k=(gPark.at(jx,jy)>.9)&(gz(jx,jy)>WL+.6)&(gR0.at(jx,jy)>.45)&(gBr.at(jx,jy)<.42);jx,jy=jx[k],jy[k];k=np.array([np.hypot(tr[:,0]-a,tr[:,1]-b).min()>4.5 for a,b in zip(jx,jy)]);jx,jy=jx[k],jy[k];plant('park trees',jx,jy,gz(jx,jy)-.06,rg.uniform(4,6,len(jx)),rg.uniform(11,18,len(jx)),2)     # crowns that merge in the aerial photo
plant('trees',tr[:,0],tr[:,1],np.where(RO(tr[:,0],tr[:,1])<.4,np.maximum(gz(tr[:,0],tr[:,1]),gZ.at(tr[:,0],tr[:,1])+.14*(gDK.at(tr[:,0],tr[:,1])>0)),gz(tr[:,0],tr[:,1]))-.06,tr[:,2]*1.12,np.maximum(5.5,tr[:,3]),1)
q=random.Random(11);KT=[(2,1.),(1,1.),(1,1.),(1,1.06)]
for (a,s),(i,f) in zip(sst.trees,KT):link(KC,'street tree',TM[i],(*street.XY(a,VC+s*4.05),sst.pz(a,VC+s*4)-.03),(0,0,q.uniform(0,6))).scale=(f,)*3
BU=[]
for i,(H,R_,n) in enumerate(((1.7,.95,9000),(2.3,1.25,15000),(1.2,1.0,8000))):a=street.tree(f'bush {i}',60+i,H,R_,bark,lf[(2,1,3)[i]],n,.05,.0,i==2);BU.append(joined(f'bush {i}',a))
LIB['bush']=libcoll('bush',BU)
# ================================================================ grass, weeds, shrubs
g1=street.leafmat('grass',(.060,.115,.020),(.15,.21,.05));g2=street.leafmat('grass dry',(.30,.25,.12),(.42,.35,.19));LIB['turf']=libcoll('turf',[turf(f'turf {i}',i,g1,g2,430,.72,(.13,.17,.22,.10,.15,.28)[i]) for i in range(6)]);LIB['tuft']=libcoll('tuft',[turf(f'tuft {i}',20+i,g1,g2,60,.10,(.14,.20,.10,.26)[i]) for i in range(4)])
alongs=np.concatenate([q['E']['p'][::3] for q in ST]);g60=np.full((N,N),1e3);cx,cy=np.meshgrid(E0+np.arange(N)*4.,N1-np.arange(N)*4.)
for p in alongs:g60=np.minimum(g60,np.hypot(cx-p[0],cy-p[1]))
G60=Grid(E0,N1,4.,g60);HP=np.array(hp) if hp else np.zeros((1,2))
def grassy(x,y):return SM(.36,.62,gR.at(x,y)*.85+(vnoise(x*.35,y*.35,11)-.5)*.75+(vnoise(x*1.3,y*1.3,12)-.5)*.5)
def clear(x,y,r=.15):
    k=(gz(x,y)>WL+.12)&(gBD.at(x,y)>r)&(gSd.near(x,y)>1.7)&~gStrip.near(x,y)&((gW.near(x,y)<0)|(RO(x,y)>.18)|(gDK.at(x,y)>20))&~gFore.near(x,y);i=np.nonzero(k)[0]
    for a in range(0,len(i),50000):j=i[a:a+50000];k[j]&=(np.hypot(x[j,None]-HP[None,:,0],y[j,None]-HP[None,:,1]).min(1)>2.6)
    return k
def slope(x,y,e=.5):return np.arctan((gz(x,y+e)-gz(x,y-e))/(2*e)),-np.arctan((gz(x+e,y)-gz(x-e,y))/(2*e))
sp=.62;gx,gy=np.meshgrid(np.arange(E0+2,E0+SZ-2,sp),np.arange(N1-SZ+2,N1-2,sp));gx=(gx+rg.uniform(-.5,.5,gx.shape)*sp).ravel();gy=(gy+rg.uniform(-.5,.5,gy.shape)*sp).ravel();d6=G60.at(gx,gy);shore=np.abs(gz(gx,gy)-WL-.35)<.25;k=(d6<62)|shore;gx,gy,d6,shore=gx[k],gy[k],d6[k],shore[k];p_=grassy(gx,gy)*(1-.75*SM(42,62,d6))+.8*shore*(gR.at(gx,gy)>.25);k=(rg.random(len(gx))<p_)&clear(gx,gy);e=dline(rl,gx,gy)>13.2;k&=e;gx,gy,p_,shore=gx[k],gy[k],p_[k],shore[k]
rx,ry=slope(gx,gy);n=len(gx);scatter(C,'grass',LIB['turf'],np.column_stack([gx,gy,gz(gx,gy)]),np.column_stack([rx,ry,rg.uniform(0,6.283,n)]),(.55+.55*np.clip(p_,0,1))*rg.uniform(.75,1.25,n)*np.where(shore,1.7,1),rg.integers(0,6,n))
def imp(f):
    a=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=f);return [o for o in bpy.data.objects if o not in a]
def wco(o):n=len(o.data.vertices);c=np.empty(n*3);o.data.vertices.foreach_get('co',c);m=np.array(o.matrix_world);return c.reshape(-1,3)@m[:3,:3].T+m[:3,3]
for kd in('dandelion_01','nettle_plant','weed_plant_02','shrub_02','grass_medium_01'):
    n=imp(f'{P}/web/public/ph/m/{kd}/{kd}.gltf');q=[]
    for o in n:
        if o.type=='MESH':c=wco(o);me=o.data.copy();me.vertices.foreach_set('co',(c-[c[:,0].mean(),c[:,1].mean(),c[:,2].min()]).ravel());q.append((float(c[:,2].max()-c[:,2].min()),me))
    for o in n:bpy.data.objects.remove(o)
    LIB[kd]=libcoll(kd,[m for _,m in q]);print('  ',kd,[round(a,2) for a,_ in q],flush=True)
def weeds(name,kd,x,y,z,sc,seed=0):
    n=len(x);q=np.random.default_rng(seed);return scatter(C,name,LIB[kd],np.column_stack([x,y,z]),np.column_stack([q.normal(0,.05,n),q.normal(0,.05,n),q.uniform(0,6.283,n)]),sc,q.integers(0,len(LIB[kd].objects),n))
fx,fy,_,ox,oy=np.array(FL).T;m_=len(fx);LX=[];LY=[];LZ=[];LS=[]                                     # foot of walls and fences
for t in range(9):
    o=rg.uniform(-1.3,1.3,m_);s=np.where(rg.random(m_)<.7,-1,1);e=.19+rg.random(m_)**2*.28;k=vnoise((fx+o)*.35,fy*.35,21)+rg.uniform(-.25,.25,m_)>.42;x=(fx-oy*o+ox*e*s)[k];y=(fy+ox*o+oy*e*s)[k];LX.append(x);LY.append(y)
for i,b in enumerate(BL):                                         # foot of buildings near the streets
    r=np.array([p[:2] for p in b['ring']],float)
    if G60.at(*r.mean(0))>70:continue
    for a,c in zip(r,np.roll(r,-1,0)):
        l=math.dist(a,c)
        if l<1:continue
        n=int(l*1.6);t=rg.random(n);nn=np.array([c[1]-a[1],a[0]-c[0]])/l;q=a+(c-a)*t[:,None];z0=q+nn*.3;nn=nn*(1 if np.mean(gBD.at(*z0.T))>0 else -1);q=q+nn*rg.uniform(.06,.34,(n,1));k=(gBD.at(*q.T)>.03)&(vnoise(q[:,0]*.3,q[:,1]*.3,22)+rg.uniform(-.2,.2,n)>.5);LX.append(q[k,0]);LY.append(q[k,1])
x=np.concatenate(LX);y=np.concatenate(LY);k=(~gStrip.near(x,y))&(gBD.at(x,y)>.03)&(gz(x,y)>WL+.2)&(gF.at(x,y)>.1);x,y=x[k],y[k];on=(RO(x,y)<0)&(gW.near(x,y)>=0)&(gP.near(x,y)>0);fo=gFore.near(x,y);on|=fo;zf=np.where(fo,gFZ.at(x,y),np.where(on,gZ.at(x,y)+.18,gz(x,y)));n=len(x);kd=rg.random(n);sc=rg.uniform(.6,1.35,n)*np.where(on,.55,1)
k=kd<.80;weeds('weeds tufts','tuft',x[k],y[k],zf[k],sc[k],1);k=(kd>=.80)&(kd<.88)&~on;weeds('weeds nettles','nettle_plant',x[k],y[k],zf[k],sc[k]*.8,2);k=(kd>=.88)&(kd<.95);weeds('weeds broad','weed_plant_02',x[k],y[k],zf[k],sc[k]*.8,3);k=kd>=.95;weeds('weeds dandelion','dandelion_01',x[k],y[k],zf[k],sc[k],4)
gt=[]
def f(x,y,yaw,l):k=(rg.random(len(x))<.55*SM(.45,.7,vnoise(x*.25,y*.25,31)))&free(x,y,.1);gt.append(np.column_stack([x[k],y[k],gZ.at(x[k],y[k])+.045]))
rows(-.03,.35,f,.4);a=np.concatenate(gt);weeds('weeds gutter','tuft',*a.T,rg.uniform(.25,.7,len(a)),5)
gt=[]
def f(x,y,yaw,l):
    k=(rg.random(len(x))<.5*SM(.4,.7,vnoise(x*.25,y*.25,32)))&free(x,y,.05);gt.append(np.column_stack([x[k],y[k],gZ.at(x[k],y[k])+.185]))
rows(.21,.4,f,.4);rows(2.45,.5,f,.4);a=np.concatenate(gt);weeds('weeds pavement joints','tuft',*a.T,rg.uniform(.16,.45,len(a)),6)
n=26000;x=rg.uniform(E0+5,E0+SZ-5,n*14);y=rg.uniform(N1-SZ+5,N1-5,n*14);k=(G60.at(x,y)<60);x,y=x[k],y[k];p_=grassy(x,y);k=(p_>.5)&clear(x,y,.4)&(dline(rl,x,y)>13.2);x,y=x[k][:n],y[k][:n];kd=rg.random(len(x));k=kd<.42;weeds('meadow dandelion','dandelion_01',x[k],y[k],gz(x[k],y[k]),rg.uniform(.7,1.2,k.sum()),7);k=(kd>.42)&(kd<.52)&(vnoise(x*.1,y*.1,33)>.5);weeds('meadow nettles','nettle_plant',x[k],y[k],gz(x[k],y[k]),rg.uniform(.5,1.,k.sum()),8);k=kd>.62;weeds('meadow tussocks','tuft',x[k],y[k],gz(x[k],y[k]),rg.uniform(.9,1.9,k.sum()),9)
x=rg.uniform(E0+5,E0+SZ-5,90000);y=rg.uniform(N1-SZ+5,N1-5,90000);k=(G60.at(x,y)<60)&(vnoise(x*.09,y*.09,41)>.56);x,y=x[k],y[k];k=(gR.at(x,y)>.45)&clear(x,y,1.5)&(RO(x,y)>1.3);x,y=x[k],y[k];k=rg.random(len(x))<.28;x,y=x[k],y[k]
i=rg.integers(0,m_,500);bxx,byy=fx[i]+ox[i]*rg.uniform(1.0,2.0,500),fy[i]+oy[i]*rg.uniform(1.0,2.0,500);k=clear(bxx,byy,1.2)&(vnoise(bxx*.08,byy*.08,42)>.45);x=np.concatenate([x,bxx[k]]);y=np.concatenate([y,byy[k]]);weeds('shrubs','bush',x,y,gz(x,y)-.05,rg.uniform(.7,1.3,len(x)),10)
# Krachtstrasse as in 04_scene.py
q=random.Random(11);KW={'tuft':[],'dandelion_01':[],'weed_plant_02':[]}
def kw(u,v,z_=None,sc=1):kd='tuft' if q.random()<.72 else('dandelion_01','weed_plant_02')[q.random()<.5];KW[kd].append((*street.XY(u,v),(sst.pz(u,v) if z_ is None else z_)-.01,sc*q.uniform(.6,1.3)))
for i in range(700):
    u=q.uniform(1160,1262);s=q.choice((-1,1));n=math.sin(u*.9+s)*math.sin(u*.37)
    if n<-.1 and q.random()<.85:continue
    kw(u,(WF+q.uniform(.06,.22)) if s<0 else EF-q.uniform(.06,.22),sc=.55)
for i in range(260):u=q.uniform(1159,1270);kw(u,VC+q.choice((-1,1))*3.04,zu(u),.35)
for a,s in sst.trees:
    for i in range(46):kw(a+q.uniform(-.66,.66),VC+s*4.04+q.uniform(-.66,.66),sc=.7)
for kd,v in KW.items():a=np.array(v);weeds('Krachtstrasse '+kd,kd,a[:,0],a[:,1],a[:,2],a[:,3],12)
say('plants')
# ================================================================ parked cars (models of the walkable scene, repainted as in 04_scene.py)
def carpaint(name,col,tex=None):
    m=mats.N(name);c=col
    if tex:x=m.n('ShaderNodeTexImage');x.image=tex;b=m.bw(x.outputs[0]);c=m.mix(1,m.mix(m.ramp(b,.0,.5),(0.02,.02,.02),(1.15,1.15,1.15)),col,'MULTIPLY')
    c=m.mix(m.ramp(m.math('ADD',m.math('MULTIPLY',m.noise(3,8,.7),.6),m.math('MULTIPLY',m.z(),-.5)),.0,.28,0,.55),c,(.13,.115,.09));r=m.ramp(m.noise(4,6),.3,.7,.28,.5);m.pbr(c,r,Coat_Weight=.55,Coat_Roughness=.12);return m.m
CM=dict(glass=mats.N('car glass').pbr((.008,.01,.01),.03,Coat_Weight=1),chrome=mats.N('chrome').pbr((.55,.55,.55),.18,metal=1),rub=mats.N('tyre').pbr((.012,.012,.012),.85));white=mats.flat('plate white',(.72,.72,.68),.4)
ROLE={'trabant':{'initialShadingGroup':'tint','aiStandardSurface1SG':'glass'},'vaz2106':{'Steel':'paint','Glass':'glass','Chrome':'chrome','Rubber':'rub'},'zastava':{'Paint_Metallic_Cream':'paint','Glass_Basic_Grey':'glass','Tire':'rub','Steel_Rough_1':'chrome'},'trabant2':{'Object012_mtl':'tint'},'golf':{'phong4SG':'paint','phong1SG':'glass'}}
CK={};PC={};from mathutils.bvhtree import BVHTree
def carkind(k):
    if k in CK:return CK[k]
    L_=[];T_=[]
    for o in imp(f'{P}/web/public/models/{k}.glb'):
        if o.type=='MESH':L_.append((o.data,o.matrix_world.copy(),[(re.sub(r'\.\d+$','',s.material.name) if s.material else '') for s in o.material_slots]));T_.append((wco(o),[tuple(p.vertices) for p in o.data.polygons]))
        o['tmp']=1
    for o in [o for o in bpy.data.objects if 'tmp' in o]:bpy.data.objects.remove(o)
    fr=None
    if k=='trabant':
        V=np.concatenate([v for v,_ in T_]);n=0;F=[]
        for v,f in T_:F+=[tuple(a+n for a in p) for p in f];n+=len(v)
        t=BVHTree.FromPolygons(V.tolist(),F);a=t.ray_cast(Vector((-3,0,.64)),Vector((1,0,0)));b=t.ray_cast(Vector((3,0,.27)),Vector((-1,0,0)));fr=(a[0].x if a[0] else -1.76,b[0].x if b[0] else 1.8)
    CK[k]=(L_,fr);return CK[k]
def car(k,x,y,z_,a,roll,col,cc=None):
    L_,fr=carkind(k);cc=cc or C;R=Matrix.Translation((x,y,z_))@Matrix.Rotation(a,4,'Z')@Matrix.Rotation(roll,4,'X')
    for me,mw,sl in L_:
        o=bpy.data.objects.new('car '+k,me);cc.objects.link(o);o.matrix_world=R@mw
        for i,s in enumerate(sl):
            r=ROLE.get(k,{}).get(s)
            if not r:continue
            if r in CM:m=CM[r]
            else:
                if (k,col) not in PC:PC[k,col]=carpaint(f'{k} {col}',col,next((q.image for q in me.materials[i].node_tree.nodes if q.type=='TEX_IMAGE' and q.image),None) if r=='tint' else None)
                m=PC[k,col]
            o.material_slots[i].link='OBJECT';o.material_slots[i].material=m
    if fr:                                                        # covers the joke plate of the model; numbers invented
        g=G();g.box('pl',fr[0]-.012,fr[0]+.01,-.27,.27,.51,.655);g.box('pl',fr[1]-.01,fr[1]+.02,-.21,.21,.175,.36);link(cc,'car plate',gmesh(g,'plate',{'pl':white})).matrix_world=R;t=f'I{rd.choice("ABCDEFH")} {rd.randint(10,99)}-{rd.randint(10,99)}'
        for X,Z,s,zr_ in((fr[0]-.014,.54,.115,-math.pi/2),(fr[1]+.022,.235,.09,math.pi/2)):cu=bpy.data.curves.new('plate','FONT');cu.body=t;cu.size=s;cu.align_x='CENTER';cu.materials.append(CM['rub']);o=bpy.data.objects.new('car plate no',cu);cc.objects.link(o);o.matrix_world=R@Matrix.Translation((X,0,Z))@Matrix.Rotation(zr_,4,'Z')@Matrix.Rotation(math.pi/2,4,'X')
aU=math.atan2(U[1],U[0]);W0,E0_=VC-1.78,VC+1.78
for k,u,v,t,c in(('trabant',1181,W0,0,(.36,.42,.36)),('vaz2106',1190.5,W0,0,(.30,.045,.03)),('golf',1209,W0,math.pi,(.42,.41,.38)),('trabant2',1217.5,W0,0,(.45,.47,.36)),('trabant',1236,W0,math.pi,(.50,.46,.34)),('zastava',1229,E0_,math.pi,(.55,.43,.23)),('trabant',1176,E0_,math.pi,(.20,.30,.42)),('vaz2106',1205,E0_,math.pi,(.50,.48,.42))):car(k,*street.XY(u,v),zu(u)+.045*(1-((v-VC)/2.78)**2)+.004,aU+t,0,c,KC)
CAMP=[c[0] for c in json.load(open(P+'/blender/setting_cams.json')).values() if len(c[0])==2];PALE=(0,1,2,3,5,7)
CC=[(.36,.42,.36),(.20,.30,.42),(.50,.46,.34),(.45,.47,.36),(.30,.045,.03),(.42,.41,.38),(.09,.14,.08),(.52,.50,.45)];nc=0;KI=['trabant','trabant2','vaz2106','zastava','trabant','trabant2','trabant','golf']
for i in range(6,len(MAIN['p'])-4,8):
    if rd.random()<.34:continue
    s=1 if rd.random()<.62 else -1;p=MAIN['p'][i]+MAIN['n'][i]*3.0*s;x,y=p;c=MAIN['z'];sl=math.atan2(c[i+1]-c[i-1],MAIN['d'][i+1]-MAIN['d'][i-1])
    if dside(x,y)<9 or min(math.dist((x,y),c) for c in CAMP)<11:continue
    k=KI[nc%8];car(k,x,y,float(gZ.at(x,y))+.056+.045*(1-.72)+.0,ang(MAIN,i)+(math.pi if rd.random()<.35 else 0)+rd.gauss(0,.012),0,CC[(nc*5+3)%8] if k in('vaz2106','golf') else CC[PALE[nc%6]]);nc+=1
for kk,ii in(('Kynaststrasse',(20,38,41,60)),('Friedrich-Junge-Strasse',(12,20,31))):
    e=BY[kk]['E']
    for i in ii:
        if i<len(e['p'])-2:p=e['p'][i]-e['n'][i]*(BY[kk]['w']/2-1.05);car(KI[nc%8],*p,float(gZ.at(*p))+.078,ang(e,i),0,CC[PALE[nc%6]]);nc+=1
say('cars',nc+8)
# ================================================================ surroundings for the horizon (far.json: buildings of today, terrain)
FJ=json.load(open(P+'/web/public/far.json'));t=FJ['t'];tz=bank(np.array(t['z'],float).reshape(t['h'],t['w']),32.85,D['water'])-B0;fx_=t['e0']+np.arange(t['w'])*t['step'];fy_=t['n1']-np.arange(t['h'])*t['step'];X,Y=np.meshgrid(fx_,fy_);id_=np.arange(X.size).reshape(X.shape);xa,ya=X[:-1,:-1],Y[1:,:-1];ins=(xa>=E0)&(xa+10<=E0+SZ)&(ya>=N1-SZ)&(ya+10<=N1);wt=(tz[:-1,:-1]<WL-.7)&(tz[1:,1:]<WL-.7)&(tz[1:,:-1]<WL-.7)&(tz[:-1,1:]<WL-.7);J,I=np.nonzero(~ins&~wt);F=np.stack([id_[J+1,I],id_[J+1,I+1],id_[J,I+1],id_[J,I]],1);
def haze(m,D_=11000.):
    t=m.node_tree;o=next(n for n in t.nodes if n.type=='OUTPUT_MATERIAL');a=o.inputs[0].links[0].from_socket;c=t.nodes.new('ShaderNodeCameraData');q=t.nodes.new('ShaderNodeMath');q.operation='DIVIDE';q.inputs[1].default_value=-D_;t.links.new(c.outputs['View Distance'],q.inputs[0]);e=t.nodes.new('ShaderNodeMath');e.operation='EXPONENT';t.links.new(q.outputs[0],e.inputs[0]);x=t.nodes.new('ShaderNodeMixShader');em=t.nodes.new('ShaderNodeEmission');em.inputs[0].default_value=(.50,.60,.72,1);em.inputs[1].default_value=.42;t.links.new(e.outputs[0],x.inputs[0]);t.links.new(em.outputs[0],x.inputs[1]);t.links.new(a,x.inputs[2]);t.links.new(x.outputs[0],o.inputs[0]);return m
def farg():m=mats.N('far ground');a=m.mix(m.ramp(m.noise(.006,5),.42,.58),(.050,.075,.024),(.115,.108,.080));a=m.mix(m.ramp(m.noise(.0022,3),.5,.6),a,(.022,.040,.014));return m.pbr(m.mix(m.ramp(m.noise(.09,4),.3,.7,0,.6),a,(.045,.050,.028)),.95)
fg=haze(farg())
e=((X>E0)&(X<E0+SZ)&(Y>N1-SZ)&(Y<N1));zf=np.where(e,tz-.35,tz-.03);link(C,'far ground',fastmesh('far ground',np.stack([X.ravel(),Y.ravel(),zf.ravel()],1),F,fg))
e0,e1,n1_,n0=fx_[0],fx_[-1],fy_[0],fy_[-1];V=[];F=[]
for a,b,c,d in((-9000,e0,-9000,11000),(e1,10000,-9000,11000),(e0,e1,n1_,11000),(e0,e1,-9000,n0)):n=len(V);V+=[(a,c,.8),(b,c,.8),(b,d,.8),(a,d,.8)];F.append([n,n+1,n+2,n+3])
link(C,'far plain',fastmesh('far plain',V,np.array(F),fg,False));fm=[haze(mats.flat(f'far wall {i}',tuple(v*.6 for v in c),.9)) for i,c in enumerate([(.40,.36,.29),(.33,.31,.28),(.38,.31,.23),(.27,.15,.11),(.44,.42,.36)])]+[haze(mats.flat(f'far roof {i}',tuple(v*.6 for v in c),.9)) for i,c in enumerate([(.20,.115,.09),(.12,.11,.105),(.26,.245,.23)])];V=[];F={};MI={}
def fa(f,m):F.setdefault(len(f),[]).append(f);MI.setdefault(len(f),[]).append(m)
for i,b in enumerate(FJ['b']):
    a=[(b[k],b[k+1]) for k in range(3,len(b)-1,2)];s=sum(a[k-1][0]*a[k][1]-a[k][0]*a[k-1][1] for k in range(len(a)));gt_=Grid(t['e0'],t['n1'],float(t['step']),tz).at(sum(p[0] for p in a)/len(a),sum(p[1] for p in a)/len(a))
    if gt_<WL+.4 or b[0]-B0<WL+.4:continue
    a=a if s>0 else a[::-1];n=len(a);z0,z1=b[0]-B0-.8,b[0]-B0+b[1];o=len(V);V+=[(*p,z0) for p in a]+[(*p,z1) for p in a];rc=5+(0 if i%7<4 else i%3);up_=b[2]-b[1]+1 if b[2]-b[1]>1.2 and n<9 else 0
    for k in range(n):q=(k+1)%n;fa((o+k,o+q,o+n+q,o+n+k),i%5)
    if up_:
        cx_,cy_=sum(p[0] for p in a)/n,sum(p[1] for p in a)/n;V+=[(cx_+(p[0]-cx_)*.35,cy_+(p[1]-cy_)*.35,z1+up_) for p in a]
        for k in range(n):q=(k+1)%n;fa((o+n+k,o+n+q,o+2*n+q,o+2*n+k),rc)
        fa(tuple(range(o+2*n,o+3*n)),rc)
    else:fa(tuple(range(o+n,o+2*n)),rc)
link(C,'far buildings',fastmesh('far buildings',V,[np.array(F[k]) for k in F],fm,False,np.concatenate([np.array(MI[k]) for k in F])))
q=np.random.default_rng(5);x,y=xa[~ins&~wt],ya[~ins&~wt];zq=tz[:-1,:-1][~ins&~wt];mn=np.minimum(np.minimum(tz[:-1,:-1],tz[1:,:-1]),np.minimum(tz[:-1,1:],tz[1:,1:]))[~ins&~wt];k=(mn>-.6)&(q.random(len(x))<np.where((y<900)&(x<1000),.75,.3));x,y,zq=x[k]+q.random(k.sum())*10,y[k]+q.random(k.sum())*10,zq[k];fb={(round(b[3]/14),round(b[4]/14)) for b in FJ['b']};k=np.array([(round(a/14),round(b/14)) not in fb for a,b in zip(x,y)]);x,y,zq=x[k],y[k],zq[k];plant('far trees',x,y,zq-.1,4+3*q.random(len(x)),9+8*q.random(len(x)),6);say('surroundings')
# ================================================================ light and cameras
src=open(P+'/blender/04_scene.py').read();a=src.index('S.world=bpy.data.worlds.new');b=src.index('CAM={');exec(src[a:b])           # sky and sun exactly as in the finished scene
S.view_settings.view_transform='AgX';S.view_settings.exposure=.95
try:S.view_settings.look='AgX - Medium High Contrast'
except TypeError:pass
def floor(x,y):return float(gZ.at(x,y))+(.2 if gDK.at(x,y)>0 else .08) if gW.near(x,y)>=0 and RO(x,y)<.2 else float(gz(x,y))
CAM=json.load(open(P+'/blender/setting_cams.json'))
for n,(p,tg,f) in CAM.items():
    c=bpy.data.cameras.new(n);o=bpy.data.objects.new(n,c);S.collection.objects.link(o);air=len(p)>2;z_=p[2] if air else floor(*p)+1.6;o.location=(*p[:2],z_);d=Vector((tg[0]-p[0],tg[1]-p[1],tg[2]-(z_ if air else 1.6)));c.lens=f;c.clip_start=.05;c.clip_end=20000
    if air:o.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
    else:dl=math.hypot(d.x,d.y);o.rotation_euler=Vector((d.x,d.y,0)).to_track_quat('-Z','Y').to_euler();c.shift_y=d.z/dl*f/36      # upright verticals
S.camera=bpy.data.objects['s1'];S['stralau_setting']=1
for o in list(bpy.data.objects):
    if o.users==0:bpy.data.objects.remove(o)
bpy.ops.outliner.orphans_purge(do_recursive=True);bpy.ops.wm.save_as_mainfile(filepath=out);import os;say('saved',round(os.path.getsize(out)/1e6),'MB, objects',len(C.all_objects))
