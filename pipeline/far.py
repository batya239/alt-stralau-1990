"""Surroundings outside the detailed map: today's LoD2 footprints under 27 m, and terrain. Context only."""
import pickle,json,sys,numpy as np
from shapely.geometry import Polygon
W,out=sys.argv[1:3]; B=pickle.load(open(W+'/lod2.pkl','rb')); o=[]
for b in B:
    if not b['ground']: continue
    g=max(b['ground'],key=len); P=Polygon(g[:,:2]).simplify(.7); z=np.vstack(b['roofs'])[:,2]
    if P.is_empty or P.geom_type!='Polygon' or P.area<60: continue
    c=P.centroid; e,n=c.x-396000,c.y-5816000; gz=g[:,2].min(); h=float(np.median(z)-gz)
    if (-165<e<1140 and 400<n<1700) or h>27 or h<3: continue
    o.append([round(float(gz),1),round(h,1),round(float(z.max()-gz),1)]+[round(v,1) for q in np.array(P.exterior.coords)[:-1]-[396000,5816000] for v in q])
d=np.load(W+'/dem2.npz'); z=d['z'][::5,::5]; json.dump(dict(b=o,t=dict(e0=float(d['e0'])-396000,n1=float(d['n1'])-5816000,step=float(d['r'])*5,w=z.shape[1],h=z.shape[0],z=z.round(1).ravel().tolist())),open(out,'w')); print(len(o),z.shape)
