import sys,numpy as np,cv2
raw,W=sys.argv[1:3]
a=np.fromfile(raw+'/dgm1/396_5816/dgm1_33_396_5816_2_be_2025.xyz',sep=' ').reshape(-1,3); print(a[:2],a[-1],len(a))
e=np.floor(a[:,0]).astype(int);n=np.floor(a[:,1]).astype(int); Z=np.full((2000,2000),np.nan,np.float32); Z[1999-(n-5816000),e-396000]=a[:,2]
Z=np.where(np.isfinite(Z),Z,np.nanmedian(Z)); print(np.percentile(Z,[0,5,25,50,75,95,100]))
# extend 200 m west by edge replication
Z=np.hstack([np.repeat(Z[:,:1],250,1),Z]); Z=cv2.GaussianBlur(Z,(0,0),1.5)[::2,::2]
np.savez(W+'/dem2.npz',z=Z,e0=395750.,n1=5818000.,r=2.)
v=np.clip((Z-31.5)/10*255,0,255).astype(np.uint8);cv2.imwrite(W+'/dem.jpg',v)
