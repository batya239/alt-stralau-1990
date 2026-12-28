import sys
sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from ortho import *
from scipy.optimize import least_squares
W,raw=sys.argv[1:3]; p1,f1=cam(W+'/camb_14_90.json'); p,f=cam(W+'/cam_94_730.json')
a=cv2.imread(raw+'/aerial1990/14_90.jpg',0);b=cv2.imread(raw+'/aerial1994/13_730.jpg',0)
E0,N1,w,h=395900,5818100,2500,2700
sg=np.array([100,100,100,.02,.02,.02,20,20,2e-3,2e-3])
def G(x,sc):
    x=cv2.GaussianBlur(x.astype(np.float32),(0,0),1.2); m=np.hypot(cv2.Sobel(x,5,1,0),cv2.Sobel(x,5,0,1)); return np.minimum(m/(cv2.blur(m,(61,61))+3),4).astype(np.float32)
for res,T,Rr in [(2.,150,60),(1.,120,25),(.5,120,16),(.5,120,10)]:
    ww,hh=int(w/res),int(h/res); g1=G(ortho(a,p1,f1,E0,N1,res,ww,hh),res);g2=G(ortho(b,p,f,E0,N1,res,ww,hh),res)
    P=[];Q=[];S=[]
    for y in range(Rr,hh-T-Rr,T//2):
        for x in range(Rr,ww-T-Rr,T//2):
            m=cv2.matchTemplate(g2[y-Rr:y+T+Rr,x-Rr:x+T+Rr],g1[y:y+T,x:x+T],cv2.TM_CCOEFF_NORMED); _,v,_,l=cv2.minMaxLoc(m); 
            q=lambda x,y:(E0+(x+T/2)*res,N1-(y+T/2)*res,34.5); P.append(q(x,y));Q.append(q(x+l[0]-Rr,y+l[1]-Rr));S.append(v)
    P,Q,S=map(np.array,(P,Q,S)); k=S>max(.18,np.percentile(S,55)); P,Q=P[k],Q[k]; tgt=project(p,f,Q); p0=p.copy()
    r=least_squares(lambda q:np.r_[(project(p0+q*sg,f,P)-tgt).ravel()/(4*res),q[6:]*.3],np.zeros(10),loss='cauchy'); p=p0+r.x*sg; e=np.hypot(*(project(p,f,P)-tgt).T)*.33
    print(res,len(P),'score',np.median(S[k]).round(2),'resid m',np.median(e).round(2),'<3m',(e<3).mean().round(2))
json.dump(dict(p=p.tolist(),f=f,resid_m=float(np.median(e))),open(W+'/camb_94.json','w'))
