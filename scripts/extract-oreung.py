"""Orthophoto/OSM plan for five visible mound outer surfaces, public footpaths and documented pine belt."""
import hashlib,json,math,sys,xml.etree.ElementTree as E
from pathlib import Path
import numpy as np
from shapely.geometry import Polygon,LineString,Point,box
from shapely.ops import unary_union
osm,out=map(Path,sys.argv[1:])
R=E.parse(osm).getroot()
n={q.get('id'):(float(q.get('lon')),float(q.get('lat'))) for q in R.findall('node')};
F=111320*math.cos(math.radians(35.832));S=256*2**18
def xy(lon,lat):return [[round((lon-129.211)*F,6),round((lat-35.832)*111132,6)]][0]
def ort(x,y):
 a=(225157*256+x)/S;b=(103098*256+y)/S
 return xy(a*360-180,math.degrees(math.atan(math.sinh(math.pi*(1-2*b)))))
def way(i):
 w=R.find(f"./way[@id='{i}']");return [xy(*n[q.get('ref')]) for q in w.findall('nd') if q.get('ref') in n]
# Fit the second annotated aerial to the georeferenced tile using six immutable public-visible ties.
Q=np.array([[262,275,1],[624,125,1],[646,369,1],[94,390,1],[277,382,1],[199,213,1]])
P=np.array([[295,294],[717,142],[745,421],[96,435],[310,429],[200,226]])
fit=np.linalg.lstsq(Q,P,rcond=None)[0];e=np.linalg.norm(Q@fit-P,axis=1)
def px(x,y):return (np.array([x,y,1])@fit)*[587/800,345/470]+[68,53]
p=lambda x,y:ort(*px(x,y))
tasks=[
 ('west','서쪽 큰 주봉',[(412,253),(420,238),(441,224),(463,222),(483,230),(497,249),(500,272),(488,294),(478,309),(455,315),(434,312),(414,297),(410,280)],[(456,265,9.91)]),
 ('south-twin','남동쪽 표주박형',[(534,317),(543,305),(557,298),(569,300),(578,297),(592,299),(604,310),(606,322),(599,333),(586,340),(574,336),(562,340),(549,338),(538,330)],[(556,317,5.97),(586,318,4.56)]),
 ('central','중앙 원형',[(510,258),(520,244),(538,238),(556,239),(572,251),(579,264),(577,279),(565,292),(550,298),(530,294),(517,286),(508,272)],[(545,266,6.75)]),
 ('north','북쪽 소봉',[(522,199),(531,188),(545,185),(556,190),(562,201),(557,212),(546,222),(533,219),(524,212)],[(544,201,3.56)]),
 ('east','북동쪽 낮은 봉분',[(572,213),(583,206),(598,206),(607,215),(610,224),(598,234),(584,233),(574,225)],[(591,220,1.82)])
]
# Oblique photo confirms six recognizable crowns across five enclosures; no archaeological plan inferred.
m=[]
for id,name,points,peaks in tasks:
 f=[p(*s) for s in points]; poly=Polygon(f);assert poly.is_valid
 q=[[*p(x,y),h] for x,y,h in peaks];assert all(poly.covers(Point(a,b)) for a,b,_ in q)
 m.append({'id':id,'name':name,'outline':f,'peaks':q,'area':round(poly.area,6),'sourcePixel':points})
PARK=Polygon(way(477256796));F0=box(*[-428,-1136,-90,-774]);shrine=Polygon(way(1168383405));visitorStructures=Polygon(way(1168383406))
# The park boundary is not a free access declaration. Clip known external visitor way data only.
paths={}
for i in [372398307,372398317,941771649,941771654]:
 l=LineString(way(i)).intersection(PARK).intersection(F0).difference(shrine.buffer(8)).difference(visitorStructures.buffer(2.5))
 paths[i]=[list(g.coords) for g in getattr(l,'geoms',[l]) if g.geom_type=='LineString' and g.length>2]
assert all(paths.values())
wood={}
for i in (941771655,941771656,941771657):
 g=Polygon(way(i)).intersection(F0).intersection(PARK).difference(shrine.buffer(12)).difference(visitorStructures.buffer(7))
 for z,j in enumerate(getattr(g,'geoms',[g])):
  if j.geom_type=='Polygon' and j.area>40:wood[f'{i}:{z}']=dict(outer=list(j.exterior.coords),holes=[list(x.coords) for x in j.interiors])
lawn=Polygon([ort(x,y) for x,y in [(331,342),(330,300),(335,264),(368,248),(381,237),(414,225),(450,209),(482,196),(523,189),(555,166),(569,171),(579,213),(586,252),(584,301),(587,347),(559,354),(528,350),(489,350),(454,356),(416,357),(377,365),(347,359)]])
sites=[Polygon(v['outline']) for v in m];assert all(lawn.covers(v) for v in sites)
assert all(not a.intersects(b) for i,a in enumerate(sites) for b in sites[i+1:])
assert PARK.covers(lawn)
d={'site':'Oreung present exterior','parkWay':477256796,'mounds':m,'paths':paths,'woodland':wood,'lawn':list(lawn.exterior.coords),'target':ort(487,285),
 'moundView':ort(473,284),'publicPathView':ort(463,365),'imageryTileOrigin':[225157,103098],'imageryZoom':18,'secondaryTieRMSErrorM':float(np.sqrt((e**2).mean())*587/800*.48419),
 'sourceOSMSHA256':hashlib.sha256(osm.read_bytes()).hexdigest(),'attribution':'© OpenStreetMap contributors · ODbL 1.0. Outlines are image approximations; no archaeological survey or original imagery in asset.',
 'moundSources':'Five exterior bodies; one southern double crest. Published numbers and some heights differ. Only largest official approx 10m used as scale anchor; others visual approximation.'}
out.write_text(json.dumps(d,ensure_ascii=False,separators=(',',':'))+'\n')
print('lawn:',lawn.bounds,'mounds:',[(t['id'],[round(x,1) for x in Polygon(t['outline']).bounds],t['area']) for t in m]);print('trail metres',sum(LineString(e).length for a in paths.values() for e in a),'wood',[(i,round(Polygon(p['outer'],p['holes']).area,2)) for i,p in wood.items()],'targets',d['target'],d['publicPathView'])
