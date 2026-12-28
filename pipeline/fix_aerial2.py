"""Corrections from both 1990 aerial frames (stereo by eye, about +-2 m), run after fix_houses.py. Usage: fix_aerial2.py <root> [s864 ring as JSON] [--walls]; --walls raises the survey walls of s602 by 6 m, use it once on a fresh scene.json"""
import json,sys,os,shutil,math
R=sys.argv[1]+'/';f=R+'web/public/scene.json';bk=R+'data/work/scene_before_aerial2.json'
if not os.path.exists(bk):shutil.copy(f,bk)
D=json.load(open(f));B={b['id']:b for b in D['buildings']};N='two aerial frames compared (stereo by eye, about 2 m)'
B['t34'].update(ring=[[150.6,1309.9],[162.9,1303.3],[121.6,1232.1],[109.3,1238.8]],eaves_h=30,ridge_h=30,height_basis=N)   # roof corners measured; base was traced on the leaning wall
B['t29'].update(ring=[[-3.5,1232.5],[24.5,1202.3],[17.7,1197.3],[-13.4,1224.3]],eaves_h=10.5,ridge_h=10.5,height_basis=N)   # the strip towards the street is a loading canopy, 6.5 m deep and 4.5 m high
B['s602'].update(eaves_h=30.0,ridge_h=30.0,height_basis='same roof level as the main block in 1990 (aerial photos)')
B['t67'].update(eaves_h=11.5,ridge_h=11.5,height_basis=N)
if len(sys.argv)>2 and sys.argv[2]!='--walls':B['s864']['ring']=json.loads(sys.argv[2])
D['buildings']=[b for b in D['buildings'] if b['id']!='t35']   # t35 was the slab's side wall, seen leaning in frame 14_90
for i in('s602',):
    if B[i].get('walls') and '--walls' in sys.argv:
        z0=B[i]['g']+24
        for k in('walls','roofs'):B[i][k]=[[[p[0],p[1],p[2]+6 if p[2]>z0-3 else p[2]] for p in q] for q in B[i][k]]
json.dump(D,open(f+'.tmp','w'),separators=(',',':'));os.replace(f+'.tmp',f)
g=R+'data/buildings.geojson';J=json.load(open(g));ID=lambda q:q['properties'].get('id') or q.get('id');J['features']=[q for q in J['features'] if ID(q)!='t35']
for q in J['features']:
    if ID(q) in('t34','t29','s602','t67'):
        b=B[ID(q)];q['properties'].update({k:b[k] for k in('eaves_h','ridge_h','height_basis')})
        if ID(q) in('t34','t29'):r=[[x+396000,y+5816000] for x,y in b['ring']];old=q['geometry']['coordinates'][0][0];assert abs(old[0]-r[0][0])<20,old;q['geometry']['coordinates']=[r+r[:1]]
json.dump(J,open(g,'w'));print(len(D['buildings']),'buildings')
