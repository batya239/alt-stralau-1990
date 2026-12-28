"""-> data/buildings.geojson (central, EPSG:25833) , web/public/scene.json, ground textures"""
import sys,pickle,json
sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from ortho import *; from bundle_geom import ray; import trace_1990 as t, shapely
from shapely.geometry import Polygon,LineString,Point,MultiPolygon,mapping,shape
from shapely.ops import unary_union
W,raw,root=sys.argv[1:4]; OX,OY=396000.,5816000.; p,f=cam(W+'/camb_14_90.json'); im=cv2.imread(raw+'/aerial1990/14_90.jpg',0); im=cv2.GaussianBlur(im,(0,0),.9)
d=np.load(W+'/dem2.npz'); DZ,de,dn,dr=d['z'],float(d['e0']),float(d['n1']),float(d['r'])
gz=lambda x,y:DZ[np.clip(((dn-np.asarray(y))/dr).astype(int),0,DZ.shape[0]-1),np.clip(((np.asarray(x)-de)/dr).astype(int),0,DZ.shape[1]-1)]
B=pickle.load(open(W+'/pen.pkl','rb')); HT=json.load(open(W+'/heights.json'))['b']
street=LineString([t.loc(k,[c])[0] for k,c in t.STREET+t.STREET2[1:]])
alk=[(shape(x['geometry']),x['properties']) for x in json.load(open(raw+'/wfs/gebaeude.json'))['features']]
den=[(shape(x['geometry']),x['properties']) for x in json.load(open(raw+'/wfs/denkmale.json'))['features']]
L=lambda P:(np.asarray(P,float)-[OX,OY]).round(2).tolist()
out=[]; geom={}
def monument(c): 
    m=[q for g,q in den if g.contains(c)]; return m[0]['link'] if m else None
for i,(sure,name) in t.SURV.items():
    b=B[i]; P=b['poly']; c=P.representative_point(); a=[q for g,q in alk if g.contains(c) and q.get('namlag')]; z=np.vstack(b['roofs'])[:,2]; g=float(gz(c.x,c.y)); m=monument(c)
    src=['LoD2 Berlin (shape today)','aerial photo 1990, frame 14_90']+([m] if m else [])
    ID=f's{i}'; dist=street.distance(shapely.affinity.translate(P,-OX,-OY))
    out.append(dict(id=ID,name=name,address=(a[0]['namlag'] if a else None),status='surviving',confidence=('documented' if m else 'aerial') if sure else 'guess',height_basis='LoD2 (today)',eaves_h=round(float(np.percentile(z,20))-g,1),ridge_h=round(float(z.max())-g,1),roof_type='lod2',street_front=bool(dist<16),sources=src,poly=P))
    if i in t.OVR: out[-1].update(eaves_h=t.OVR[i][0],ridge_h=t.OVR[i][0],roof_type='flat',height_basis=t.OVR[i][1]); continue
    geom[ID]=dict(roofs=[np.c_[np.array(r)[:,:2]-[OX,OY],np.array(r)[:,2]].round(2).tolist() for r in b['roofs']],walls=[np.c_[np.array(r)[:,:2]-[OX,OY],np.array(r)[:,2]].round(2).tolist() for r in b['walls']])
used=0; surv=unary_union([B[i]['poly'] for i in t.SURV])
for i,(k,P,h0,ty,nm) in enumerate(t.R):
    P=np.array(t.loc(k,P))+[OX,OY]; m=HT[i] if i<len(HT) else dict(margin=0,h=h0); ok=not nm.startswith('Bottle') and m['margin']>=.3 and abs(m['h']-h0)<=4; h=round((m['h']+h0)/2*2)/2 if ok else h0; used+=ok
    if ty=='glass': h=h0
    q=project(p,f,np.c_[P,np.full(len(P),34.5)]); r=ray(p,f,q); g=float(np.median(gz(P[:,0],P[:,1]))); X=(p[:3]+r*((g+h-p[2])/r[:,2])[:,None])[:,:2]; pg=Polygon(X).buffer(0)
    if pg.intersection(surv).area>.45*pg.area: print('skip overlap',i,nm); continue
    dist=street.distance(shapely.affinity.translate(pg,-OX,-OY)); q8=np.round(q).astype(int); mk=np.zeros(im.shape,np.uint8); cv2.fillPoly(mk,[q8],1); x0,y0=q8.min(0);x1,y1=q8.max(0); tone=float(np.median(im[y0:y1,x0:x1][mk[y0:y1,x0:x1]>0]))
    rise=0 if ty in('flat','glass','saw') else round(min(3.5,.22*np.sqrt(pg.minimum_rotated_rectangle.area)*.6+.6),1)
    out.append(dict(id=f't{i}',name=nm or 'Building (use unknown)',address=None,status='demolished',confidence='aerial',height_basis='storey estimate + shadow/stereo' if ok else 'storey estimate (guess)',eaves_h=h,ridge_h=h+rise,roof_type=ty,street_front=bool(dist<16),sources=['aerial photo 1990, frame 14_90 (hand traced)'],poly=pg,tone=round(tone)))
    if nm in t.HAND: out[-1].update(status='surviving',confidence='documented',height_basis='shadow and photo estimate',sources=out[-1]['sources']+['https://denkmaldatenbank.berlin.de/daobj.php?obj_dok_nr='+t.HAND[nm]])
