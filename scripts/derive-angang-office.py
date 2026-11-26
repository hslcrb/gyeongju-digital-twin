"""Georeference the verified Northern Gyeongju Welfare Centre main block only."""
import argparse,json,math,re,xml.etree.ElementTree as E
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('osm',type=Path);p.add_argument('office',type=Path);p.add_argument('out',type=Path);a=p.parse_args()
r=E.parse(a.osm).getroot();w=next(w for w in r.findall('way') if w.get('id')=='1354179559')
assert any(t.get('v')=='북경주 행정복지센터' for t in w.findall('tag'))
assert any(t.get('k')=='addr:street' and t.get('v')=='비화원로' for t in w.findall('tag'))
s=a.office.read_text();assert '비화원로 47' in s;m=re.search(r'LatLng\((35\.\d+),\s*(129\.\d+)\)',s);assert float(m[1])==35.990226
ns={n.get('id'):(float(n.get('lat')),float(n.get('lon'))) for n in r.findall('node')}
ids=[n.get('ref') for n in w.findall('nd')[:-1]];assert len(ids)==10
ll=[ns[i] for i in ids]
fc=111320*math.cos(math.radians(35.832));p0=[[(lon-129.211)*fc,(lat-35.832)*111132] for lat,lon in ll];X,Y=[sum(v[k] for v in p0)/len(p0) for k in range(2)]
foot=[[u-X,v-Y] for u,v in p0]
lat,lon=35.832+Y/111132,129.211+X/fc
d=dict(name='북경주행정복지센터',address='경주시 안강읍 비화원로 47',osmWay=1354179559,osmVersion=int(w.get('version')),osmNodes=ids,osmRingLatLon=ll,officialMapPin=[float(m[1]),float(m[2])],latitudeLongitude=[lat,lon],projectedCenter=[X,Y],orientationDegrees=0,
 footprint=foot,facadeVertexIndices=[1,2,3],imagery=dict(z=18,tiles=[[225172,102948],[225172,102949]],description='Current roof massing and concave southwestern facade checked with registered OSM outline; detail of rounded public exterior in City photo.'),frontOnly=True)
a.out.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
