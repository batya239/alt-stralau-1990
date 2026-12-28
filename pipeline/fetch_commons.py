import json,sys,urllib.request,urllib.error,time,os
M=json.load(open(sys.argv[1]));out=sys.argv[2];w=sys.argv[3];os.makedirs(out,exist_ok=True)
for i in map(int,sys.argv[4:]):
    f=f"{out}/{i}.jpg"
    if os.path.exists(f):continue
    m=M[i];u=(m["th"] or m["url"]).replace("/400px-","/%spx-"%w) if m["w"]>int(w) else m["url"]
    for a in range(4):
        try:open(f+".t","wb").write(urllib.request.urlopen(urllib.request.Request(u,headers={"User-Agent":"model-research/1.0 (generic client)"}),timeout=60).read());os.replace(f+".t",f);break
        except urllib.error.HTTPError as e:
            if e.code!=429:print(i,e.code,u);break
            time.sleep(int(e.headers.get("Retry-After") or 10)+3)
    time.sleep(.7)