print(len(out),'buildings; measured height used for',used)
json.dump(dict(type='FeatureCollection',crs=dict(type='name',properties=dict(name='urn:ogc:def:crs:EPSG::25833')),features=[dict(type='Feature',properties={k:v for k,v in o.items() if k!='poly'},geometry=mapping(o['poly'])) for o in out]),open(root+'/data/buildings.geojson','w'),ensure_ascii=False,indent=0)
# ---- ground
E0,N1,Wm,Hm=-160.,1700.,1300.,1300.; r=.4; w=int(Wm/r); yy,xx=np.mgrid[:w,:w]; Zg=cv2.resize(DZ[int((dn-OY-N1)/dr):int((dn-OY-N1+Hm)/dr),int((OX+E0-de)/dr):int((OX+E0+Wm-de)/dr)],(w,w))
o=ortho(im,p,f,OX+E0,OY+N1,r,w,w,Zg)
def ras(polys,buf=0):
    m=np.zeros((w,w),np.uint8)
    for P in polys:
        P=P.buffer(buf)
        for q in (P.geoms if P.geom_type=='MultiPolygon' else [P]): cv2.fillPoly(m,[np.round((np.array(q.exterior.coords)[:,:2]-[E0,N1])*[1,-1]/r).astype(int)],1)
    return m
lp=[shapely.affinity.translate(x['poly'],-OX,-OY) for x in out]
fo=o.astype(np.float32); mean=cv2.blur(fo,(9,9)); sd=np.sqrt(np.maximum(cv2.blur(fo*fo,(9,9))-mean**2,0)); ms=cv2.blur(fo,(41,41))
wat=1-ras([Polygon(q) for q in t.LAND])
print('water frac',wat.mean(),'water tone',np.median(fo[wat>0]),'land pixels dark&flat next to water',((wat==0)&(mean<62)&(sd<9)).mean())
# barges/boats: bright blobs on water
wi=cv2.erode(wat,np.ones((5,5))); br=cv2.morphologyEx(((mean>115)&(wi>0)).astype(np.uint8),cv2.MORPH_OPEN,np.ones((5,5))); n,lab,st,_=cv2.connectedComponentsWithStats(br); boats=[]
for i in range(1,n):
    if st[i,4]*r*r<25: continue
    c,(a,b),ang=cv2.minAreaRect(np.argwhere(lab==i)[:,::-1].astype(np.float32)); a,b=a*r,b*r
    if a<b: a,b,ang=b,a,ang+90
    if st[i,4]*r*r/(a*b)<.6 or b>12 or a<6 or a/b<2: continue
    boats.append([round(E0+c[0]*r,1),round(N1-c[1]*r,1),round(a+1,1),round(b+1,1),round(-ang,1)])
for x1,y1,x2,y2 in t.BARGES:
    a,b=[np.array([-160+x*.8552,1700-y*.8552]) for x,y in((x1,y1),(x2,y2))]; c=(a+b)/2
    if all(np.hypot(*(c-q[:2]))>9 for q in boats): boats.append([round(c[0],1),round(c[1],1),round(float(np.hypot(*(b-a))),1),7.5,round(float(np.degrees(np.arctan2(*(b-a)[::-1]))),1)])
