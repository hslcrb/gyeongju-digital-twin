"""Build a small ODbL map extract and separate DSM sample grid; no network calls."""
from datetime import datetime, timezone
import gzip, hashlib, json, math
from pathlib import Path
import sys
import xml.etree.ElementTree as ET

import numpy as np
from PIL import Image

ORIGIN = 129.211, 35.832
MX = 111320 * math.cos(math.radians(ORIGIN[1]))
MY = 111132
BBOX = 129.487, 35.794, 129.516, 35.817
# Local model stays within the map extract. Coastline must cross south/north.
EXTENT = 25000, -4000, 27375, -1750
STEP = 25
OSM_URL = 'https://api.openstreetmap.org/api/0.6/map?bbox=' + ','.join(map(str, BBOX))
TILE = 'Copernicus_DSM_COG_10_N35_00_E129_00_DEM'
DEM_URL = f'https://copernicus-dem-30m.s3.amazonaws.com/{TILE}/{TILE}.tif'
ROADS = {'primary', 'primary_link', 'secondary', 'tertiary', 'tertiary_link',
         'residential', 'unclassified', 'service', 'pedestrian', 'living_street'}
# OSM identifiers distinguish landmarks without inventing their measured dimensions.
LIGHTS = {13729267611: '송대말등대'}

def xy(lon, lat):
    return [round((lon-ORIGIN[0])*MX, 2), round((lat-ORIGIN[1])*MY, 2)]

def write(out, name, obj):
    (out/name).write_bytes(gzip.compress(json.dumps(obj, ensure_ascii=False,
            separators=(',', ':')).encode(), mtime=0))

def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def main():
    osm, dem, out = map(Path, sys.argv[1:4])
    out.mkdir(parents=True, exist_ok=True)
    root = ET.parse(osm).getroot()
    if root.tag != 'osm':
        raise ValueError('Not an OSM map response')
    nodes = {int(n.attrib['id']): xy(float(n.attrib['lon']),float(n.attrib['lat']))
             for n in root.findall('node')}
    features = {k: [] for k in ('coastline','breakwater','buildings','roads','green','lights')}
    for w in root.findall('way'):
        p = [nodes[int(n.attrib['ref'])] for n in w.findall('nd')]
        if len(p)<2:
            continue
        t = {tag.attrib['k']:tag.attrib['v'] for tag in w.findall('tag')}
        id = int(w.attrib['id'])
        closed = len(p)>=4 and p[0]==p[-1]
        if t.get('natural')=='coastline':
            features['coastline'].append([id,p])
        elif t.get('man_made')=='breakwater' and closed:
            features['breakwater'].append([id,p])
        elif 'building' in t and closed:
            try: levels = float(t.get('building:levels',1))
            except ValueError: levels=1
            if not math.isfinite(levels): levels=1
            features['buildings'].append([id,max(1,min(8,levels)),p])
        elif t.get('highway') in ROADS and t.get('area')!='yes':
            features['roads'].append([id,t['highway'],p])
        elif closed and (t.get('natural')=='wood' or t.get('leisure')=='park'):
            features['green'].append([id,p])
    for id,label in LIGHTS.items():
        features['lights'].append([id,label,nodes[id]])
    if len(features['coastline'])<3 or len(features['breakwater'])<5:
        raise ValueError('Unexpectedly sparse coast or harbor sources')
    write(out,'gampo-osm.odbl.json.gz',{'source':OSM_URL,'sha256':digest(osm),
          'attribution':'© OpenStreetMap contributors','license':'ODbL-1.0',
          'licenseUrl':'https://www.openstreetmap.org/copyright','bbox':BBOX,'features':features})
    x0,y0,x1,y1=EXTENT
    nx,ny=(x1-x0)//STEP+1,(y1-y0)//STEP+1
    with Image.open(dem) as im:
        if im.size!=(3600,3600) or im.mode!='F':
            raise ValueError('Unexpected source DEM raster')
        a=np.asarray(im)
        scale_x,scale_y,_=im.tag_v2[33550]
        _,_,_,left,top,_=im.tag_v2[33922]
        x=(ORIGIN[0]+(x0+np.arange(nx)*STEP)/MX-left)/scale_x
        y=(top-(ORIGIN[1]+(y0+np.arange(ny)*STEP)/MY))/scale_y
        if x.min()<0 or x.max()>=a.shape[1] or y.min()<0 or y.max()>=a.shape[0]:
            raise ValueError('Unexpected tile coverage')
        h=a[np.ix_(y.astype(int),x.astype(int))]
        if not np.isfinite(h).all():
            raise ValueError('Invalid elevation')
        write(out,'gampo-dsm.json.gz',{'source':DEM_URL,'sha256':digest(dem),
              'origin':ORIGIN,'extent':EXTENT,'step':STEP,'heights':np.round(h.astype(float),2).tolist()})

if __name__ == '__main__':
    main()
