"""Public-facing north dune edge and pine cover. Do not add areas for navigation."""
import sys,math,json,hashlib,xml.etree.ElementTree as ET
from pathlib import Path
from shapely.geometry import Polygon,LineString
from shapely.ops import unary_union
from shapely.geometry.polygon import orient
source,out=map(Path,sys.argv[1:3]);E=ET.parse(source).getroot()
F=111320*math.cos(math.radians(35.832))
def xy(lon,lat):return [(lon-129.211)*F,(lat-35.832)*111132]
def pixel(x,y):
 a=(225335*256+x)/(256*2**18);b=(103242*256+y)/(256*2**18)
 return xy(a*360-180,math.degrees(math.atan(math.sinh(math.pi*(1-2*b)))))
def poly(row):return Polygon([pixel(*p) for p in row])
N={a.get('id'):xy(float(a.get('lon')),float(a.get('lat'))) for a in E.findall('node')}
def coords(way):return [N[n.get('ref')] for n in way.findall('nd')]
def w(i):return coords(E.find(f'way[@id="{i}"]'))
def polys(q):return [p for p in getattr(q,'geoms',[q]) if p.geom_type=='Polygon' and p.area>.02]
def serialize(p):
 r=orient(p,1);return dict(outer=list(r.exterior.coords),holes=[list(a.coords) for a in r.interiors])
shore=LineString(w(1322778692));beach=Polygon(w(568437409))
scope=poly([(303,113),(425,112),(465,171),(421,313),(361,333),(272,312),(284,224)])
avoid=[];way_ids=[]
for way in E.findall('way'):
 t={k.get('k'):k.get('v') for k in way.findall('tag')};p=coords(way)
 if len(p)<2:continue
 if 'highway' in t:
  a=LineString(p).buffer(6.9 if t['highway'] in ('primary','secondary') else 3.95)
 elif len(p)>3 and p[0]==p[-1] and ('building' in t or t.get('landuse') in ('farmland','residential') or t.get('tourism') in ('camp_site','caravan_site') or t.get('amenity')=='parking' or t.get('natural')=='water'):
  a=Polygon(p).buffer(2.9)
 else:continue
 if a.intersects(scope):avoid.append(a);way_ids.append(way.get('id'))
imageGuards=[poly([(238,105),(290,102),(317,183),(309,212),(265,218),(240,177)]).buffer(3.1),poly([(254,305),(293,303),(318,310),(321,344),(256,341)]).buffer(3.4),LineString([pixel(171,306),pixel(270,278),pixel(344,251)]).buffer(2.95)]
guards=unary_union(avoid+imageGuards)
# Retain small photo-covered canopy groups only. Keep building and road buffers intact.
tree_masks=[
[(321,135),(346,122),(351,136),(364,141),(371,158),(362,177),(365,189),(351,206),(324,197),(306,175),(310,151)],
[(326,205),(345,193),(368,201),(380,217),(381,238),(374,254),(363,260),(344,248),(326,249),(309,237),(304,220)],
[(314,260),(346,263),(354,280),(347,298),(337,310),(320,317),(306,308),(289,299),(293,282)]
]
owned=unary_union([poly(p) for p in tree_masks]).intersection(scope).difference(guards).difference(shore.buffer(17.0))
pine=[a for a in polys(owned) if a.area>55]
# Actual inner beach sand, not a historic shoreline restoration or a new ridge profile.
sand=poly([(404,132),(432,132),(445,150),(440,184),(430,214),(423,252),(418,288),(395,315),(370,313),(362,291),(369,267),(376,232),(381,207),(388,180),(399,153)])
sand=sand.intersection(scope).intersection(beach).difference(guards).difference(owned.buffer(.4)).difference(shore.buffer(9.5))
dune=[a for a in polys(sand) if a.area>25]
assert len(pine)>=2 and sum(p.area for p in dune)>950
P=dict(beachWay=568437409,mainCoast=1322778692,officialPin=[129.452492624973,35.66221949129356],woodland={str(j):serialize(p) for j,p in enumerate(pine)},drySand=[serialize(p) for p in dune],guardWays=way_ids,guardArea=[serialize(p) for p in polys(guards.intersection(scope.buffer(12)))],referenceCoast=list(shore.intersection(scope.buffer(130)).coords),scope=serialize(scope),woodAreaM2=sum(p.area for p in pine),sandAreaM2=sum(p.area for p in dune),minSandSeaAwayM=min(p.distance(shore) for p in dune),minForestSeaAwayM=min(p.distance(shore) for p in pine),target=pixel(381,230),detailView=pixel(352,208),sha256Source=hashlib.sha256(source.read_bytes()).hexdigest(),imagery=[18,225335,103242])
print(scope.bounds,'pine',P['woodAreaM2'],'sand',P['sandAreaM2'],'min coast buffers',P['minForestSeaAwayM'],P['minSandSeaAwayM'],'guards',way_ids)
out.write_text(json.dumps(P,ensure_ascii=False,separators=(',',':'))+'\n')