print('boats',len(boats))
# trees: dark, rough texture off buildings/water/street
bm=ras(lp,2.0); sm=ras([street],3.2); side=[LineString([t.loc(k,[c])[0] for k,c in v]) for v in t.SIDE.values()]; sm|=ras(side,3)
m5=cv2.blur(fo,(13,13)); s5=np.sqrt(np.maximum(cv2.blur(fo*fo,(13,13))-m5**2,0)); can=((m5<118)&(s5>13)&(bm==0)&(wat==0)).astype(np.uint8); can=cv2.morphologyEx(can,cv2.MORPH_OPEN,cv2.getStructuringElement(2,(15,15))); can=cv2.morphologyEx(can,cv2.MORPH_CLOSE,cv2.getStructuringElement(2,(9,9)))
rail=Polygon([(-160,1420),(-20,1700),(-160,1700)]); can[ras([rail])>0]=0
dt=cv2.distanceTransform(can,2,5)*r; rng=np.random.default_rng(5); trees=[]
cy,cx=np.nonzero(dt>=1.6); k=rng.permutation(len(cy))[:60000]; k=k[np.argsort(-np.minimum(dt[cy[k],cx[k]],5)-rng.uniform(0,1.5,len(k)))]; cell={}
for y,x in zip(cy[k],cx[k]):
    R=np.clip(float(dt[y,x])*1.35,2.4,rng.uniform(3.6,6.2)); X,Y=x*r,y*r; gi,gj=int(X//8),int(Y//8)
    if any((X-a)**2+(Y-b)**2<(.8*(R+q))**2 for u in(-1,0,1) for v in(-1,0,1) for a,b,q in cell.get((gi+u,gj+v),())): continue
    cell.setdefault((gi,gj),[]).append((X,Y,R)); trees.append([round(E0+X,1),round(N1-Y,1),round(R,1),round(float(np.clip(R*2.1+rng.uniform(1,4),4,16)),1)])
print('trees',len(trees))
# street trees recorded as planted by 1990
st=0
for x in json.load(open(raw+'/wfs/strassenbaeume.json'))['features']:
    q=x['properties']; c=x['geometry']['coordinates']; c=(c[0]-OX,c[1]-OY)
    if str(q.get('pflanzjahr') or '').isdigit() and int(q['pflanzjahr'])<=1985 and E0<c[0]<900 and 500<c[1]<N1 and all(np.hypot(c[0]-a[0],c[1]-a[1])>4 for a in trees) and street.distance(Point(c))<25: trees.append([round(c[0],1),round(c[1],1),3.5,11.]); st+=1
print('register trees added',st)
hw=lambda L:[list(map(float,q)) for q in L.coords]
# colourised ground
v=np.clip((fo-40)/190,0,1)[...,None]; sand=np.array([[96,112,122]])*(.55+.0*v)+v*np.array([[95,105,110]]); grass=np.array([58,92,78])*(.6+.9*v); gm=cv2.GaussianBlur(np.clip(((ms<112)&(s5>7)).astype(np.float32)+can,0,1),(0,0),6)[...,None]*.85
col=np.where(bm[...,None]>0,np.array([88,98,104])*1.,sand*(1-gm)+grass*gm); cv2.imwrite(root+'/web/public/ground.jpg',col.clip(0,255).astype(np.uint8),[1,86]); cv2.imwrite(root+'/web/public/aerial1990.jpg',o,[1,86])
cv2.imwrite(root+'/web/public/mask.jpg',cv2.resize(np.dstack([cv2.GaussianBlur(fo,(0,0),3),np.where(wat>0,255,0),gm[...,0]/.85*255]).clip(0,255).astype(np.uint8),(1625,1625),interpolation=cv2.INTER_AREA),[1,90])
step=int(4/r); z4=np.where(wat>0,30.5,np.maximum(Zg,33.0))[::step,::step]; 
json.dump(dict(origin=[OX,OY],ground=dict(e0=E0,n1=N1,size=Wm,n=int(z4.shape[0]),step=4,z=z4.round(2).ravel().tolist()),water=32.4,street=hw(street),sides={k:hw(s) for k,s in zip(t.SIDE,side)},trees=trees,boats=boats,huts=[t.loc(k,[c])[0] for k,c in t.HUTS],chimneys=[t.loc(k,[c])[0] for k,c,_ in t.CHIMNEYS],
 buildings=[dict({k:v for k,v in x.items() if k not in('poly',)},g=round(float(gz(x['poly'].centroid.x,x['poly'].centroid.y)),2),ring=L(np.array((x['poly'] if x['poly'].geom_type=='Polygon' else max(x['poly'].geoms,key=lambda q:q.area)).exterior.coords)[:-1,:2]),**geom.get(x['id'],{})) for x in out]),open(root+'/web/public/scene.json','w'),ensure_ascii=False)
v=cv2.cvtColor(o,8); v[wat>0]=v[wat>0]*.6+np.array([120,40,0])*.4
for x,y,R,_ in trees: cv2.circle(v,(int((x-E0)/r),int((N1-y)/r)),int(R/r),(60,220,60),2)
for x,y,a,b,an in boats: cv2.polylines(v,[cv2.boxPoints((((x-E0)/r,(N1-y)/r),(a/r,b/r),-an)).astype(int)],True,(0,200,255),2)
for P in lp: 
    for q in (P.geoms if P.geom_type=='MultiPolygon' else [P]): cv2.polylines(v,[np.round((np.array(q.exterior.coords)[:,:2]-[E0,N1])*[1,-1]/r).astype(int)],True,(60,60,255),2)
cv2.imwrite(W+'/x.jpg',cv2.resize(v,(1450,1450),interpolation=cv2.INTER_AREA))
