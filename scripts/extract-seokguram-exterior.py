"""Extract only publicly mapped protection hall outline, not the broader cave geometry."""
import argparse
import gzip
import json
import math
import xml.etree.ElementTree as ET
from pathlib import Path

p=argparse.ArgumentParser()
p.add_argument('--osm',type=Path,required=True)
p.add_argument('--terrain',type=Path,default=Path('data/gyeongju-scene.json.gz'))
p.add_argument('--output',type=Path,default=Path('data/seokguram-exterior.json'))
p.add_argument('--place',type=Path,default=Path('src/seokguram-exterior-place.json'))
args=p.parse_args()
root=ET.parse(args.osm).getroot()
way=next(w for w in root.findall('way') if w.get('id')=='372401044')
nodes={n.get('id'):(float(n.get('lon')),float(n.get('lat'))) for n in root.findall('node')}
raw=[nodes[n.get('ref')] for n in way.findall('nd')]
if raw[0]!=raw[-1]:raise ValueError('Public envelope outline must be a closed building ring')
raw=raw[:-1]
grid=json.load(gzip.open(args.terrain,'rt'))['grid']
def project(lon,lat):
    return ((lon-129.211)*111320*math.cos(math.radians(35.832)),(lat-35.832)*111132)
def scene_grade(x,y):
    u,v=(x-grid['x'])/grid['step'],(y-grid['y'])/grid['step']
    i,j=math.floor(u),math.floor(v)
    u,v=u-i,v-j
    mat=grid['heights']
    a,b,c,d=mat[j][i],mat[j][i+1],mat[j+1][i],mat[j+1][i+1]
    return 2*(a+(b-a)*u+(d-b)*v if u>=v else a+(d-c)*u+(c-a)*v)
xy=[project(*f) for f in raw]
x,y=[sum(q)/len(q) for q in zip(*xy)]
# The longer mapped wall runs NE/SW. Take local X northeast, so the
# publicly photographed front on local -Y is southeast-facing.
edges=[]
for a,b in zip(xy,xy[1:]+xy[:1]):
    dx,dy=b[0]-a[0],b[1]-a[1]
    edges.append((math.hypot(dx,dy),dx,dy))
_,A,B=max(edges)
if B<0:A,B=-A,-B
angle=math.atan2(B,A)
c,s=math.cos(angle),math.sin(angle)
local=[((A-x)*c+(B-y)*s,-(A-x)*s+(B-y)*c) for A,B in xy]
w=max(a for a,b in local)-min(a for a,b in local)
d=max(b for a,b in local)-min(b for a,b in local)
if not (9<w<14 and 5<d<10):raise ValueError('Mapped shell proportions have changed; verify source')
z=[scene_grade(*f) for f in xy]
datum=max(z)+.11
lat,lon=[sum(q)/len(q) for q in zip(*[(v,u) for u,v in raw])]
out={
  'source':{'way':372401044,'url':'https://www.openstreetmap.org/way/372401044','revision':way.get('timestamp'),
    'licence':'ODbL-1.0','externalOnly':True,
    'terrain':'Existing Copernicus scene triangle, 2x displayed vertical scale; not a surveyed footing level.'},
  'shell':{'mapRing':[[round(a,3),round(b,3)] for a,b in xy],
    'center':[round(x,3),round(y,3)],'angle':round(angle,8),'width':round(w,3),'depth':round(d,3),
    'datum':round(datum,4),'gradeMetres':[round(m,4) for m in z]},
}
args.output.write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
# Position for visitors' exterior-oriented digital viewpoint, not navigational coordinates.
place=[{'id':'seokguram','name':'석굴암','group':'보문·토함산','lon':round(lon,9),'lat':round(lat,9),
  'detail':'목조 보호각의 공개 외관 · 실제 건물 외곽 기준, 높이·부재는 근사',
  'source':out['source']['url'],'zoom':40,'xy':out['shell']['center'],
  'elevation':round(datum/2,5),'eyeOffsetMetres':[19,5.7,10]}]
args.place.write_text(json.dumps(place,ensure_ascii=False,indent=2)+'\n')
