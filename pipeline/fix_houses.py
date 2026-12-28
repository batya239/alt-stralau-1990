"""Repair survey-based houses: 1990 outlines where today's survey is split or altered, then close holes and ground floating walls.
Usage: fix_houses.py <project dir>. Safe to run again. Outlines were checked on both 1990 aerial frames."""
import json,sys,math
R=sys.argv[1];OX,OY=396000,5816000
AB='street front from early 1990s photos (scrapbook p. 67, 74) and a 2008 photo of nos. 14-10 (Commons, Necrophorus)'
M=dict(walls=None,roofs=None,roof_type='mansard')
KW=dict(M,eaves_h=17.0,ridge_h=20.1,confidence='documented',height_basis='LoD2 eaves; roof form from the 1990 aerial photos')
E={'s878':dict(KW,ring=[[47.3,1317.2],[62.8,1344.2],[73.9,1337.8],[58.5,1310.8]]),
 's869':dict(KW,ring=[[62.8,1344.2],[78.2,1371.1],[89.3,1364.7],[73.9,1337.8]]),
 's895':dict(KW,ring=[[78.2,1371.1],[94.4,1399.3],[105.6,1393.0],[89.3,1364.7]]),
 # nos. 3-4: LoD2 parts s1040 + s1041 are one house; the infill s763 (2A) is later than 1990
 's1040':dict(KW,ring=[[79.3,1309.0],[94.7,1335.8],[106.9,1328.8],[92.1,1306.5],[85.5,1306.4]]),
 # nos. 5-6A: one L-shaped block in 1990, s944 + s945 + s946
 's945':dict(KW,ring=[[94.7,1335.8],[115.0,1371.2],[134.0,1361.7],[128.4,1350.5],[118.9,1355.9],[115.0,1348.7],[117.5,1347.3],[106.9,1328.8]]),
 # Tunnelstrasse 37-38: the higher part s194 (23.9 m) is not in the 1990 photo
 's181':dict(M,eaves_h=17.3,ridge_h=19.4,ring=[[830.2,710.9],[843.6,719.0],[854.0,701.0],[841.5,695.8]],address='Tunnelstraße 37, 38',height_basis='LoD2 eaves; roof form from the 1990 aerial photo'),
 's156':dict(walls=None,roofs=None,roof_type='flat',eaves_h=6.8,ridge_h=6.8,ring=[[829.4,625.3],[824.8,632.8],[834.5,639.0],[839.1,631.6]],height_basis='LoD2 eaves; flat roof in the 1990 aerial photo'),
 't44':dict(ring=[[82.5,1306.0],[95.8,1298.7],[90.5,1289.0],[77.2,1296.3]],name='White cabin',eaves_h=3.2,ridge_h=4.9,roof_type='gable',confidence='documented',height_basis='one storey in an early 1990s photo; estimated')}
DROP={'s1041','s763','s944','s946','s194'}
SRC='Kurt Bothe scrapbook, FHXB Museum (museum-digital 7384), p. 74'
def prop(p):
    e=E.get(p['id'])
    if e:
        for k,v in e.items():
            if k!='ring':p[k]=v
        if p['id'][0]!='t' and p['id'] not in('s181','s156') and AB not in p['sources']:p['sources'].append(AB)
        if p['id']=='t44' and SRC not in p['sources']:p['sources'].append(SRC)
    return e
f=R+'/data/buildings.geojson';d=json.load(open(f));d['features']=[x for x in d['features'] if x['properties']['id'] not in DROP]
for x in d['features']:
    p=x['properties'];e=E.get(p['id'])
    if e:prop(p);p.pop('walls',None);p.pop('roofs',None);x['geometry']=dict(type='Polygon',coordinates=[[[a+OX,b+OY] for a,b in e['ring']+e['ring'][:1]]])
json.dump(d,open(f,'w'),ensure_ascii=False)
f=R+'/web/public/scene.json';d=json.load(open(f));B=d['buildings']=[b for b in d['buildings'] if b['id'] not in DROP]
for b in B:
    e=prop(b)
    if e:b['ring']=e['ring']
def dist(p,a,b):
    dx,dy=b[0]-a[0],b[1]-a[1];L=dx*dx+dy*dy or 1e-9;t=max(0,min(1,((p[0]-a[0])*dx+(p[1]-a[1])*dy)/L));return math.hypot(p[0]-a[0]-t*dx,p[1]-a[1]-t*dy)
def inside(p,r):
    c=False
    for i in range(len(r)):
        a,b=r[i],r[i-1]
        if (a[1]>p[1])!=(b[1]>p[1]) and p[0]<(b[0]-a[0])*(p[1]-a[1])/(b[1]-a[1])+a[0]:c=not c
    return c
log=[]
for b in B:
    if not b.get('walls') or b['id'] in('s240','s241','s242'):continue      # church is modelled by hand
    r=b['ring'];z0=min(p[2] for w in b['walls'] for p in w);n=len(r)
    def ends(w):return max(((p,q) for p in w for q in w),key=lambda s:math.dist(s[0][:2],s[1][:2]))
    def low(p):                                    # height that a neighbour covers at this point
        return max([z0+o['eaves_h'] for o in B if o is not b and (inside(p,o['ring']) or any(dist(p,o['ring'][j-1],o['ring'][j])<.3 for j in range(len(o['ring']))))],default=z0)
    for w in b['walls']:
        m=min(p[2] for p in w);a,c=ends(w);mid=((a[0]+c[0])/2,(a[1]+c[1])/2);L=math.dist(a[:2],c[:2])
        if m>z0+1.5 and L>.3 and low(mid)<m-1.5 and not any(o is not w and min(p[2] for p in o)<z0+1.5 and dist(mid,*(q[:2] for q in ends(o)))<.35 for o in b['walls']) and any(dist(mid,r[i-1],r[i])<.3 for i in range(n)):
            for p in w:
                if p[2]<m+.3:p[2]=z0
            log.append((b['id'],'grounded',round(L,1)))
    new=[]
    for i in range(n):
        a,c=r[i-1],r[i];L=math.dist(a,c);k=max(1,int(L/.25));free=[]
        for j in range(k):
            t=(j+.5)/k;p=(a[0]+t*(c[0]-a[0]),a[1]+t*(c[1]-a[1]));free.append(not any(dist(p,*(q[:2] for q in ends(w)))<.3 for w in b['walls']))
        j=0
        while j<k:
            if not free[j]:j+=1;continue
            s=j
            while j<k and free[j]:j+=1
            if (j-s)*L/k<.5:continue
            P=[(a[0]+t*(c[0]-a[0]),a[1]+t*(c[1]-a[1])) for t in(s/k,j/k)];mid=((P[0][0]+P[1][0])/2,(P[0][1]+P[1][1])/2);z=low(mid)
            rz=[q[2] for f_ in b['roofs'] for q in f_ if min(math.dist(q[:2],x) for x in P)<.6];top=min(rz) if rz else z0+b['eaves_h']
            if top-z<1.5:continue
            if z>z0:z-=.3
            new.append([[*P[0],z],[*P[1],z],[*P[1],top],[*P[0],top],[*P[0],z]]);log.append((b['id'],'closed',round((j-s)*L/k,1)))
    b['walls']+=new
json.dump(d,open(f,'w'),ensure_ascii=False,separators=(',',':'));print(len(B),'buildings');print(log)
