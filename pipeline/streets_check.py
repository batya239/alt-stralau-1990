# python -I streets_check.py osm.json outdir : current street lines (thin, coloured) and modelled lines (red/blue) over the 1990 photo
import json,math,cv2,numpy as np,sys
def utm(lo,la):
  a=6378137;f=1/298.257222101;e=f*(2-f);k=.9996;p=math.radians(la);l=math.radians(lo-15);ep=e/(1-e);N=a/math.sqrt(1-e*math.sin(p)**2);T=math.tan(p)**2;C=ep*math.cos(p)**2;A=math.cos(p)*l
  M=a*((1-e/4-3*e*e/64-5*e**3/256)*p-(3*e/8+3*e*e/32+45*e**3/1024)*math.sin(2*p)+(15*e*e/256+45*e**3/1024)*math.sin(4*p)-35*e**3/3072*math.sin(6*p))
  return 500000+k*N*(A+(1-T+C)*A**3/6+(5-18*T+T*T+72*C-58*ep)*A**5/120)-396000,k*(M+N*math.tan(p)*(A*A/2+(5-T+9*C+4*C*C)*A**4/24+(61-58*T+T*T+600*C-330*ep)*A**6/720))-5816000
d=json.load(open('web/public/scene.json'));G=d['ground'];im=cv2.imread('web/public/aerial1990.jpg');s=im.shape[0]/G['size'];k=2
base=cv2.resize(im,None,fx=k/s*1.0,fy=k/s*1.0,interpolation=cv2.INTER_AREA) if k<s else im
q=lambda P:np.int32([[(p[0]-G['e0'])*k,(G['n1']-p[1])*k] for p in P])
o=base.copy();W={}
for w in json.load(open(sys.argv[1]))['elements']:
  P=[utm(p['lon'],p['lat']) for p in w['geometry']];W.setdefault(w['tags']['name'],[]).append(P)
cols=[(0,255,255),(255,255,0),(0,255,0),(255,0,255),(0,165,255),(180,255,180)]
for i,(n,L) in enumerate(sorted(W.items())):
  c=cols[i%6]
  for P in L:cv2.polylines(o,[q(P)],False,c,1,16)
  big=max(L,key=lambda P:sum(math.dist(a,b) for a,b in zip(P,P[1:])));m=q(big)[len(big)//2];cv2.putText(o,n,tuple(int(v) for v in m),0,.45,(0,0,0),3,16);cv2.putText(o,n,tuple(int(v) for v in m),0,.45,c,1,16)
for n,L in d['sides'].items():cv2.polylines(o,[q(L)],False,(0,0,255),3)
cv2.polylines(o,[q(d['street'])],False,(255,0,0),2)
D=sys.argv[2];cv2.imwrite(D+'/w.png',o[300:1500,0:1250]);cv2.imwrite(D+'/e.png',o[900:2300,1000:2200])
cv2.imwrite(D+'/w0.png',base[300:1500,0:1250]);cv2.imwrite(D+'/e0.png',base[900:2300,1000:2200])
for n in('Alt-Stralau','Glasbläserallee','Kynaststraße','Markgrafendamm','Fischzug'):print(n,[[(round(x),round(y)) for x,y in P] for P in W.get(n,[])])
print(sorted(W))
