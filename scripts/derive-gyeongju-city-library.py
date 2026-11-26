"""Georeference only the formally named OSM building; north-up aerial for the front apron."""
from pathlib import Path
import argparse,json,math,xml.etree.ElementTree as ET
p=argparse.ArgumentParser();p.add_argument('osm',type=Path);p.add_argument('output',type=Path);p.add_argument('--ground',type=Path);a=p.parse_args()
r=ET.parse(a.osm).getroot();w=next(w for w in r.findall('way') if w.get('id')=='535902973');n={n.get('id'):(float(n.get('lat')),float(n.get('lon'))) for n in r.findall('node')}
geo=[n[d.get('ref')] for d in w.findall('nd')][:-1]
ox,oy=129.211,35.832
project=lambda pair:((pair[1]-ox)*111320*math.cos(math.radians(oy)),(pair[0]-oy)*111132)
raw=[project(p) for p in geo];X,Y=[sum(p[i] for p in raw)/4 for i in (0,1)]
theta=math.atan2(raw[1][1]-raw[2][1],raw[1][0]-raw[2][0])
c,s=math.cos(theta),math.sin(theta);local=lambda p:((p[0]-X)*c+(p[1]-Y)*s,-(p[0]-X)*s+(p[1]-Y)*c)
rim=[local(p) for p in raw]
lo=min(x for x,y in rim);hi=max(x for x,y in rim);south=min(y for x,y in rim)
print(geo, rim, (X,Y),theta*180/math.pi)
data={'address':'경주시 원화로 431-12','buildingWay':535902973,'wayVersion':int(w.get('version')),'alternateNeighborWayExcluded':535902974,'latitudeLongitude':geo,'projectedCenter':[X,Y],'rotationDegrees':theta*180/math.pi,'ring':rim,'publicApronApproximateRing':[[lo+2,south+2],[lo+2,south-5],[lo+12,south-8],[hi-12,south-8],[hi-2,south-5],[hi-2,south+2]]}
if a.ground:
 context=json.loads(a.ground.read_text())
 h=None
 for A,B,C in context['ground']:
  dx,dy=B[0]-A[0],B[1]-A[1];ex,ey=C[0]-A[0],C[1]-A[1];D=dx*ey-dy*ex
  if abs(D)<1e-8:continue
  u=((X-A[0])*ey-(Y-A[1])*ex)/D;v=(dx*(Y-A[1])-dy*(X-A[0]))/D
  if min(u,v,1-u-v)>=-1e-6:
   h=A[2]+u*(B[2]-A[2])+v*(C[2]-A[2]);break
 if h is None:raise ValueError('No terrain triangle for translated building origin')
 assert context['source']['gyeongju.glb']=='b2e79981c04bf62e4ec4c8206dc733eb985987b83d953fd7ea3ad4bec4c8b880'
 data['projectDeploymentGroundSource']={'gitBlob':'936fec0a7e2bb40502693912f4f647e30812f7dd','sha256':context['source']['gyeongju.glb'],'verifiedBytes':1551732}
 data['displayDatumMetres']=h
a.output.write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n')
