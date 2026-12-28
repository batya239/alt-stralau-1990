# python -I streets.py web/public/scene.json : street centre lines, run after export.py / evidence_soviet.py
# Lines: OpenStreetMap (ODbL), kept only where the 1990 aerial photo shows the street or its tree cover hides it; see SOURCES.md
import json,sys
from shapely.geometry import LineString,Point,Polygon
f=sys.argv[1];d=json.load(open(f))
MAIN=[(-161,1434),(-147,1424),(-136,1413),(-119,1395),(-79,1348),(-45,1309),(-24,1286),(-11,1271),(24,1230),(45,1205),(65,1182),(84,1160),(94,1154),(117,1139),(164,1108),(196,1088),(234,1064),(251,1055),(288,1035),(325,1016),(367,993),(392,983),(419,972),(454,959),(498,947),(534,939),(573,930),(612,920),(654,910),(664,906),(673,897),(693,869),(715,840),(742,804),(753,789),(770,767),(789,748),(812,713),(836,678),(847,664),(866,637),(879,620),(888,607),(906,584)]
SIDE={ # name: line, carriageway width, surface, pavement width
 'Krachtstrasse':([(24,1230),(28,1238),(35,1248),(58,1290),(65,1302),(110,1381),(116,1396)],6,'asphalt',2),
 'Brewery yard road':([(116,1396),(119,1407),(128,1435),(139,1458),(149,1480)],5,'asphalt',0),
 'Bahrfeldtstrasse (west)':([(62,1297),(82,1284),(100,1272)],5.5,'sett',1.6),
 'Bahrfeldtstrasse (east)':([(343,1136),(319,1148),(288,1163),(250,1182),(227,1194),(200,1209)],5.5,'sett',1.8),
 'Friedrich-Junge-Strasse':([(234,1064),(238,1072),(257,1107),(284,1156),(288,1163)],6,'asphalt',2),
 'Kynaststrasse':([(-136,1413),(-124,1424),(-112,1434),(-99,1445),(-84,1461),(-72,1476),(-58,1496),(-47,1508),(-35,1522),(-24,1540),(-16.7,1558),(-8.3,1575),(.8,1593),(6.7,1612),(10,1627),(15.8,1648),(18,1665),(21.5,1690),(23,1699)],7,'asphalt',2),
 'Factory lane':([(114,1391),(125,1383),(140,1368),(150,1358)],4.5,'asphalt',0),
 'Shipyard lane':([(601,923),(621,966),(642,995)],4,'sett',0)}
d['street']=[list(map(float,p)) for p in MAIN];d['sides']={k:[list(map(float,p)) for p in v[0]] for k,v in SIDE.items()};d['sideInfo']={k:dict(w=v[1],surface=v[2],pave=v[3]) for k,v in SIDE.items()}
R=[(LineString(MAIN),4)]+[(LineString(v[0]),v[1]/2) for v in SIDE.values()]
# chimneys: position and height solved from two 1990 frames (chimneys.py)
d['chimneys']=[[16.7,1386.2,57],[40.6,1436.5,49],[563.6,1043.4,29],[201.7,1364.6,57]]
# ring railway: centre line and east edge of the embankment from the city terrain model; siding: route approximate
d['railway']=dict(line=[[7,1704],[4,1696],[-4,1676],[-12,1652],[-20,1622],[-28,1599],[-36,1578],[-45,1556],[-59,1536],[-71,1516],[-85,1496],[-100,1476],[-116,1456],[-138,1428],[-162,1396],[-168,1388]],edge=[[13,1698],[10,1676],[6,1656],[2,1636],[-7,1616],[-15,1596],[-23,1576],[-31,1556],[-43,1536],[-52,1516],[-69,1496],[-84,1476],[-98,1458]],siding=[[20,1699],[17.8,1680],[14.5,1655],[10,1632],[7.2,1612],[7.6,1598],[10,1580],[7.5,1560],[4.5,1545],[0,1515],[-4,1500]])
# buildings on Kynaststrasse missed in the first tracing
G=d['ground']
KY=LineString(SIDE['Kynaststrasse'][0]+[(25,1712)])  # the street stays at the foot of the embankment
for j in range(G['n']):
  for i in range(G['n']):
    x=G['e0']+i*G['step'];y=G['n1']-j*G['step'];k=j*G['n']+i
    if x<60 and y>1400 and G['z'][k]>35.2 and KY.distance(Point(x,y))<8.5:G['z'][k]=35.2
for i,h,t,r in(('t203',8,60,[(42,1679.8),(64.5,1672.8),(54.5,1644.8),(35.8,1647.8)]),('t204',6.5,70,[(37.8,1647.5),(49,1644.8),(37,1593.8),(27,1597.8)]),('t205',4,75,[(27.5,1672.5),(37,1670.8),(35,1654.3),(27.8,1655.8)]),('t206',5,75,[(65.8,1653.8),(78,1648.8),(69.5,1612.8),(59,1623.8)]),('t207',3.2,85,[(3.6,1584.6),(7.6,1582.4),(-.6,1562),(-4.6,1564)])):
  x=sum(p[0] for p in r)/4;y=sum(p[1] for p in r)/4;d['buildings']=[b for b in d['buildings'] if b['id']!=i]
  d['buildings'].append(dict(id=i,name='Works building, Kynaststrasse',address=None,status='demolished',confidence='aerial',height_basis='storey estimate (guess)',eaves_h=h,ridge_h=h+(2 if h>6 else 0),roof_type='gable' if h>6 else 'flat',street_front=i in('t205','t207'),sources=['aerial photo 1990, frame 14_90 (hand traced)'],tone=t,g=G['z'][int((G['n1']-y)/G['step'])*G['n']+int((x-G['e0'])/G['step'])],ring=[list(p) for p in r]))
RL=LineString(d['railway']['line']);RS=LineString(d['railway']['siding']);d['trees']=[t for t in d['trees'] if RL.distance(Point(t[:2]))>17 and RS.distance(Point(t[:2]))>2.2]
n=len(d['trees']);d['trees']=[t for t in d['trees'] if all(l.distance(Point(t[:2]))>w+.8 for l,w in R)];print('trees on carriageways removed',n-len(d['trees']))
for b in d['buildings']:
  p=Polygon(b['ring']).buffer(0)
  for (l,w),k in zip(R,['Alt-Stralau']+list(SIDE)):
    if p.distance(l)<w:print('overlap',k,b['id'],b['name'],round(w-p.distance(l),1),'m')
json.dump(d,open(f,'w'),ensure_ascii=False)
