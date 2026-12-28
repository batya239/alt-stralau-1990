import sys,json,gzip,urllib.request,urllib.parse,concurrent.futures as cf
P=json.load(gzip.open(sys.argv[1]))
Q=sys.argv[2:]
def s(q):
    u="https://api.sketchfab.com/v3/search?"+urllib.parse.urlencode(dict(type="models",q=q,downloadable="true",count=24))
    out=[]
    for _ in range(3):
        try:r=json.load(urllib.request.urlopen(urllib.request.Request(u,headers={"User-Agent":"model-search/1.0"}),timeout=30))
        except Exception as e:return q,out+[str(e)]
        for m in r["results"]:
            if m["uid"] in P: out.append((m["uid"],m["name"][:48],m["faceCount"],(m.get("license")or{}).get("label"),m["likeCount"],m["user"]["username"]))
        u=r.get("next")
        if not u:break
    return q,out
with cf.ThreadPoolExecutor(5) as ex:
    for q,o in ex.map(s,Q):
        print("==",q)
        for x in o:print("  ",*x if isinstance(x,tuple) else [x],sep=" | ")
