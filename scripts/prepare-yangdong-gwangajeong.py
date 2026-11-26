"""Archive only the assembly's public building outline, wall and approach lines."""
import math,sys,hashlib,json,gzip
import xml.etree.ElementTree as E
from pathlib import Path
from PIL import Image
from shapely.geometry import Polygon,LineString,box
import numpy as np
osm,dem,parent,out=map(Path,sys.argv[1:])
r=E.parse(osm).getroot();mx=111320*math.cos(math.radians(35.832))
n={p.attrib['id']:((float(p.attrib['lon'])-129.211)*mx,(float(p.attrib['lat'])-35.832)*111132) for p in r.findall('node')}
ways={w.attrib['id']:w for w in r.findall('way')}
def p(w):return [n[k.attrib['ref']] for k in ways[str(w)].findall('nd')]
rel=next(x for x in r.findall('relation') if x.attrib['id']=='10961795')
roles={i.attrib['role']:int(i.attrib['ref']) for i in rel.findall('member')}
assert roles=={'outer':374496164,'inner':788202754}
rect=(3657,18575,3740,18655);clip=box(*rect); a,b,c,d=rect
outer=p(roles['outer']);hole=p(roles['inner'])
arch=Polygon(outer,[hole]);assert arch.is_valid and clip.covers(arch) and 270<arch.area<278
path=LineString(p(374018352)).intersection(clip)
assert path.geom_type=='LineString' and path.length>55
walls={}
for id in (789729294,789729295):
    geom=LineString(p(id)).intersection(clip)
    if geom.geom_type=='LineString':walls[id]=list(geom.coords)
with Image.open(dem) as im:
    g=np.asarray(im);sx,sy,_=im.tag_v2[33550];_,_,_,lon,lat,_=im.tag_v2[33922]
def S(x,y):
    u=(129.211+x/mx-lon)/sx;v=(lat-(35.832+y/111132))/sy
    i,j=int(u),int(v);a,b=u-i,v-j
    return float(g[j,i]*(1-a)*(1-b)+g[j,i+1]*a*(1-b)+g[j+1,i]*(1-a)*b+g[j+1,i+1]*a*b)
ys=list(range(b,d,4))+[d];xs=list(range(a,c,4))+[c]
heights=[[round(S(x,y),4) for x in xs] for y in ys]
har=[n0 for n0 in arch.centroid.coords[0]]; print('height',S(*har), 'courtyard',Polygon(hole).area)
P=json.load(gzip.open(parent,'rt'))['grid'];arr=P['heights']
def project(x,y):
 u=(x-P['x'])/P['step'];v=(y-P['y'])/P['step'];i,j=int(u),int(v);a,b=u-i,v-j
 aa,bb,cc,dd=arr[j][i],arr[j][i+1],arr[j+1][i],arr[j+1][i+1]
 return 2*(aa+(bb-aa)*a+(dd-bb)*b if a>=b else aa+(dd-cc)*a+(cc-aa)*b)
center=[round(x,4) for x in har]
D=dict(relation=10961795,outerId=roles['outer'],courtyardId=roles['inner'],footwayId=374018352,rect=rect,
       outer=outer,courtyard=hole,approach=list(path.coords),walls=walls,center=center,areaM2=round(arch.area,3),
       siteDatum=round(2*S(*har),3),regionalDatum=round(project(*har),3),
       xSamples=xs,ySamples=ys,heights=heights,osmSha=hashlib.sha256(osm.read_bytes()).hexdigest(),demSha=hashlib.sha256(dem.read_bytes()).hexdigest(),
       attribution='© OpenStreetMap contributors / ODbL 1.0; Copernicus DEM GLO-30')
out.write_text(json.dumps(D,ensure_ascii=False,separators=(',',':'))+'\n')
