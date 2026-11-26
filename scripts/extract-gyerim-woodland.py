"""Pin the mapped Gyerim boundary and clipped public-footway geometry."""
import hashlib,json,math,sys,xml.etree.ElementTree as E
from pathlib import Path
from shapely.geometry import Polygon,LineString
source,out=map(Path,sys.argv[1:3])
xml=E.parse(source).getroot()
mx=111320*math.cos(math.radians(35.832));my=111132
nodes={n.get('id'):((float(n.get('lon'))-129.211)*mx,(float(n.get('lat'))-35.832)*my) for n in xml.findall('node')}
ways={int(w.get('id')):w for w in xml.findall('way')}
def coordinates(w):return [nodes[n.get('ref')] for n in w.findall('nd')]
w=ways[382133881]
boundary=Polygon(coordinates(w))
assert boundary.is_valid and boundary.area>18000
r=lambda p:[round(float(q),3) for q in p]
trails=[]
for k,w in ways.items():
    props={t.get('k'):t.get('v') for t in w.findall('tag')}
    if props.get('highway') not in ('footway','path') or props.get('access') in ('private','no'):continue
    if not all(n.get('ref') in nodes for n in w.findall('nd')):continue
    line=LineString(coordinates(w)).intersection(boundary)
    if line.is_empty:continue
    for l in (line.geoms if hasattr(line,'geoms') else (line,)):
        if l.geom_type!='LineString' or l.length<4:continue
        trails.append({'osm':k,'version':int(w.get('version')),'widthM':1.65 if props['highway']=='footway' else 1.28,
                       'lengthM':round(l.length,2),'widthIsMeasured':False,
                       'points':[r(p) for p in l.coords]})
s={'boundaryWay':382133881,'boundary':[r(p) for p in boundary.exterior.coords],
   'referenceCenter':r(boundary.representative_point().coords[0]),'areaM2':round(boundary.area),
   'attribution':'© OpenStreetMap contributors, ODbL 1.0',
   'osmResponseSha256':hashlib.sha256(source.read_bytes()).hexdigest(),'routes':trails,
   'scoped':['No original source images','Shapes are clipped public map lines; widths and gravel are approximate.']}
out.write_text(json.dumps(s,ensure_ascii=False,indent=2)+'\n')
print('park',s['areaM2'],'trails',len(trails),'OSM IDs',sorted(set(t['osm'] for t in trails)), 'metres',round(sum(t['lengthM'] for t in trails)))
