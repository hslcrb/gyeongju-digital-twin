import math,json,xml.etree.ElementTree as E
from PIL import Image, ImageDraw
N,L=35.8071099137,129.3112238105;T=2**26
ix=int((L+180)/360*2**18)-1;iy=int((1-math.asinh(math.tan(math.radians(N)))/math.pi)/2*2**18)-1
def px(lat,lon):return ((lon+180)/360*T-256*ix,(1-math.asinh(math.tan(math.radians(lat)))/math.pi)/2*T-256*iy)
def ll(x,y):return (math.degrees(math.atan(math.sinh(math.pi*(1-2*(y+iy*256)/T)))),360*(x+ix*256)/T-180)

R=E.parse('ref/osm.xml').getroot();nodes={n.get('id'):(float(n.get('lat')),float(n.get('lon'))) for n in R.findall('node')}
img=Image.open('ref/aerial19.jpg');d=ImageDraw.Draw(img)
for w in R.findall('way'):
 q={p.get('k'):p.get('v') for p in w.findall('tag')};p=[px(*nodes[a.get('ref')]) for a in w.findall('nd')]
 if len(p)<2 or not any(274<x<485 and 338<y<551 for x,y in p):continue
 if 'building'in q:d.line(p,fill='#efcc52',width=2);print('building',w.get('id'),q,[tuple(round(x) for x in v) for v in p])
 if 'highway'in q:d.line(p,fill='#905af2',width=1)
for n in ['368632971','12265454207']:
 x,y=px(*nodes[n]);print(n,[x,y]);d.ellipse((x-3,y-3,x+3,y+3),fill='red')
img.crop((285,350,468,500)).resize((915,750)).save('ref/contour.jpg')
def en(lat,lon):return [(lon-129.211)*111320*math.cos(math.radians(35.832)),(lat-35.832)*111132]
Geo=ll(401.5,407.0);A=en(*Geo);u=en(*ll(381,394));v=en(*ll(421,424));a=math.atan2(v[1]-u[1],v[0]-u[0])
print('anchor',Geo,A,'heading',math.degrees(a))
json.dump(dict(anchor=A,yaw=a,facadeAnchorWgs84=Geo,osmMuseumTags=['12265454207','368632971'],baseBounds=[22.0,4.3]),open('ref/plan.json','w'))
