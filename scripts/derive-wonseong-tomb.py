"""Register only the circular mound and its adjacent public stone slab."""
import argparse,json,math,xml.etree.ElementTree as E
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('osm',type=Path);p.add_argument('out',type=Path);a=p.parse_args()
r=E.parse(a.osm).getroot();ids=[5923867786,5923867886]
nodes=[next(n for n in r.findall('node') if n.get('id')==str(id)) for id in ids]
assert all(any(t.get('k')=='name:en' and 'Wonseong' in t.get('v') for t in n.findall('tag')) for n in nodes)
z,tx,ty=18,225240,103156;N=2**z*256
f=111320*math.cos(math.radians(35.832))
def ll(x,y):return math.degrees(math.atan(math.sinh(math.pi*(1-2*(ty*256+y)/N)))),360*(tx*256+x)/N-180
def P(lat,lon):return [(lon-129.211)*f,(lat-35.832)*111132]
center=(39.5,22.1);stone=(46.2,52.5);lat,lon=ll(*center);X,Y=P(lat,lon);A,B=P(*ll(*stone))
osm=[[int(n.get('id')),float(n.get('lat')),float(n.get('lon'))] for n in nodes]
distance=[math.hypot(x-X,y-Y) for _,l,b in osm for x,y in [P(l,b)]]
d=dict(site='경주 원성왕릉',address='경주시 외동읍 괘능리 산17번지',osmNameNodes=osm,osmMarkerOffsetsMetres=distance,
 latitudeLongitude=[lat,lon],projectedCenter=[X,Y],orientationDegrees=0,
 imagery={'z':z,'tile':[tx,ty],'moundCenterPixel':center,'frontStonePixel':stone,'description':'Readable aerial ring and front stone; no detached approach features. Aerial estimates, not a site survey.'},
 radius=11.5,height=6.0,stoneHeight=.95,railingPosts=25,railingRails=2,
 footprint=[[13.0*math.cos(i*math.tau/64),13.0*math.sin(i*math.tau/64)] for i in range(64)],
 stoneOffset=[A-X,B-Y],statueScope='Only the zodiac exterior relief and slab immediately in front; no detached lions or approach statues.')
a.out.write_text(json.dumps(d,indent=2,ensure_ascii=False)+'\n')
