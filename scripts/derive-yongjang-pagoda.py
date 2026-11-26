"""Keep the named monument's OSM point only after checking the same outcrop in aerial imagery."""
import argparse,json,math,xml.etree.ElementTree as E
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('osm',type=Path);p.add_argument('out',type=Path);a=p.parse_args()
n=next(i for i in E.parse(a.osm).getroot().findall('node') if i.get('id')=='6478262287')
assert any(t.get('v')=='용장사지 3층 석탑' for t in n.findall('tag'))
y,x=float(n.get('lat')),float(n.get('lon'));N=2**18
fx=(x+180)/360*N;fy=(1-math.asinh(math.tan(math.radians(y)))/math.pi)/2*N
assert int(fx)==225169 and int(fy)==103136
fc=111320*math.cos(math.radians(35.832))
ring=[[-4.2,-1.4],[-3.8,-2.8],[-1.6,-3.53],[.44,-3.41],[2.66,-2.77],[3.52,-2.02],[3.85,-.78],[3.38,.84],[2.68,2.47],[.74,3.07],[-1.65,2.83],[-3.48,2.21],[-4.11,.62]]
d=dict(address='경주시 내남면 용장리 산1-1',osmNode=int(n.get('id')),osmVersion=int(n.get('version')),latitudeLongitude=[y,x],projectedCenter=[(x-129.211)*fc,(y-35.832)*111132],orientationDegrees=8,imagery={'z':18,'tile':[int(fx),int(fy)],'namedNodePixel':[(fx%1)*256,(fy%1)*256],'interpretation':'The light exposed outcrop confirms vicinity, not a direct aerial tower centroid or footprint. Keep the named monument node.'},rockRing=ring,visibleHeight=4.42,baseShim=0.06,stepCount=4,storyCount=3,basePanelWidth=2.57)
a.out.write_text(json.dumps(d,indent=2,ensure_ascii=False)+'\n')
