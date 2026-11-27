"""Sample the public Copernicus tile and extract only the mapped local routes."""
from pathlib import Path
import argparse, gzip, hashlib, json, math
from PIL import Image
from shapely.geometry import LineString, box

p=argparse.ArgumentParser(description=__doc__)
p.add_argument('dem',type=Path)
p.add_argument('roads',type=Path)
p.add_argument('output',type=Path)
a=p.parse_args()
src=json.load(gzip.open(a.roads,'rt'))
bounds=[20110,-6140,20435,-5810]
roi=box(*bounds)
ways=[]
for oid,tags,parts in src['ways']:
    paths=[pts for pts in parts if LineString(pts).buffer(12).intersects(roi)]
    if paths:
        ways.append({'id':oid,'tags':tags,'paths':paths})
assert {w['id'] for w in ways}=={389527422,550097604,1010955825,1010955826,1010955827,1010955828},[w['id'] for w in ways]
im=Image.open(a.dem)
sx,sy,_=im.tag_v2[33550]
_,_,_,ox,oy,_=im.tag_v2[33922]
mx=111320*math.cos(math.radians(35.832));my=111132.
def high(x,y):
    # Pixel centers, not the GeoTIFF upper-left pixel corner.
    u=(129.211+x/mx-ox)/sx-.5
    v=(oy-(35.832+y/my))/sy-.5
    i,j=int(u),int(v);f,g=u-i,v-j
    return round(2*((1-f)*(1-g)*im.getpixel((i,j))+f*(1-g)*im.getpixel((i+1,j))+
                    (1-f)*g*im.getpixel((i,j+1))+f*g*im.getpixel((i+1,j+1))),3)
xs=list(range(bounds[0],bounds[2]+1,5))
ys=list(range(bounds[1],bounds[3]+1,5))
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
data={'rect':bounds,'verticalScale':2,'originalDSM':'Copernicus DEM GLO-30 / 250m derived regional simulation; reprojection per project convention',
      'fineGridMeaning':'30m source, sampled every 5m for mesh blending; not a surveyed road grade',
      'evidence':['https://dataspace.copernicus.eu/explore-data/data-collections/copernicus-contributing-missions/collections-description/COP-DEM','https://www.openstreetmap.org/copyright'],
      'demSha256':sha(a.dem),'roadDataSha256':sha(a.roads),'xs':xs,'ys':ys,
      'highGrid':[[high(x,y) for x in xs] for y in ys],'ways':ways}
a.output.write_text(json.dumps(data,ensure_ascii=False,separators=(',',':'))+'\n')
