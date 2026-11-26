"""Take the visible western plinth from a north-up georeferenced reference tile.

The original OSM node is stored for reproducibility but is not the tower's
base center. The pixel traces are documented estimates, not a survey.
"""
import json,math,argparse,xml.etree.ElementTree as E
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('osm',type=Path);p.add_argument('out',type=Path);a=p.parse_args()
r=E.parse(a.osm).getroot();n=next(k for k in r.findall('node') if k.get('id')=='10689844429')
assert any(t.get('v')=='장항리사지 오층석탑' for t in n.findall('tag'))
z,tx,ty=18,225278,103142
def ll(x,y):
 N=2**z*256
 return (math.degrees(math.atan(math.sinh(math.pi*(1-2*(ty*256+y)/N)))),360*(tx*256+x)/N-180)
fac=111320*math.cos(math.radians(35.832))
def P(lat,lon):return ((lon-129.211)*fac,(lat-35.832)*111132)
# The bright edge of the southwestern platform, not the dark overhanging
# silhouette/shadow. The nearby northeastern lower fragments are not modeled.
centerPixel=(139.9,132.5)
referenceNeighborPixel=(151.0,114.5)
center=ll(*centerPixel);X,Y=P(*center)
OSM=(float(n.get('lat')),float(n.get('lon')));A,B=P(*OSM)
b=2.75
data={'address':'경주시 문무대왕면 장항리 1083','osmContextNode':10689844429,'osmVersion':int(n.get('version')),'osmPointLatitudeLongitude':OSM,
 'coordinateEvidence':{'z':z,'tile':[tx,ty],'visiblePlinthCenterPixel':centerPixel,'otherVisibleStonePixelExcluded':referenceNeighborPixel,
 'offsetFromNamedOSMPointMetres':math.hypot(A-X,B-Y),'estimationLimit':'Relative location and orientation from low-resolution public aerial and cardinal photos, approximate within a few metres; no surveyed footprint.'},
 'latitudeLongitude':center,'projectedCenter':[X,Y],
 'orientationDegrees':38,'nominalPlinthWidthMetres':5.5,'targetVisibleHeightMetres':9.1,
 'ring':[[-b,-b],[b,-b],[b,b],[-b,b]],'storeys':5,'underRoofStepsPerStorey':5}
a.out.write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n')
print(data)
