import math,json,xml.etree.ElementTree as E
from PIL import Image, ImageDraw
N,L=35.86073160319575,129.20102674540723;T=2**27
ix=int((L+180)/360*2**19)-1;iy=int((1-math.asinh(math.tan(math.radians(N)))/math.pi)/2*2**19)-1
def px(lat,lon):return ((lon+180)/360*T-256*ix,(1-math.asinh(math.tan(math.radians(lat)))/math.pi)/2*T-256*iy)
def ll(x,y):return (math.degrees(math.atan(math.sinh(math.pi*(1-2*(y+iy*256)/T)))),360*(x+ix*256)/T-180)
R=E.parse('ref/osm.xml').getroot();nodes={n.get('id'):(float(n.get('lat')),float(n.get('lon'))) for n in R.findall('node')};way=next(w for w in R.findall('way') if w.get('id')=='1196816764');P=[nodes[q.get('ref')] for q in way.findall('nd')][:-1]
print('osm pixels', [px(*q) for q in P])
im=Image.open('ref/aerial19.jpg');d=ImageDraw.Draw(im);d.line([px(*q) for q in P+[P[0]]],fill='#f7ed35',width=2)
pts=[(353,487),(397,421),(466,464),(416,540)]
d.line(pts+[pts[0]],fill='#f35488',width=2);im.crop((335,388,495,555)).resize((800,835)).save('ref/roofcompare.jpg')
MX=111320*math.cos(math.radians(35.832));MY=111132
def en(lat,lon):return [(lon-129.211)*MX,(lat-35.832)*MY]
a=en(*ll(412,480));u=en(*ll(365,520));v=en(*ll(425,439))
angle=math.atan2(v[1]-u[1],v[0]-u[0]);print('roof center ll',ll(412,480),'anchor metres',a,'yaw',math.degrees(angle))
json.dump(dict(anchor=a,yaw=angle,sizeApprox=[21.25,14.8],osmFootprint=P,roofAnchor=ll(412,480),cityMarker=(N,L)),open('ref/plan.json','w'))
