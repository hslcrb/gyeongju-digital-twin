"""Compare exterior footprint sources; candidate status is not a rendered-occupancy claim."""
import argparse, collections, gzip, hashlib, json, math, re
from pathlib import Path
from zipfile import ZipFile
from xml.etree import ElementTree as ET
from shapely import STRtree, make_valid
from shapely.geometry import Polygon, box
from shapely.ops import unary_union

p=argparse.ArgumentParser()
p.add_argument('reference',type=Path)
p.add_argument('data',type=Path)
p.add_argument('apartment_xlsx',type=Path)
p.add_argument('output',type=Path)
a=p.parse_args()
def load(f):
    with gzip.open(f,'rt') as src:return json.load(src)
def read(n):return load(a.data/(n+'.json.gz'))
def hashfile(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def clean(x):return re.sub(r'\s+',' ',x or '').strip()
# Restrict report to public compound/building aggregates; no workbook contact or resident data.
with ZipFile(a.apartment_xlsx) as z:
    strings=[''.join(x.text or '' for x in t.findall('.//{*}t')) for t in ET.fromstring(z.read('xl/sharedStrings.xml'))]
    rows=[]
    for r in ET.fromstring(z.read('xl/worksheets/sheet1.xml')).findall('.//{*}row'):
        cells={}
        for c in r:
            v=c.findtext('{*}v')
            if v is not None:cells[re.sub(r'\d','',c.attrib['r'])]=clean(strings[int(v)] if c.attrib.get('t')=='s' else v)
        if cells.get('A','').isdigit() and cells.get('B'):
            rows.append(dict(zip(['index','complex','parcelLabel','roadAddress','floors','blocks'],(cells.get(k,'') for k in ['A','B','D','E','F','G']))))
extent=box(-850,-330,1120,2390)
def polygon(r):
    q=Polygon(r)
    return q if q.is_valid else make_valid(q)
def xy(ll):
    return ((ll[0]-129.211)*111320*math.cos(math.radians(35.832)),(ll[1]-35.832)*111132)
old=collections.defaultdict(list)
def add(key,rings,source,levels=None,clip=None):
    if len(rings)<3:return
    q=polygon(rings)
    if clip is not None:q=q.intersection(clip)
    if q.area>0:
        old[key].append((q,source,levels))
for ident,level,ring in read('gyeongju-scene')['footprints']:add('w'+str(ident),ring,'regional source',level)
for ident,ring,tags in read('city-detail')['ways']:
    if len(ring)>=4 and ring[0]==ring[-1] and tags.get('building') not in (None,'no'):
        if polygon(ring).intersection(extent).area>8:add('w'+str(ident),ring,'city source',tags.get('building:levels'),extent)
for ident,level,ring in read('gampo-osm.odbl')['features']['buildings']:add('w'+str(ident),ring,'Gampo source',level)
oldRows=[(ident,unary_union([e[0] for e in es]),es) for ident,es in old.items()]
tree=STRtree([x[1] for x in oldRows])
ref=load(a.reference)
records=[]
counts=collections.Counter()
for key,(kind,rings,floors,height) in ref['data'].items():
    shape=unary_union([Polygon([xy(c) for c in p[0]],[[xy(c) for c in h] for h in p[1:]]) for p in rings])
    if not shape.is_valid: shape=make_valid(shape)
    if shape.area<=0:continue
    sources=old.get(key,[])
    # The same ID is stronger than accidental geometry overlap. If unavailable,
    # union intersecting alternative source slices to detect multi-geometry coverage.
    others=[oldRows[i] for i in tree.query(shape,predicate='intersects')]
    if sources:
        prev=unary_union([x[0] for x in sources])
        union=shape.union(prev).area
        ratio=shape.intersection(prev).area/union if union>0 else 0.
        status='shape-consistent-id' if ratio>=.90 else 'shape-review-id'
        keys=[key]
    else:
        hits=[(ident,v.intersection(shape).area) for ident,v,_ in others]
        hits=[(ident,z) for ident,z in hits if z>0]
        mapped=unary_union([v for ident,v,_ in others if any(ident==i for i,_ in hits)])
        ratio=shape.intersection(mapped).area/shape.area
        status='shape-overlap-different-id' if ratio>=.65 else ('partial-overlap-review' if ratio>=.10 else 'no-match-in-base-sources')
        keys=[i for i,_ in sorted(hits,key=lambda x:-x[1])[:8]]
    detected=sorted({s for k in keys for _,s,_ in old.get(k,[])})
    lonlat=shape.representative_point()
    records.append([key,kind,status,round(ratio,4),round(lonlat.x,1),round(lonlat.y,1),floors,height,detected,keys])
    counts[status]+=1
    if kind=='apartments':counts['apartments:'+status]+=1
data={'referenceTimestamp':ref['snapshotTimestamp'],'referenceSha256':hashfile(a.reference),'comparison':'regional, city-detail and Gampo source data only; independent landmark meshes are not included; no-match candidate is not a missing visible building assertion','schema':['osmID','buildingTag','class','iou_or_coverage','eastM','northM','sourceLevels','sourceHeightM','existingSources','nearSourceIDs'],'classCounts':dict(counts),
      'existingSourceIDCount':len(old),'existingSourceCounts':dict(collections.Counter(i[1] for q in old.values() for i in q)),'apartmentRows':len(rows),
      'municipalWorkbookSha256':hashfile(a.apartment_xlsx),'records':records,'municipalComplexes':rows}
with a.output.open('wb') as raw:
    with gzip.GzipFile(filename='',mode='wb',fileobj=raw,mtime=0) as f:
        f.write((json.dumps(data,ensure_ascii=False,separators=(',',':'))+'\n').encode())
print(json.dumps({k:v for k,v in data.items() if k not in ('records','municipalComplexes')},ensure_ascii=False,indent=2))
