"""Derive two approximate plinth centres from the documented public aerial tile."""
import argparse,json,math,xml.etree.ElementTree as E
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('osm',type=Path);p.add_argument('out',type=Path);a=p.parse_args()
node=next(n for n in E.parse(a.osm).getroot().findall('node') if n.get('id')=='5450638273')
assert any(t.get('v')=='천군동삼층석탑' for t in node.findall('tag'))
z,tx,ty=18,225211,103091
def ll(x,y):
 N=2**z*256
 return math.degrees(math.atan(math.sinh(math.pi*(1-2*(ty*256+y)/N)))),360*(tx*256+x)/N-180
def P(lat,lon):return (lon-129.211)*111320*math.cos(math.radians(35.832)),(lat-35.832)*111132
towers=[]
for id,pixel,base,top in [('west',(151.8,155.5),6.15,7.7),('east',(204.0,164.3),6.18,6.7)]:
 lat,lon=ll(*pixel);x,y=P(lat,lon);b=base/2
 towers.append(dict(id=id,centerPixel=pixel,latitudeLongitude=[lat,lon],projectedCenter=[x,y],ring=[[-b,-b],[b,-b],[b,b],[-b,b]],nominalBase=base,visibleTop=top))
mid=[round(sum(t['projectedCenter'][i] for t in towers)/2,8) for i in range(2)]
data=dict(address='경주시 천군동 550-2·550-3',osmContextNode=5450638273,osmPointLatitudeLongitude=[float(node.get('lat')),float(node.get('lon'))],z=z,tile=[tx,ty],description='Approximate bright plinth centers from north-up Esri aerial; nearby dark shadow and broader ring excluded. Widths and angles are estimates, not surveys.',projectedCenter=mid,orientationDegrees=-11,towers=towers,storeys=3,stepsPerRoof=5)
a.out.write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n')
