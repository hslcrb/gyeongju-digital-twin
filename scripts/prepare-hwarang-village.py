"""Store hand-picked roof/apron geometry from source imagery, the OSM route and DEM."""
import xml.etree.ElementTree as X
from pathlib import Path
import sys,json,math,gzip,hashlib
from PIL import Image
from shapely.geometry import Polygon,Point,LineString,box
import numpy as np
osm,dem,parent,ortho,out=map(Path,sys.argv[1:])
mx=111320*math.cos(math.radians(35.832));my=111132.
def metric(lon,lat):return ((lon-129.211)*mx,(lat-35.832)*my)
zoom=18;tilex=225136;tiley=103064;S=256*2**zoom
def xy(p):
 u,v=p;lon=360*(tilex*256+u)/S-180;lat=math.degrees(math.atan(math.sinh(math.pi*(1-2*(tiley*256+v)/S))))
 return metric(lon,lat)
# Source image vertices; visible roof/parapet traces, not measured wall dimensions.
traces={
 'outer':[(168,323),(203,310),(247,289),(258,314),(273,320),(287,328),(299,341),(305,355),(308,369),(307,383),(301,397),(291,410),(277,419),(259,424),(242,422),(226,414),(215,405),(168,407)],
 'annex':[(168,325),(203,310),(225,349),(218,363),(218,374),(223,389),(216,405),(168,406)],
 'upperWing':[(207,307),(246,291),(263,329),(223,346)],
 'roofWalk':[(226,363),(236,353),(250,349),(266,345),(281,347),(290,359),(294,372),(292,384),(282,394),(266,399),(254,397),(244,407),(231,408),(222,402),(228,391),(221,381)],
 'roofGreenA':[(256,364),(264,358),(276,357),(281,365),(278,372),(272,377),(260,377),(253,372)],
 'roofGreenB':[(230,385),(237,381),(245,386),(249,395),(243,401),(233,402),(228,396)],
 'arrival':[(304,356),(336,348),(349,371),(352,385),(343,401),(330,415),(306,411),(298,397),(304,381)],
}
R={k:[tuple(round(q,5) for q in xy(v)) for v in vv] for k,vv in traces.items()}
O=Polygon(R['outer']);assert O.is_valid and 3000<O.area<4300
root=X.parse(osm).getroot()
po=next(n for n in root.findall('node') if n.attrib['id']=='8198918389')
pin=metric(float(po.attrib['lon']),float(po.attrib['lat']));assert O.covers(Point(pin))
N={x.attrib['id']:metric(float(x.attrib['lon']),float(x.attrib['lat'])) for x in root.findall('node')}
wa=next(x for x in root.findall('way') if x.attrib['id']=='971088526')
E=(-2981,3143,-2863,3248);rect=box(*E);a,b,c,d=E
path=LineString([N[n.attrib['ref']] for n in wa.findall('nd')]).intersection(rect)
paths=[list(s.coords) for s in (path.geoms if hasattr(path,'geoms') else [path]) if s.geom_type=='LineString' and s.length>4]
assert paths
with Image.open(dem) as im:
 g=np.asarray(im);sx,sy,_=im.tag_v2[33550];_,_,_,cutx,cuty,_=im.tag_v2[33922]
def dm(x,y):
 u=(129.211+x/mx-cutx)/sx;v=(cuty-(35.832+y/my))/sy
 i,j=int(u),int(v);a,b=u-i,v-j
 return float(g[j,i]*(1-a)*(1-b)+g[j,i+1]*a*(1-b)+g[j+1,i]*b*(1-a)+g[j+1,i+1]*a*b)
x=list(range(a,c,4))+[c];y=list(range(b,d,4))+[d]
h=[[round(dm(i,j),5) for i in x] for j in y]
datum=np.median([dm(*xy(p)) for p in [(329,369),(332,384),(324,402),(321,356)]])*2
assert rect.covers(O) and rect.covers(Polygon(R['arrival']))
dictionaries=dict(site='Hwarang Village Exhibition Hall exterior',osmPoi=8198918389,osmApproach=971088526,osmAttraction=1167349086,rect=E,officialMapId=5,
 imagery={'service':'Esri World Imagery','zoom':zoom,'tileOrigin':[tilex,tiley],'controlPixel':[256.00284,373.99196],'control':list(pin),'tracedPixels':traces,'imageSha':hashlib.sha256(ortho.read_bytes()).hexdigest()},
 rings=R,route=paths,plazaLevel=round(float(datum),3),xs=x,ys=y,heights=h,areaM2=round(O.area,2),point=[round(q,5) for q in O.centroid.coords[0]],
 facadeCenter=xy((306,374)),curveCutline=10,
 roofHanok=[{'pos':xy((292,357)),'rot':-.32,'width':9.3,'depth':5.7}, {'pos':xy((245,379)),'rot':-.44,'width':6.4,'depth':4.7}],
 limits='Visible exterior only. Orthophoto roof trace and photo reference; not surveyed wall outlines, structural sizes or current access.',
 hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (osm,dem,parent)})
out.write_text(json.dumps(dictionaries,ensure_ascii=False,separators=(',',':'))+'\n')
print(dictionaries['point'],dictionaries['plazaLevel'],dictionaries['areaM2'],[round(LineString(p).length,2) for p in paths]);print(O.bounds,Polygon(R['arrival']).bounds)
