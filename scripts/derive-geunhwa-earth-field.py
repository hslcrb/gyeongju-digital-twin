"""Conservative interior portion visibly earth on public north-up imagery."""
import math,json,sys
from pathlib import Path
p=Path(sys.argv[1]);n=2**19;f=111320*math.cos(math.radians(35.832))
def world(x,y):
 lat=math.degrees(math.atan(math.sinh(math.pi*(1-2*(206110+y/256)/n))))
 lon=(450344+x/256)/n*360-180
 return [(lon-129.211)*f,(lat-35.832)*111132]
# Entire top of tan ground, with the light margin and trees deliberately not included.
px=[[94,275],[112,242],[143,226],[179,228],[220,244],[254,267],[254,294],[232,342],[190,345],[128,340],[90,324]]
obs=[[79,236],[127,207],[188,214],[284,258],[270,337],[223,419],[188,498],[141,588],[88,594],[22,572],[3,532],[4,455],[23,385]]
plan=dict(source='https://www.gyeongju.go.kr/rainfall/page.do?mnu_uid=2232',aerial={'service':'Esri World Imagery','zoom':19,'referenceTile':[206110,450344],'tilePixels':[256,256],'xTiles':[450344,450345],'yTiles':[206110,206111,206112]},
 polygon=list(map(lambda p:world(*p),px)),visibleEarthUnclosedAuditPolygon=list(map(lambda p:world(*p),obs)),pixels=px,scope='Partial aerial-verified earthen field only. No dimensions/surfacing survey; no site routes, sports equipment or interior.')
p.write_text(json.dumps(plan,ensure_ascii=False,indent=2)+'\n')
