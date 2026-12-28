import json,sys,os,re,time,urllib.request,urllib.error
root=sys.argv[1];C=json.load(open(root+'/data/raw/commons/meta.json'))
ids=[int(x) for x in sys.argv[2].split(',')]
for i in ids:
    o=f'{root}/data/raw/commons/car/{i}.jpg'
    if os.path.exists(o) and os.path.getsize(o)>5000: continue
    c=C[i];u=re.sub(r'\?.*','',c['th']).replace('/500px-','/960px-') if c['w']>960 else re.sub(r'\?.*','',c['url'])
    for t in range(5):
        try:
            d=urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'photo-viewer/1.0'}),timeout=40).read();open(o,'wb').write(d);break
        except urllib.error.HTTPError as e:
            if e.code!=429: print(i,e.code,u);break
            time.sleep(6*(t+1))
        except Exception as e: print(i,e)
    else: print(i,'FAILED')
    time.sleep(.6)
print('have',len(os.listdir(root+'/data/raw/commons/car')))
