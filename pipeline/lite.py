"""Small copies of the big files for phones -> web/public/lite/ (same paths as in web/public/). Usage: python -I pipeline/lite.py <root>
Run again after changing textures, sky, light or models; then `node loadlist.mjs` in web/. Models need npx (gltf-transform)."""
import sys,os,json,glob,subprocess,concurrent.futures as cf
import numpy as np,cv2
from PIL import Image
P=sys.argv[1]+'/web/public/';O=P+'lite/';GT=['npx','--yes','@gltf-transform/cli@4.2.1']
used=json.load(open(sys.argv[1]+'/web/src/loadlist.json'))
def out(p):os.makedirs(os.path.dirname(O+p),exist_ok=True);return O+p
def img(p,n,q=80):
    a=Image.open(P+p);k=n/max(a.size)
    if k<1:a=a.resize((round(a.width*k),round(a.height*k)),Image.LANCZOS)
    a.save(out(p),**(dict(quality=q,optimize=True) if p.endswith('jpg') else dict(optimize=True)))
for f in glob.glob(P+'ph/*/*.jpg'):
    p=os.path.relpath(f,P)
    if p.split('/')[1]!='m':img(p,768 if 'diff' in p else 512)
for f in glob.glob(P+'fac/*.*g'):img(os.path.relpath(f,P),512)
for p,n in(('ground.jpg',2048),('aerial1990.jpg',2048)):img(p,n)
# sky: RGBE file, averaged down to 1024 x 512
a=cv2.imread(P+'ph/sky2.hdr',cv2.IMREAD_UNCHANGED);cv2.imwrite(out('ph/sky2.hdr'),cv2.resize(a,(1024,512),interpolation=cv2.INTER_AREA))
# light probes: half the resolution along the ground
J=json.load(open(P+'gi.json'));b=np.fromfile(P+'gi.bin','<f2').reshape(3,J['nl'],J['nz'],J['nx'],4).astype('f4')
b=(b[:,:,::2,::2]+b[:,:,1::2,::2]+b[:,:,::2,1::2]+b[:,:,1::2,1::2])/4;b.astype('<f2').tofile(out('gi.bin'));J.update(nx=J['nx']//2,nz=J['nz']//2,s=J['s']*2);json.dump(J,open(out('gi.json'),'w'))
# cars and props: fewer triangles, small pictures, Draco; names stay because cars.js looks materials up by name
def model(p):
    o=out(p[:-5]+'.glb' if p.endswith('gltf') else p);t=o+'.tmp.glb';s=0.35 if os.path.getsize(P+p)>1.5e6 else .6
    for c in(['weld',P+p,t],['simplify',t,t,'--ratio',str(s),'--error','0.002'],['resize',t,t,'--width','512','--height','512'],['draco',t,o]):
        r=subprocess.run(GT+c,capture_output=True,text=True)
        if r.returncode:return p+' FAILED '+c[0]+' '+(r.stderr or r.stdout)[-300:]
    os.remove(t);return f'{p} {os.path.getsize(P+p)/1e6:.1f} -> {os.path.getsize(o)/1e6:.2f} MB'
L=[k[1:] for k in used if (k.startswith('/models/') and k.count('/')==2 and k.endswith('.glb') and 'kracht' not in k) or k.endswith('.gltf')]
subprocess.run(GT+['--version'],capture_output=True)
with cf.ThreadPoolExecutor(6) as ex:
    for r in ex.map(model,L):print(r)
print('total',round(sum(os.path.getsize(f) for f in glob.glob(O+'**',recursive=True) if os.path.isfile(f))/1e6,1),'MB')
