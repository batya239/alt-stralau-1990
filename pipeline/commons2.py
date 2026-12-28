import json,urllib.request,urllib.parse,time,re,sys
U='https://commons.wikimedia.org/w/api.php?'; H={'User-Agent':'research-script/1.0'}
T=['Dorfkirche Stralau 1984.jpg','Dorfkirche Stralau 20030921.JPG','Berlin, Friedrichshain, Alt-Stralau, Werkstattgebaeude Stralauer Glashuette.jpg','Berlin, Friedrichshain, Alt-Stralau, Zentralbuero der Stralauer Glashuette 01.jpg','Berlin-Stralau Hüttenhäuser Alt-Stralau 46 Hinterhaus (FoP-Germany).jpg','Stralau Glasfabrik.jpg','New and old buildings at the beginning of Stralau.jpg','Alt-Stralau Dorfkirche Friedrichshain AMA fec (91).JPG']
r=json.load(urllib.request.urlopen(urllib.request.Request(U+urllib.parse.urlencode(dict(format='json',action='query',titles='|'.join('File:'+t for t in T),prop='imageinfo',iiprop='url|extmetadata',iiurlwidth=640)),headers=H),timeout=30))
for n,p in enumerate(r['query']['pages'].values()):
    i=p.get('imageinfo')
    if not i: print('missing',p['title']); continue
    i=i[0]; e=i['extmetadata']; c=lambda k:re.sub('<[^>]*>','',e.get(k,{}).get('value',''))[:60].strip(); print(f'9_{n}',p['title'],'|',c('LicenseShortName'),'|',c('DateTimeOriginal'),'|',c('Artist'))
    try: open(f'{sys.argv[1]}/9_{n}.jpg','wb').write(urllib.request.urlopen(urllib.request.Request(i['thumburl'],headers=H),timeout=30).read())
    except Exception as x: print('  dl',x)
    time.sleep(2)
