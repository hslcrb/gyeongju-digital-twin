"""Register only the public high bay of the 1995 outer gate, not the private compound."""
import argparse,json,math,xml.etree.ElementTree as E
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('osm',type=Path);p.add_argument('out',type=Path);a=p.parse_args()
r=E.parse(a.osm).getroot()
rel=next(k for k in r.findall('relation') if k.get('id')=='10954658')
assert any(t.get('v')=='향단' for t in rel.findall('tag'))
ref=next(w for w in r.findall('way') if w.get('id')=='787561507')
assert any(t.get('k')=='building' for t in ref.findall('tag'))
pt={k.get('id'):(float(k.get('lat')),float(k.get('lon'))) for k in r.findall('node')}
rr=[pt[k.get('ref')] for k in ref.findall('nd')]
z,tx,ty=18,225191,102940
N=2**z*256
# South raised roof only: small tile edges are indistinct; the present east
# facade and opposite roof photograph plus the footprint narrow this estimate.
p0=(40.30,73.70)
lon=360*(tx*256+p0[0])/N-180;lat=math.degrees(math.atan(math.sinh(math.pi*(1-2*(ty*256+p0[1])/N))))
assert min(q[0] for q in rr)<lat<max(q[0] for q in rr)
assert min(q[1] for q in rr)<lon<max(q[1] for q in rr)
fc=111320*math.cos(math.radians(35.832))
d=dict(site='경주 양동 향단',osmReference=787561507,osmVersion=int(ref.get('version')),osmContextRelation=10954658,latitudeLongitude=[lat,lon],projectedCenter=[(lon-129.211)*fc,(lat-35.832)*111132],orientationDegrees=88.2,referenceImage={'z':z,'tile':[tx,ty],'approximateGateRoofCenterPixel':p0,'scope':'Approximate raised southern roof bay, not the adjoining building or entire OSM polygon.'},footprint=[[-1.38,-1.26],[1.38,-1.26],[1.38,1.28],[-1.38,1.28]],roofWidth=4.22,roofDepth=3.78,nominalRidgeBeforeRidgeTiles=4.11)
a.out.write_text(json.dumps(d,indent=2,ensure_ascii=False)+'\n')
