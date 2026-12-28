"""Parse CityGML LoD2 -> pickle: list of dict(id,attrs,ground z,roofs[list of Nx3],ground[list])"""
import sys,glob,pickle,re
import xml.etree.ElementTree as ET
import numpy as np
from concurrent.futures import ProcessPoolExecutor
loc=lambda e:e.tag.split('}')[1]
def parse(p):
    out=[]
    def polys(e):
        r=[]
        for l in e.iter():
            if loc(l)=='exterior':
                for q in l.iter():
                    if loc(q)=='posList': r.append(np.array(q.text.split(),float).reshape(-1,3))
        return r
    def gid(e): return next((v for k,v in e.attrib.items() if k.endswith('}id')),None)
    def one(b,parent=None):
        d=dict(id=gid(b),parent=parent,roofs=[],ground=[],walls=[],attrs={})
        for c in b:
            t=loc(c)
            if t=='boundedBy':
                s=c[0]; k={'RoofSurface':'roofs','GroundSurface':'ground','WallSurface':'walls'}.get(loc(s))
                if k: d[k]+=polys(s)
            elif t=='consistsOfBuildingPart': one(c[0],d['id'])
            elif t in('measuredHeight','roofType','function','name'): d['attrs'][t]=c.text
            elif 'Attribute' in t: d['attrs'][c.attrib.get('name')]=c[0].text
            elif t=='address':
                for q in c.iter():
                    if loc(q) in('ThoroughfareName','ThoroughfareNumber'): d['attrs'][loc(q)]=q.text
        if d['roofs']: out.append(d)
    for _,e in ET.iterparse(p):
        if loc(e)=='cityObjectMember':
            for b in e:
                if loc(b)=='Building': one(b)
            e.clear()
    return out
if __name__=='__main__':
    fs=sorted(glob.glob(sys.argv[1]+'/*/*.xml'))
    with ProcessPoolExecutor(6) as ex: r=[b for l in ex.map(parse,fs) for b in l]
    pickle.dump(r,open(sys.argv[2],'wb')); print(len(fs),len(r)); print(r[0]['attrs'])
    P=np.vstack([x for b in r for x in b['ground']]); print(P.min(0),P.max(0),np.median(P[:,2]))
