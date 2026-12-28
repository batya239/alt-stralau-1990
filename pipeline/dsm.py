import sys,pickle
sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from ortho import *
W,raw=sys.argv[1:3]; p1,f1=cam(W+'/camb_14_90.json');p2,f2=cam(W+'/camb_13_206.json')
i1=cv2.imread(raw+'/aerial1990/14_90.jpg',0);i2=cv2.imread(raw+'/aerial1990/13_206.jpg',0)
b=p1[:3]-p2[:3]; rot=np.arctan2(b[1],b[0]); B=np.hypot(b[0],b[1]); H=(p1[2]+p2[2])/2; print('base',B,'H',H,'dZ',b[2],'rot',np.degrees(rot))
res=.3; Z0=34.; E0,N1,wE,hN=395950,5817750,1750,1700; w,h=int(wE/res),int(hN/res)
A=ortho(i1,p1,f1,E0,N1,res,w,h,Z0,rot);C=ortho(i2,p2,f2,E0,N1,res,w,h,Z0,rot)
cl=cv2.createCLAHE(2.5,(24,24)); A=cl.apply(A);C=cl.apply(C)
cv2.imwrite(W+'/rect90.png',A);cv2.imwrite(W+'/rect206.png',C)
# point at height z displaced away from nadir: cam1 is east => shifts west in A, east in C. disparity d = xA-xC = -(z-Z0)*B/(H-z)/res
k=B/(H-45)/res; print('px per m',k)
# use C as left image: xC - xA = +k*(z-Z0)
def sg(L,Rr,mn,nd): return cv2.StereoSGBM_create(mn,nd,5,8*25,32*25,2,31,5,120,2,cv2.STEREO_SGBM_MODE_SGBM_3WAY).compute(L,Rr).astype(np.float32)/16
mn=-16; nd=128
from concurrent.futures import ThreadPoolExecutor
nb=6; bh=h//nb+1; pad=64
def band(i):
    y0,y1=max(0,i*bh-pad),min(h,(i+1)*bh+pad); L,Q=C[y0:y1],A[y0:y1]
    d=sg(L,Q,mn,nd); return d[i*bh-y0:min(h,(i+1)*bh)-y0]
with ThreadPoolExecutor(3) as e: d=np.vstack(list(e.map(band,range(nb))))
z=np.where(d>mn,d/k,np.nan); print('valid',np.isfinite(z).mean())
# forward warp left-pixel (C geometry) to ground
yy,xx=np.nonzero(np.isfinite(z)); zz=z[yy,xx]; c,s=np.cos(rot),np.sin(rot); 
gx=E0+c*xx*res+s*yy*res; gy=N1+s*xx*res-c*yy*res
fz=zz/(p2[2]-Z0); X=gx+(p2[0]-gx)*fz; Y=gy+(p2[1]-gy)*fz
r2=.5; EO,NO,w2,h2=395950,5817700,3500,3200
ix=((X-EO)/r2).astype(int);iy=((NO-Y)/r2).astype(int);k2=(ix>=0)&(iy>=0)&(ix<w2)&(iy<h2)
D=np.full((h2,w2),-99.,np.float32); np.maximum.at(D,(iy[k2],ix[k2]),(zz[k2]+Z0).astype(np.float32)); D[D<0]=np.nan
np.save(W+'/dsm1990.npy',D); print('dsm coverage',np.isfinite(D).mean())
v=np.clip((np.nan_to_num(D,nan=30)-30)/30*255,0,255).astype(np.uint8); cv2.imwrite(W+'/dsm.jpg',cv2.resize(cv2.applyColorMap(v,cv2.COLORMAP_TURBO),None,fx=.4,fy=.4,interpolation=cv2.INTER_AREA))
