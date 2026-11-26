"""Extract only the public stadium perimeter; no paths/entries or field geometry."""
import argparse
import gzip
import json
import math
from pathlib import Path
import xml.etree.ElementTree as ET
p=argparse.ArgumentParser()
p.add_argument('--osm',required=True,type=Path)
p.add_argument('--scene',type=Path,default=Path('data/gyeongju-scene.json.gz'))
p.add_argument('--data',type=Path,default=Path('data/gyeongju-civic-stadium-exterior.json'))
p.add_argument('--place',type=Path,default=Path('src/gyeongju-civic-stadium-exterior-place.json'))
a=p.parse_args()
root=ET.parse(a.osm).getroot()
w=next(o for o in root.findall('way') if o.get('id')=='640767501')
tags={x.get('k'):x.get('v') for x in w.findall('tag')}
if tags.get('leisure')!='stadium' or tags.get('name')!='경주시민운동장':
    raise ValueError('Not the reviewed Hwangseong stadium')
nodes={n.get('id'):(float(n.get('lon')),float(n.get('lat'))) for n in root.findall('node')}
raw=[nodes[n.get('ref')] for n in w.findall('nd')]
if raw[0]!=raw[-1] or len(raw)<15:raise ValueError('Stadium outline must close')
raw=raw[:-1]
def xy(lon,lat):
    return ((lon-129.211)*111320*math.cos(math.radians(35.832)),(lat-35.832)*111132)
q=[xy(*p) for p in raw]
xmin,xmax=min(x for x,y in q),max(x for x,y in q)
ymin,ymax=min(y for x,y in q),max(y for x,y in q)
cx,cy=(xmin+xmax)/2,(ymin+ymax)/2
grid=json.load(gzip.open(a.scene,'rt'))['grid']
H=grid['heights']
def height(x,y):
    A,B=(x-grid['x'])/grid['step'],(y-grid['y'])/grid['step']
    i,j=math.floor(A),math.floor(B)
    u,v=A-i,B-j
    h0,h1,h2,h3=H[j][i],H[j][i+1],H[j+1][i],H[j+1][i+1]
    return 2*(h0+(h1-h0)*u+(h3-h1)*v if u>=v else h0+(h3-h2)*u+(h2-h0)*v)
datum=height(cx,cy)
doc={'source':{'way':640767501,'url':'https://www.openstreetmap.org/way/640767501',
       'revision':w.get('timestamp'),'licence':'ODbL-1.0',
       'officialAerial':'https://www.gjnews.com/news/view.php?idx=85139',
       'coverage':'Public outer outline only; no access or operational geometry.'},
     'stadium':{'center':[round(cx,4),round(cy,4)],'ring':[[round(x-cx,4),round(y-cy,4)] for x,y in q],
                'width':round(xmax-xmin,3),'length':round(ymax-ymin,3),'datum':round(datum,5),
                'gradeMetres':[round(height(x,y),5) for x,y in q]}}
a.data.write_text(json.dumps(doc,ensure_ascii=False,indent=2)+'\n')
lon0=129.211+cx/(111320*math.cos(math.radians(35.832)))
lat0=35.832+cy/111132
place=[{'id':'civic-stadium','name':'경주시민운동장','group':'교통·생활','lon':round(lon0,9),'lat':round(lat0,9),
        'xy':doc['stadium']['center'],'elevation':round(datum/2,6),'zoom':225,
        'detail':'황성공원 시민운동장 외관 · 공개 사진과 OSM 윤곽 기준',
        'source':doc['source']['url'],'eyeOffsetMetres':[-199,82,170]}]
a.place.write_text(json.dumps(place,ensure_ascii=False,indent=2)+'\n')
