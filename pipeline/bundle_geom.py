import numpy as np
from camera import R
def ray(p,f,xy):
    v=xy[:,1]-p[7]; u=(xy[:,0]-p[6]-v*p[9])/(1+p[8]); return np.c_[u,-v,-np.full(len(u),f)]@R(*p[3:6]).T
