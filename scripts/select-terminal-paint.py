"""Trace only individual visible aligned white strokes, with separately conserved host support."""
import json,math,sys,hashlib
from pathlib import Path
from shapely.geometry import Polygon,LineString,Point
from shapely.ops import unary_union
from xml.etree import ElementTree as ET
R=Path(sys.argv[1]);O=Path(sys.argv[2]);SOURCE=Path(sys.argv[3]);F=111320*math.cos(math.radians(35.832))
def xy(lon,lat):return ((lon-129.211)*F,(lat-35.832)*111132)
def p(u,v):
 n=2**27;x=(450308*256+u)/n;y=(206169*256+v)/n
 return xy(x*360-180,math.degrees(math.atan(math.sinh(math.pi*(1-2*y)))))
regions={
 'north':[(36,106,44.2,123.7),(41,104,49.0,121.4),(45.6,101.9,53.6,119.1),(50.2,99.4,58.2,116.7),(59.4,96.4,66,113.8),(63.8,94.0,71.8,111.9),(68.8,92.3,76.8,109.7),(73.6,90.7,81.5,107.6),(78.7,88.9,86.4,105.8),(86.3,87.0,94.3,104.3),(90.8,84.9,98.8,102.0),(95.1,83.9,103.1,101.8),(99.8,83.1,107.8,100.5)],
 'south':[(42.1,129.7,49.5,144.7),(46.5,126.1,54.1,142.5),(50.8,123.9,58.6,140.6),(55.5,122.1,63.5,138.9),(60.2,120.4,68.4,136.7),(64.7,118.2,73.4,135.1),(69.4,116.5,77.8,133.8),(74.1,114.2,82.0,132.1),(78.8,112.0,87.3,129.6),(83.4,109.5,91.5,126.7),(94.4,104.6,102.5,123.0),(98.9,103.1,107.0,121.8),(103.1,101.4,111.4,119.7),(107.3,100.9,115.7,117.9),(112.1,100.2,119.8,115.6)]
}
def surfaces(mode):
 T=json.loads((R/(mode+'-clip.json')).read_text())
 return T,unary_union([Polygon([g['v'][i][:2] for i in f]) for k,g in T.items() if k.startswith(('Surface_Public_Asphalt','streetsasphalt','street-jointsasphalt')) for f in g['f']])
def shape(q,w):
 a,b,c,d=q
 # Source pixel interval approximates a photographed stroke. Ends and width are
 # ordinary image estimates; no repetition is filled underneath a vehicle.
 dx,dy=c-a,d-b;k=w/math.hypot(dx,dy);u=-dy*k;v=dx*k
 return Polygon([p(a-u,b-v),p(c-u,d-v),p(c+u,d+v),p(a+u,b+v)])
A,AC=surfaces('central');B,BC=surfaces('city')
osm=ET.parse(R/'terminal-osm.xml');N={e.get('id'):(float(e.get('lon')),float(e.get('lat'))) for e in osm.findall('node')}
way=next(e for e in osm.findall('way') if e.get('id')=='1164614198')
nodes=[xy(*N[r.get('ref')]) for r in way.findall('nd')]
verified={};rejected=[]
for half,rows in regions.items():
 for i,q in enumerate(rows):
  key=f'{half}_{i+1:02d}';S=shape(q,.83)
  ca=S.intersection(AC.buffer(-.02)).area/S.area;cb=S.intersection(BC.buffer(-.02)).area/S.area
  print(key,'central/ city overlap',round(ca,3),round(cb,3),'from OSM',round(S.distance(LineString(nodes)),2))
  if ca>=.997 and cb>=.997:
   verified[key]={'pixels':q,'poly':list(S.exterior.coords)[:-1],'area':S.area}
  else:rejected.append([key,round(ca,6),round(cb,6)])
print('kept:',list(verified),len(verified))
codes={mode:hashlib.sha256((SOURCE/name).read_bytes()).hexdigest() for mode,name in [('central','road-network-central.glb'),('city','city-detail.glb')]}
D={'hostRevision':codes,'origin':xy(*N['10831436517']),'node':10831436517,'way':1164614198,'OSMxy':nodes,'imagery':{'z':19,'x':450308,'y':206169,'sourceDate':'2024-02-10','sourceAGL':'GE01','resolutionMetres':.46,'accuracyMetres':5,'metaId':5395182},'panels':verified,'unsupported':rejected}
O.write_text(json.dumps(D,ensure_ascii=False,indent=2)+'\n')
