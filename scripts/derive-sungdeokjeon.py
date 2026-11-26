"""Cross-referenced public imagery identifies W1430297522 as the main hall, not the name pin at the separate gate."""
import math,json,argparse,xml.etree.ElementTree as E
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('osm',type=Path);p.add_argument('output',type=Path);a=p.parse_args()
r=E.parse(a.osm).getroot();n={x.get('id'):x for x in r.findall('node')}
w=next(x for x in r.findall('way') if x.get('id')=='1430297522')
def ll(x):return (float(x.get('lat')),float(x.get('lon')))
geo=[ll(n[d.get('ref')]) for d in w.findall('nd')][:-1]
fac=111320*math.cos(math.radians(35.832))
P=lambda point:((point[1]-129.211)*fac,(point[0]-35.832)*111132)
points=list(map(P,geo));X,Y=[sum(p[i] for p in points)/4 for i in (0,1)]
z=math.atan2(points[0][1]-points[1][1],points[0][0]-points[1][0])
c,s=math.cos(z),math.sin(z);local=lambda p:((p[0]-X)*c+(p[1]-Y)*s,-(p[0]-X)*s+(p[1]-Y)*c)
L=[local(p) for p in points]
named=ll(n['4393043890'])
data={'address':'경주시 탑동 77','wgs84Footprint':geo,'osmWay':int(w.get('id')),'osmWayVersion':int(w.get('version')),
      'complexNameOSMNode':4393043890,'complexNamePinLatitudeLongitude':named,'pinIsNotHallFootprint':True,
      'nearbyGateWayExcluded':1430297524,'rotationDegrees':math.degrees(z),'projectedCenter':[X,Y], 'ring':L,
      'frontFacing':'approximately east', 'frontBays':3,'sideBays':2,'roofShape':'matbae (gable; matched public front view)' }
a.output.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
print(data)
