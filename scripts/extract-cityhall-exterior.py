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
separate=next(n for n in r.findall('way') if n.get('id')=='1333352590')
annexNodes=[project(*nodes[n.get('ref')]) for n in separate.findall('nd')]
if len(annexNodes)!=5 or annexNodes[0]!=annexNodes[-1]:
    raise ValueError('The detached public annex footprint changed; check the aerial')
annex=[(round((X-x)*c+(Y-y)*s,4),round(-(X-x)*s+(Y-y)*c,4)) for X,Y in annexNodes[:-1]]
east=branch(tuple(range(3,17)))
if not (max(v[0] for v in east)>64 and min(v[1] for v in east)<-70 and
        26<min(v[1] for v in annex)<30):
    raise ValueError('Public campus segmentation no longer matches the source geometry')
data={'source':{'way':1138401440,'annexWay':1333352590,'url':'https://www.openstreetmap.org/way/1138401440',
  'revision':way.get('timestamp'),'annexRevision':separate.get('timestamp'),'licence':'ODbL-1.0',
  'officialAerial':'https://www.gyeongju.go.kr/open_content/ko/page.do?mnu_uid=1584',
  'officialMain':'https://www.gyeongju.go.kr/open_content/ko/page.do?mnu_uid=1582',
  'officialNewWing':'https://www.gyeongju.go.kr/open_content/ko/page.do?mnu_uid=1583',
  'coverage':'Public exterior masses, main and west frontages, eastern new wing, rear extension and detached annex; photographic divisions and all heights are approximations.'},
 'main':{'center':[round(x,4),round(y,4)],'datum':round(z,5),'angle':round(A,8),'frontWidth':round(W,4),
    'coreDepth':round(D,4),'outline':principal,'westWing':west,'forecourt':'photo-informed public paved strip; approximate limits only'},
 'campus':{'eastWingAndExtension':east,'detachedRearAnnex':annex,
    'visualSectionsLocalY':{'blueCrownLimit':-54,'arcRoofLimit':-31,'rearExtensionBegin':16},
    'reconstruction':'Overlap of official exterior aerial silhouettes and the connected OSM way; divisions and height are visually estimated. Rendered surfaces are opaque, no floorplans or interiors.'}}
# OSM road centerline only. Do not confuse this with a measured curb edge.
def to_local(point):
    xx,yy=project(*point);return ((xx-x)*c+(yy-y)*s,-(xx-x)*s+(yy-y)*c)
def point_segment(p,a,b):
    v=(b[0]-a[0],b[1]-a[1]);l=v[0]*v[0]+v[1]*v[1]
    t=max(0,min(1,((p[0]-a[0])*v[0]+(p[1]-a[1])*v[1])/l)) if l>1e-14 else 0
    return math.dist(p,(a[0]+v[0]*t,a[1]+v[1]*t))
def segment_gap(a,b,c,d):
    def cross(a,b,c):return (b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1])
    if max(min(a[0],b[0]),min(c[0],d[0]))<=min(max(a[0],b[0]),max(c[0],d[0])) and \
       max(min(a[1],b[1]),min(c[1],d[1]))<=min(max(a[1],b[1]),max(c[1],d[1])) and \
       cross(a,b,c)*cross(a,b,d)<=0 and cross(c,d,a)*cross(c,d,b)<=0:return 0.
    return min(point_segment(a,c,d),point_segment(b,c,d),point_segment(c,a,b),point_segment(d,a,b))
fits=[]
for wayRoad in r.findall('way'):
    t={v.get('k'):v.get('v') for v in wayRoad.findall('tag')}
    if t.get('highway') not in {'primary','primary_link','secondary','tertiary','unclassified','residential','service','living_street','trunk'}:continue
    if t.get('bridge')=='yes' or t.get('tunnel')=='yes':continue
    road=[to_local(nodes[n.get('ref')]) for n in wayRoad.findall('nd')]
    if len(road)<2:continue
    d=min(segment_gap(A,B,P,Q) for ring in (east,annex) for A,B in zip(ring,ring[1:]+ring[:1])
          for P,Q in zip(road,road[1:]))
    if d<25:fits.append((d,int(wayRoad.get('id')),t.get('name','')))
assert len(fits)>=8 and min(fits)[0]>4.5, 'A checked road line conflicts with a new exterior outline'
gap,wayFit,roadName=min(fits)
data['campus']['publicRoadFit']={'nearestCenterlineGapMetres':round(gap,3),'osmWay':wayFit,
  'roadName':roadName,'nearbyWaysCheckedWithin25m':len(fits),'notCurbClearance':True}
a.data.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
lon=129.211+x/(111320*math.cos(math.radians(35.832)));lat=35.832+y/111132
place=[{'id':'cityhall','name':'경주시청','group':'교통·생활','lon':round(lon,9),'lat':round(lat,9),
  'xy':data['main']['center'],'elevation':round(z/2,6),'zoom':86,'source':data['source']['url'],
  'detail':'공개 본관·신관·증축관·별관 외장 · 공식 공중사진·OSM 외곽 기반 근사',
  'eyeOffsetMetres':[81,86,158], 'frameFovDegrees':51, 'minHorizontalFovDegrees':55}]
place.append({**place[0],'id':'cityhall-frontage','name':'경주시청 · 본관 정면',
    'detail':'기존 본관 정면 · 세로 돌기둥과 격자 유리 · 옥상 태양광',
    'eyeOffsetMetres':[9,13,83],'frameFovDegrees':51,'minHorizontalFovDegrees':56})
a.place.write_text(json.dumps(place,ensure_ascii=False,indent=2)+'\n')
