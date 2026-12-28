# python -I chimneys.py : position and height of the chimneys from their lean in two 1990 frames (picks are pixels in the 400 px review tiles)
import sys,json,numpy as np
sys.path.insert(0,'/Users/dmitry.batkovich/alt-stralau-1990/pipeline')
from camera import project
from scipy.optimize import least_squares
S=json.load(open('web/public/scene.json'));G=S['ground'];C=[[19.23,1385.85],[38.46,1436.15],[547.69,1060.0],[200.0,1368.46]]
gz=lambda x,y:G['z'][int((G['n1']-y)/G['step'])*G['n']+int((x-G['e0'])/G['step'])]
K=[{'14_90':((257,208),(138,193)),'13_206':((150,207),(212,188))},{'14_90':((258,205),(181,200)),'13_206':((192,203),(230,192))},{'14_90':((318,285),(290,300)),'13_206':((240,288),(288,300))},{'14_90':((262,215),(168,233)),'13_206':((172,230),(240,218))}]
cam={f:json.load(open(f'data/work/camb_{f}.json')) for f in K[0]};out=[]
for (x,y),k in zip(C,K):
  z=gz(x,y);obs=[]
  for f,(b,t) in k.items():
    c=cam[f];u=project(np.array(c['p']),c['f'],np.array([[396000+x,5816000+y,z+h] for h in(0,20,40,60)],float));o=np.floor(u.mean(0)-110);obs.append((c,np.array([b,t])*.55+o))
  def F(q):return np.concatenate([(project(np.array(c['p']),c['f'],np.array([[396000+q[0],5816000+q[1],z+q[2]],[396000+q[0],5816000+q[1],z+q[3]]]))-o).ravel() for c,o in obs])
  r=least_squares(F,[x,y,0,40]);print([round(v,1) for v in r.x],'residual px',np.abs(r.fun).round(1).tolist());out.append([round(float(r.x[0]),1),round(float(r.x[1]),1),round(float(r.x[3]),0)])
print(out)
