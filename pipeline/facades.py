# cut facade tiles (colour, normal, height, roughness) with their real size out of scans and rectified photos
import cv2,numpy as np,json,os,sys
os.chdir(sys.argv[1]);O='web/public/fac/';J={}
def tile(name,a,d,R,box,W,H,seam=.05,maxpx=2048,gain=(1,1,1),glass=None,flat=0,dim=1):
    x0,y0,x1,y1=[int(v) for v in box];a=a[y0:y1,x0:x1,:3].astype('f4')/255;d=d[y0:y1,x0:x1].astype('f4')
    k=min(1,maxpx/max(a.shape[:2]));sz=(max(8,int((x1-x0)*k)),max(8,int((y1-y0)*k)));a=cv2.resize(a,sz,interpolation=cv2.INTER_AREA);d=cv2.resize(d,sz,interpolation=cv2.INTER_AREA)
    n=int(sz[0]*seam) # cross-fade so the tile repeats sideways
    if n>2:
        w=np.linspace(.5,0,n)[None,:]
        for m in (a,d):
            q=w[...,None] if m.ndim==3 else w;L=m[:,:n].copy();r=m[:,-n:][:,::-1].copy();m[:,:n]=L*(1-q)+r*q;m[:,-n:]=(r*(1-q)+L*q)[:,::-1]
    d=np.clip(d,0,1);px=W/sz[0];dep=(.5-d)*2*R;s0=a.max(2)-a.min(2);G0=cv2.morphologyEx(((dep>.05)&(s0<.2)&(a.mean(2)<.62)).astype('u1'),cv2.MORPH_CLOSE,np.ones((9,9)))>0 if glass is None else np.zeros(d.shape,bool)
    if glass is None and name[:3]!='lo':a=np.where((G0&(dep>.09))[...,None],a*(.3 if name=='win_up' else .62),a)
    lum=cv2.cvtColor(a,cv2.COLOR_BGR2GRAY);det=(lum-cv2.GaussianBlur(lum,(0,0),6))*.02 # fine relief from brightness, ~cm
    z=cv2.GaussianBlur(d,(0,0),1)*2*R+det*(1-flat);gx=cv2.Sobel(z,cv2.CV_32F,1,0)/8/px;gy=cv2.Sobel(z,cv2.CV_32F,0,1)/8/px;gx,gy=np.clip(gx,-1.2,1.2),np.clip(gy,-1.2,1.2)
    gx,gy,dep=np.where(G0,0,gx),np.where(G0,0,gy),np.where(G0,np.clip(dep,.1,.22),dep)
    N=np.dstack([np.ones_like(gx),gy,-gx]);N/=np.linalg.norm(N,axis=2,keepdims=True)
    s=a.max(2)-a.min(2);g=((dep>.06)&(s<.16)&(lum<.5)) if glass is None else cv2.resize(glass[y0:y1,x0:x1].astype('f4'),sz)>.5
    g=cv2.morphologyEx(g.astype('u1'),cv2.MORPH_OPEN,np.ones((3,3)));rough=np.where(g>0,.1,.92).astype('f4');rough=cv2.GaussianBlur(rough,(0,0),.8)
    if glass is not None and dim:a=np.where((g>0)[...,None],np.minimum(a,.12+a*.3),a)  # blown-out sky reflections in the photo
    a=a*np.array(gain[::-1],'f4');q=[cv2.IMWRITE_JPEG_QUALITY,90]
    cv2.imwrite(O+name+'_c.jpg',np.clip(a*255,0,255).astype('u1'),q);cv2.imwrite(O+name+'_n.jpg',np.clip(N*127.5+127.5,0,255).astype('u1'),q)
    cv2.imwrite(O+name+'_h.png',np.dstack([np.zeros_like(rough),rough,np.clip(dep/.5,0,1)]).__mul__(255).astype('u1'))  # r=depth/0.5m, g=roughness
    J[name]=dict(w=round(W,2),h=round(H,2),glass=round(float(g.mean()),3),px=sz)
def scan(n,real=None):
    a=cv2.imread(f'data/work/ortho/{n}_a.png',-1);d=cv2.imread(f'data/work/ortho/{n}_d.png',-1);d=(d if d.ndim==2 else d[...,0]).astype('f4')/65535;d[a[...,3]<128]=0;return a,d
S=dict(tenement=(15.21,.634),factory=(35,35/989.56*42.96),arch=(23.3,1.459),plant=(31.66,2.481),windows=(9.75,.467),lowhouse=(10.73,.349))
# boxes are given in the pixels of a preview sheet: (scan, scale, y offset)
def cut(name,sc,k,oy,b,mul=1,off=0,**kw):
    a,d=scan(sc);w,R=S[sc];ppm=a.shape[1]/w;d=d+off;B=[b[0]*k,(b[1]-oy)*k,b[2]*k,(b[3]-oy)*k];B[1]=max(0,B[1]);B[3]=min(a.shape[0],B[3]);tile(name,a,d,R*mul,B,(B[2]-B[0])/ppm*mul,(B[3]-B[1])/ppm*mul,**kw)
