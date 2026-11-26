"""Combine original ODbL centers with current OSM API way tags and clip to 경주시."""
import json,gzip,hashlib,sys,glob,collections,math
from pathlib import Path
from shapely.geometry import Polygon,LineString,Point
from shapely.ops import unary_union
src,raw,out=map(Path,sys.argv[1:4])
d=json.load(gzip.open(src,'rt')); parent=unary_union([Polygon(p[0],p[1:]).buffer(0) for p in d['polygons']])
raw_files=sorted(raw.glob('wayids-*.json'))+[raw/'repair.json']; ways={}
for f in raw_files:
    ways.update({int(e['id']):e for e in json.loads(f.read_text())['elements'] if e['type']=='way'})
by_id={}
def mapped(oid):return oid if oid in ways else oid//1000
for k,i,p in d['paths']:
    if k not in ('motorway','motorway_link'):continue
    id=mapped(i)
    if id not in ways:raise ValueError(f'OSM way API metadata missing {i}')
    e=ways[id]; nodes=e['nodes']; tags=e['tags']
    if tags.get('highway') not in ('motorway','motorway_link'):
        if LineString(p).intersection(parent).length<.02:continue
        raise ValueError(f'Unexpected highway fallback {id}')
    by_id[i]=(id,k,p, nodes if len(nodes)==len(p) else None,tags)
# Inherit route only for geometry graph-connected ramps, never infer from nearest distance.
at=collections.defaultdict(set); refs={}
for i,(id,k,p,n,t) in by_id.items():
    for xy in map(tuple,p):at[xy].add(i)
    if t.get('ref') in ('1','65','20','301'):refs[i]={t['ref']}
for _ in range(10):
    changed=False
    for i,(id,k,p,n,t) in by_id.items():
        if i in refs:continue
        ref=set().union(*(refs.get(j,set()) for j in at[tuple(p[0])]|at[tuple(p[-1])]))
        if ref:refs[i]=ref;changed=True
    if not changed:break
def parts(g):
    if g.geom_type=='LineString':
        if g.length>.02:yield g
    elif hasattr(g,'geoms'):
        for h in g.geoms:yield from parts(h)
def nlanes(t):
    try:return max(1,min(8,int(t.get('lanes'))))
    except (TypeError,ValueError):return None
result=[]
stats=collections.Counter(); metres=collections.Counter()
for i,(id,k,p,n,t) in by_id.items():
    section='tunnel' if t.get('tunnel') not in (None,'no','building_passage') else 'bridge' if t.get('bridge') not in (None,'no') else 'ramp' if k=='motorway_link' else 'main'
    ref=t.get('ref')
    if not ref:ref='-'.join(sorted(refs.get(i,set()))) or 'unassigned'
    origin=LineString(p)
    for s in parts(origin.intersection(parent)):
        pp=list(s.coords)
        if origin.project(Point(pp[0]))>origin.project(Point(pp[-1])):pp=pp[::-1]
        q=[[round(x,3),round(y,3)] for x,y in pp]
        if len(q)<2:continue
        lanes=nlanes(t)
        surface=t.get('surface','unknown')
        measured_width=None
        try:
            w=float(str(t.get('width')).replace('m','').strip())
            if 2.5<=w<=48:measured_width=w
        except ValueError:pass
        result.append({'osm':id,'sourcePart':i,'nodeIds':n,'version':ways[id]['version'],'highway':k,'route':ref,'shape':section,'p':q,
                       'lanes':lanes,'oneway':t.get('oneway','assumed-motorway' if k=='motorway' else 'not-tagged'),'width':measured_width,
                       'surface':surface,'name':t.get('name'),'layer':t.get('layer'),'bridge':t.get('bridge'),'tunnel':t.get('tunnel')})
        stats[section]+=1;metres[section]+=s.length
        stats['explicit_lanes']+=bool(lanes);stats['direction_ref_'+ref]+=1
meta={'attribution':'© OpenStreetMap contributors; ODbL 1.0','sourceSnapshot':hashlib.sha256(src.read_bytes()).hexdigest(),
    'sourceWayMetadata':{f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in raw_files},
    'boundaryCode':d['boundaryCode'],'segments':dict(stats),'directionalCentrelineMeters':{k:round(v) for k,v in metres.items()},
    'scope':'motorway and motorway_link clipped to the city polygon; tunnel tagged ways preserved as data only'}
out.write_bytes(gzip.compress(json.dumps({**meta,'ways':result},separators=(',',':'),ensure_ascii=False).encode(),mtime=0))
print(meta['segments'],meta['directionalCentrelineMeters'])
