"""Hwangseong Park legacy forest only: OSM path geometry with imagery-traced tree stands."""
import math,sys,json,hashlib,xml.etree.ElementTree as E
from pathlib import Path
from shapely.geometry import Point,Polygon,LineString,box
from shapely.ops import unary_union
from shapely.geometry.polygon import orient
osm,d_stadium,d_arts,out=map(Path,sys.argv[1:])
A=E.parse(osm).getroot();F=111320*math.cos(math.radians(35.832));S=256*2**18
def XY(lo,la):return [round((lo-129.211)*F,6),round((la-35.832)*111132,6)]
def ort(x,y):
 a=(225163*256+x)/S;b=(103065*256+y)/S
 return XY(a*360-180,math.degrees(math.atan(math.sinh(math.pi*(1-2*b)))))
N={q.get('id'):XY(float(q.get('lon')),float(q.get('lat'))) for q in A.findall('node')}
W={int(x.get('id')):x for x in A.findall('way')}
def way(n):return [N[t.get('ref')] for t in W[n].findall('nd') if t.get('ref') in N]
def tags(n):return {t.get('k'):t.get('v') for t in W[n].findall('tag')}
def cut(a,b,c,d):
 u=ort(a,b);v=ort(c,d);return box(u[0],v[1],v[0],u[1])
PARK=Polygon(way(545261145)); FOCUS=cut(3,27,590,565).intersection(PARK)
stadium=json.loads(d_stadium.read_text())['stadium']; xc,yc=stadium['center']; ST=Polygon([(x+xc,y+yc) for x,y in stadium['ring']])
AC=unary_union([Polygon([XY(*p) for p in u['outlineLonLat']]) for u in json.loads(d_arts.read_text())['buildings']])
stat=Point(N['5192889415']); omit=unary_union([ST.buffer(32),AC.buffer(38),stat.buffer(17)])
# The original rock plinth/figure is not part of this model; neither are amphitheatres or sporting grounds.
for wid in W:
 t=tags(wid);p=way(wid)
 if len(p)>3 and p[0]==p[-1] and (t.get('building') not in (None,'no') or t.get('leisure') in ('stadium','pitch','sports_centre')):
  q=Polygon(p)
  if q.is_valid and FOCUS.intersects(q):omit=omit.union(q.buffer(6.5))
A0=FOCUS.difference(omit)
paths={}
for n in (42479212,535902975,42479087,42479086,53446027,1168481437,535888361,535888385):
 q=LineString(way(n)).intersection(A0)
 for l in getattr(q,'geoms',[q]):
  if l.geom_type=='LineString' and l.length>4:
   paths.setdefault(str(n),dict(lines=[],surface=tags(n).get('surface','not mapped · neutral path approximation'),width=3.15 if n==535902975 else 2.15))['lines'].append(list(l.coords))
assert {'535902975','42479212'}.issubset(paths)
def geom(p):return [r for r in getattr(p,'geoms',[p]) if r.geom_type=='Polygon' and r.area>45]
def outline(p):p=orient(p,sign=1);return dict(outer=list(p.exterior.coords),holes=[list(a.coords) for a in p.interiors])
traces=[
 ('old-pine-north','pine',.80,[(4,100),(25,95),(46,112),(83,119),(113,144),(146,145),(167,139),(198,127),(218,135),(208,168),(187,194),(147,211),(112,220),(79,214),(43,196),(4,188)]),
 ('old-pine-core','pine',.92,[(5,189),(38,188),(65,200),(98,199),(130,192),(165,204),(188,227),(212,244),(236,252),(264,246),(290,257),(320,279),(340,302),(332,324),(294,340),(284,373),(297,400),(267,433),(230,451),(204,453),(177,473),(145,465),(115,441),(100,435),(73,451),(59,463),(43,456),(21,448),(4,452)]),
 ('central-open-mixed','mixed',.54,[(215,171),(238,167),(263,186),(299,192),(321,208),(351,209),(385,224),(422,235),(444,254),(449,282),(424,304),(396,306),(381,289),(344,277),(298,249),(267,236),(229,214),(199,201)]),
 ('east-fork-mixed','mixed',.47,[(331,312),(358,296),(384,307),(409,329),(440,347),(457,373),(469,392),(467,418),(447,437),(408,449),(384,473),(357,482),(325,479),(307,453),(309,428),(301,410),(310,384)]),
 ('south-fork-pine','pine',.52,[(177,499),(214,486),(246,481),(279,470),(311,479),(335,499),(346,523),(355,547),(327,559),(300,560),(264,554),(229,552),(202,561),(177,555),(160,530)]),
]
stands=[];covered=Polygon()
roads=[]
for n,w in W.items():
 tag=tags(n);p=way(n)
 if len(p)>1 and tag.get('highway') in ('tertiary','unclassified','service','residential','primary','secondary') and LineString(p).intersects(A0):
  roads.append(LineString(p).buffer(4.75 if tag['highway']=='unclassified' else 3))
