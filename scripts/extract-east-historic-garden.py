import math,sys,json,hashlib,xml.etree.ElementTree as ET
from pathlib import Path
from shapely.geometry import Polygon,LineString,Point,box
from shapely.ops import unary_union
from shapely.geometry.polygon import orient
osm,gyerim,old,out=map(Path,sys.argv[1:])
A=ET.parse(osm).getroot(); Z=256*2**18; F=111320*math.cos(math.radians(35.832))
def metric(lo,la): return [(lo-129.211)*F,(la-35.832)*111132]
def M(x,y):return [round(z,6) for z in metric((225166*256+x)*360/Z-180,math.degrees(math.atan(math.sinh(math.pi*(1-2*(103088*256+y)/Z)))))]
Nodes={n.attrib['id']:metric(float(n.attrib['lon']),float(n.attrib['lat'])) for n in A.findall('node')}
Ways={int(w.attrib['id']):w for w in A.findall('way')}
def coords(i):return [Nodes[n.attrib['ref']] for n in Ways[i].findall('nd') if n.attrib['ref'] in Nodes]
def corners(a,b,c,d):
 p=M(a,b);q=M(c,d);return box(p[0],q[1],q[0],p[1])
north=Polygon(coords(42437451));tower=Polygon(coords(382132601))
south=unary_union([Polygon(coords(i)) for i in (382133887,382133888)])
G=Polygon(json.loads(gyerim.read_text())['boundary'])
DA=Polygon(json.loads(old.read_text())['parkFootprintXYM'])
bounds=north.union(south).bounds
areas=[north.buffer(2),south.buffer(2)]
paths={0:[],1:[]}
for i,w in Ways.items():
 tags={j.attrib['k']:j.attrib['v'] for j in w.findall('tag')}
 if tags.get('bridge') in ('yes','viaduct') or tags.get('tunnel')=='yes' or tags.get('highway') not in ('footway','path','pedestrian'):continue
 ps=coords(i)
 if len(ps)<2:continue
 for site,area in enumerate(areas):
  q=LineString(ps).intersection(area)
  for s in getattr(q,'geoms',[q]):
   if s.geom_type=='LineString' and s.length>3.:
    paths[site].append(dict(way=i, coords=list(s.coords),width=2.0 if site==0 else 2.55))
assert len(paths[0])>=14 and len(paths[1])>=3
buffers=[unary_union([LineString(x['coords']).buffer(x['width']*.5+.22,quad_segs=6) for x in p]) for p in paths.values()]
# Photo evidence for northern meadow texture; red/orange field palette documented by municipality.
# These visual bands are not survey/exact planting operations. Orthophoto outlines identify garden compartments.
P=[
 ('북동 바깥_금영화',0,'eschscholzia',[(350,106),(365,106),(385,113),(399,117),(405,139),(400,156),(383,163),(365,158),(357,146),(353,128)],1.6),
 ('동편_분홍초화',0,'pink',[(399,173),(413,173),(421,187),(423,208),(419,229),(401,237),(389,228),(383,210),(385,194)],1.8),
 ('북편_분홍초화',0,'pink',[(282,114),(302,110),(315,115),(329,118),(339,134),(337,143),(321,149),(302,148),(290,142),(278,131)],2.4),
 ('중심왼편_혼합양귀비',0,'poppy',[(262,148),(273,145),(287,151),(294,169),(289,181),(279,184),(264,175),(253,169),(254,157)],3.0),
 ('서편_붉은양귀비',0,'poppy',[(218,162),(238,157),(249,162),(252,174),(258,186),(259,200),(253,212),(235,211),(224,199),(216,185)],2.1),
 ('중심동편_오렌지초화',0,'eschscholzia',[(335,153),(351,152),(367,166),(372,187),(366,202),(354,211),(345,204),(343,189),(337,176)],1.8),
 ('남편_분홍과백색',0,'pink',[(279,209),(292,202),(307,211),(327,211),(338,224),(333,242),(322,250),(305,251),(293,242),(280,236),(270,224)],2.6),
 ('남측곡선_붉은양귀비',0,'poppy',[(223,225),(239,223),(255,224),(267,236),(272,247),(265,256),(251,260),(243,252),(227,251),(220,241)],2.3),
 ('해자방향_양귀비띠',1,'poppy',[(361,484),(397,471),(424,450),(437,445),(447,467),(455,483),(439,504),(402,523),(367,550),(351,546)],1.30),
 ('해자방향_금영화띠',1,'eschscholzia',[(363,558),(398,530),(445,507),(468,491),(478,512),(487,538),(477,549),(404,555),(381,574),(341,607),(351,577)],1.55),
 ('동쪽긴_양귀비띠',1,'poppy',[(460,425),(505,409),(542,394),(582,384),(604,383),(615,399),(583,417),(530,440),(485,472),(477,467)],1.32),
 ('동쪽긴_금영화띠',1,'eschscholzia',[(488,480),(534,451),(576,425),(623,399),(642,399),(652,408),(606,435),(544,471),(501,499),(495,500)],1.55),
]
outbeds=[];used=[Polygon(),Polygon()]
def rings(s):return dict(outer=list(orient(s,sign=1).exterior.coords),holes=[list(a.coords) for a in s.interiors])
for n,i,s,p,r in P:
 q=Polygon([M(*v) for v in p]).buffer(0).intersection((north,south)[i].buffer(-1.2)).difference(buffers[i]).difference(used[i])
 for t in getattr(q,'geoms',[q]):
  if t.geom_type!='Polygon' or t.area<6:continue
  assert not any(t.intersects(a) for a in [G,DA,tower])
  outbeds.append(dict(name=n,site=i,species=s,relativeDensity=r,area=round(t.area,4),rings=rings(t),imageryPx=p));used[i]=used[i].union(t)
assert len(outbeds)>=12
allbeds=unary_union(used)
d=dict(site='east-historic-garden',officialReferenceSeason='Example May–early June (not current bloom)',northWay=42437451,southernBoundaries=[382133887,382133888],siteBoundsM=list(bounds),beds=outbeds,paths=paths,
 controlTower=382132601,nearbyDistanceM={'Cheomseongdae':allbeds.distance(tower),'Gyerim':allbeds.distance(G),'Daereungwon':allbeds.distance(DA)},targets=[M(304,183),M(420,517)],imagery={'zoom':18,'tileOrigin':[225166,103088]},sourceHash=hashlib.sha256(osm.read_bytes()).hexdigest(),license='ODbL 1.0 (mapped geometry). Species and scale are interpretive.')
out.write_text(json.dumps(d,ensure_ascii=False,separators=(',',':'))+'\n')
print('paths',[(i,len(q),round(sum(LineString(p['coords']).length for p in q))) for i,q in paths.items()],'beds',[(i,sum(t['area'] for t in outbeds if t['site']==i)) for i in (0,1)],'near',d['nearbyDistanceM'],'targets',d['targets'])
