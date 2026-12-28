# corrections from the photo search (data/photos90s.md); run after export.py
import json,sys
R=sys.argv[1];src91='https://commons.wikimedia.org/wiki/File:Ringbahnbrücke_Oberspree_910513.jpg'
E={'t31':dict(name='Carpet factory Protzen & Sohn',address='Alt-Stralau 3-4',status='surviving',confidence='documented',height_basis='five storeys in photos; about 18.5 m estimated',eaves_h=18.5,ridge_h=18.5,roof_type='flat',add=[src91,'photos of 2009 (Commons, J. Zägel)']),
 't2':dict(eaves_h=11.9,ridge_h=14.0,roof_type='gable',height_basis='measured from the architect\'s drawing',add=['steiner.ag conversion drawings (2000)']),
 's610':dict(name="Workers' tenement blocks, Alt-Stralau 46",add=['ddrbildarchiv.de 60241 (1968); match to this building inferred']),'s690':dict(name="Workers' tenement blocks, Alt-Stralau 46",add=['ddrbildarchiv.de 60241 (1968); match to this building inferred']),
 's242':dict(add=['Commons photo 1984 (U. Waack): bare brick tower','ddrbildarchiv.de, 22 Dec 1992'])}
def fix(p):
    e=E.get(p['id'])
    if e:
        for k,v in e.items():
            if k=='add':p['sources']=p['sources']+[s for s in v if s not in p['sources']]
            else:p[k]=v
        return 1
    return 0
f=R+'/data/buildings.geojson';d=json.load(open(f));n=sum(fix(x['properties']) for x in d['features']);json.dump(d,open(f,'w'),ensure_ascii=False)
f=R+'/web/public/scene.json';d=json.load(open(f));m=sum(fix(b) for b in d['buildings']);d['pale_chimney']=[-146.5,1331];json.dump(d,open(f,'w'),ensure_ascii=False,separators=(',',':'));print(n,m)
