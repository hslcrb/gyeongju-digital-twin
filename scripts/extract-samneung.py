"""Three photographed earth forms inside mapped site; position geofit is a visual approximation."""
import sys,json,math,hashlib,xml.etree.ElementTree as ET
from pathlib import Path
from shapely.geometry import Polygon,LineString,Point
from shapely.ops import unary_union
from shapely.geometry.polygon import orient
A,B=map(Path,sys.argv[1:3]);O=ET.parse(A).getroot();F=111320*math.cos(math.radians(35.832))
def xy(lon,lat):return [(lon-129.211)*F,(lat-35.832)*111132]
def pixel(x,y):
 x=(225158*256+x)/(256*2**18);y=(103121*256+y)/(256*2**18)
 return xy(x*360-180,math.degrees(math.atan(math.sinh(math.pi*(1-2*y)))))
def poly(q):return Polygon([pixel(*p) for p in q])
N={n.get('id'):xy(float(n.get('lon')),float(n.get('lat'))) for n in O.findall('node')}
def way(i):return [N[n.get('ref')] for n in O.find(f'way[@id="{i}"]').findall('nd')]
def shell(points):return points if points[-1]==points[0] else [*points,points[0]]
def dump(p):
 p=orient(p,1);return dict(outer=list(p.exterior.coords),holes=[list(z.coords) for z in p.interiors])
site=Polygon(way(793392343)); neighbor=Polygon(way(793392344))
lawn=poly([(215,296),(231,293),(248,290),(274,287),(294,282),(324,279),(345,277),(367,281),(394,274),(406,272),(399,291),(409,308),(403,326),(384,330),(363,330),(341,326),(321,334),(298,340),(278,349),(255,366),(235,366),(215,374),(210,351),(214,323)])
forest_extent=poly([(162,260),(198,250),(255,250),(317,244),(366,239),(417,236),(446,263),(459,310),(452,344),(429,382),(395,391),(338,405),(287,414),(228,421),(177,398),(161,363),(155,303)])
paths={}
for i in (76821536,76821538,132535455,690454806,1234253830,1239878696,1239878730,1239878731):
 c=LineString(way(i)).intersection(forest_extent)
 paths[str(i)]=[list(r.coords) for r in getattr(c,'geoms',[c]) if r.geom_type=='LineString' and r.length>1]
paths={k:v for k,v in paths.items() if v}
m=[]
for id,(x,y),d,h in [('west',(244,329),18,5.4),('middle',(289,322),18,5.8),('east',(337,306),16,4.5)]:
 cx,cy=pixel(x,y); r=d/2
 ps=[(cx+r*math.cos(j*math.tau/42),cy+r*math.sin(j*math.tau/42)) for j in range(42)]
 p=Polygon(ps); assert site.buffer(2).covers(p) and lawn.buffer(1).covers(p)
 m.append(dict(id=id,peaks=[[cx,cy,h]],outline=shell(ps),referenceDiameterM=d,referenceReliefM=h))
M=unary_union([Polygon(p['outline']) for p in m]); assert len(M.geoms)==3
pzone=unary_union([LineString(row).buffer(2.35) for a in paths.values() for row in a])
forest=forest_extent.difference(lawn.buffer(2.8)).difference(pzone).difference(neighbor.buffer(5))
ps=list(forest.geoms) if forest.geom_type=='MultiPolygon' else [forest]
ps=[s for s in ps if s.area>18]
assert forest_extent.distance(neighbor)>70
P=dict(osmSite=793392343,excludedNeighbor=793392344,scope='exterior only, indicated kings traditional, precise archaeological survey not reproduced',territory=dump(site),shadeScope=dump(forest_extent),forestAreaM2=round(sum(z.area for z in ps),4),mounds=m,lawn=list(lawn.exterior.coords),woodland={str(k):dump(z) for k,z in enumerate(ps)},paths=paths,target=pixel(282,324),moundView=pixel(278,330),publicPathView=pixel(187,303),rawOSMSHA256=hashlib.sha256(A.read_bytes()).hexdigest(),imageOrigin=[18,225158,103121])
B.write_text(json.dumps(P,ensure_ascii=False,separators=(',',':'))+'\n')
print('park', site.bounds,'mounds',[(a['id'],a['peaks']) for a in m],'trees scope',forest.bounds,forest.area,'paths',[(k,len(v)) for k,v in paths.items()])
