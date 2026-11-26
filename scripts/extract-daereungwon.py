"""Filter park-contained OSM public trail and tumulus geometry with reproducible provenance."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
from shapely.geometry import Polygon,LineString
from shapely.ops import unary_union
import json,math,xml.etree.ElementTree as E
p=ArgumentParser();p.add_argument('osm',type=Path);p.add_argument('out',type=Path);a=p.parse_args()
raw=a.osm.read_bytes(); r=E.fromstring(raw)
ox,oy=129.211,35.832
m=111320*math.cos(math.radians(oy))
N={n.get('id'):((float(n.get('lon'))-ox)*m,(float(n.get('lat'))-oy)*111132) for n in r.findall('node')}
def tags(w):return {x.get('k'):x.get('v') for x in w.findall('tag')}
W={int(w.get('id')):(tags(w),[N[s.get('ref')] for s in w.findall('nd') if s.get('ref') in N]) for w in r.findall('way')}
ref,rawpark=W[42435919];P=Polygon(rawpark).buffer(0)
paths=[]
mounds=[]
known={
382249601:('cheonmachong','천마총',12.7,'https://portal.nrich.go.kr/kor/archeologyUsrView.do?idx=11258'),
382249596:('hwangnamdaechong','황남대총',22.93,'https://portal.nrich.go.kr/kor/archeologyUsrView.do?idx=5506&menuIdx=567'),
382249593:('michuwangneung','미추왕릉',None,None),
382249575:('geomchong','검총',None,None)}
def coords(ps):return [[round(x,3),round(y,3)] for x,y in ps]
clean=[]
for oid,(t,q) in sorted(W.items()):
    if t.get('historic')!='tomb' or len(q)<6 or q[0]!=q[-1]:continue
    poly=Polygon(q)
    if not poly.is_valid or not P.covers(poly.representative_point()) or poly.intersection(P).area<poly.area*.98:continue
    x,y=poly.centroid.coords[0]
    b=poly.bounds
    name=known.get(oid,('tumulus-'+str(oid),'이름 미표기 봉분',None,None))
    profile={'id':name[0],'name':name[1],'heightM':name[2],'sizeReference':name[3]}
    if oid==382249601:profile['referenceDiameterM']=47.
    if oid==382249596:profile.update({'northHeightM':22.93,'southHeightM':22.24,'referenceLengthWidthM':[120.,80.]})
    if not name[2]:profile['heightModelM']=round(min(12.5,2*(poly.area/math.pi)**.5*.25),2)
    if oid==382249596:
      # Preserve the actual OSM east/west boundary on each 1m northing slice.
      s=[]
      for i in range(1,math.ceil(b[3]-b[1])):
       y2=b[1]+i;q2=poly.intersection(LineString([(b[0]-1,y2),(b[2]+1,y2)]))
       if q2.geom_type!='LineString' or q2.length<.09:continue
       s.append([round(y2,3),round(q2.bounds[0],3),round(q2.bounds[2],3)])
      profile['twinSlices']=s
      profile['endpointsXYM']=[coords([min(q,key=lambda p:p[1]),max(q,key=lambda p:p[1])])[0],coords([max(q,key=lambda p:p[1])])[0]]
    mounds.append(dict(osmWay=oid,centerXYM=coords([(x,y)])[0],boundsM=[round(e,3) for e in b],footprint=coords(q),**profile))
    clean.append(poly)
assert set(known).issubset({p['osmWay'] for p in mounds})
def lines(g):
    if g.geom_type=='LineString':
        if g.length>=2.5:yield g
    elif hasattr(g,'geoms'):
        for k in g.geoms:yield from lines(k)
# Keep only surfaced/open outdoor pedestrian centerlines; never join across absent segments.
union=unary_union(clean).buffer(.55)
for oid,(t,q) in sorted(W.items()):
    if t.get('highway') not in ('footway','path','pedestrian','steps') or len(q)<2 or t.get('access') in ('private','no','permit') or t.get('indoor') in ('yes','room') or t.get('tunnel') not in (None,'no') or t.get('covered')=='yes':continue
    if t.get('highway')=='steps':continue # vertical detail/physical steps not confirmed
    for l in lines(LineString(q).intersection(P).difference(union)):
        paths.append({'osmWay':oid,'xy':coords(l.coords),'surface':t.get('surface'),'lengthM':round(l.length,2)})
water=[]
for oid,(t,q) in sorted(W.items()):
    if t.get('natural')=='water' and len(q)>=4 and q[0]==q[-1] and P.covers(Polygon(q).representative_point()):
        water.append({'osmWay':oid,'ring':coords(q)})
out={'water':water,'parkWay' :42435919,'parkFootprintXYM':coords(rawpark),'bbox':[129.2083,35.8322,129.215,35.8412],
     'rawSha256':sha256(raw).hexdigest(),'attribution':'© OpenStreetMap contributors','license':'ODbL-1.0',
     'officialPark':'https://gyeongju.go.kr/tour/page.do?mnu_uid=4729',
     'mounds':mounds,'paths':paths}
a.out.write_text(json.dumps(out,ensure_ascii=False,separators=(',',':'))+'\n')