road_mask=unary_union(roads)
paths_shape=unary_union([LineString(line).buffer(u['width']*.5,cap_style='flat',quad_segs=5) for u in paths.values() for line in u['lines']])
for n,sp,m,K in traces:
 p=Polygon([ort(*px) for px in K]).buffer(0).intersection(A0).difference(road_mask).difference(covered).difference(paths_shape.buffer(.98))
 for j,poly in enumerate(geom(p)):
  stands.append(dict(id=f'{n}:{j}',kind=sp,density=m,areaM2=round(poly.area,3),rings=outline(poly),imagePixels=K))
 covered=covered.union(p)
# Contextual 8월 photo-style local ground cover, not species or mapped bed lines.
low=[]
for n,B in [('limited-walk-edge-north',[(210,401),(239,398),(268,398),(290,419),(272,446),(231,470),(199,470),(186,458)]),('limited-walk-edge-south',[(222,502),(261,483),(290,482),(312,485),(331,512),(321,525),(292,527),(253,518)])]:
 p=Polygon([ort(*px) for px in B]).intersection(covered).difference(paths_shape.buffer(.52))
 for j,q in enumerate(geom(p)):low.append(dict(id=f'{n}:{j}',rings=outline(q),areaM2=round(q.area,3)))
world=covered.union(paths_shape)
assert world.distance(ST)>45 and world.distance(AC)>450
# Shoots sit adjacent to mapped asphalt, not in the athlete compound or a future building.
route=LineString(paths['535902975']['lines'][0]); pick=Point(ort(302,500));s=route.project(pick);pp=route.interpolate(s)
pines=[round(q,6) for q in ort(157,329)];walk=[round(q,6) for q in pp.coords[0]]
maybe={'parkWay':545261145,'sources':'2024–26 public city photos, representative exterior woodland only','paths':paths,'stands':stands,'understory':low,
'targets':{'mature':pines,'fork':walk},'worldBounds':list(world.bounds),'distanceToStadiumOutlineM':round(world.distance(ST),3),'distanceToArtsOutlineM':round(world.distance(AC),3),
'junction':list(LineString(paths['535902975']['lines'][0]).intersection(LineString(paths['535888361']['lines'][0])).coords[0]),'osmSHA256':hashlib.sha256(osm.read_bytes()).hexdigest(),'tileZoom':18,'tileOrigin':[225163,103065],'note':'No exact tree positioning or now-bloom. Coverage limited to verified wooded part. Neutral paths are photo-style when OSM lacks designation.'}
out.write_text(json.dumps(maybe,ensure_ascii=False,separators=(',',':'))+'\n')
print('bounds',world.bounds,'paths',[(i,len(q['lines']),round(sum(LineString(p).length for p in q['lines']),2)) for i,q in paths.items()],'stands',[(i['id'],i['areaM2']) for i in stands],'understory',[(q['id'],q['areaM2']) for q in low],pines,walk,maybe['distanceToStadiumOutlineM'],maybe['distanceToArtsOutlineM'])
