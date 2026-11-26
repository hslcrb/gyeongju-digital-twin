"""Map only three visible patches of the eastern hard-rock cape; no harbor or access model."""
import math,sys,json,hashlib,xml.etree.ElementTree as E
from pathlib import Path
from shapely.geometry import Polygon,LineString,box
from shapely.ops import unary_union
from shapely.geometry.polygon import orient
S,O=map(Path,sys.argv[1:3]);r=E.parse(S).getroot();F=111320*math.cos(math.radians(35.832))
def xy(lon,la):return [(lon-129.211)*F,(la-35.832)*111132]
def p(x,y):
 x=(225367*256+x)/(256*2**18);y=(103126*256+y)/(256*2**18)
 return xy(x*360-180,math.degrees(math.atan(math.sinh(math.pi*(1-2*y)))))
def poly(a):return Polygon([p(*k) for k in a])
N={k.get('id'):xy(float(k.get('lon')),float(k.get('lat'))) for k in r.findall('node')}
def pts(w):return [N[k.get('ref')] for k in w.findall('nd')]
def way(id):return pts(r.find(f'way[@id="{id}"]'))
def polys(q):return [g for g in getattr(q,'geoms',[q]) if g.geom_type=='Polygon' and g.area>.25]
def out(q):
 q=orient(q,1);return dict(outer=list(q.exterior.coords),holes=[list(c.coords) for c in q.interiors])
C=LineString(way(576373406))
scope=poly([(511,503),(598,504),(609,527),(570,540),(539,542),(507,529)])
guards={}
for ele in r.findall('way'):
 t={n.get('k'):n.get('v') for n in ele.findall('tag')};a=pts(ele);id=ele.get('id')
 if len(a)<2:continue
 if t.get('man_made') in ('breakwater','pier') and len(a)>3 and a[0]==a[-1]:g=Polygon(a).buffer(8.5)
 elif 'highway' in t:g=LineString(a).buffer(4.2)
 elif len(a)>3 and a[0]==a[-1] and 'building' in t:g=Polygon(a).buffer(3.4)
 else:continue
 if g.intersects(scope.buffer(120)):guards[id]=g
G=unary_union(list(guards.values()))
# Existing 4.540km southern boundary of GampoNature's cliff inset. No replacement cut.
gampoRect=box(25820,-4540,26150,-4330)
raw=[
 ('west',[(516,512),(529,510),(540,511),(546,514),(543,518),(545,522),(538,527),(529,525),(523,520),(517,522)],.86),
 ('middle',[(548,509),(556,505),(565,507),(573,511),(576,516),(568,522),(563,525),(554,528),(550,523),(551,519),(544,516)],1.26),
 ('east',[(568,506),(577,503),(585,506),(590,503),(600,506),(596,512),(593,515),(585,521),(580,518),(577,514)],.94)]
rocks=[];owned=Polygon()
for key,co,h in raw:
 q=poly(co).intersection(scope).difference(C.buffer(2.15)).difference(gampoRect.buffer(2.5)).difference(G).difference(owned.buffer(.45))
 q=max(polys(q),key=lambda l:l.area)
 assert q.area>48;owned=owned.union(q)
 rocks.append(dict(id=key,ring=out(q),displayReliefM=h,visibleAreaM2=q.area))
V=unary_union([Polygon(z['ring']['outer'],z['ring']['holes']) for z in rocks])
assert len(polys(V))==3 and V.distance(C)>2.1 and V.distance(gampoRect)>2.49
# A thin, single bare-rock transition between the same three pale patches, not a new land boundary.
exposed=poly([(507,509),(527,499),(541,501),(558,502),(577,500),(598,503),(607,514),(606,525),(590,533),(569,539),(551,541),(535,539),(521,534),(508,529),(501,521)])
apron=exposed.intersection(scope).difference(C.buffer(2.15)).difference(gampoRect.buffer(2.5)).difference(G)
apron=max(polys(apron), key=lambda p:p.area)
assert apron.area>420 and all(apron.buffer(.006).covers(q) for q in V.geoms)
local=C.intersection(scope.buffer(38))
P=dict(asset='jeonchon-outer-rock-exposure',harborMarker=5796008690,coastWay=576373406,trailWay=1504026473,breakwaterWays=[1504026474,1504026476],sourceRectAvoid=out(gampoRect),referenceCoast=[list(w.coords) for w in getattr(local,'geoms',[local]) if w.geom_type=='LineString'],guardArea=[out(q) for q in polys(G.intersection(scope.buffer(120)))],guardWays=list(guards),scope=out(scope),apron=out(apron),apronAreaM2=apron.area,rocks=rocks,minCoastM=V.distance(C),minLandUseGuardM=V.distance(G),minExistingCliffM=V.distance(gampoRect),officialReference=['https://www.gyeongju.go.kr/tour/page.do?mnu_uid=4742','https://www.gyeongju.go.kr/design/tour2019/img/sub/gampoCourse22.jpg','https://www.gyeongju.go.kr/design/tour2019/img/sub/gampoCourse23.jpg'],target=p(556,517),close=p(553,515),rawSHA256=hashlib.sha256(S.read_bytes()).hexdigest(),imagery=[18,225367,103126])
print('area',[(x['id'],x['visibleAreaM2']) for x in rocks],'OSM',P['minCoastM'],'public walkway and pier guards',P['minLandUseGuardM'],'existing inset',P['minExistingCliffM'],'bbox',V.bounds,'guard keys',list(guards))
O.write_text(json.dumps(P,ensure_ascii=False,separators=(',',':'))+'\n')
