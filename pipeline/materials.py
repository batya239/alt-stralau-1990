"""List of everything used to make the model -> web/public/materials.json + small thumbnails in web/public/mat/.
Usage: .venv/bin/python -I pipeline/materials.py <root>   (run `node used.mjs` in web/ first if textures or models changed)
Facts come from SOURCES.md, data/*.md, photos.json and scene.json. A field that is not recorded there stays None and is
shown as "not recorded"; nothing is filled in by guessing. Every link in the notes must turn up in the list (checked at the end)."""
import json,re,sys,os,urllib.parse as up,cv2,numpy as np
R=sys.argv[1];rd=lambda p:open(f'{R}/{p}',encoding='utf8').read();js=lambda p:json.loads(rd(p))
SRC,P90,SOV,LIT=[rd(p) for p in('SOURCES.md','data/photos90s.md','data/photos_soviet.md','data/literature.md')]
PH,SC=js('web/public/photos.json'),js('web/public/scene.json');USED=set(js('data/work/assets_used.json'));T=f'{R}/web/public/mat';os.makedirs(T,exist_ok=True);made=set()
def thumb(src,k):
    a=cv2.imread(f'{R}/web/public/{src}',cv2.IMREAD_UNCHANGED if src.endswith('.hdr') else cv2.IMREAD_COLOR)
    if src.endswith('.hdr'):h=a.shape[0];a=a[int(h*.15):int(h*.55),:int(h*.8)];a=(a/(a+np.median(a))*255).clip(0,255).astype('u1')
    h,w=a.shape[:2]
    if w>3*h:a=a[:,:3*h]
    s=min(1,220/min(a.shape[:2]));a=cv2.resize(a,None,fx=s,fy=s,interpolation=cv2.INTER_AREA);h,w=a.shape[:2];x,y=max(0,(w-330)//2),max(0,(h-330)//2);cv2.imwrite(f'{T}/{k}.jpg',a[y:y+330,x:x+330],[1,82]);made.add(k+'.jpg');return f'mat/{k}.jpg'
def item(n,s,by=None,d=None,l=None,u=None,x='',t=None,skip=''):   # skip: letters of fields that make no sense for this item
    return dict(n=n,s=s,by=by,d=d,l=l,u=[u] if isinstance(u,str) else list(u or []),x=x,t=t,skip=skip)
rows=lambda txt,head:[[c.strip() for c in l.strip().strip('|').split('|')] for l in txt.split(head,1)[1].split('\n## ')[0].split('\n# ')[0].splitlines() if l.startswith('|') and not l.startswith('|---')][1:]
S,M=[],[];grp=lambda L,k,note,items:L.append(dict(k=k,note=note,items=items))
RR='rights reserved';CMN='https://commons.wikimedia.org/wiki/'
# ---------- 1 sources
photos={}
nm={b['id']:b['name'] for b in SC['buildings']}|{'memorial':'Karl Marx memorial'};cap=lambda s:s[0].upper()+s[1:]
for i,st in enumerate(PH['sets']):
    B=list(dict.fromkeys(cap(nm[k]) for k,v in PH['ids'].items() if v==i))
    for p in st['ph']:q=photos.setdefault(p['f'],(p,[]));q[1].extend(b for b in B if b not in q[1])
TEX={'91':'the carpet factory','48':'the school','97':'the glassworks office','99':'the bottle tower','164':'the palm kernel warehouse',**{k:'the memorial reliefs' for k in('160','161','162','163')}}
def ph(p,B):
    k=p['f'][:-4];x='Building: '+'; '.join(B)+'.'+(f' Also cut into a texture for {TEX[k]}.' if k in TEX else '')
    return item(p['c'] or B[0],'copied',p['by'],p['d'],p['l'],p['u'],x,thumb('photos/'+p['f'],'p_'+k))
air=[ph(p,B) for p,B in photos.values() if 'Interflug' in p['by']];ground=[ph(p,B) for p,B in photos.values() if 'Interflug' not in p['by']]
geo={r[0]:r for r in rows(SRC,'# Sources (all from Geoportal')};GP='https://gdi.berlin.de'
A9,A4=[v for k,v in geo.items() if k.startswith('Aerial')]
grp(S,'Aerial photos','The main evidence for where buildings stood and how high they were.',[
 item('Aerial photos of Berlin, scale 1:12,000','copied','Interflug / Geoportal Berlin',A9[2],A9[3],GP,'Four frames (13_205, 13_206, 14_90, 14_91). Outlines, heights and chimneys were measured on them; "1990 photo" in the panel shows one. The height of the sun suggests late May to July rather than 1 May.',thumb('aerial1990.jpg','aerial1990')),
 item('Aerial photos of Berlin, scale 1:12,500','data','BSF / Geoportal Berlin',A4[2],A4[3],GP,'Two frames (13_729, 13_730), used to check what still stood four years later.')]+air)
grp(S,'Maps and city data','Measured data. Most of it shows today, not 1990.',[
 *[item(n,'data','Geoportal Berlin',v[2],v[3]+(' (as recorded in SOURCES.md)' if 'not yet' in v[3] else ''),GP,x) for v,n,x in(
  (geo['LoD2 buildings'],'3D building survey (LoD2)','Shape of the buildings that still stand, and the city beyond the map edge.'),
  (geo['DGM1 terrain'],'Terrain model, 1 m grid (DGM1)','Height of the ground and the railway embankment today.'),
  (geo['ALKIS buildings, trees, monuments (WFS)'],'Land register: buildings, trees, monuments (ALKIS)','Outlines and addresses.'))],
 item('Street centre lines','data','OpenStreetMap contributors',None,'ODbL',None,'Compared with the 1990 aerial photo; streets not visible there were left out.')])
mon={}
for b in SC['buildings']:
    for u in b['sources']:
        if 'denkmaldatenbank' in u:mon.setdefault(u,[]).append(cap(b['name']))
grp(S,'Monument register','Official descriptions of listed buildings. Only facts were taken from the texts.',[item('; '.join(dict.fromkeys(v)),'read','Monument database of Berlin',None,None,u,'Object '+u.split('=')[-1]) for u,v in mon.items()])
grp(S,'Photos with an open licence, shown in the model','Click a building to see its photos in full size.',ground)
oth=[item(m['title'][:-4],'data',m['author'],m['date'],m['licence'],m['source'],m['shows']+'.') for m in js('data/raw/soviet/commons/meta.json') if up.unquote(m['source']) not in {up.unquote(p['u']) for p,_ in photos.values()}]
have={up.unquote(p['u']) for p,_ in photos.values()}|{CMN+'File:Dorfkirche_Stralau_1984.jpg'};look=[]
RW={r[0]:r for h in('## A. ','## B. ') for r in rows(P90,h)};ttl={'A2':'Railway bridge and carpet factory','A3':'Glassworks from the street','A4':'Glassworks before demolition','A5':'Weidner mortar works','A6':'Palm kernel warehouse from the shore','A7':'Village church in snow','A9':'Pedestrian tunnel, Kynaststrasse','A10':'Glassworks workshop: photos and drawings (PDF)','A11':'Glassworks workshop','A12':'Karl Marx memorial','B1':'Two blocks at Friedrich-Junge-Strasse','B2':'House pair on Stralau','B3':'Alt-Stralau street','B4':'Waterways research institute, interior (HB22220)','B5':'Engelhardt brewery, interior','B6':'District nursery, portraits in a greenhouse','B7':'Village church, interior','B8':'View from Rummelsburg bay','B9':'Osthafen harbour (two photos)'}
for k,r in RW.items():
    if k in('A1','A8') or not r[-1].startswith('Looked'):continue   # A1, A8 are in the carousel; "Caption" rows were never seen
    u=re.findall(r'https?://[^\s;)]+',r[1]);lic=r[3];x=re.sub(r'\*\*','',r[4]).strip()+'.';d=re.sub(r', in file name| per search extract','',r[2])
    if r[1].startswith('same page'):u=prev   # the same web page as the row above
    prev=u
    if k=='B9':u.append(u[0].replace('123923a.jpg','123923b.jpg'))
    if lic.startswith('CC'):l,by=lic.split(', ',1);oth.append(item(ttl[k],'data',by,d,l,u,x))
    else:
        by='ddrbildarchiv.de' if lic=='same' else re.sub(r'^\(c\) |, licence for sale','',lic);ids=re.search(r'ids? ([\d, ]+)|archive, ([\d, ]+)|ddrbildarchiv ([\d, ]+)',r[1])
        if ids:x+=' Archive nos. '+next(g for g in ids.groups() if g).strip(' ,')+'.'
        look.append(item(ttl[k],'looked',by,d,RR,u,x))
grp(S,'Other photos with an open licence','Studied as evidence, not shown in the model.',oth)
sb,la,rest={},{},[]
seen={x.split('#')[0] for i in look for x in i['u']}
for st in PH['sets']:
    for t,u in st['ln']:
        if 'fhxb_sfh' in u:
            m=re.search(r'p\. (\d+)(?: \((.*)\))?',t);q=sb.setdefault(int(m[1]),(u,[]));q[1].append(m[2]) if m[2] not in q[1] else 0
        elif 'landesarchiv' in u or 'stadtmuseum' in u:la.setdefault(u,t)
        elif u.split('#')[0] not in seen:rest.append((t,u))
BO='https://berlin.museum-digital.de/object/7384';url0=next(iter(sb.values()))[0].split('#')[0]
for r in rows(SOV,'Most photos are undated'):
    for p in re.findall(r'\d+',r[0]) if '-' not in r[0] else range(int(r[0].split('-')[0]),int(r[0].split('-')[1])+1):
        q=sb.setdefault(int(p),(f'{url0}#page={p}',[r[1]]))
grp(S,'Scrapbook "Halbinsel Stralau"','Kurt Bothe collected these photos from 1990 on; FHXB Museum, 102 pages. Most are undated: early to mid 1990s is an estimate. They were looked at only. What they show was drawn again by hand.',
 [item(f'Page {p}','looked','collected by Kurt Bothe, FHXB Museum (photographers not recorded)','undated, probably older than the 1990s' if p==94 else 'undated, early to mid 1990s (estimate)',RR,[u]+([BO] if p==min(sb) else []),'; '.join(cap(c) for c in v)+'.') for p,(u,v) in sorted(sb.items())])
LX={'2295':'F Rep. 290 (01) 0346603'}
def arch(t,u):
    d,_,n=t.partition(', ');n=re.sub(r' \((Landesarchiv|Stadtmuseum) Berlin\)','',n);L='Landesarchiv' in t;k=u.split('x')[-1]
    if not L:d,n=re.sub(r' \(.*','',d),'Village church'+(', from the Spree' if 'Spree' in t else '')
    return item(cap(n),'linked','Landesarchiv Berlin (photographer not recorded)' if L else 'Stadtmuseum Berlin (photographer not recorded)',d,RR,u,(LX.get(k,'F Rep. 290 (01), one of nos. 0406170-0406199')+'.') if L else 'Inventory no. '+u.split('/')[-1]+'.')
ar=[arch(t,u) for u,t in la.items()]+[item('Village church (nos. 1391509 and 1415033)','linked','Stadtmuseum Berlin (photographer not recorded)',None,RR,None,'The notes give 1957, 1973 and 1976 for all four church photos together, not for each one.'),
 item('Street scene and Karl Marx memorial (nos. 51279, 36595, 36598-36601)','linked','ddrbildarchiv.de','1972 and 1987',RR,None,'Found in the archive list. These images were not opened.')]
grp(S,'Photos in city archives','Found by the archive search and linked. Not copied, because the rights are reserved.',ar)
RX={'segelschule':('Sailing school Rummelsburg, exhibition PDF',RR),'hinz-':('hinz-architekten.de',RR),'buergerforum':(None,None),'humanistisch':('humanistisch.de',None)}
for t,u in rest:
    by,l=next(v for k,v in RX.items() if k in u);m=re.match(r'(\d{1,2} \w+ \d{4}|\d{4}), ',t);n=cap(t[m.end():] if m else t)
    look.append(item(n,'looked' if 'hinz' in u or 'buerger' in u else 'linked',by,m[1] if m else None,l,u,''))
look.append(item('Works railway in Kynaststrasse (two photos)','looked','K.-F. Seitz','1967',RR,'https://stralau.in-berlin.de/blog/index.php?s=glaswerk','Rails in a strip of setts, asphalt beside, brick wall below the railway. Page of 25 February 2010.'))
grp(S,'Photos elsewhere, rights reserved','Looked at or linked only. No pixels from these photos are in the model.',look)
D=lambda n,by,d,u,x,l=None:item(n,'read',by,d,l,u,x)
grp(S,'Archives, documents and websites','Only facts were taken from these.',[
 D('East Berlin trade register, C Rep. 304 no. 3','Landesarchiv Berlin','entries 1952-1990',None,'Inland shipping companies at Alt-Stralau 55-58 (110-15-10, -1469, -1603).'),
 D('Directory of 1988',None,'1988',None,'Agrees with the trade register about Alt-Stralau 55-58.'),
 D('Project record INBAT','CORDIS (EU project database)','2001',None,'Deutsche Binnenreederei still listed at the address.'),
 D('District planning document',None,'2011','https://politik-bei-uns.de/file/562352361ae6a04ac42c87ed','Bahrfeldtstrasse 36 was built in 1989.'),
 D('Street names in 1990','Kauperts; German Wikipedia',None,None,'Which streets had their present names in 1990.'),
 D('Goldenes Haus: storeys then and now','heinze.de; berlin-visavis.de',None,None,'Eight storeys in 1990, three added later.'),
 D('Kindergarten building','casa-ingenieure.de',None,None,'Two-storey masonry building of the 1950s.'),
 D('Works railway in Kynaststrasse','stralau.in-berlin.de','25 February 2010','https://stralau.in-berlin.de/blog/index.php?s=glaswerk','Rails lay in the paving until 2009.'),
 D('Two glassworks chimneys','luise-berlin.de','describes 2000','http://www.luise-berlin.de/bms/bmstxt00/0002proc.htm','About 60 m high, still there in 2000. Used to check the measured heights.'),
 D('Closed children\'s home, Alt-Stralau 34','former inmates, on fhzz.de',None,'https://fhzz.de/durchgangsheim-alt-stralau/','Barred windows. Personal memories, not verified; the pattern of the bars is assumed.'),
 D('Closed children\'s home, Alt-Stralau 34','former inmates, on buergerforum-stralau.de',None,None,'Barred windows, as above.'),
 D('Memories of the 1980s on Stralau','Erhard Weinholz, fhzz.de',None,'https://fhzz.de/erinnerung-an-stralau/','Few cars, potholes, crumbling plaster. Works were dirty and in use, not abandoned.'),
 D('Squat at Alt-Stralau 46','taz; berlin-besetzt.de no. 265','12 January 1996 (taz)',None,'Partly empty for years, squatted from 1994 or 1995.')])
# books: written out by hand from data/literature.md; "S" there = only reported by another source
B=lambda n,by,d,u=None,x='':item(n,'book',by,d,None,u,x,skip='l');Z=lambda n,by,d,u=None,x='':item(n,'unseen',by,d,None,u,x,skip='l')
grp(S,'Books and stories about Stralau: German','Background reading. Except for the leads listed under documents, nothing in the model comes from these books, and no text was copied.',[
 B('Letter to Bettina','Achim von Arnim','5 September 1809','http://www.textkritik.de/bka/dokumente/dok_b/betz.htm'),
 B('Der Stralauer Fischzug, im Jahre 1806 (poem)','Achim von Arnim','1806 (in the title)','https://www.volksliederarchiv.de/hoch-will-ich-den-koenig-preisen-stralauer-fischzug-1806/'),
 B('Der Strahlower Fischzug (folk play)','Julius von Voss','1822','https://digital.zlb.de/viewer/api/v1/records/14195962/files/source/Voss.pdf'),
 B('Letter to his father','Karl Marx','November 1837','http://www.zeno.org/Philosophie/M/Marx,+Karl/Brief+an+den+Vater'),
 B("L'Adultera, chapters 8-9",'Theodor Fontane','1882'),B('Irrungen, Wirrungen, chapter 3','Theodor Fontane','1888'),
 B('Der Stechlin (Liebesinsel)','Theodor Fontane',None),B('Effi Briest, Stine, Die Poggenpuhls, Meine Kinderjahre','Theodor Fontane',None,None,'Brief mentions.'),
 B('Das Vermaechtnis des Inka','Karl May',None,'https://www.karl-may-gesellschaft.de/kmg/pinnwand/kmgnachr/137/index.htm','Read as quoted there.'),
 B('Die Nebelkraehe','Zille',None,'https://www.diegeschichteberlins.de/geschichteberlins/persoenlichkeiten/persoenlichkeitenot/398-kuenstlerfamilie-tuebbecke.html','Long excerpt.'),
 B('Berlin Alexanderplatz','Doeblin','1929',None,'Excerpt; a pun only.'),
 B('Essay on Berlin waterways','Groeschner','2020','https://kultur-mitte.de/blog/2020/09/15/berliner-wasserstrassen/'),
 B('Sonja: "negativ-dekadent", chapter on the closed home','Kettelhake','2014','https://www.wandel.kulturring.berlin/neu/papillon-auf-alt-stralau','Read as quoted there.'),
 B('Short mentions','Geibel, Kuhn, Moritz, Kretzer, Glassbrenner',None),Z('Titles not recorded','Temming (2014); Helmut Meyer (East German children\'s book)',None)])
grp(S,'Books and stories about Stralau: English','',[
 B('Letter to his father, in English','Karl Marx','1837','https://www.marxists.org/archive/marx/works/1837-pre/letters/37_11_10.htm'),B('Biography of Marx','Mehring',None),
 B('Trials and Tribulations','Theodor Fontane',None,'https://archive.org/details/TrialsAndTribulations'),
 B('The Self-Made Man','Kloeden','1876','https://archive.org/details/selfmademanautob00klde'),B('The Story of My Life','Ebers','1893','https://www.gutenberg.org/ebooks/5599'),
 B('Berlin under the New Empire','Vizetelly','1879',None,'One line on the festival.'),B('Metropolis','Kerr','2019','https://prhinternationalsales.com/book/?isbn=9780735218901'),
 B('Travel guides','Bradshaw; Baedeker','Baedeker: 1912 and 1923; Bradshaw: not recorded'),
 Z('One Day a Year','Christa Wolf',None),Z('Travel guide','Grieben','1867'),Z('Der Klang der Familie',None,None)])
grp(S,'Books and stories about Stralau: Russian','',[
 B('Letters of Marx and Heinrich Marx, vol. 40','Karl Marx; Heinrich Marx','1837','https://marxism-leninism.info/marx_engels/40.htm'),
 B('Karl Marx (biographical fiction)','Serebryakova',None,'https://sv-scena.ru/Buki/Karl-Marks.html'),
 B('Istoriya s fotografiey, on the Dnieper Flotilla in 1945','Kachuk','2016','https://csdfmuseum.ru/articles/202'),Z('Memoir','General Rosly','1983'),
 B('The Buchholz Family, in Russian','Stinde','1886'),B('Thriller (title not recorded)','Revzin','2020'),Z('Works not named in the notes','Mehring; Doeblin',None),
 B('Essay reconstructing 1985','Koshman','2024','https://schon.berlin/feature/2024/05/23/fridrihshayn-kotorogo-net','A later reconstruction, not an eyewitness.')])
# ---------- 2 textures and models
PHL,PHB='CC0','Poly Haven (artist not recorded)';PHU='https://polyhaven.com';nice=lambda k:cap(re.sub(r'_0*(\d+)$',r' \1',k).replace('_',' '))
WH=dict(gravel_concrete_03='Washed concrete and pebble-dash panels',bitumen='Dark flat roofs',brown_mud_03='Bare soil',church_bricks_02='Church tower and some brick walls',church_bricks_03='Fieldstone and brick of the church',clay_roof_tiles_03='Tiled roofs',cobblestone_square='Setts in gutters and side streets',concrete_pavement='Pavement slabs',concrete_wall_007='Concrete walls, posts and light roofs',corrugated_iron_02='Metal walls',gravel_ground_01='Gravel and dirt',green_rough_planks='Green wooden walls and fences',grey_plaster_02='Brown and grey render',grey_roof_tiles_02='Slate roofs',leafy_grass='Grass on the ground',plastered_wall_04='Light and ochre render, fire walls',red_bricks_04='Brick walls',rubble='Rubble on the ground',tarred_gravel='Grey flat roofs',weathered_plank_siding='Wooden walls and fences',worn_asphalt='Carriageways',worn_mossy_plasterwall='Grey weathered render',yellow_brick='Yellow brick walls')
tx=sorted({u.split('/')[1] for u in USED if re.match(r'ph/[^/]+/diff',u)});assert set(tx)==set(WH),set(tx)^set(WH)
grp(M,'Surface textures','Scans of real surfaces from other places, chosen because they look plausible. They are not evidence about Stralau.',[item(nice(k),'generic',PHB,None,PHL,PHU,WH[k]+f'. File: {k}.',thumb(f'ph/{k}/diff.jpg','t_'+k)) for k in tx])
SKY={'ph/sky2.hdr':'wasteland_clouds_puresky','ph/sky.hdr':'kloofendal_48d_partly_cloudy_puresky'}
grp(M,'Sky','The weather and the time of day (about 18:45) are invented.',[item(nice(SKY[k]),'generic',PHB,None,PHL,PHU,f'Also lights the scene. File: {k[3:]}.',thumb(k,'sky')) for k in sorted(USED) if k in SKY])
tiles={u[4:-4] if 'marx' in u else u[4:-6] for u in USED if re.match(r'fac/(\w+_c|marx_\w)\.jpg',u)}
com=re.findall(r'^- (\d+)\.jpg: (.+?), (CC [^,]+), (.+?), (https\S+)$',SRC,re.M);C={k:(by,d,l,u) for k,by,l,d,u in com};fac=lambda k:thumb(f'fac/{k}.jpg' if k.startswith('marx') else f'fac/{k}_c.jpg','f_'+k)
real=dict(ca_full=('91','Carpet factory, full height','Also borrowed for other brick halls.'),ca_up=('91','Carpet factory, upper floor','Also borrowed for other brick halls.'),ca_gnd=('91','Carpet factory, ground floor','Also borrowed for other brick halls.'),sc_full=('48','School',''),sc_bar=('48','School with window bars','The bars were drawn on by hand from the memories of former inmates; pattern assumed.'),of_full=('97','Glassworks office',''),bt_slit=('99','Bottle tower',''),bt_band=('99','Bottle tower, north wing',''),pk_full=('164','Palm kernel warehouse',''),marx_a=('161','Memorial relief',''),marx_b=('163','Memorial relief',''),marx_c=('162','Memorial, portrait side',''),marx_d=('160','Memorial, rear side',''))
grp(M,'Facades from photos of the building itself','Cut from later photos (2009-2018), so boarded windows and wear may be younger than 1990. Under the share-alike terms these textures keep the licence of the photo.',[item(n,'real',C[k][0],C[k][1]+' (photo)',C[k][2],C[k][3],x,fac(f)) for f,(k,n,x) in real.items() if f in tiles])
SK={m[4]:(m[1],m[2],m[3]+m[4]) for m in re.finditer(r'^- "(.+)" by (.+?), CC Attribution, (https://sketchfab\S+-)([0-9a-f]{32})$',SRC,re.M)};CA='CC Attribution'
def scan(uid):return next(v for k,v in SK.items() if k.startswith(uid))
bor=dict(ten_up='4101',ten_gnd='4101',ten_base='4101',pl_up='b380',pl_top='b380',pl_gnd='b380',pl_wall='b380',fa_gnd='4a31',fa_gable='4a31',fa_wall='4a31',win_up='6a41',ar_up='18a4',lo='587b');bn=dict(ten_up='Tenement, upper floor',ten_gnd='Tenement, ground floor with gate',ten_base='Tenement, base',pl_up='Works building, upper floor',pl_top='Works building, top floor',pl_gnd='Works building, ground floor',pl_wall='Works building, blank wall',fa_gnd='Brick factory, ground floor',fa_gable='Brick factory, gable',fa_wall='Brick factory, blank wall',win_up='Brick building with steel windows',ar_up='Rendered house, upper floor',lo='Low house')
grp(M,'Facades borrowed from other real buildings','These walls stand somewhere else. They dress tenements, halls and small houses in Stralau for which no usable photo was found.',[item(bn[k],'generic',scan(v)[1],None,CA,scan(v)[2],f'Cut from the scan "{scan(v)[0]}".',fac(k)) for k,v in bor.items() if k in tiles])
SBK='Drawn from what the scrapbook page shows';drawn=dict(gw_band=('Glassworks main block, upper floors',SBK+' (p. 95).'),gw_gnd=('Glassworks main block, ground floor',SBK+' (p. 95).'),gw_end=('Glassworks main block, end wall',SBK+' (p. 95).'),gold=('Goldenes Haus, bronze panels',SBK.replace('page shows','pages show')+' (p. 52-53).'),shaft=('Concrete shaft wall','Light shaft of the Goldenes Haus (p. 52-53); also used on the office slab.'),slab=('Office slab, Alt-Stralau 55-58','Invented. No photo of these walls was found.'),fas_up=('Waterways institute, upper floors','Drawn from photos of 2012 on Commons.'),fas_gnd=('Waterways institute, ground floor','Drawn from photos of 2012 on Commons.'),villa=('Protzen villa, street front','Drawn from the photo of January 1974; hidden parts guessed.'),villa_side=('Protzen villa, side','Drawn from the photo of January 1974; hidden parts guessed.'),b46=('Alt-Stralau 46','Drawn from a photo of 1975 and scrapbook p. 61.'),weidner=('Gustav Weidner building',SBK+' (p. 53).'),gr10=('Alt-Stralau 10, ground floor',SBK.replace('page shows','pages show')+' (p. 53, 81, 82).'),gr11=('Alt-Stralau 11, ground floor',SBK.replace('page shows','pages show')+' (p. 53, 81, 82).'),gr12=('Alt-Stralau 12, ground floor',SBK.replace('page shows','pages show')+' (p. 53, 81, 82).'),kita_st=('Kindergarten, street side','Drawn from pictures taken before the 2015 renovation and scrapbook p. 94; colours in 1990 assumed.'),kita_gd=('Kindergarten, garden side','Drawn from pictures taken before the 2015 renovation and scrapbook p. 94; colours in 1990 assumed.'),kita_end=('Kindergarten, end wall','Guessed; colours as on the other sides.'),wtz=('Bahrfeldtstrasse 36','Drawn from a photo of 2011; whether it was blue in 1990 is not certain.'))
un=tiles-set(real)-set(bor)-set(drawn);assert not un,un
grp(M,'Facades drawn by hand','Drawn by a script for this model, on top of the Poly Haven surfaces above. No pixels from rights-reserved photos are used.',[item(n,'invented' if k in('slab','kita_end') else 'drawn','made for this model (facades_soviet.py)',None,None,None,x,fac(k),'d') for k,(n,x) in drawn.items() if k in tiles])
glb=dict(trabant='b250',trabant2='9b3c',vaz2106='a73b',vaz2104='ba56',multicar='b780',zastava='32c0',golf='c9f4',kadett='ebfc',wreck='c39a',izh='b978',bin='e915',bike='5773',bike2='1795',rowboat='3e90',bricks='d2bf');gx=dict(trabant='The number plate is made up.',wreck='Placed as a wreck.',izh='Placed as a wreck.')
gl=sorted(u[7:-4] for u in USED if u.startswith('models/') and 'kracht' not in u and '/b/' not in u);assert set(gl)<=set(glb),gl
grp(M,'Vehicles and props (Sketchfab)','Where they stand is invented. The cars were repainted for the model.',[item(scan(glb[k])[0],'generic',scan(glb[k])[1],None,CA,scan(glb[k])[2],(gx.get(k,'')+f' File: {k}.glb.').strip()) for k in glb if k in gl])
pm=sorted({u.split('/')[2] for u in USED if u.startswith('ph/m/')});pt=lambda k:next(u for u in sorted(USED) if u.startswith(f'ph/m/{k}/') and 'diff' in u)
grp(M,'Plants and props (Poly Haven)','Generic models; where they stand is invented. The picture shows the surface texture of the model.',[item(nice(k),'generic',PHB,None,PHL,PHU,f'File: {k}.',thumb(pt(k),'m_'+k)) for k in pm])
own=lambda n,s,x,t=None,l=None,u=None,by='made for this model',sk='d':item(n,s,by,None,l,u,x,t,sk)
grp(M,'Made by script for this model','',[
 own('Buildings, modelled in Blender','mixed','All 220 buildings. Shapes follow photos, surveys and the 1990 aerial photo; 154 works halls and small buildings are known only from that aerial photo, so their walls are invented. Click a building to see what its look is based on. Files: kracht.glb and the folder b.'),
 own('Trees','mixed','Position and size come from the 1990 aerial photo; species and shape are invented. Generated with ez-tree.',None,'MIT','https://dgreenheck.github.io/ez-tree/','ez-tree by Daniel Greenheck'),
 own('Ground picture','mixed','Grass and bare soil follow the brightness of the 1990 aerial photo (DL-DE Zero 2.0); the colours are invented, because the photo is black and white.',thumb('ground.jpg','ground')),
 own('Signs, shop names and roof letters','mixed','Drawn after the scrapbook photos and other evidence; exact places are approximate.'),
 own('Grass, wires, lamps, fences, puddles, dirt, curtains','invented','Shaped or scattered by the page itself. Number and place are invented.'),
 own('Bounced light','mixed','Ray-traced from the model itself.'),
 own('Contact shadows','mixed','Drawn by n8ao. SOURCES.md records CC0; the installed package file says ISC.',None,'CC0 or ISC (records disagree)','https://github.com/N8python/n8ao',by='n8ao (author not recorded)')])
# ---------- checks and output
J=dict(tabs=[dict(k='Sources',groups=S),dict(k='Textures & models',groups=M)]);[i.update(skip=i['skip']+'d') for g in M for i in g['items'] if not i['d']];al=[(g['k'],i) for t in J['tabs'] for g in t['groups'] for i in g['items']];norm=lambda u:up.unquote(u).split('#')[0].rstrip('/.,')
L={norm(u) for _,i in al for u in i['u']}
for n,txt in(('SOURCES',SRC),('photos90s',P90),('photos_soviet',SOV),('literature',LIT)):
    for u in sorted({norm(x) for x in re.findall(r'https?://[^\s|;]+?(?=\)[,\s:.]|[\s|;]|\)?$)',txt,re.M)}-L):print('link in',n,'but not in the list (lead, unopened page or unplaced model?):',u)
F=dict(by='author',d='date',l='licence',u='link');sk0={}
for t in J['tabs']:
    print('==',t['k'],sum(len(g['items']) for g in t['groups']))
    for g in t['groups']:
        mis={F[k]:[i['n'] for i in g['items'] if not i[k] and k not in i['skip']] for k in('by','l','d','u')};print(f"{len(g['items']):4} {g['k']}",{k:(len(v) if len(v)==len(g['items']) or len(v)>6 else v) for k,v in mis.items() if v})
for f in set(os.listdir(T))-made:os.remove(f'{T}/{f}')   # thumbnails of items that are gone
for _,i in al:
    for k in[k for k,v in i.items() if v in('',None,[]) and k in('x','t','skip')]:del i[k]
json.dump(J,open(f'{R}/web/public/materials.json','w'),ensure_ascii=False,separators=(',',':'));print(len(made),'thumbnails',sum(os.path.getsize(f'{T}/{f}') for f in made)//1024,'KB')
