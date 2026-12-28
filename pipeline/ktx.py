"""GPU-compressed copies (KTX2) of the textures and of the models that contain textures -> web/public/k/ and web/public/lite/k/.
Usage: python -I pipeline/ktx.py <root> <basisu program> [filter]. Colour and roughness use ETC1S (small), normal maps UASTC (clean relief)."""
import sys,os,io,json,glob,struct,subprocess,tempfile,hashlib,concurrent.futures as cf
from PIL import Image
R,BU=sys.argv[1:3];FI=sys.argv[3] if len(sys.argv)>3 else '';P=R+'/web/public/';TMP=tempfile.mkdtemp()
def enc(im,kind,flip,cap=2048):
    "kind: c colour, n normal, d data. Returns the ktx2 bytes"
    alpha='A' in im.getbands() and im.getchannel('A').getextrema()[0]<250;im=im.convert('RGBA' if alpha else 'RGB')
    k=min(1,cap/max(im.size));s=tuple(max(4,round(v*k/4)*4) for v in im.size)
    if s!=im.size:im=im.resize(s,Image.LANCZOS)
    n=hashlib.sha1(im.tobytes()+repr((im.size,kind,flip)).encode()).hexdigest();a,b=f'{TMP}/{n}.png',f'{TMP}/{n}.ktx2';im.save(a,compress_level=1)
    q=dict(c=['-q','235','-comp_level','2'],d=['-q','190','-comp_level','2','-linear'],n=['-uastc','-uastc_level','1','-uastc_rdo_l','2','-ktx2_zstandard_level','18','-linear'])[kind]
    r=subprocess.run([BU,'-ktx2','-mipmap',*(['-y_flip'] if flip else []),*q,'-file',a,'-output_file',b],capture_output=True,text=True)
    if not os.path.exists(b):raise RuntimeError(r.stdout[-400:]+r.stderr[-400:])
    d=open(b,'rb').read();os.remove(a);os.remove(b);return d
def put(p,d):os.makedirs(os.path.dirname(p),exist_ok=True);open(p,'wb').write(d)
def kinds(J):
    K={};t=lambda x,k:x and K.__setitem__(J['textures'][x['index']]['source'],k)
    for m in J.get('materials',[]):
        p=m.get('pbrMetallicRoughness',{});t(m.get('occlusionTexture'),'d');t(p.get('metallicRoughnessTexture'),'d');t(m.get('normalTexture'),'n');t(m.get('emissiveTexture'),'c');t(p.get('baseColorTexture'),'c')
        for e in m.get('extensions',{}).values():
            for k,v in e.items():
                if isinstance(v,dict) and 'index' in v:t(v,'c' if 'olor' in k or 'diffuse' in k else 'd')
    return K
def model(src,dst):
    d=open(src,'rb').read();base=os.path.dirname(src)
    if d[:4]==b'glTF':
        n=struct.unpack('<I',d[12:16])[0];J=json.loads(d[20:20+n]);B=d[28+n:]
    else:J=json.loads(d);assert len(J['buffers'])==1;B=open(base+'/'+J['buffers'][0].pop('uri'),'rb').read()
    if not J.get('images'):return
    K=kinds(J);V=J.get('bufferViews',[]);new={}
    for i,m in enumerate(J['images']):
        raw=B[V[m['bufferView']].get('byteOffset',0):][:V[m['bufferView']]['byteLength']] if 'bufferView' in m else open(base+'/'+m['uri'],'rb').read()
        if i in K:new[i]=enc(Image.open(io.BytesIO(raw)),K[i],False,1024 if 'lite' in src else 2048)
        else:new[i]=raw[:0]
    old={m['bufferView']:i for i,m in enumerate(J['images']) if 'bufferView' in m};out=bytearray()
    for i,v in enumerate(V):
        b=new[old[i]] if i in old else B[v.get('byteOffset',0):][:v['byteLength']]
        v['byteOffset']=len(out);v['byteLength']=max(1,len(b));v['buffer']=0;out+=b or b'\0';out+=b'\0'*(-len(out)%8)
    for i,m in enumerate(J['images']):
        if 'bufferView' not in m:m.pop('uri');m['bufferView']=len(V);V.append(dict(buffer=0,byteOffset=len(out),byteLength=max(1,len(new[i]))));out+=new[i] or b'\0';out+=b'\0'*(-len(out)%8)
        m['mimeType']='image/ktx2'
    for t in J['textures']:t['extensions']={'KHR_texture_basisu':{'source':t.pop('source')}}
    for k in('extensionsUsed','extensionsRequired'):J[k]=sorted({*J.get(k,[]),'KHR_texture_basisu'})
    J['buffers']=[dict(byteLength=len(out))];j=json.dumps(J,separators=(',',':')).encode();j+=b' '*(-len(j)%4)
    put(dst,struct.pack('<4sIIII',b'glTF',2,20+len(j)+8+len(out),len(j),0x4E4F534A)+j+struct.pack('<II',len(out),0x004E4942)+out);return dst
def tex(src,dst,kind):put(dst,enc(Image.open(src),kind,True));return dst
job=[]
for o in('','lite/'):
    for f in glob.glob(P+o+'ph/*/*.jpg'):
        r=os.path.relpath(f,P+o)
        if r.split('/')[1]!='m':job.append((tex,f,P+o+'k/'+r[:-3]+'ktx2',{'dif':'c','nor':'n','arm':'d'}[os.path.basename(f)[:3]]))
    for f in('ground.jpg','aerial1990.jpg'):job.append((tex,P+o+f,P+o+'k/'+f[:-3]+'ktx2','c'))
    for f in glob.glob(P+o+'models/*.glb')+glob.glob(P+o+'ph/m/*/*.gl[bt]*'):
        if 'kracht' not in f:job.append((model,f,P+o+'k/'+os.path.relpath(f,P+o).replace('.gltf','.glb')))
job=[j for j in job if FI in j[1]]
with cf.ThreadPoolExecutor(5) as X:
    F={X.submit(j[0],*j[1:]):j for j in job}
    for f in cf.as_completed(F):
        s,d=F[f][1:3]
        try:r=f.result();print(os.path.relpath(s,P),f'{os.path.getsize(s)/1e6:.2f} ->',f'{os.path.getsize(d)/1e6:.2f} MB' if r else 'no textures',flush=True)
        except Exception as e:print('FAIL',s,repr(e)[:300],flush=True)
