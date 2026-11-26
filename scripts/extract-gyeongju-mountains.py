#!/usr/bin/env python3
"""Extract named OpenStreetMap natural=peak points from an explicit Geofabrik PBF.
Output derived OSM data separately under ODbL 1.0; not combined with the ESA mask.
"""
import argparse
import gzip
import hashlib
import json
import math
from pathlib import Path
import re
import osmium
from shapely.geometry import Point, Polygon
from shapely.ops import unary_union

p=argparse.ArgumentParser(description=__doc__)
p.add_argument('--pbf',type=Path,required=True)
p.add_argument('--region',type=Path,required=True)
p.add_argument('--output',type=Path,required=True)
args=p.parse_args()
with gzip.open(args.region,'rt') as f: source=json.load(f)
shape=unary_union([Polygon(p[0],p[1:]).buffer(0) for p in source['polygons']])
xmin,ymin,xmax,ymax=shape.bounds
origin=(129.211,35.832)
scale=(111320*math.cos(math.radians(origin[1])),111132)
grid=source['grid']
height=grid['heights']

def terrain(x,y):
    s=max(0,min(len(height[0])-1.001,(x-grid['x'])/grid['step']))
    t=max(0,min(len(height)-1.001,(y-grid['y'])/grid['step']))
    i,j=int(s),int(t);u,v=s-i,t-j
    a,b,c,d=height[j][i],height[j][i+1],height[j+1][i],height[j+1][i+1]
    return a+(b-a)*u+(d-b)*v if u>=v else a+(d-c)*u+(c-a)*v

class Points(osmium.SimpleHandler):
    def __init__(self):
        super().__init__()
        self.places=[]
    def node(self,n):
        if n.tags.get('natural')!='peak' or not n.location.valid():return
        name=n.tags.get('name:ko') or n.tags.get('name')
        if not name:return
        lon,lat=n.location.lon,n.location.lat
        x,y=round((lon-origin[0])*scale[0],1),round((lat-origin[1])*scale[1],1)
        if not (xmin<x<xmax and ymin<y<ymax and shape.covers(Point(x,y))):return
        ele=n.tags.get('ele','').strip()
        elev=round(terrain(x,y),1)
        measured=float(ele) if re.fullmatch(r'\d+(\.\d+)?',ele) and 0<float(ele)<1400 else None
        detail='OSM 지명 · 월드 높이는 Copernicus DSM 격자에 맞춤'
        if measured is not None:detail=f'OSM 표기 {measured:g} m · 월드 높이는 DSM 격자 기준'
        self.places.append(dict(id=f'mountain-{n.id}',name=name,group='산 · 숲',lon=lon,lat=lat,
                                xy=[x,y],elevation=elev,osmElevation=measured,zoom=560,
                                detail=detail,source=f'https://www.openstreetmap.org/node/{n.id}'))

handler=Points()
for node in osmium.FileProcessor(args.pbf,osmium.osm.NODE).with_filter(osmium.filter.TagFilter(('natural','peak'))):
    handler.node(node)
# OSM tags give semantic names (not a complete national geological survey list).
summits=sorted(handler.places,key=lambda v:(-(v['osmElevation'] or v['elevation']),v['name'],v['id']))
with args.pbf.open('rb') as f: checksum=hashlib.file_digest(f,'sha256').hexdigest()
args.output.parent.mkdir(parents=True,exist_ok=True)
reader=osmium.io.Reader(str(args.pbf))
date=reader.header().get('osmosis_replication_timestamp')
reader.close()
args.output.write_text(json.dumps({'dataset':'OpenStreetMap / Geofabrik South Korea','license':'ODbL-1.0',
  'attribution':'© OpenStreetMap contributors','snapshot':date,'pbfSha256':checksum,'places':summits},ensure_ascii=False,indent=2)+'\n')
print(len(summits),date)
print([(it['name'],it['osmElevation'],it['elevation']) for it in summits[:20]])
