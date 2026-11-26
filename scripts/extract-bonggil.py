"""Land-only verified subset. Do not modify shoreline or derive a beach from a water buffer."""
import sys,json,math,hashlib,xml.etree.ElementTree as ET
from pathlib import Path
from shapely.geometry import Polygon,LineString,box
from shapely.ops import unary_union
from shapely.geometry.polygon import orient
A,B=map(Path,sys.argv[1:3]);O=ET.parse(A).getroot();F=111320*math.cos(math.radians(35.832))
def xy(lon,lat):return [(lon-129.211)*F,(lat-35.832)*111132]
def pix(x,y):
 x=(225357*256+x)/(256*2**18);y=(103174*256+y)/(256*2**18)
 return xy(x*360-180,math.degrees(math.atan(math.sinh(math.pi*(1-2*y)))))
def poly(rows):return Polygon([pix(*p) for p in rows])
N={n.get('id'):xy(float(n.get('lon')),float(n.get('lat'))) for n in O.findall('node')}
def way(i):return [N[n.get('ref')] for n in O.find(f'way[@id="{i}"]').findall('nd')]
def polys(p):return [o for o in getattr(p,'geoms',[p]) if o.geom_type=='Polygon' and o.area>.03]
def out(p):
 p=orient(p,1);return dict(outer=list(p.exterior.coords),holes=[list(z.coords) for z in p.interiors])
beach=Polygon(way(564995117));main=LineString(way(22493499))
landCap=poly([(423,-534),(598,-533),(598,-355),(465,-345),(422,-424)])
props=[]
for w in O.findall('way'):
  info={n.get('k'):n.get('v') for n in w.findall('tag')}; wid=w.get('id')
  points=[N[n.get('ref')] for n in w.findall('nd')]
  if len(points)<2:continue
  if 'highway' in info:
   geom=LineString(points).buffer(4.8 if info['highway']=='primary' else 2.8)
  elif (len(points)>3 and points[0]==points[-1]) and ('building' in info or info.get('amenity')=='parking' or info.get('landuse') in ('farmland','residential') or info.get('natural')=='water'):
   geom=Polygon(points).buffer(1.85)
  else:continue
  if geom.intersects(landCap):props.append(geom)
avoid=unary_union(props)
# The green patch visible at the north dry backing; remove every mapped building and aisle.
grass=poly([(435,-526),(450,-529),(469,-522),(483,-523),(488,-509),(482,-492),(473,-486),(461,-493),(446,-491),(439,-499)])
grass=grass.intersection(landCap).intersection(beach).difference(avoid).difference(main.buffer(12))
# The beach's visual landward interior. Exact latest shoreline is out of scope.
sand=poly([(466,-526),(543,-527),(566,-516),(569,-491),(573,-449),(572,-420),(575,-391),(572,-362),(548,-354),(519,-358),(507,-385),(497,-418),(493,-453),(484,-486),(472,-501)])
sand=sand.intersection(landCap).intersection(beach).difference(avoid).difference(main.buffer(9.5)).difference(grass)
a=[p for p in polys(sand) if p.area>10]
b=[p for p in polys(grass) if p.area>2.5]
assert a and b and sum(o.area for o in a)>2200
assert min(p.distance(main) for p in a)>9.4 and min(p.distance(main) for p in b)>11.9
P=dict(asset='bonggil-landward-sandscape',beachWay=564995117,mainCoastWay=22493499,sand=[out(g) for g in a],grass=[out(g) for g in b],scope=out(landCap),shoreSafeDistanceM=min(p.distance(main) for p in a+b),sandAreaM2=sum(p.area for p in a),grassAreaM2=sum(p.area for p in b),roadAndBuildingGuard=[out(p) for p in polys(avoid.intersection(landCap))],target=pix(520,-442),sandsView=pix(523,-424),duneView=pix(485,-510),referenceCoast=list(main.intersection(landCap.buffer(60)).coords),sourceOSMSHA256=hashlib.sha256(A.read_bytes()).hexdigest(),imageryViewport=[18,225357,103174],offshoreAssetsUnmodified=['munmu-daewangam.glb','igyeondae-pavilion-exterior-city.glb','gampo-nature-coast.glb'])
print('sand',P['sandAreaM2'],'grass',P['grassAreaM2'],'shore',P['shoreSafeDistanceM'], 'bounds',landCap.bounds, 'grass shapes',[(p.bounds,p.area) for p in b])
B.write_text(json.dumps(P,ensure_ascii=False,separators=(',',':'))+'\n')
