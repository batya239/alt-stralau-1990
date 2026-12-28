import urllib.error,sys,json,urllib.request,urllib.parse,re,os,concurrent.futures as cf,time
# usage: commons.py outdir ; collects freely licensed photos of Stralau, small previews + metadata
out=sys.argv[1];os.makedirs(out,exist_ok=True);UA={"User-Agent":"model-research/1.0 (generic client)"}
def api(**k):
    time.sleep(1.5)
    for a in range(5):
        try:return _api(**k)
        except urllib.error.HTTPError as e:
            if e.code!=429:raise
            time.sleep(int(e.headers.get("Retry-After") or 15)+5)
    raise SystemExit("rate limited")
def _api(**k):
    k.update(action="query",format="json");return json.load(urllib.request.urlopen(urllib.request.Request("https://commons.wikimedia.org/w/api.php?"+urllib.parse.urlencode(k),headers=UA),timeout=40))
seen=set();files=set()
def cat(c,d):
    if c in seen or d>3 or re.search("Maps|stamps|Ships",c):return
    seen.add(c)
    for m in api(list="categorymembers",cmtitle=c,cmlimit=300)["query"]["categorymembers"]:
        t=m["title"]
        if t.startswith("Category:"):cat(t,d+1)
        elif re.search(r"\.(jpe?g|png)$",t,re.I):files.add(t)
cat("Category:Berlin-Stralau",0)
fl=sorted(files);meta=[]
for i in range(0,len(fl),40):
    r=api(titles="|".join(fl[i:i+40]),prop="imageinfo",iiprop="url|size|extmetadata",iiurlwidth=400)
    for p in r["query"]["pages"].values():
        ii=p["imageinfo"][0];e=ii.get("extmetadata",{});g=lambda k:re.sub("<[^>]+>","",str(e.get(k,{}).get("value","")))[:160]
        meta.append(dict(t=p["title"],url=ii["url"],th=ii.get("thumburl"),w=ii["width"],h=ii["height"],lic=g("LicenseShortName"),by=g("Artist"),date=g("DateTimeOriginal"),desc=g("ImageDescription")))
meta.sort(key=lambda m:m["t"]);json.dump(meta,open(out+"/meta.json","w"),ensure_ascii=False,indent=0)
for i,m in enumerate(meta):print(i,m["t"][5:90],m["w"],m["lic"],m["date"][:12],sep="|")