cut('ten_up','tenement',5.231,0,[372,24,564,184],gain=(.86,.83,.76))
cut('ten_gnd','tenement',5.231,0,[22,24,758,254],gain=(.86,.83,.76),seam=.01)
cut('ten_base','tenement',5.231,0,[372,184,564,254],gain=(.86,.83,.76))
cut('pl_up','plant',8.095,333,[100,466,374,534],seam=.03)
cut('pl_top','plant',8.095,333,[100,407,374,466],seam=.03)
cut('pl_gnd','plant',8.095,333,[100,548,374,650],seam=.03)
cut('pl_wall','plant',8.095,333,[16,470,100,548],seam=.12)
cut('fa_gnd','factory',5.238,666,[172,782,338,930],seam=.02,gain=(.92,.86,.8))
cut('fa_gable','factory',5.238,666,[68,672,610,932],seam=0)
cut('fa_wall','factory',5.238,666,[96,735,310,790],seam=.1,gain=(.92,.86,.8))
cut('win_up','windows',3.836,1665,[271,1670,441,1898],mul=1.6,seam=.03)
cut('ar_up','arch',6.47,1332,[143,1337,499,1411],off=-.28,gain=(.8,.76,.68))
cut('lo','lowhouse',5.238,1000,[34,1016,532,1186],seam=.01,gain=(.8,.78,.72))
# rectified photos
def rect(i,q,W,H,ppm):
    im=cv2.imread(f'data/raw/commons/{i}.jpg');w,h=int(W*ppm),int(H*ppm);q=np.float32(q)*(im.shape[1]/960 if i.startswith('big') else 1);M=cv2.getPerspectiveTransform(np.float32(q),np.float32([[0,0],[w,0],[w,h],[0,h]]));return cv2.warpPerspective(im,M,(w,h),flags=cv2.INTER_AREA)
def photo(name,i,q,W,H,ppm,wins,box=None,rec=.22,**kw):
    a=rect(i,q,W,H,ppm);d=np.full(a.shape[:2],.5,'f4');g=np.zeros(a.shape[:2],'f4');v=cv2.cvtColor(a,cv2.COLOR_BGR2HSV)
    for x0,y0,x1,y1 in wins:
        X=[int(t*ppm) for t in (x0,y0,x1,y1)];d[X[1]:X[3],X[0]:X[2]]=.5-rec/2;g[X[1]:X[3],X[0]:X[2]]=1
    b=box or [0,0,W,H];tile(name,a,d,1,[t*ppm for t in b],b[2]-b[0],b[3]-b[1],glass=g,**kw);cv2.imwrite(f'data/work/rect_{name}.jpg',a)
if __name__=='__main__':
    P=60;ca=[[290,578],[1722,318],[1722,1400],[290,1392]];r=lambda L:[[v/P for v in q] for q in L]
    cw=r([[x+c,y0,x+c+w,y1] for c in(0,282) for x,w,y0,y1 in[(445,100,240,372),(445,100,450,583),(445,100,668,798),(433,46,88,155),(498,48,88,155)]])
    photo('ca_full','full/91',ca,34,17.5,P,cw,r([[372,6,935,806]])[0],seam=.02,gain=(.9,.9,.95))
    photo('ca_up','full/91',ca,34,17.5,P,cw,r([[372,392,935,592]])[0],seam=.02,gain=(.9,.9,.95))
    photo('ca_gnd','full/91',ca,34,17.5,P,[],r([[372,806,935,1010]])[0],seam=.02,gain=(.9,.9,.95))
    P=90;sq=[[1364,158],[1672,482],[1674,2072],[1364,2148]]
    k=17/900;sw=[[v*k for v in q] for q in[(48,120,122,218),(196,120,268,218),(52,318,132,428),(208,318,288,428),(55,550,140,670),(220,555,300,672)]]
    photo('sc_full','full/48',sq,5.9,17,P,sw,[0,0,5.9,740*k],rec=.16,dim=0,seam=.02,gain=(.95,.92,.92))
    P=70;ow=[[x,y0,x+42,y1] for x in(118,227,338,450,567,675) for y0,y1 in((298,368),(420,500))]
    k=lambda x,y:((x-71)/686*18.4,(y-268)/241*6.5)
    photo('of_full','big/97',[[72,268],[758,268],[755,509],[70,509]],18.4,6.5,P,[[*k(a,b),*k(c,d)] for a,b,c,d in ow],rec=.1,seam=0,gain=(.9,.88,.85))
    photo('bt_slit','big/99',[[222,268],[520,158],[525,425],[225,418]],22,16,85,[],[13.6,.6,22,11.2],seam=.03,gain=(.8,.84,.86))
    photo('bt_band','big/99',[[645,285],[900,370],[900,522],[645,495]],25,13,80,[],[0,.2,4.75,10],seam=.03)
    photo('pk_full','big/164',[[263,262],[336,262],[333,497],[260,497]],4.5,17.3,60,[],seam=.03)
    json.dump(J,open(O+'fac.json','w'));print(json.dumps(J))
