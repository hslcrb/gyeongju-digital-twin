"""Record the same-site southern visible corridor; imagery is not distributed."""
import math,json,sys,xml.etree.ElementTree as ET
from pathlib import Path
from shapely.geometry import Polygon,LineString,box
from shapely.geometry.polygon import orient
D=json.loads(Path(sys.argv[1]).read_text()); O=ET.parse(sys.argv[2]).getroot()
F=111320*math.cos(math.radians(35.832))
def xy(lo,la):return [(lo-129.211)*F,(la-35.832)*111132]
def px(x,y):
 a=(225150*256+x)/(256*2**18);b=(103077*256+y)/(256*2**18)
 return xy(a*360-180,math.degrees(math.atan(math.sinh(math.pi*(1-2*b)))))
nodes={n.get('id'):xy(float(n.get('lon')),float(n.get('lat'))) for n in O.findall('node')}
def w(i):return [nodes[n.get('ref')] for n in O.find(f'way[@id="{i}"]').findall('nd')]
R=D['rectM']; seam=R[1]; bottom=px(0,1080)[1]; rect=box(R[0],bottom,R[2],seam)
got=Polygon(w(42432304)); ext=Polygon([px(x,y) for x,y in [
 (253,750),(623,750),(601,772),(580,801),(569,828),(563,864),(566,896),(563,925),(565,950),(565,980),(571,1011),(569,1042),(573,1080),(294,1080),(293,1045),(290,1015),(284,984),(281,945),(278,914),(274,879),(270,844),(270,819),(267,793),(266,773)]])
ext=ext.intersection(got).intersection(rect)
assert ext.is_valid and ext.area>20000
# Reuse the exact old cross-section endpoints (extractor quantization is sub-mm).
cap=LineString([(R[0],seam),(R[2],seam)])
old=Polygon(D['water'][0]['outer'],D['water'][0]['holes']).intersection(cap)
assert old.length>155 and ext.intersection(cap).hausdorff_distance(old)<.002
walk={}
for i in (277271945,361265511):
 q=LineString(w(i)).intersection(rect)
 if q.is_empty:continue
 walk[i]=q.distance(ext)
 for chain in getattr(q,'geoms',[q]):
  if chain.geom_type=='LineString':assert chain.distance(ext)>5
def out(p):
 p=orient(p,1)
 return {'outer':list(p.exterior.coords),'holes':[list(q.coords) for q in p.interiors]}
D.update(rectM=[R[0],bottom,R[2],R[3]],extensionSeamNorthM=seam,extensionWater=[out(ext)],extensionAreaM2=ext.area,existingMappedTrailDistanceM=walk)
Path(sys.argv[3]).write_text(json.dumps(D,ensure_ascii=False,separators=(',',':'))+'\n')
print('south',bottom,'north seam',seam,'length',seam-bottom,'area',ext.area,'mapped far path',walk)
