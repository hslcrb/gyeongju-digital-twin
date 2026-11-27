"""OSM municipal exterior geometry audit; no address, occupier or personal attributes."""
import argparse, gzip, hashlib, json, math
from collections import Counter
from pathlib import Path
import osmium
from shapely.geometry import shape, mapping
from shapely.ops import transform
from shapely import prepare, make_valid
from shapely.errors import GEOSException

parser=argparse.ArgumentParser()
parser.add_argument('snapshot',type=Path)
parser.add_argument('boundary',type=Path)
parser.add_argument('out',type=Path)
a=parser.parse_args()
with gzip.open(a.boundary,'rt') as f: boundary=next(x for x in json.load(f)['features'] if x.get('id')=='47130')
b=shape(boundary['geometry']); prepare(b); minx,miny,maxx,maxy=b.bounds
meta=osmium.io.Reader(str(a.snapshot))
h=meta.header()
ts=h.get('osmosis_replication_timestamp');source=h.get('osmosis_replication_base_url'); sequence=h.get('osmosis_replication_sequence_number')
meta.close()
goo=osmium.geom.GeoJSONFactory()
s=Counter();records={}
def polygon_parts(q):
    if q.geom_type=='Polygon':
        yield q
    elif hasattr(q,'geoms'):
        for g in q.geoms:yield from polygon_parts(g)
def num(v,lo,hi):
    try:
        x=float(str(v).strip().removesuffix(' m'))
        return x if math.isfinite(x) and lo<=x<=hi else None
    except (ValueError,TypeError):return None
def write(o):
    kind=o.tags.get('building')
    if not kind or kind in {'no','proposed','construction','demolished','ruins','roof'}:
        return
    try:
        q=shape(json.loads(goo.create_multipolygon(o)))
    except (RuntimeError,ValueError,GEOSException):
        s['invalidArea']+=1;return
    x,y,X,Y=q.bounds
    if X<minx or Y<miny or x>maxx or y>maxy:return
    if not q.is_valid:
        q=make_valid(q);s['boundaryCandidatesRepaired']+=1
    center=q.representative_point()
    if not b.covers(center):return
    rings=[]
    for p in polygon_parts(q):
        if p.is_empty or p.area<1e-11:continue
        rings.append([[[round(x,7),round(y,7)] for x,y,*_ in r.coords] for r in [p.exterior,*p.interiors]])
    if not rings:return
    key=('w' if o.from_way() else 'r')+str(o.orig_id())
    records[key]=[kind,rings,num(o.tags.get('building:levels'),.5,100),num(o.tags.get('height'),.5,350)]
for o in osmium.FileProcessor(str(a.snapshot)).with_locations().with_areas():
    if isinstance(o,osmium.osm.Area):write(o)
s.update(Counter(k[0] for k in records.values()))
m={'source':'https://download.geofabrik.de/asia/south-korea.html','snapshotTimestamp':ts,'replicationSource':source,'replicationSequence':sequence,
 'boundaryCode':'47130','boundarySha256':hashlib.sha256(a.boundary.read_bytes()).hexdigest(),
 'license':'ODbL 1.0','contributors':'© OpenStreetMap contributors',
 'counts':dict(s),'data':dict(sorted(records.items()))}
with a.out.open('wb') as raw:
    with gzip.GzipFile(filename='',mode='wb',fileobj=raw,mtime=0) as gz:gz.write((json.dumps(m,ensure_ascii=False,separators=(',',':'))+'\n').encode())
print('footprints',len(records),'apartments',s['apartments'],'snapshot',ts,'size',a.out.stat().st_size)
