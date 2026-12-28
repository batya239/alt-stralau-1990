# corrections from the East German era / early 1990s photo search (data/photos_soviet.md). Run after export.py and evidence90.py. Usage: <root>
import json,sys
R=sys.argv[1];OX,OY=396000.,5816000.
S='Kurt Bothe scrapbook, FHXB Museum (museum-digital 7384), p. ';W='https://berlin.museum-digital.de/object/60912';A='aerial photo 1990, frame 14_90 (hand traced)'
E={'t32':dict(name='Protzen villa (WF training workshop)',address='Alt-Stralau 3-4',status='surviving',confidence='documented',ring=[[-138.0,1373.6],[-124.2,1359.0],[-133.2,1350.5],[-147.0,1365.1]],eaves_h=9.2,ridge_h=12.8,roof_type='hip',height_basis='estimated from the January 1974 photo',add=[W]),
 't29':dict(name='Glassworks main block',address='Alt-Stralau 63-67',confidence='documented',eaves_h=13,ridge_h=13,roof_type='flat',height_basis='three tall storeys in photos; about 13 m estimated',add=[S+'95; match by position inferred']),
 't34':dict(name='Haus der Binnenschiffahrt (probable)',address='Alt-Stralau 55-58 (probable)',eaves_h=27,ridge_h=27,height_basis='shadow length against buildings of known height; about 27 m',add=[S+'53 (sign only; which building on the site is inferred)','East Berlin trade register (Landesarchiv C Rep. 304): VEB Binnenreederei and its combine at Alt-Stralau 55-58, 1973/1979 to 1990']),
 't68':dict(name='Waterways research institute (probable)',address='Alt-Stralau 44 (probable)',confidence='aerial',eaves_h=11.5,ridge_h=11.5,height_basis='three storeys and attic in photos; about 11.5 m estimated',street_front=True,add=['photos of 2012 (Commons, A. M. Arnold)']),
 's845':dict(add=[S+'81']),'s755':dict(add=[S+'82']),'s894':dict(add=[S+'53, 82']),'s599':dict(confidence='documented',add=[S+'52-53']),'s610':dict(add=[S+'61']),'s690':dict(add=[S+'61']),
 's40':dict(add=[S+'93']),'s127':dict(add=[S+'93']),'t177':dict(add=[S+'98-99']),'t176':dict(add=[S+'98-99']),'s242':dict(add=[S+'28-29'])}
E['s148']=dict(add=['closed children\'s home (Durchgangsheim) until 1989; window bars from memories of former inmates: fhzz.de, buergerforum-stralau.de'])
E['s962']=dict(name='Kindergarten (today Kita Bahrfeldtstrasse)',address='Bahrfeldtstrasse 9-10',height_basis='LoD2 (today); same outline in 1990',add=[S+'94 (kindergarten of the glassworks; match by building shape)','building from the 1950s: casa-ingenieure.de','photos from before the 2015 renovation: hinz-architekten.de'])
for i in('s830','s831','s834','s835'):E[i]=dict(name='Brewing industry research centre',address='Bahrfeldtstrasse 36',confidence='aerial',eaves_h=12.8,ridge_h=12.8,roof_type='flat',walls=None,roofs=None,height_basis='three storeys; about 12.8 m from the lower part today and the short 1990 shadow',add=['district planning document 2011: built 1989','photo of 2011 (Commons, Assenmacher)'])
for i in('s895','s869','s878','s945','s1040'):E[i]=dict(add=[S+'67, 74'])
N=[dict(id='t200',name='Protzen coach house',address='Alt-Stralau 3-4',status='surviving',confidence='documented',height_basis='estimated from the January 1974 photo',eaves_h=5.2,ridge_h=9.4,roof_type='remise',street_front=True,sources=[A,W],tone=110,g=34.3,ring=[[-131.2,1387.2],[-125.6,1381.6],[-135.4,1372.4],[-141.0,1378.0]]),
 dict(id='t201',name='Gustav Weidner mortar works',address='next to Alt-Stralau 10',status='demolished',confidence='documented',height_basis='two storeys in photos; about 7.6 m estimated',eaves_h=7.6,ridge_h=7.6,roof_type='flat',street_front=True,sources=[A,S+'53','https://fhzz.de/erinnerung-an-stralau/2/'],tone=80,g=34.8,ring=[[51.0,1178.0],[57.8,1171.7],[49.6,1163.6],[42.8,1169.9]])]
N.append(dict(id='t202',name='Store beside the kindergarten',address='Bahrfeldtstrasse 9',status='demolished',confidence='aerial',height_basis='one storey, estimated',eaves_h=3.2,ridge_h=3.2,roof_type='flat',street_front=False,sources=[A],tone=70,g=34.9,ring=[[200.9,1186.2],[208.4,1182.6],[202.6,1171.4],[195.1,1175.2]]))
def fix(p):
    e=E.get(p['id'])
    if e:
        for k,v in e.items():
            if k=='add':p['sources']=p['sources']+[s for s in v if s not in p['sources']]
            elif k!='ring' and(v is not None or k in p):p[k]=v
    return e
f=R+'/data/buildings.geojson';d=json.load(open(f));d['features']=[x for x in d['features'] if x['properties']['id'] not in('t200','t201','t202')]
C=lambda r:dict(type='Polygon',coordinates=[[[x+OX,y+OY] for x,y in r+r[:1]]])
for x in d['features']:
    e=fix(x['properties'])
    if e and 'ring' in e:x['geometry']=C(e['ring'])
for n in N:d['features'].append(dict(type='Feature',properties={k:v for k,v in n.items() if k not in('g','ring')},geometry=C(n['ring'])))
json.dump(d,open(f,'w'),ensure_ascii=False)
f=R+'/web/public/scene.json';d=json.load(open(f));d['buildings']=[b for b in d['buildings'] if b['id'] not in('t200','t201','t202')]
for b in d['buildings']:
    e=fix(b)
    if e and 'ring' in e:b['ring']=e['ring']
d['buildings']+=N
json.dump(d,open(f,'w'),ensure_ascii=False,separators=(',',':'));print(len(d['buildings']),'buildings')
