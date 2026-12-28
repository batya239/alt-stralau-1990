import json,cv2,numpy as np,sys
r=sys.argv[1]; F=json.load(open(r+'/data/buildings.geojson'))['features']; P=[f['properties'] for f in F]
print('all have confidence+source+height basis:',all(p['confidence'] in('documented','aerial','guess') and p['sources'] and p['height_basis'] for p in P),len(P)); print('all cite 1990 photo:',all(any('1990' in s for s in p['sources']) for p in P)); print('unique ids',len({p['id'] for p in P})==len(P)); print('street front:',sum(p['street_front'] for p in P))
t=cv2.imread(r+'/data/work/v/top.png').astype(int); a=cv2.resize(cv2.imread(r+'/web/public/aerial1990.jpg',0),(1300,1300),interpolation=cv2.INTER_AREA)
s=json.load(open(r+'/web/public/scene.json')); g=s['ground']; m=np.zeros((1300,1300),np.uint8)
for b in s['buildings']: cv2.fillPoly(m,[np.round((np.array(b['ring'])-[g['e0'],g['n1']])*[1,-1]).astype(int)],1)
hsv=cv2.cvtColor(t.astype(np.uint8),cv2.COLOR_BGR2HSV); q=((hsv[...,1]>110)&(hsv[...,2]>70)).astype(np.uint8); q=cv2.morphologyEx(q,cv2.MORPH_OPEN,np.ones((3,3))); print('footprint pixels rendered as building: %.1f%%'%(100*(q&m).sum()/m.sum()))
o=cv2.cvtColor(a,8); e=cv2.morphologyEx(q,cv2.MORPH_GRADIENT,np.ones((3,3))); o[e>0]=(40,200,255); cv2.imwrite(r+'/data/work/v/cmp.jpg',np.hstack([t[60:1060,0:1000].astype(np.uint8),o[60:1060,0:1000]]))
