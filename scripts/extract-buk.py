"""Select a dry strip visible in the orthophoto and described in the city's dated flower photos."""
import json,math,sys
from pathlib import Path
from xml.etree import ElementTree as ET
sys.path.insert(0,__import__('os').environ.get('PYTHONPATH','').split(':')[0])
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
R=ET.parse(sys.argv[1]);OUT=Path(sys.argv[2]);F=111320*math.cos(math.radians(35.832))
def xy(lon,lat): return [(lon-129.211)*F,(lat-35.832)*111132]
def ortho(px,py):
 n=2**26;u=(225181*256+px)/n;v=(103081*256+py)/n
 return xy(u*360-180,math.degrees(math.atan(math.sinh(math.pi*(1-2*v)))))
N={n.get('id'): xy(float(n.get('lon')),float(n.get('lat'))) for n in R.findall('node')}
wn={n.get('id'):n for n in R.findall('way')}
def way(id):
 n=wn[str(id)];return [N[x.get('ref')] for x in n.findall('nd')]
# Trim the measured vegetation-only strip well before the curb/side scan and the lower tread.
candidate=Polygon([ortho(*p) for p in [(310,391),(340,405),(374,421),(403,435),(439,449),(471,460),(496,467),(516,472),(529,475),(523,494),(504,495),(476,492),(450,482),(419,465),(389,453),(359,438),(336,427),(315,413)]])
WB=box(2540,935,2920,1230)
water=Polygon(way(361265541)).buffer(0).intersection(WB)
# Lower line is visibly taken as a tread buffer without an invented transit or access tag.
lower=LineString([ortho(*p) for p in [(270,407),(320,435),(365,456),(415,478),(465,497),(510,506),(563,502),(600,501)]])
guardList=[(1353619522,5.0),(216551445,5.0),(556933606,2.4)]
guards=[]
for id,b in guardList:
 p=LineString(way(id)).intersection(WB); guards.append((id,p,b))
G=unary_union([p.buffer(b) for _,p,b in guards]+[lower.buffer(2.0)])
S=candidate.difference(G.union(water.buffer(3.0))).buffer(-.35)
assert S.geom_type=='Polygon' and 390<S.area<1500,(S.geom_type,S.area)
def enc(p):return {'outer':list(p.exterior.coords)[:-1],'holes':[list(q.coords)[:-1] for q in p.interiors]}
def as_lines(g):return [list(p.coords) for p in getattr(g,'geoms',[g]) if p.geom_type=='LineString' and p.length]
D=dict(clip=enc(S),patchArea=S.area,orthoAnchor={'z':18,'x':225181,'y':103081},center=ortho(426,458),detail=ortho(450,470),riverPolygons=[enc(p) for p in getattr(water,'geoms',[water]) if p.geom_type=='Polygon'],riverOSM=361265541,wayGuards=[{'way':i,'buffer':b,'lines':as_lines(g)} for i,g,b in guards]+[{'way':None,'buffer':2.0,'lines':as_lines(lower),'source':'orthophoto tread only'}])
OUT.write_text(json.dumps(D,ensure_ascii=False,indent=2)+'\n');print('area',S.area,'bounds',S.bounds,'water min dist',S.distance(water),'protected paths min',S.distance(G),'center',D['center'],'detail',D['detail'])
