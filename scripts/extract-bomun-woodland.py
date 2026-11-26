"""Aerial canopy pockets around one city-mapped public Bomun promenade segment, not a species inventory."""
import sys,json,math,hashlib,xml.etree.ElementTree as ET
from pathlib import Path
from shapely.geometry import Polygon,LineString,box
from shapely.ops import unary_union
from shapely.geometry.polygon import orient
A,B=map(Path,sys.argv[1:3]);O=ET.parse(A).getroot();F=111320*math.cos(math.radians(35.832))
def xy(lon,lat):return [(lon-129.211)*F,(lat-35.832)*111132]
def pix(x,y):
 x=(225202*256+x)/(256*2**18);y=(103078*256+y)/(256*2**18)
 return xy(x*360-180,math.degrees(math.atan(math.sinh(math.pi*(1-2*y)))))
def poly(q):return Polygon([pix(*p) for p in q])
N={n.get('id'):xy(float(n.get('lon')),float(n.get('lat'))) for n in O.findall('node')}
def way(i):return [N[n.get('ref')] for n in O.find(f'way[@id="{i}"]').findall('nd')]
def polys(p):return [o for o in getattr(p,'geoms',[p]) if o.geom_type=='Polygon' and o.area>.10]
def out(p):
 p=orient(p,1);return dict(outer=list(p.exterior.coords),holes=[list(z.coords) for z in p.interiors])
water=Polygon(way(28419792)); FULL=LineString(way(441854115))
# Grounded continuous path, no existing bridges, roadway or buildings inside the selection.
extent=poly([(172,225),(546,280),(585,397),(507,415),(183,361),(172,325)])
bounds=box(*extent.bounds)
path=FULL.intersection(extent);assert path.geom_type=='LineString' and 190<path.length<260
roads={}
for w in O.findall('way'):
 t={n.get('k'):n.get('v') for n in w.findall('tag')}; id=w.get('id')
 if t.get('highway') not in ('primary','secondary','tertiary','trunk'):continue
 r=LineString(way(id))
 if r.distance(extent)>60:continue
 roads[id]=r
road=unary_union(list(roads.values()));roadex=road.buffer(8.0)
waterline=water.intersection(bounds.buffer(8))
PB=path.buffer(1.19,cap_style='flat').difference(water.buffer(.7)).difference(roadex)
assert abs(PB.area/(2*1.19)-path.length)<1.5 and len(polys(PB))==1
canopies=[
[(60,226),(106,237),(158,268),(185,291),(171,323),(125,309),(72,267),(53,246)],
[(191,293),(229,306),(270,330),(297,351),(305,364),(264,377),(222,350),(191,325)],
[(315,348),(357,364),(404,376),(407,389),(362,397),(319,378)],
[(429,371),(469,365),(504,366),(548,352),(571,352),(568,380),(528,388),(490,398),(450,398),(429,388)],
[(361,330),(388,326),(409,328),(416,333),(409,347),(380,347)],
[(475,327),(505,316),(532,320),(548,326),(526,339),(503,346),(481,348)],
]
shade=unary_union([poly(row) for row in canopies]).intersection(extent).difference(roadex).difference(water.buffer(3.75)).difference(path.buffer(2.60))
woods=[p for p in polys(shade) if p.area>35]
P=dict(osmPath=441854115,osmLake=28419792,path=list(path.coords),pathLengthM=path.length,pathSurface=out(polys(PB)[0]),roadWidthsNotSurveyed=True,pathHalfWidthM=1.19,roadReference={k:list(v.intersection(extent.buffer(35)).coords) for k,v in roads.items() if v.intersection(extent.buffer(35)).geom_type=='LineString'},localWaterOutline=[out(o) for o in polys(waterline)],woodland={str(i):out(p) for i,p in enumerate(woods)},forestAreaM2=sum(z.area for z in woods),target=pix(282,334),walkView=pix(329,355),woodView=pix(468,384),rawOSMSHA256=hashlib.sha256(A.read_bytes()).hexdigest(),imageOrigin=[18,225202,103078],
 scope='public west shore section on land, approximate path finish and canopy. No new route, private structures, water mesh or changed original lake.')
B.write_text(json.dumps(P,ensure_ascii=False,separators=(',',':'))+'\n')
print('path',path.length,'roads',path.distance(road),'shore',path.distance(water),'woods',[(i,round(g.area)) for i,g in enumerate(woods)],'bounds',extent.bounds,'mask',len(woods))
