import sys,urllib.request,cv2,numpy as np
from concurrent.futures import ThreadPoolExecutor
I=sys.argv[2:]
def f(i):
    try:
        b=urllib.request.urlopen(urllib.request.Request(f'https://cdn.polyhaven.com/asset_img/thumbs/{i}.png?width=256&height=256',headers={'User-Agent':'research-script/1.0'}),timeout=30).read(); a=cv2.imdecode(np.frombuffer(b,np.uint8),1)
        s=190/max(a.shape[:2]); a=cv2.resize(a,None,fx=s,fy=s)
    except Exception as e: a=np.zeros((190,190,3),np.uint8)
    c=np.zeros((210,190,3),np.uint8); c[:a.shape[0],:a.shape[1]]=a; cv2.putText(c,i[:26],(2,205),0,.36,(255,255,255),1,16); return c
with ThreadPoolExecutor(6) as e: o=list(e.map(f,I))
while len(o)%9: o.append(o[0]*0)
cv2.imwrite(sys.argv[1],np.vstack([np.hstack(o[i:i+9]) for i in range(0,len(o),9)]))
