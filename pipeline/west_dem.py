# python -I west_dem.py : real terrain west of x = 0 (tile 394_5816). Before, the value at x = 0 was smeared westwards.
# data/work/west.xyz = rows of the tile with E >= 395780. Water cells keep their level. Buildings there get their true ground height.
import json,numpy as np,cv2
a=np.fromfile('data/work/west.xyz',sep=' ').reshape(-1,3);e=np.floor(a[:,0]).astype(int)-395780;n=np.floor(a[:,1]).astype(int)-5816000
Z=np.full((2000,220),np.nan,'f4');Z[n,e]=a[:,2];Z=np.where(np.isfinite(Z),Z,np.nanmedian(Z));Z=cv2.GaussianBlur(Z,(0,0),1.3)
f='web/public/scene.json';d=json.load(open(f));G=d['ground'];N=G['n'];z=np.array(G['z']).reshape(N,N)
for i in range(N):
  x=G['e0']+i*G['step']
  if x>=0:break
  for j in range(N):
    y=G['n1']-j*G['step']
    if z[j,i]>30.6:z[j,i]=max(33.,round(float(Z[min(1999,int(y)),int(x+220)]),2))
G['z']=z.ravel().tolist();c=0
for b in d['buildings']:
  X=np.mean(b['ring'],0)
  if X[0]<0:
    g=round(float(Z[int(X[1]),int(X[0]+220)]),2)
    if abs(g-b['g'])>.15 and not b.get('walls'):print(b['id'],b['name'],b['g'],'->',g);b['g']=g;c+=1
json.dump(d,open(f,'w'),ensure_ascii=False);print('ground heights corrected',c)
for y in range(1696,1380,-20):print(y,[round(float(z[int((1700-y)/4),i]),1) for i in range(0,50,2)])
