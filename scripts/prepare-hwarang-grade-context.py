"""Extract only the public approach OSM centreline and local Copernicus sample grid."""
from PIL import Image
from pathlib import Path
from xml.etree import ElementTree as X
import sys,json,math,hashlib
osm,dem,local,out=map(Path,sys.argv[1:])
r=X.parse(osm).getroot(); im=Image.open(dem); d=json.loads(local.read_text())
sx,sy,_=im.tag_v2[33550];_,_,_,ox,oy,_=im.tag_v2[33922]
mx=111320*math.cos(math.radians(35.832));my=111132.
N={n.attrib['id']:((float(n.attrib['lon'])-129.211)*mx,(float(n.attrib['lat'])-35.832)*my) for n in r.findall('node')}
source=next(w for w in r.findall('way') if w.attrib['id']=='971088526')
tags={n.attrib['k']:n.attrib['v'] for n in source.findall('tag')}
assert tags.get('highway')=='service' and tags.get('name')=='석현로'
P=[N[n.attrib['ref']] for n in source.findall('nd')]
def height(x,y):
 u=(129.211+x/mx-ox)/sx;v=(oy-(35.832+y/my))/sy;i,j=int(u),int(v);a,b=u-i,v-j
 return round(2*((1-a)*(1-b)*im.getpixel((i,j))+a*(1-b)*im.getpixel((i+1,j))+(1-a)*b*im.getpixel((i,j+1))+a*b*im.getpixel((i+1,j+1))),3)
rect=[-3110,3000,-2715,3405]
xs=list(range(-3110,-2700,10));ys=list(range(3000,3420,10))
doc={'basis':'Copernicus GLO-30 blend; world vertical intentionally doubled; not a grade survey','license':'OSM ODbL-1.0; Copernicus DEM GLO-30',
     'way':971088526,'wayClass':'service','wayName':'석현로','surfaceWidthMetres':3.3,'sourceTagsWithMarkingEvidence':{k:tags[k] for k in tags if k in ('lanes','width','markings','crossing:markings')},
     'roadCentreline':[[round(x,4),round(y,4)] for x,y in P], 'rect':rect,'x':xs,'y':ys,
     'highGrid':[[height(x,y) for x in xs] for y in ys],'oldHallDatum':d['plazaLevel'],
     'osmSha256':hashlib.sha256(osm.read_bytes()).hexdigest(),'demSha256':hashlib.sha256(dem.read_bytes()).hexdigest()}
out.write_text(json.dumps(doc,ensure_ascii=False,separators=(',',':'))+'\n')
