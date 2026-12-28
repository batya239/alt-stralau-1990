# Building photos for the click panel: writes web/public/photos/*.jpg and web/public/photos.json. Usage: photos.py <root>
import cv2,json,sys,os,re,glob,urllib.parse as up
r=sys.argv[1];C=json.load(open(r+'/data/raw/commons/meta.json'));O=r+'/web/public/photos';os.makedirs(O,exist_ok=True)
B='Photo of a public information board; original date not given'
MS={m['file']:m for m in json.load(open(r+'/data/raw/soviet/commons/meta.json'))}
P90=r+'/data/raw/photos90s/';RB='https://commons.wikimedia.org/wiki/File:'
KG='https://gdi.berlin.de/data/luftbild_1990_12/pictures/1990_12_'
X={'ka1':('kita/aerial1990_14_90_kita_x5.jpg','1 May 1990','From above: four street dormers and one long garden dormer','Interflug / Geoportal Berlin','DL-DE Zero 2.0',KG+'14_90_pan.jpg',None),
'ka2':('kita/aerial1990_13_206_kita_x5.jpg','1 May 1990','From above, with the garden and paths','Interflug / Geoportal Berlin','DL-DE Zero 2.0',KG+'13_206_pan.jpg',None),
'kb':('kita/Berlin-Friedrichshain_Bahrfeldtstrasse_2011.jpg','16 April 2011','Bahrfeldtstrasse: no. 2 on the right, no. 36 with blue windows on the left','Assenmacher','CC BY-SA 3.0',RB+'Berlin-Friedrichshain_Bahrfeldtstraße.jpg',None),
'rb91':('ringbahn_bridge_1991*','13 May 1991','Factory gable and chimney seen from the railway (cropped)','Roehrensee','CC BY-SA 4.0',RB+'Ringbahnbrücke_Oberspree_910513.jpg',(.80,.25,1,.75)),
's74':('museums/W7JG5M3P4O.jpg','January 1974','Training workshop, villa and coach house from the street','Industriesalon Schöneweide','CC BY-SA 4.0','https://berlin.museum-digital.de/index.php?t=objekt&oges=60912',(.095,.122,.905,.878)),
**{k:('commons/'+f,d,c,by,'CC BY-SA 3.0 DE','https://commons.wikimedia.org/wiki/File:Bundesarchiv_Bild_183-'+u,None) for k,f,d,c,by,u in(
 ('b75','treptow_harbour_1975*','23 March 1975','Both blocks behind the boats in Treptow harbour','Bundesarchiv / Kutscher','P0323-0002'),
 ('b56','treptow_harbour_1956*','31 January 1956','Both blocks from Treptow harbour','Bundesarchiv / Krueger','36001-0007'),
 ('b51','stralauer_bruecke_1951_view_to*','27 July 1951','Factory gable at the left edge, behind the old wooden bridge (match inferred)','Bundesarchiv / Schmidtke','11524-0001'),
 ('b80','treptow_harbour_1980*','28 September 1980','Church spire above the trees, from Treptow harbour','Bundesarchiv','W0928-0011'))},
'fas16':('FAS*HB22216*','1970s, per archive','Drilling rig in the institute yard','Bundesanstalt für Wasserbau','CC BY 4.0','https://commons.wikimedia.org/wiki/Category:Forschungsanstalt_für_Schifffahrt,_Wasser-_und_Grundbau_Berlin',None),
'fas17':('FAS*HB22217*','1970s, per archive','Institute van in front of the hall','Bundesanstalt für Wasserbau','CC BY 4.0','https://commons.wikimedia.org/wiki/Category:Forschungsanstalt_für_Schifffahrt,_Wasser-_und_Grundbau_Berlin',None)}
SB='https://fhxb-museum.de/xmap/media/sammlung_heimatmuseum_friedrichshain/scrapbooks__fotoalben__fotosammlungen___friedrichshain/text/fhxb_sfh_029_72_geschwaerzt_kl.pdf#page='
K=lambda *p:[(f'Early 1990s scrapbook, p. {i} ({t})',SB+str(i)) for i,t in p]   # Kurt Bothe, FHXB Museum: rights reserved, linked only
LAB='https://www.landesarchiv-berlin.findbuch.net/php/view.php?link=46205265702e203239302028303129x'   # rights reserved, linked only
A=lambda *p:[(f'{d}, {t} (Landesarchiv Berlin)',LAB+i) for i,d,t in p];DB='https://www.ddrbildarchiv.de/info/ddr/'
# group: ids, note, [(photo, date override or None, caption)], [(link text, url)]  -- photos nearest to 1990 first
G=[
(['t32','t200'],'',[('s74',0,0),(517,0,'Villa, before renovation'),(516,0,'Coach house')],[]),
(['t29'],'',[],K((95,'main block, street front'))),
(['t201'],'',[],K((53,'Weidner front'))),
(['s845'],'',[],K((81,'doors'),(82,'gates'))),(['s755'],'',[],K((81,'doors'),(82,'gates'))),(['s894'],'',[],K((53,'pub "Alt Stralau"'),(82,'doors and gates'))),
(['s599','s602'],'Today the Spreegold flats, rebuilt with three more floors.',[],K((52,'"Berlin Kosmetik VEB"'),(53,'behind the car park sign'))+A(('4150','5 September 2000','behind Bahrfeldtstrasse 2'))),
*[(b,n,p,K((67,'nos. 10-14, and the door of no. 12'),(74,'no. 14 left, blank end wall of no. 3 right'))+A(('22142','5 September 2000','Krachtstrasse'),('22143','5 September 2000','Krachtstrasse'),('22144','5 September 2000','Krachtstrasse'))) for b,n,p in((['s895','s869','s878'],'The 2008 photo was taken after renovation. In the early 1990s the render was dark and crumbling.',[(311,0,'Nos. 14 to 10, renovated')]),(['s945','s1040'],'No photo of this street front was found. It is modelled like the houses opposite.',[]))],
(['t44'],'',[],K((74,'white cabin on the right'))),
(['s962'],'No ground-level photo from the 1990s was found. The scrapbook photo is undated, probably older, and matched by the shape of the building.',[('ka1',0,0),('ka2',0,0)],[('Undated older photo in the scrapbook, p. 94 (garden front in snow)',SB+'94'),('Before and after the 2015 renovation (architect)','http://web.archive.org/web/20160331070724/http://hinz-architekten.de/portfolio/dachausbau-kita-stralau/'),('Today (operator)','https://humanistisch.de/kitas/kitas-berlin-brandenburg/kita-bahrfeldtstrasse/')]),
(['s830','s831','s834','s835'],'',[('kb',0,0)],[]),
(['s736'],'',[('kb',0,0)],A(('4150','5 September 2000','Bahrfeldtstrasse 2, unrenovated'))),
(['t34'],'Seat of the East German inland shipping company, Alt-Stralau 55-58; a separate address from the Goldenes Haus (no. 53, today Spreegold). Which building on the site carried the name is inferred. Only its sign was photographed.',[],K((53,'sign of the Haus der Binnenschiffahrt'))),
(['t31'],'',[('s74',0,0),('rb91',0,0),(91,0,'Yard side, windows broken'),(93,0,'Yard side and chimney'),(92,0,'From across the cleared site'),(87,0,'Gable and chimney'),(127,0,'Yard side, overgrown'),('b51',0,0)],[]+[]),
(['s40','s127'],'',[(97,0,'Long side, windows boarded up'),(96,0,'Entrance tower'),(134,0,'Long side'),(135,0,'From across the cleared site')],[('1996, glassworks with this office behind','https://fhzz.de/erinnerung-an-stralau/')]+K((93,'office and gatehouse'))),
(['t2'],'',[(95,0,'During site clearance'),(133,0,'Long side'),(131,0,'Open ground floor'),(132,0,'Open ground floor')],[('1999-2000, architect\'s photos and drawings (PDF)','https://steiner.ag/wp-content/uploads/2000/06/220412-Glasfabrik-Stralau-Umnutzung-und-Ausstellung-A3-1.pdf')]+A(('2310','5 September 2000','cleared glassworks site'))),
(['t4'],'Taken inside the glassworks. Which hall is not stated.',[(199,'6 July 1973','Glassworker at the furnace')],[]),
(['t177','t176'],'',[(233,0,'Upper floors'),(239,0,'Brewery walls in front'),(241,0,'Tower front'),(242,0,'Tower and north wing'),(240,0,'Seen from the brewery yard'),(99,0,'Tower and north wing'),(149,0,'After conversion to flats'),(234,0,'Glass roof'),(238,0,'Staircase'),(236,0,'Hall, interior'),(237,0,'Tiled room, interior')],[]+K((98,'brewery gate'),(99,'tower and gate'))),
(['s936'],'',[(30,0,'Land side, renovated'),(164,0,'Land side, renovated'),(171,0,'Gable'),(165,0,'From across the water'),(76,'about 1890','Works from the lake'),(173,'Undated',B),(166,'Undated','Grain silos. '+B),(170,'Undated','Sack chute. '+B),(172,'Undated','Staircase. '+B)],[('1997, warehouse from the shore (match inferred)','https://fhzz.de/erinnerung-an-stralau/2/')]+[('1 September 1989, warehouse from Rummelsburg (exhibition PDF, p. 89)','https://segelschule-rummelsburg.de/wp-content/uploads/2025/02/Wasserfest-Ausstellung-Historie.pdf#page=89'),('1973, film still (same PDF, p. 86)','https://segelschule-rummelsburg.de/wp-content/uploads/2025/02/Wasserfest-Ausstellung-Historie.pdf#page=86')]),
(['s610','s690'],'Which photo shows which of the two blocks is not certain.',[('b75',0,0),('b56',0,0),(154,'Undated','Rear building. '+B),(155,'Undated','Front building, destroyed in the war. '+B),(156,'After wartime damage','The front building in ruins. '+B)],[('1968, both blocks (match inferred)','https://www.ddrbildarchiv.de/info/ddr-fotos/altbauten-halbinsel-stralau-friedrich-junge-strasse-ecke-alt-stralau-berlin-60241.html')]+K((61,'no. 46, street front'))),
(['s148'],'',[(46,'2008 or earlier','Street side'),(254,0,'Street side'),(128,0,'Gable and street side'),(48,0,'Gable and street side')],[]+A(('2303','5 September 2000','school and gym'))+[('East German era sign at no. 34 (PDF, p. 52)','http://buergerforum-stralau.de/wordpress/wp-content/uploads/2015/03/Horch-und-Guck-Heft-79-2013-01-Dem-Freiheitsdrang-entgegenwirken.pdf#page=52')]),
(['s170','s169'],'',[(94,0,'Gymnasium wing'),(253,0,'Street side'),(129,0,'Joint with the older school'),(130,0,'Window detail')],[]+A(('2303','5 September 2000','school and gym'))),
(['s220'],'',[(252,0,'Street side')],[]+A(('2295','5 February 1992','corner of Tunnelstrasse; house match inferred'))),
(['s210'],'',[(40,0,'Gable and side'),(41,0,'Gable end'),(250,0,'Side')],[]),
(['s239','s240','s241','s242'],'The tower is white in later photos. In the December 1992 photos it was bare brick, so the model shows brick.',[(213,0,'Choir'),('b80',0,0),(214,'21 September 2003','Tower base and roof'),(37,0,'From the street'),(38,0,'From the cemetery'),(107,0,'Tower and nave'),(215,0,'In snow'),(216,0,'From across the Spree'),(200,'April 1950','From the water'),(193,'1947','From the water'),(142,'about 1900 (montage)','Photo of a public information board'),(83,'about 1830','Engraving, church in the distance'),(85,0,'Interior'),(82,0,'Choir, interior'),(81,0,'Altar')],[('December 1992, church and tower','https://www.ddrbildarchiv.de/suche/ddr/c-641/stralau.html'),('1990, interior','https://www.xn--brger-fr-denkmale-22bg.de/stralauer-dorfkirche.html')]+K((28,'church'),(29,'church and chapel'))+[('15 June 1957 (Stadtmuseum Berlin)','https://sammlung-online.stadtmuseum.de/Details/Index/1391461'),('16 June 1973, from the Spree (Stadtmuseum Berlin)','https://sammlung-online.stadtmuseum.de/Details/Index/1391430')]),
(['t68'],'Probably the waterways research institute, Alt-Stralau 44. Matched by its position next to no. 46, not stated by a source.',[(43,0,'Street side, disused'),(44,0,'Street side, disused'),(42,0,'Name plaque of the institute'),('fas17',0,0),('fas16',0,0)],[]),
(['memorial'],'',[(196,'September 1964','Relief'),(195,'September 1964','Portrait side'),(34,0,'Relief'),(161,0,'Relief, north-west'),(163,0,'Relief, south-west'),(162,0,'Portrait side'),(160,0,'Rear side'),(158,0,'Whole site from the west')],[('1987','https://www.ddrbildarchiv.de/suche/ddr/c-641/stralau.html')])]
def save(im,k):
    s=min(1,1280/max(im.shape[:2]));im=cv2.resize(im,None,fx=s,fy=s,interpolation=cv2.INTER_AREA) if s<1 else im
    cv2.imwrite(f'{O}/{k}.jpg',im,[1,86]);return im.shape[1],im.shape[0]
