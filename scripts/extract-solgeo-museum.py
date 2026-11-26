"""Georeference manually observed public roof envelopes and narrow OSM park paths."""
import argparse,math,hashlib,json,xml.etree.ElementTree as ET
from pathlib import Path
from shapely.geometry import LineString,box,Polygon
from shapely.ops import unary_union
p=argparse.ArgumentParser(description=__doc__);p.add_argument('osm',type=Path);p.add_argument('output',type=Path)
a=p.parse_args();raw=a.osm.read_bytes();R=ET.fromstring(raw)
def ll(px,py):
 z=18;n=2**z;x=(225216+px/256)/n;y=(103092+py/256)/n
 return [round(x*360-180,9),round(math.degrees(math.atan(math.sinh(math.pi*(1-2*y)))),9)]
def pix(lon,lat):
 n=2**18;x=(lon+180)/360*n;y=(1-math.asinh(math.tan(math.radians(lat)))/math.pi)/2*n
 return ((x-225216)*256,(y-103092)*256)
roof=[
 ('upper-bar',[(45,83),(87,73),(128,255),(86,265)],5.62),
 ('west-terraced-bar',[(129,425),(182,413),(272,696),(208,713)],6.01),
 ('center-north',[(185,394),(236,379),(287,543),(238,563)],6.88),
 ('middle-long',[(264,416),(331,394),(365,510),(300,539)],7.11),
 ('east-pond-edge',[(398,376),(442,364),(490,559),(446,574)],6.72),
 ('north-small',[(330,373),(380,359),(396,415),(349,430)],6.51),
 ('east-terraced-bar',[(360,473),(423,459),(465,650),(405,674)],6.18),
 ('south-square',[(279,634),(352,614),(388,742),(312,758)],7.70),
 ('south-west-infill',[(230,603),(282,589),(307,664),(264,685)],5.70),
]
def origin(x,y):
 return (310+x/4,409+y/4)
px_polys=[Polygon([origin(*p) for p in row]) for _,row,_ in roof]
def iterlines(g):
 if g.geom_type=='LineString' and g.length>2.8:yield g
 elif hasattr(g,'geoms'):
  for x in g.geoms:yield from iterlines(x)
nd={n.get('id'):[float(n.get('lon')),float(n.get('lat'))] for n in R.findall('node')}
ways={int(w.get('id')):(dict((t.get('k'),t.get('v')) for t in w.findall('tag')),[nd[n.get('ref')] for n in w.findall('nd')]) for w in R.findall('way')}
paths=[]
for oid in (1009211879,1009742243,1009633328):
 t,q=ways[oid];assert t['highway']=='footway'
 for seg in iterlines(LineString([pix(*c) for c in q]).intersection(box(280,361,484,613)).difference(unary_union(px_polys).buffer(2))):
  paths.append({'osmWay':oid,'lonLat':[ll(*v) for v in seg.coords],'surface':t.get('surface')})
aprons=[]
for shape in [[(90,275),(126,264),(174,408),(129,419)],[(413,357),(459,351),(507,558),(482,598),(468,527)]]:
 overlap=Polygon([origin(*p) for p in shape]).difference(unary_union(px_polys).buffer(.75))
 for item in ([overlap] if overlap.geom_type=='Polygon' else list(overlap.geoms)):
  if item.area>9 and not item.interiors:
   aprons.append([ll(*p) for p in item.exterior.coords])
water=ways[1009742242];assert water[0]['natural']=='water'
D={'name':'솔거미술관','address':'경주시 경감로 614 (엑스포공원·아평지 인근)','referenceLonLat':ll(386,535),'roofSource':'Visible exterior envelopes manually interpreted from Esri z18 imagery, not OSM building ways or cadastral survey',
'roofs':[{'id':k,'footprintLonLat':[ll(*origin(*p)) for p in pts+[pts[0]]],'heightModelM':h} for k,pts,h in roof],
'publicWaySegments':paths,'visibleApronTracesLonLat':aprons,'pond':{'osmWay':1009742242,'outlineLonLat':water[1]},
'osmHash':hashlib.sha256(raw).hexdigest(),'osmBBox':[129.285,35.8251,129.296,35.8313],'attribution':'© OpenStreetMap contributors, ODbL 1.0',
'sources':{
 'operator':'https://www.gjsam.or.kr/programs/page/page.aspx?mnu_uid=83','operatorExterior':'https://www.gjsam.or.kr/design/images/ko/img/03/inner_img_04.jpg',
 'designer':'https://iroje.com/newsletter/vol-112/','designerSlope':'https://iroje.com/newsletter/vol-114/',
 'walking':'https://www.gjsam.or.kr/programs/page/page.aspx?mnu_uid=164','aerial':'https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer'}}
a.output.write_text(json.dumps(D,ensure_ascii=False,indent=2)+'\n')
