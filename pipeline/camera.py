import numpy as np
# p = X0,Y0,Z0,omega,phi,kappa,cx,cy,affinity,shear ; f fixed (px). image y down.
def R(o,p,k):
    co,so,cp,sp,ck,sk=np.cos(o),np.sin(o),np.cos(p),np.sin(p),np.cos(k),np.sin(k)
    return np.array([[1,0,0],[0,co,-so],[0,so,co]])@np.array([[cp,0,sp],[0,1,0],[-sp,0,cp]])@np.array([[ck,-sk,0],[sk,ck,0],[0,0,1]])
def project(p,f,P):
    q=(P-p[:3])@R(*p[3:6]); u=-f*q[:,0]/q[:,2]; v=f*q[:,1]/q[:,2]
    return np.c_[p[6]+u*(1+p[8])+v*p[9], p[7]+v]
