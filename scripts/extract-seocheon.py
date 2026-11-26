"""Bound cross section on the left-bank park and visible river from georeferenced imagery and OSM."""
import json,hashlib,sys,math,xml.etree.ElementTree as ET
from pathlib import Path
from shapely.geometry import Polygon,LineString,Point,box
from shapely.ops import unary_union
from shapely.geometry.polygon import orient
src,dest=map(Path,sys.argv[1:])
r=ET.parse(src).getroot();ways={e.get('id'):e for e in r.findall('way')};F=111320*math.cos(math.radians(35.832));Z=256*2**18
def xy(lo,la):return [round((lo-129.211)*F,7),round((la-35.832)*111132,7)]
def ort(x,y):
 a=(225150*256+x)/Z;b=(103077*256+y)/Z
 return xy(a*360-180,math.degrees(math.atan(math.sinh(math.pi*(1-2*b)))))
N={n.get('id'):xy(float(n.get('lon')),float(n.get('lat'))) for n in r.findall('node')}
def way(i):return [N[n.get('ref')] for n in ways[str(i)].findall('nd') if n.get('ref') in N]
def poly(P):return Polygon([ort(*q) for q in P])
def boxpx(a,b,c,d):
 q=ort(a,b);p=ort(c,d);return box(q[0],p[1],p[0],q[1])
def polys(shape):return [o for o in getattr(shape,'geoms',[shape]) if o.geom_type=='Polygon' and o.area>.03]
def export(p):
 q=orient(p,1);return dict(outer=list(q.exterior.coords),holes=[list(a.coords) for a in q.interiors])
park=Polygon(way(1334116510));water=Polygon(way(42432304))
assert r.find("./relation[@id='18648119']/member[@ref='42432304']") is not None
# Do not include the transverse structure visible upstream/downstream of this cropped optical window.
bounds=boxpx(12,365,765,750)
W=water.intersection(bounds)
# Sandy exposed feature discernible in the aerial view; not underwater depth/bathymetry.
sand=poly([(591,371),(615,388),(617,420),(610,449),(617,479),(616,515),(624,548),(620,578),(620,601),(612,626),(612,657),(610,694),(600,718),(589,743),(565,749),(554,720),(544,696),(545,668),(546,637),(549,598),(539,565),(540,532),(534,493),(538,457),(544,424),(560,400),(577,383)])
sand=W.intersection(sand)
W=W.difference(sand)
# Plant and lawn polygons are on the sampled western park only, not in the water or along private paths.
LAND=park.intersection(boxpx(15,397,302,722)).difference(water.buffer(.22))
plant=[
 ('wide-autumn-meadow',[(112,404),(156,400),(196,408),(202,434),(190,459),(160,487),(148,516),(130,532),(102,509),(68,497),(50,478),(59,448),(82,421)]),
 ('bank-silver-grass',[(229,410),(249,398),(268,395),(274,415),(265,449),(259,480),(250,505),(238,528),(220,550),(209,535),(210,509),(216,473)]),
 ('low-fringe',[(191,557),(218,550),(243,544),(254,560),(250,585),(241,624),(248,651),(240,674),(217,673),(183,663),(168,640),(171,610),(182,590)]),
 ('meadow-southern-edge',[(73,570),(102,546),(126,540),(151,550),(157,568),(144,597),(132,616),(123,643),(109,667),(89,679),(58,672),(32,659),(34,627),(55,593)]),
]
groups=[];Union=Polygon()
for n,coords in plant:
 S=poly(coords).intersection(LAND).difference(Union)
 for k,t in enumerate(polys(S)):groups.append(dict(id=f'{n}:{k}',rings=export(t),areaM2=round(t.area,4)))
 Union=Union.union(S)
trees=[]
for j,(x,y,spread,h) in enumerate([(259,617,2.5,4.9),(256,646,3.9,6.7),(258,665,4.1,7.4),(255,688,3.5,6.1),(251,704,3.3,5.7)]):
 p=ort(x,y)
 if LAND.buffer(.02).covers(Point(p)):trees.append(dict(id=j,point=p,spreadApproxM=spread,heightApproxM=h,style='willow-form; species and stem locations not surveyed'))
# Public walking/cycling lines on far bank are alignment references; no new deployed routes.
walk={}
for wid in (277271945,361265511):
 g=LineString(way(wid)).intersection(bounds)
 walk[str(wid)]=[list(t.coords) for t in getattr(g,'geoms',[g]) if t.geom_type=='LineString' and t.length>3]
assert len(trees)>2 and len(groups)>=4;assert water.intersection(LAND).area<.005
D=dict(asset='seocheon-left-bank',parkWay=1334116510,riverWay=42432304,waterRelation=18648119,riverCenterline=132580559,
 rectM=bounds.bounds,land=[export(q) for q in polys(LAND)],water=[export(q) for q in polys(W)],sand=[export(q) for q in polys(sand)],
 vegetation=groups,trees=trees,externalWalkReference=walk,targets=dict(grass=ort(198,543),bank=ort(290,563)),rawOSMSHA256=hashlib.sha256(src.read_bytes()).hexdigest(),
 imageryTileOrigin=[225150,103077],imageryZoom=18,scope='one small left-bank public riparian scenery window; no routes freshly opened, no flow, depth or flood/watergate simulation')
dest.write_text(json.dumps(D,ensure_ascii=False,separators=(',',':'))+'\n')
print('rect',bounds.bounds,'park',LAND.area,'water',W.area,'sand',sand.area,'grasses',[(r['id'],r['areaM2']) for r in groups],trees, D['targets'],[(k,len(v)) for k,v in walk.items()])
