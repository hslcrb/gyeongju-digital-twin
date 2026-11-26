"""One verified dry exposed bedrock bench north of the port; no new footprint into water."""
import math,sys,json,hashlib,xml.etree.ElementTree as E
from pathlib import Path
from shapely.geometry import Polygon,LineString,box
from shapely.ops import unary_union
from shapely.geometry.polygon import orient
S,O=map(Path,sys.argv[1:3]);r=E.parse(S).getroot();F=111320*math.cos(math.radians(35.832))
def xy(lon,la):return [(lon-129.211)*F,(la-35.832)*111132]
def p(x,y):
 x=(225379*256+x)/(256*2**18);y=(103105*256+y)/(256*2**18)
 return xy(x*360-180,math.degrees(math.atan(math.sinh(math.pi*(1-2*y)))))
def poly(a):return Polygon([p(*k) for k in a])
N={k.get('id'):xy(float(k.get('lon')),float(k.get('lat'))) for k in r.findall('node')}
def pts(w):return [N[k.get('ref')] for k in w.findall('nd')]
def way(id):return pts(r.find(f'way[@id="{id}"]'))
def polys(q):return [g for g in getattr(q,'geoms',[q]) if g.geom_type=='Polygon' and g.area>.25]
def out(q):
 q=orient(q,1);return dict(outer=list(q.exterior.coords),holes=[list(c.coords) for c in q.interiors])
C=LineString(way(576409437))
scope=poly([(414,145),(448,145),(451,151),(446,168),(438,180),(426,192),(407,190),(408,175)])
guards={}
for ele in r.findall('way'):
 t={n.get('k'):n.get('v') for n in ele.findall('tag')};a=pts(ele);id=ele.get('id')
 if len(a)<2:continue
 if t.get('man_made') in ('breakwater','pier') and len(a)>3 and a[0]==a[-1]:g=Polygon(a).buffer(8.5)
 elif 'highway' in t:g=LineString(a).buffer(4.25)
 elif len(a)>3 and a[0]==a[-1] and 'building' in t:g=Polygon(a).buffer(3.4)
 else:continue
 if g.intersects(scope.buffer(165)):guards[id]=g
G=unary_union(list(guards.values()))
# Current GampoNature north Oryu cutoff: -1650m; scope is well south of that inset.
northNature=box(26780,-1650,27380,-700)
apron=poly([(425,147),(445,147),(449,153),(442,165),(437,181),(427,189),(414,189),(411,182),(417,167),(420,155)]).intersection(scope).difference(C.buffer(2.8)).difference(G.buffer(.6))
apron=max(polys(apron),key=lambda z:z.area)
raw=[
 ('upper',[(429,149),(440,148),(445,153),(442,157),(435,162),(433,166),(423,164),(425,156)],.66),
 ('seaward',[(435,160),(440,160),(437,171),(434,177),(428,181),(422,179),(422,173),(430,170)],.97),
 ('south',[(420,172),(423,172),(423,177),(427,180),(423,187),(413,186),(412,181),(416,180)],.68)]
rocks=[];owned=Polygon()
for key,co,h in raw:
 q=max(polys(poly(co).intersection(apron.buffer(-.17)).difference(owned.buffer(.42))),key=lambda z:z.area)
 assert q.area>15;owned=owned.union(q);rocks.append(dict(id=key,ring=out(q),displayReliefM=h,visibleAreaM2=q.area))
V=unary_union([Polygon(z['ring']['outer'],z['ring']['holes']) for z in rocks]);assert len(polys(V))==3
local=C.intersection(scope.buffer(60))
P=dict(asset='cheoksa-north-rock',coastWay=576409437,breakwaterWays=[1499209907,1499209916],sourceRectAvoid=out(northNature),referenceCoast=[list(w.coords) for w in getattr(local,'geoms',[local]) if w.geom_type=='LineString'],guardArea=[out(q) for q in polys(G.intersection(scope.buffer(165)))],guardWays=list(guards),scope=out(scope),apron=out(apron),apronAreaM2=apron.area,rocks=rocks,minCoastM=V.distance(C),minLandUseGuardM=V.distance(G),minExistingCliffM=V.distance(northNature),officialReference=['https://gyeongju.go.kr/tour/page.do?mnu_uid=4661','https://gyeongju.go.kr/design/tour2019/img/sub/tMonth_2022/220303_3.jpg','https://gyeongju.go.kr/tour/page.do?mnu_uid=4701','https://gyeongju.go.kr/design/tour2019/img/sub/tMonth_2025/202507-03.jpg'],target=p(432,166),close=p(430,171),rawSHA256=hashlib.sha256(S.read_bytes()).hexdigest(),imagery=[18,225379,103105])
print('areas',[(z['id'],z['visibleAreaM2']) for z in rocks], 'base',apron.area,'coast',P['minCoastM'],'built guards',P['minLandUseGuardM'],'other nature',P['minExistingCliffM'],'bbox',V.bounds)
O.write_text(json.dumps(P,ensure_ascii=False,separators=(',',':'))+'\n')
