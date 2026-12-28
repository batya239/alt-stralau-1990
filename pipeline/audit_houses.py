"""List survey-based houses whose shell is broken: outline edges with no wall, walls that start in the air. Usage: audit_houses.py scene.json"""
import json,sys,math
d=json.load(open(sys.argv[1]));B=d['buildings']
def seg(w):
    # longest horizontal extent of a wall polygon
    return max(((p,q) for p in w for q in w),key=lambda s:math.dist(s[0][:2],s[1][:2]))
def dist(p,a,b):
    dx,dy=b[0]-a[0],b[1]-a[1];L=dx*dx+dy*dy or 1e-9;t=max(0,min(1,((p[0]-a[0])*dx+(p[1]-a[1])*dy)/L))
    return math.hypot(p[0]-a[0]-t*dx,p[1]-a[1]-t*dy)
def inside(p,r):
    c=False
    for i in range(len(r)):
        a,b=r[i],r[i-1]
        if (a[1]>p[1])!=(b[1]>p[1]) and p[0]<(b[0]-a[0])*(p[1]-a[1])/(b[1]-a[1])+a[0]:c=not c
    return c
rows=[]
for b in B:
    if not b.get('walls'):continue
    r=b['ring'];W=[(seg(w),min(p[2] for p in w),max(p[2] for p in w)) for w in b['walls']];zmin=min(z for _,z,_ in W)
    hole=0;air=0
    for i in range(len(r)):
        a,c=r[i-1],r[i];L=math.dist(a[:2],c[:2]);n=max(1,int(L/.5))
        for k in range(n):
            t=(k+.5)/n;p=(a[0]+t*(c[0]-a[0]),a[1]+t*(c[1]-a[1]));near=[z for s,z,_ in W if dist(p,*s)<.3]
            if near and min(near)<zmin+1.5:continue
            nb=[o for o in B if o is not b and (inside(p,o['ring']) or any(dist(p,o['ring'][j-1],o['ring'][j])<.25 for j in range(len(o['ring']))))]
            top=max([o['eaves_h'] for o in nb],default=0)
            if near:air+=0 if top>min(near)-zmin-1.5 else L/n
            else:hole+=0 if top>b['eaves_h']-1.5 else L/n
    if hole>1 or air>1:rows.append((hole+air,b['id'],b.get('address') or '',b['name'][:34],round(hole,1),round(air,1),b['eaves_h'],b.get('year'),[round(sum(p[i] for p in r)/len(r)) for i in(0,1)]))
print(sum(1 for b in B if b.get('walls')),'survey houses;',len(rows),'suspect  (missing m, floating m)')
for x in sorted(rows,reverse=True):print(*x[1:])
