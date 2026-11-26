"""Reproject only selected public exterior geometry from an OpenStreetMap XML extract."""
import argparse
import gzip
import json
import math
from pathlib import Path
import xml.etree.ElementTree as ET
p=argparse.ArgumentParser()
p.add_argument('--osm',required=True,type=Path)
p.add_argument('--terrain',default=Path('data/gyeongju-scene.json.gz'),type=Path)
p.add_argument('--output',default=Path('data/bunhwangsa-exterior.json'),type=Path)
p.add_argument('--place',default=Path('src/bunhwangsa-place.json'),type=Path)
args=p.parse_args()
osm=ET.parse(args.osm).getroot()
nodes={int(e.get('id')):(float(e.get('lon')),float(e.get('lat'))) for e in osm.findall('node')}
ways={int(e.get('id')):e for e in osm.findall('way')}
def xy(lon,lat):
    return ((lon-129.211)*111320*math.cos(math.radians(35.832)),(lat-35.832)*111132)
def ring(i):
    raw=[nodes[int(n.get('ref'))] for n in ways[i].findall('nd')]
    if raw[0]!=raw[-1]:
        raise ValueError(f'OSM ring {i} does not close')
    return raw[:-1]
def projected(i):
    return [list(map(lambda x:round(x,3),xy(*pair))) for pair in ring(i)]
def side(a,b):
    return (b[0]-a[0],b[1]-a[1])
watch=(479216009,1421237327,1421237326)
for i in watch:
    if i not in ways:raise ValueError('Missing exterior feature '+str(i))
h=json.load(gzip.open(args.terrain,'rt'))['grid']
tab=h['heights']
def elev(x,y):
    a,b=(x-h['x'])/h['step'],(y-h['y'])/h['step']
    i,j=math.floor(a),math.floor(b)
    u,v=a-i,b-j
    c,d,e,f=tab[j][i],tab[j][i+1],tab[j+1][i],tab[j+1][i+1]
    return c+(d-c)*u+(f-d)*v if u>=v else c+(f-e)*u+(e-c)*v
pagoda,precinct=projected(watch[1]),projected(watch[0])
x,y=[sum(z)/len(z) for z in zip(*pagoda)]
# The long edge with increasing easting is used as local +X.
u,v=side(pagoda[1],pagoda[2])
angle=math.atan2(v,u)
gx,gy=(math.cos(angle),math.sin(angle))
q=[((a-x)*gx+(b-y)*gy,-(a-x)*gy+(b-y)*gx) for a,b in pagoda]
fw=max(a for a,b in q)-min(a for a,b in q)
fd=max(b for a,b in q)-min(b for a,b in q)
if not (10<fw<17 and 10<fd<17):
    raise ValueError('Mapped pagoda plinth dimensions require review')
height=elev(x,y)
lon,lat=[sum(z)/4 for z in zip(*ring(watch[1]))]
data={'provenance':{'license':'ODbL-1.0','wayTimestamps':{str(i):ways[i].get('timestamp') for i in watch},
                    'heritage':'https://www.heritage.go.kr/heri/cul/culSelectDetail.do?ccbaCpno=1113700300000',
                    'pagodaNode':4723588467},
      'pagoda':{'way':watch[1],'center':[round(x,4),round(y,4)],'sfLonLat':[round(lon,8),round(lat,8)],
                'surfaceWorldY':round(height/500,8),'angleRadians':round(angle,8),
                'bodyWidth':7.76,'bodyDepth':7.88,'aspect':round(7.88/7.76,6),'bodyScaleSource':'photographic approximation',
                'foundationWidth':13.0,'foundationDepth':13.2,'documentedHeight':9.3,'stories':3,
                'mapFootprint':pagoda},
      'precinct':{'way':watch[0],'ring':precinct},
      'buildings':[{'way':watch[2],'ring':projected(watch[2]),'detail':'mapped plan with generic roof representation'}]}
args.output.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
loc={'id':'bunhwangsa','name':'분황사','group':'역사 도심','lon':round(lon,8),'lat':round(lat,8),
     'xy':[round(x,4),round(y,4)],'zoom':55,'detail':'모전석탑 현존 3층 · 공개 외관과 OSM 외곽을 참고한 근사',
     'elevation':round(height,4),'source':'https://www.openstreetmap.org/way/1421237327',
     'eyeOffsetMetres':[-12,8.4,24]}
args.place.write_text(json.dumps([loc],ensure_ascii=False,indent=2)+'\n')
