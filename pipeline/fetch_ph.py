"""CC0 assets from polyhaven.com -> web/public/ph"""
import json,urllib.request,os,sys
from concurrent.futures import ThreadPoolExecutor
O=sys.argv[1]; H={'User-Agent':'research-script/1.0'}
def get(u): return urllib.request.urlopen(urllib.request.Request(u,headers=H),timeout=90).read()
def save(u,p):
    os.makedirs(os.path.dirname(p),exist_ok=True)
    if not os.path.exists(p): b=get(u); open(p,'wb').write(b)
T=dict(red_bricks_04='2k',church_bricks_02='2k',church_bricks_03='2k',yellow_brick='2k',worn_mossy_plasterwall='2k',rough_plaster_broken='2k',grey_plaster_02='2k',plastered_wall_04='1k',weathered_plank_siding='1k',green_rough_planks='1k',corrugated_iron_02='1k',concrete_wall_007='1k',clay_roof_tiles_03='2k',grey_roof_tiles_02='1k',bitumen='1k',tarred_gravel='1k',cobblestone_square='2k',concrete_pavement='2k',leafy_grass='2k',gravel_ground_01='2k')
info={}
def tex(i):
    f=json.loads(get(f'https://api.polyhaven.com/files/{i}')); r=T[i]
    for ks,n in((('Diffuse','diffuse','diff','Color'),'diff'),(('nor_gl','Normal'),'nor'),(('arm','Rough'),'arm')):
        k=next((k for k in ks if k in f),None) or next((k for k in f if n=='diff' and ('diff' in k.lower() or 'col' in k.lower())),None)
        if not k: print(i,n,list(f)); continue
        save(f[k][r]['jpg']['url'],f'{O}/{i}/{n}.jpg')
    m=json.loads(get(f'https://api.polyhaven.com/info/{i}')); return i,(m.get('dimensions') or [2000])[0]/1000
def model(i):
    g=json.loads(get(f'https://api.polyhaven.com/files/{i}'))['gltf']['1k']['gltf']; save(g['url'],f'{O}/m/{i}/{i}.gltf')
    for k,v in g['include'].items(): save(v['url'],f'{O}/m/{i}/{k}')
def hdr():
    f=json.loads(get('https://api.polyhaven.com/files/kloofendal_48d_partly_cloudy_puresky')); save(f['hdri']['4k']['hdr']['url'],O+'/sky.hdr')
with ThreadPoolExecutor(6) as e:
    h=e.submit(hdr); ms=[e.submit(model,i) for i in('grass_medium_01','nettle_plant','dandelion_01','shrub_02')]
    for i,s in e.map(tex,T): info[i]=s
    h.result(); [m.result() for m in ms]
json.dump(info,open(O+'/sizes.json','w')); print(info)
