import sys,json,gzip,urllib.request,os,concurrent.futures as cf
P=json.load(gzip.open(sys.argv[1]));out=sys.argv[2]
def g(u):
    f=f"{out}/{u}.glb"
    if not os.path.exists(f):
        try:
            d=urllib.request.urlopen("https://huggingface.co/datasets/allenai/objaverse/resolve/main/"+P[u],timeout=240).read();open(f,"wb").write(d)
        except Exception as e:return u,str(e)
    m=json.load(urllib.request.urlopen(urllib.request.Request("https://api.sketchfab.com/v3/models/"+u,headers={"User-Agent":"model-search/1.0"}),timeout=30))
    json.dump(dict(uid=u,name=m["name"],author=m["user"]["displayName"],licence=m["license"]["label"],url=m["viewerUrl"]),open(f"{out}/{u}.json","w"))
    return u,m["name"],m["license"]["label"],round(os.path.getsize(f)/1e6,1)
with cf.ThreadPoolExecutor(6) as ex:
    for r in ex.map(g,sys.argv[3:]):print(*r)
