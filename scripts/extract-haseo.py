"""Trace only the photo-visible dry gravel/sand landscape west of Haseo harbor."""
import sys,math,json,hashlib,xml.etree.ElementTree as ET
from pathlib import Path
from shapely.geometry import Polygon,LineString
from shapely.ops import unary_union
from shapely.geometry.polygon import orient
S,O=map(Path,sys.argv[1:3]);r=ET.parse(S).getroot();F=111320*math.cos(math.radians(35.832))
def xy(lon,lat):return [(lon-129.211)*F,(lat-35.832)*111132]
def pix(x,y):
 x=(225346*256+x)/(256*2**18);y=(103227*256+y)/(256*2**18)
 return xy(x*360-180,math.degrees(math.atan(math.sinh(math.pi*(1-2*y)))))
def poly(a):return Polygon([pix(*p) for p in a])
n={q.get('id'):xy(float(q.get('lon')),float(q.get('lat'))) for q in r.findall('node')}
def points(w):return [n[z.get('ref')] for z in w.findall('nd')]
def w(i):return points(r.find(f'way[@id="{i}"]'))
def polys(s):return [p for p in getattr(s,'geoms',[s]) if p.geom_type=='Polygon' and p.area>.03]
def out(p):
 p=orient(p,1);return dict(outer=list(p.exterior.coords),holes=[list(a.coords) for a in p.interiors])
coast=LineString(w(1322778692));stream=LineString(w(40049034))
scope=poly([(66,295),(121,261),(242,247),(294,261),(301,355),(263,401),(153,449),(92,502),(64,489)])
guards=[];gids=[]
for o in r.findall('way'):
 t={a.get('k'):a.get('v') for a in o.findall('tag')};p=points(o);id=o.get('id')
 if len(p)<2:continue
 if 'highway' in t:
  g=LineString(p).buffer(7 if t['highway'] in ('primary','secondary') else 4)
 elif len(p)>3 and p[0]==p[-1] and ('building'in t or t.get('amenity')=='parking' or t.get('natural')=='water' or t.get('landuse') in ('farmland','residential')):
  g=Polygon(p).buffer(2.4)
 else:continue
 if g.intersects(scope.buffer(15)):guards.append(g);gids.append(id)
# The service/paved strip east and the photo-observed pile at the southwest are not natural beach.
guards.extend([poly([(306,229),(456,222),(466,407),(330,410),(322,376)]).buffer(3.7),poly([(0,413),(21,417),(50,444),(57,471),(34,484),(0,479)]).buffer(4.2)])
guard=unary_union(guards)
pebbleLine=LineString([pix(*a) for a in [(69,472),(105,443),(153,414),(188,392),(220,375),(250,361),(275,344)]])
full=poly([(72,325),(98,308),(130,276),(166,264),(207,260),(240,265),(267,274),(284,296),(286,332),(267,364),(234,392),(200,405),(158,429),(121,454),(91,484),(69,479),(64,444)])
C=full.intersection(scope).difference(guard).difference(coast.buffer(10.5)).difference(stream.buffer(8.2))
sand=[p for p in polys(C) if p.area>180]
veg0=[
[(118,306),(123,283),(153,276),(172,283),(176,297),(162,311),(134,319)],
[(178,297),(191,281),(213,278),(230,286),(230,297),(219,309),(191,315)],
[(237,301),(248,291),(267,299),(270,324),(260,334),(244,325)],
]
G=unary_union([poly(a) for a in veg0]).intersection(C).difference(guard)
green=[p for p in polys(G) if p.area>17]
assert len(sand)==1 and len(green)==3
assert sand[0].area>5500 and sand[0].distance(coast)>10.49
params=dict(coastWay=1322778692,streamWay=40049034,sand=[out(s) for s in sand],green=[out(g) for g in green],scope=out(scope),guardArea=[out(g) for g in polys(guard.intersection(scope.buffer(40)))],guardWays=gids,referenceCoast=[list(x.coords) for x in getattr(coast.intersection(scope.buffer(130)),'geoms',[coast.intersection(scope.buffer(130))]) if x.geom_type=='LineString'],referenceStream=[list(x.coords) for x in getattr(stream.intersection(scope.buffer(180)),'geoms',[stream.intersection(scope.buffer(180))]) if x.geom_type=='LineString'],stoneGradient=list(pebbleLine.coords),samplePhoto='https://www.gyeongju.go.kr/design/tour2019/img/sub/tMonth_2023/20230629_6.jpg',target=pix(204,362),stoneView=pix(184,390),scopeAreaM2=sand[0].area,greenAreaM2=sum(p.area for p in green),minCoastDistance=sand[0].distance(coast),minStreamDistance=sand[0].distance(stream),sourceOSMSHA256=hashlib.sha256(S.read_bytes()).hexdigest(),imagery=[18,225346,103227])
print('coords',scope.bounds,'dry',params['scopeAreaM2'],'greens',params['greenAreaM2'],'coast',params['minCoastDistance'],'stream',params['minStreamDistance'],'guards',gids)
O.write_text(json.dumps(params,ensure_ascii=False,separators=(',',':'))+'\n')
