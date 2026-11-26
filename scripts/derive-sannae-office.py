"""Derive the present west-side administrative block from official address + north-up imagery."""
import argparse,math,re,json,xml.etree.ElementTree as E
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('osm',type=Path);p.add_argument('officialHtml',type=Path);p.add_argument('out',type=Path);a=p.parse_args()
o=E.parse(a.osm).getroot()
w=next(w for w in o.findall('way') if w.get('id')=='175377159')
assert any(t.get('k')=='addr:street' and t.get('v')=='의곡2길' for t in w.findall('tag'))
s=a.officialHtml.read_text();assert '문복로 1822' in s and '의곡리182-5' in s
m=re.search(r'LatLng\((35\.\d+),\s*(129\.\d+)\)',s)
assert (float(m[1]),float(m[2]))==(35.7557870,129.044070)
z,i,j=18,225039,103159;N=2**z*256
fc=111320*math.cos(math.radians(35.832))
def LL(x,y):return [math.degrees(math.atan(math.sinh(math.pi*(1-2*(j*256+y)/N)))),360*(i*256+x)/N-180]
def P(lat,lon):return [(lon-129.211)*fc,(lat-35.832)*111132]
# Roof outer eaves only; dark east bridge/welfare roof excluded. Coordinates
# provided for reproduction, never intended as authoritative surveyed corners.
px=[[20.7,152.7],[104.2,162.1],[98.9,198.9],[15.1,189.4]]
world=[P(*LL(x,y)) for x,y in px];X,Y=[sum(v[k] for v in world)/4 for k in range(2)]
lat,lon=35.832+Y/111132,129.211+X/fc
a0,b0=world[3],world[2];theta=math.atan2(b0[1]-a0[1],b0[0]-a0[0]);C,S=math.cos(theta),math.sin(theta)
loc=[[(x-X)*C+(y-Y)*S,-(x-X)*S+(y-Y)*C] for x,y in world]
w0=(max(x for x,y in loc)-min(x for x,y in loc))*.5
d0=(max(y for x,y in loc)-min(y for x,y in loc))*.5
foot=[[-w0+1.3,-d0+1.04],[w0-1.13,-d0+1.04],[w0-1.13,d0-1.12],[-w0+1.3,d0-1.12]]
data=dict(site='산내면행정복지센터',address='경주시 산내면 문복로 1822',parcel='의곡리 182-5',officialMapPin=[float(m[1]),float(m[2])],supersededOsmWay=dict(id=175377159,street='의곡2길 5'),latitudeLongitude=[lat,lon],projectedCenter=[X,Y],orientationDegrees=math.degrees(theta),footprint=foot,roofHalfWidth=w0,roofHalfDepth=d0,levels=2,frontOnly=True,imagery=dict(z=z,tile=[i,j],roofOutlinePixels=px,source='Esri World Imagery, estimate from observed slate-colored roofline; no current OSM building outline claimed.'))
a.out.write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n')
