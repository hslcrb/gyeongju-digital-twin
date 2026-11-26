"""Generate the compact viewer overlay from the pinned local SGIS and NGII snapshots."""
import gzip, json, math
from pathlib import Path
from shapely.geometry import LineString
from collections import Counter

base=Path(__file__).resolve().parents[1]
def read(path):
    return json.loads(gzip.decompress((base/'data'/path).read_bytes()))
src=read('gyeongju-admin-20260701.geojson.gz')
ngii=read('gyeongju-scene.json.gz')
municipality,divisions,*districts=src['features']
assert municipality['properties']['category']=='municipal-outline' and divisions['properties']['category']=='internal-boundaries'
assert Counter(f['properties']['unit'] for f in districts)=={'읍':4,'면':8,'동':10}
mx=111320*math.cos(math.radians(35.832));my=111132
def xy(pair):
    lon,lat=pair
    return ((lon-129.211)*mx,(lat-35.832)*my)
def simplify(line):
    coords=LineString(line).simplify(8,preserve_topology=True).coords
    pts=[tuple(round(d,1) for d in p) for p in coords]
    return [v for k,v in enumerate(pts) if k==0 or v!=pts[k-1]]
original=ngii['polygons']
assert ngii['boundaryCode']=='47130' and len(original)==2
territory=[simplify(list(map(xy,r))) for r in municipality['geometry']['coordinates']]
# Current SGIS source uses a single mainland polygon. Keep the separate small
# offshore land component already pinned in the project's NGII dataset.
territory.extend([[(round(e,1),round(n,1)) for e,n in p] for p in min(original,key=lambda p:len(p[0]))])
partition=[simplify(list(map(xy,r))) for r in divisions['geometry']['coordinates']]
viewer={
  'meta':{**src['metadata'],'renderSimplifyMetres':8,'ngiiIsland':'Project 2023 city geometry; land component only'},
  'city':territory,'divisions':partition,
  'units':[{'id':str(f['id']),'name':f['properties']['name']} for f in districts],
}
assert all(r[0]==r[-1] for r in territory)
(base/'src/gyeongju-admin-boundaries.json').write_text(json.dumps(viewer,ensure_ascii=False,separators=(',',':'))+'\n')
print(len(territory),'outline rings;',len(partition),'divisions;',sum(map(len,territory+partition)),'display points.')
