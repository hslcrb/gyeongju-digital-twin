"""Two independently named footprints plus exterior axes from CCL sources."""
import math,json,argparse,xml.etree.ElementTree as E
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('osm',type=Path);p.add_argument('out',type=Path);a=p.parse_args()
r=E.parse(a.osm).getroot();n={x.get('id'):x for x in r.findall('node')};w={x.get('id'):x for x in r.findall('way')}
fac=111320*math.cos(math.radians(35.832))
def ll(node):return(float(node.get('lat')),float(node.get('lon')))
def project(q):return((q[1]-129.211)*fac,(q[0]-35.832)*111132)
def ring(k):
 x=w[str(k)];return [ll(n[d.get('ref')]) for d in x.findall('nd')][:-1]
M=ring(791068675);G=ring(791068676)
m=list(map(project,M));g=list(map(project,G))
theta=math.atan2(m[1][1]-m[2][1],m[1][0]-m[2][0])
centroid=lambda p:tuple(sum(q[i] for q in p)/len(p) for i in (0,1))
Cm,Cg=centroid(m),centroid(g);X,Y=((Cm[0]+Cg[0])/2,(Cm[1]+Cg[1])/2)
c,s=math.cos(theta),math.sin(theta)
def L(v):
 x,y=v[0]-X,v[1]-Y;return (x*c+y*s,-x*s+y*c)
data={'address':'경주시 안강읍 옥산서원길 216-27','projectedCenter':[X,Y],'rotationDegrees':math.degrees(theta)}
data['buildings']={
 'gate':{'name':'역락문','way':791068676,'version':int(w['791068676'].get('version')),'ring':[L(p) for p in g],'wgs84':G,'center':L(Cg),'bays':3},
 'pavilion':{'name':'무변루','way':791068675,'version':int(w['791068675'].get('version')),'ring':[L(p) for p in m],'wgs84':M,'center':L(Cm),'baysMain':5,'leanToSides':2,'drawingApproxWidthWithSideRoofsMetres':18.0,'drawingApproxBodyHeightMetres':7.4},
}
data['excludedNamedNeighborWays']=[791068672,791068673,791068674,791068680,791068682]
a.out.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
print(data)
