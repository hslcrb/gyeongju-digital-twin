"""Extract only the public main-building envelope from a Geofabrik Korea snapshot."""
import argparse
import gzip
import json
import math
from pathlib import Path
import osmium

p=argparse.ArgumentParser()
p.add_argument('--pbf',required=True,type=Path)
p.add_argument('--region',type=Path,default=Path('data/gyeongju-scene.json.gz'))
p.add_argument('--output',type=Path,default=Path('data/hwangseong-exterior.json'))
args=p.parse_args()
class School(osmium.SimpleHandler):
    ring=None
    def way(self,w):
        # Only one exterior footprint; no routes, building access data or mapping metadata.
        if w.id==1333352583 and w.tags.get('building')=='school':
            self.ring=[(n.lon,n.lat) for n in w.nodes]
model=School()
model.apply_file(str(args.pbf),locations=True,idx='flex_mem')
if model.ring is None or model.ring[0]!=model.ring[-1]:
    raise ValueError('Hwangseong main building exterior absent or ring invalid')
s=json.load(gzip.open(args.region,'rt'))['grid']
def geo(lon,lat):
    return ((lon-129.211)*111320*math.cos(math.radians(35.832)),(lat-35.832)*111132)
points=[geo(*p) for p in model.ring[:-1]]
a,b=points[:2]  # public-facing long wall in the cited version
dx,dy=b[0]-a[0],b[1]-a[1]
w=math.hypot(dx,dy)
angle=math.atan2(dy,dx)
u,v=math.cos(angle),math.sin(angle)
q=[((x-a[0])*u+(y-a[1])*v, -(x-a[0])*v+(y-a[1])*u) for x,y in points]
near_edge=sorted(z for x,z in q[2:])[len(q[2:])//2]
if not (90<w<155 and 5<near_edge<21):
    raise ValueError('Footprint order/width differs: review frontage source before regenerating')
local=[[round(x-w/2,3),round(z-near_edge/2,3)] for x,z in q]
east=(a[0]+b[0])/2-v*near_edge/2
north=(a[1]+b[1])/2+u*near_edge/2
def terrain(x,y):
    ii,jj=(x-s['x'])/s['step'],(y-s['y'])/s['step']
    i,j=math.floor(ii),math.floor(jj)
    u,v=ii-i,jj-j
    t=s['heights']
    aa,bb,cc,dd=t[j][i],t[j][i+1],t[j+1][i],t[j+1][i+1]
    return aa+(bb-aa)*u+(dd-bb)*v if u>=v else aa+(dd-cc)*u+(cc-aa)*v
with osmium.io.Reader(str(args.pbf)) as reader:
    snapshot=reader.header().get('osmosis_replication_timestamp')
if not snapshot:
    raise ValueError('Source PBF replication timestamp unavailable')
elevation=terrain(east,north)
doc=dict(provenance={'school':'https://www.openstreetmap.org/way/471355156','building':'https://www.openstreetmap.org/way/1333352583',
                     'license':'ODbL-1.0','snapshot':snapshot,'coordinate':'Existing Gyeongju longitude/latitude projection; model units 1 km.'},
         main={'center':[round(east,3),round(north,3)],'angleRadians':round(angle,8),'width':round(w,3),'depth':round(near_edge,3),
               'localOuterRing':local,'surfaceWorldY':round(elevation/500,8),'elevation':round(elevation,4),
               'gradeRangeMeters':[round(min(terrain(*p) for p in points)*2,3),round(max(terrain(*p) for p in points)*2,3)]})
args.output.write_text(json.dumps(doc,ensure_ascii=False,indent=2)+'\n')