known={f['properties']['id'] for f in json.load(open(r+'/data/buildings.geojson'))['features']}|{'memorial'}
mon='January February March April May June July August September October November December'.split()
def when(s):
    if m:=re.search(r'(\d{4})-(\d\d)-(\d\d)',s):return f'{int(m[3])} {mon[int(m[2])-1]} {m[1]}'
    if m:=re.search(r'(\d{1,2} \w+ \d{4})',s):return m[1]
    return re.search(r'\d{4}',s)[0]
sets=[];ids={}
for gi,(bs,note,ph,ln) in enumerate(G):
    L=[]
    for k,d,c in ph:
        if k in X:
            g,d,c,by,lic,u,cr=X[k];im=cv2.imread(glob.glob((r+'/data/raw/' if g.startswith('kita/') else r+'/data/raw/soviet/' if g.startswith(('museums/','commons/')) else P90)+g)[0])
            if g.startswith('commons/'):m=MS[os.path.basename(glob.glob(r+'/data/raw/soviet/'+g)[0])];u=m['source'];by=m['author'];lic=m['licence']
            if cr:h,w=im.shape[:2];im=im[int(cr[1]*h):int(cr[3]*h),int(cr[0]*w):int(cr[2]*w)]
        else:
            m=C[k];im=cv2.imread(f'{r}/data/raw/commons/car/{k}.jpg');by=' '.join(m['by'].split()).replace('Unknown authorUnknown author','unknown').replace('UnknownUnknown','unknown').replace('User:','') or 'not stated';lic=m['lic'];u=RB+up.quote(m['t'][5:].replace(' ','_'));d=d or when(m['date'])
        w,h=save(im,k);L.append(dict(f=f'{k}.jpg',w=w,h=h,d=d,c=c,by=by,l=lic,u=u))
    for b in bs:assert b in known,b;ids[b]=gi
    sets.append(dict(note=note,ph=L,ln=ln))
json.dump(dict(ids=ids,sets=sets),open(r+'/web/public/photos.json','w'),ensure_ascii=False)
for s in sets:print([(p['d'],p['by'][:18]) for p in s['ph']])
print(sum(len(s['ph']) for s in sets),'photos',len(ids),'buildings')
