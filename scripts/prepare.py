"""Convert public offline GIS inputs into one projected scene specification."""
import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ORIGIN = (129.211, 35.832)
MX = 111320 * math.cos(math.radians(ORIGIN[1]))
MY = 111132
STEP = 250
SOURCES = Path(sys.argv[1])
OUTPUT = Path(sys.argv[2])

def xy(lon, lat):
    return (round((lon - ORIGIN[0]) * MX, 1), round((lat - ORIGIN[1]) * MY, 1))

def read(name):
    return json.loads((SOURCES / name).read_text())

def dem(lons, lats):
    output = np.full(lons.shape, np.nan)
    for y in (35, 36):
        for x in (128, 129):
            mask = (lats >= y) & (lats < y + 1) & (lons >= x) & (lons < x + 1)
            with Image.open(SOURCES / (('n' if y == 36 else '') + str(x) + '.tif')) as f:
                a = np.asarray(f)
            px = np.clip(((lons[mask] - x) * 3600).astype(int), 0, 3599)
            py = np.clip(((y + 1 - lats[mask]) * 3600).astype(int), 0, 3599)
            output[mask] = a[py, px]
    if not np.isfinite(output).all():
        raise ValueError('DEM extent did not cover all samples')
    return np.round(output, 1)

boundary = read('boundary.json')
polygons = [[list(map(lambda p: xy(*p), ring)) for ring in polygon] for polygon in boundary['geometry']['coordinates']]
all_xy = np.array([p for poly in polygons for ring in poly for p in ring])
lo = (np.floor((all_xy.min(axis=0)-1500)/STEP)*STEP).astype(int)
hi = (np.ceil((all_xy.max(axis=0)+1500)/STEP)*STEP).astype(int)
xx, yy = np.meshgrid(np.arange(lo[0], hi[0]+STEP, STEP), np.arange(lo[1], hi[1]+STEP, STEP))
heights = dem(ORIGIN[0]+xx/MX, ORIGIN[1]+yy/MY)
# Marker candidates are vetted separately, not generated from a fuzzy search at runtime.
places = read('places.json')
for place in places:
    px,py=xy(place['lon'],place['lat'])
    col,row=(px-lo[0])/STEP,(py-lo[1])/STEP
    i,j=int(col),int(row)
    u,v=col-i,row-j
    a,b,c,d=heights[j][i],heights[j][i+1],heights[j+1][i],heights[j+1][i+1]
    place['elevation']=round(float(a+(b-a)*u+(d-b)*v if u>=v else a+(d-c)*u+(c-a)*v),1)
osm_paths = []
waters = []
footprints = []
seen = set()
for source in ('transport.json','details.json'):
    if not (SOURCES / source).exists():
        continue
    response = read(source)
    if response.get('remark'):
        raise ValueError(f'Incomplete Overpass response: {source}')
    for e in response['elements']:
        if e['type'] != 'way' or not e.get('geometry') or e['id'] in seen:
            continue
        seen.add(e['id'])
        t = e.get('tags', {})
        points = [xy(p['lon'],p['lat']) for p in e['geometry'] if p]
        if len(points) < 2:
            continue
        h = t.get('highway')
        if t.get('natural')=='water' and len(points)>=4 and points[0]==points[-1]:
            waters.append([e['id'],points[:-1]])
        elif t.get('building') and len(points)>=4 and points[0]==points[-1]:
            cx, cy = np.mean(points[:-1],axis=0)
            if abs(cx)<1750 and abs(cy)<1200:
                try:
                    levels = float(t.get('building:levels','1'))
                except ValueError:
                    levels = 1
                footprints.append([e['id'],max(1,min(levels,8)),points[:-1]])
        elif h in {'motorway','motorway_link','trunk','primary','secondary','residential','living_street','pedestrian','service','unclassified','tertiary','footway'} or t.get('railway')=='rail':
            osm_paths.append([h or 'rail',e['id'],points])
output = {'boundaryCode':boundary['properties']['SIG_CD'],'polygons':polygons,'grid':{'x':int(lo[0]),'y':int(lo[1]),'step':STEP,'heights':heights.tolist()},
          'waters':waters,'places':[{**p,'xy':xy(p['lon'],p['lat'])} for p in places], 'paths':osm_paths,'footprints':footprints}
OUTPUT.write_text(json.dumps(output,separators=(',',':'),ensure_ascii=False))
Path('src/places.json').write_text(json.dumps(output['places'],ensure_ascii=False,indent=2)+'\n')
