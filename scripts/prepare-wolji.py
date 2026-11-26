"""Archive only Wolji's mapped relation, building outlines and walkways."""
import json,math,sys,hashlib,gzip
import xml.etree.ElementTree as X
from pathlib import Path
from shapely.geometry import Polygon,box,LineString
from shapely.ops import unary_union
from shapely import constrained_delaunay_triangles
osm,regional,out=map(Path,sys.argv[1:4]);root=X.parse(osm).getroot()
mx=111320*math.cos(math.radians(35.832));my=111132
node={n.attrib['id']:((float(n.attrib['lon'])-129.211)*mx,(float(n.attrib['lat'])-35.832)*my) for n in root.findall('node')}
ways={w.attrib['id']:w for w in root.findall('way')}
def xy(w):return [node[n.attrib['ref']] for n in w.findall('nd')]
def tags(w):return {n.attrib['k']:n.attrib['v'] for n in w.findall('tag')}
def rnd(path):return [[round(x,5),round(y,5)] for x,y in path]
rel=next(r for r in root.findall('relation') if r.attrib['id']=='10997588'); parts={k:[n.attrib['ref'] for n in rel.findall('member') if n.attrib['role']==k] for k in ('outer','inner')}
assert parts=={'outer':['76732842'],'inner':['791968769','915306216']} and tags(rel)['natural']=='water'
outer=xy(ways[parts['outer'][0]]);holes=[xy(ways[i]) for i in parts['inner']]
water=Polygon(outer,holes);site=Polygon(xy(ways['477417220']));extent=(1225,162,1556,455)
assert water.is_valid and 12800<water.area<13200 and site.covers(water)
paths=[]
for i,w in ways.items():
    t=tags(w)
    if t.get('highway') in ('footway','path','pedestrian','steps') and len(xy(w))>1:
        g=LineString(xy(w)).intersection(site)
        if not g.is_empty and g.length>8:
            for p in (g.geoms if hasattr(g,'geoms') else [g]):
                if p.geom_type=='LineString' and p.length>6:
                    paths.append({'id':int(i),'kind':t['highway'],'points':rnd(p.coords)})
pavilions=[]
for i,part in [('477417219','North'),('477417218','Middle'),('477417217','South')]:
    p=Polygon(xy(ways[i])); rr=list(p.minimum_rotated_rectangle.exterior.coords)[:-1]
    a,b,c=rr[:3]; aa,bb=math.dist(a,b),math.dist(b,c)
    ax,ay=(b[0]-a[0],b[1]-a[1]) if aa>bb else (c[0]-b[0],c[1]-b[1])
    angle=math.atan2(ay,ax)
    if abs(angle)>math.pi*.5:angle-=math.copysign(math.pi,angle)
    pavilions.append({'osmId':int(i),'footprint':rnd(xy(ways[i])),'center':list(p.centroid.coords[0]),'long':max(aa,bb),'wide':min(aa,bb),'angle':angle,'key':part})
layout={'siteOsmId':477417220,'relationOsmId':10997588,'outerOsmId':int(parts['outer'][0]),'innerOsmIds':list(map(int,parts['inner'])),
        'outer':rnd(outer),'holes':[rnd(x) for x in holes],'site':rnd(site.exterior.coords),'extent':extent,'pavilions':pavilions,'paths':paths,
        'visibleWaterM2':round(water.area,2),'waterYMetres':104.85,
        'odbl':'© OpenStreetMap contributors / ODbL 1.0','osmSha256':hashlib.sha256(osm.read_bytes()).hexdigest(),'terrainSha256':hashlib.sha256(regional.read_bytes()).hexdigest(),
        'limits':'Present visible external forms approximated; historical missing structures, interiors and true pond depth omitted.'}
out.write_text(json.dumps(layout,ensure_ascii=False,separators=(',',':'))+'\n')
print([(p['key'],p['center'],p['long'],p['wide'],p['angle']) for p in pavilions],len(paths),layout['visibleWaterM2'])
