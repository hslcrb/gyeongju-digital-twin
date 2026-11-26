"""Extract a documented exterior-only shell from a public OSM XML snapshot."""
import argparse
import gzip
import json
import math
from pathlib import Path
import xml.etree.ElementTree as ET
p=argparse.ArgumentParser()
p.add_argument('--osm',required=True,type=Path)
p.add_argument('--scene',default=Path('data/gyeongju-scene.json.gz'),type=Path)
p.add_argument('--data',default=Path('data/gyeongju-cityhall-exterior.json'),type=Path)
p.add_argument('--place',default=Path('src/gyeongju-cityhall-exterior-place.json'),type=Path)
a=p.parse_args()
r=ET.parse(a.osm).getroot()
way=next(n for n in r.findall('way') if n.get('id')=='1138401440')
nodes={n.get('id'):(float(n.get('lon')),float(n.get('lat'))) for n in r.findall('node')}
poly=[nodes[n.get('ref')] for n in way.findall('nd')]
if poly[0]!=poly[-1] or len(poly)!=23:
    raise ValueError('Known public polygon order changed; re-evaluate official aerial split')
poly=poly[:-1]
def project(lon,lat):
    return ((lon-129.211)*111320*math.cos(math.radians(35.832)),(lat-35.832)*111132)
xy=[project(*p) for p in poly]
F,G=xy[1],xy[2]
A=math.atan2(G[1]-F[1],G[0]-F[0])
W=math.dist(F,G)
c,s=math.cos(A),math.sin(A)
dist=lambda P:-(P[0]-F[0])*s+(P[1]-F[1])*c
D=(dist(xy[17])+dist(xy[18]))*.50
x=(F[0]+G[0])/2-s*D/2
y=(F[1]+G[1])/2+c*D/2
q=[((X-x)*c+(Y-y)*s,-(X-x)*s+(Y-y)*c) for X,Y in xy]
def branch(indices):
    return [[round(t,4) for t in q[i]] for i in indices]
g=json.load(gzip.open(a.scene,'rt'))['grid']
h=g['heights']
def terrain(x,y):
    u,v=(x-g['x'])/g['step'],(y-g['y'])/g['step']
    i,j=math.floor(u),math.floor(v);u,v=u-i,v-j
    b00,b10,b01,b11=h[j][i],h[j][i+1],h[j+1][i],h[j+1][i+1]
    return 2*(b00+(b10-b00)*u+(b11-b10)*v if u>=v else b00+(b11-b01)*u+(b01-b00)*v)
z=terrain((F[0]+G[0])/2,(F[1]+G[1])/2)+.11
if not (50<W<57 and 15<D<24):
    raise ValueError('Measured common shell differs from reviewed site')
west=branch((21,0,1,18,19,20))
# The comparative aerial image distinguishes the main, low west wing
# and connected eastern buildings. The latter are not in this model.
principal=branch((1,2,3,16,17,18))
data={'source':{'way':1138401440,'url':'https://www.openstreetmap.org/way/1138401440',
  'revision':way.get('timestamp'),'licence':'ODbL-1.0','officialAerial':'https://www.gyeongju.go.kr/open_content/ko/page.do?mnu_uid=1584',
  'coverage':'Public main facade and visible west wing only; divide aggregate OSM outline by official campus aerial, not a survey.'},
 'main':{'center':[round(x,4),round(y,4)],'datum':round(z,5),'angle':round(A,8),'frontWidth':round(W,4),
    'coreDepth':round(D,4),'outline':principal,'westWing':west,'forecourt':'photo-informed public paved strip; approximate limits only'}}
a.data.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
lon=129.211+x/(111320*math.cos(math.radians(35.832)));lat=35.832+y/111132
place=[{'id':'cityhall','name':'경주시청','group':'교통·생활','lon':round(lon,9),'lat':round(lat,9),
  'xy':data['main']['center'],'elevation':round(z/2,6),'zoom':86,'source':data['source']['url'],
  'detail':'경주시청 공개 본관 · 격자형 정면 유리와 태양광 지붕 · 사진/OSM 기반 근사',
  'eyeOffsetMetres':[9,13,83]}]
a.place.write_text(json.dumps(place,ensure_ascii=False,indent=2)+'\n')
