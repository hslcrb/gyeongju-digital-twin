"""Recreate a manual geographic roof-envelope tracing from a north-up aerial mosaic.

Trace points are interpretation of the public aerial image, not an OSM
building outline or cadastral survey. Raster kept out of all outputs.
"""
import argparse,math,json,xml.etree.ElementTree as E
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('osm',type=Path);p.add_argument('out',type=Path);a=p.parse_args()
r=E.parse(a.osm).getroot();node=next(n for n in r.findall('node') if n.get('id')=='1780100950')
assert any(t.get('k')=='amenity' and t.get('v')=='post_office' for t in node.findall('tag'))
# Coordinates from 5x enlarged crop whose pixel zero was [183,20] in the
# two-tile (225163/225164, row 103080) z18 geographic mosaic.
poly_px=[[251,150],[257,130],[269,120],[285,120],[302,129],[326,130],[515,132],[539,128],[554,125],[566,130],[570,145],[569,239],[578,281],[588,307],[580,332],[555,378],[553,442],[534,456],[273,459],[262,447],[252,361],[234,345],[235,210],[252,207]]
upper_px=[[251,150],[257,130],[269,120],[285,120],[302,129],[326,130],[515,132],[539,128],[554,125],[566,130],[570,145],[569,239],[565,253],[531,246],[531,210],[251,203]]
snap=2**18*256
geo=lambda x,y:(math.degrees(math.atan(math.sinh(math.pi*(1-2*(103080*256+20+y/5)/snap)))),360*(225163*256+183+x/5)/snap-180)
fac=111320*math.cos(math.radians(35.832))
proj=lambda p:((p[1]-129.211)*fac,(p[0]-35.832)*111132)
raw=list(map(lambda s:proj(geo(*s)),poly_px))
center=proj(geo(411,278));X,Y=center
B,A=proj(geo(326,130)),proj(geo(515,132))
theta=math.atan2(A[1]-B[1],A[0]-B[0]);c,s=math.cos(theta),math.sin(theta)
local=lambda p:((p[0]-X)*c+(p[1]-Y)*s,-(p[0]-X)*s+(p[1]-Y)*c)
ring0=[local(p) for p in raw]
apron_px=[[256,119],[257,90],[560,95],[560,125],[532,130],[279,127]]
data={
 'address':'경주시 화랑로 136','osmPostOfficeNode':int(node.get('id')),'osmVersion':int(node.get('version')),
 'osmPointLatitudeLongitude':[float(node.get('lat')),float(node.get('lon'))],
 'projectedCenter':center,'rotationDegrees':math.degrees(theta),
 'aerialTrace':{'zoom':18,'tileOrigin':[225163,103080],'cropOriginPixels':[183,20],'scale':5,'shell':poly_px,'upper':upper_px,'apron':apron_px},
 'approximateAerialRingLatitudeLongitude':[geo(*p) for p in poly_px], 'ring':ring0,
 'upperRing':[local(proj(geo(*p))) for p in upper_px],
 'publicApronApproximateRing':[local(proj(geo(*p))) for p in apron_px]}
a.out.write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n')
print(center,theta*180/math.pi, ring0)
