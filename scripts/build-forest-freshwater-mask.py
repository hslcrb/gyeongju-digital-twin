"""Union the actual projected wetted triangles; topology and land holes are preserved.

Inward 12cm guard compensates for 1cm mesh weld and the centimetre serialization.
Closure simplifies no positive water region by more than the inwards guard.
"""
import json,sys
from pathlib import Path
from shapely import union_all
from shapely.geometry import Polygon

def polys(g):
    if g.geom_type=='Polygon':
        if not g.is_empty:yield g
    else:
        for p in getattr(g,'geoms',()):yield from polys(p)
def serial(ring):
    return [[round(x,2),round(y,2)] for x,y in ring.coords[:-1]]
out=[]
for source in json.loads(Path(sys.argv[1]).read_text()):
    joined=union_all([Polygon(t) for t in source['tri']],grid_size=.01)
    if not joined.is_valid:raise ValueError('invalid geometry '+source['id'])
    dry=union_all([Polygon(t) for t in source['dry']],grid_size=.01)
    shrunk=joined.difference(dry).buffer(-.12).simplify(.035,preserve_topology=True)
    assert shrunk.is_valid and shrunk.difference(joined).area<.001
    areas=[]
    for poly in polys(shrunk):
        if poly.area<.02:continue
        areas.append({'rings':[serial(poly.exterior)]+[serial(r) for r in poly.interiors]})
    assert areas
    out.append({k:v for k,v in source.items() if k not in ('tri','dry')}| {'areas':areas,'inputTriangles':len(source['tri']),
        'meshAreaM2':round(joined.area,2),'maskedAreaM2':round(shrunk.area,2)})
Path(sys.argv[2]).write_text(json.dumps({'units':'metres east/north','guardM':.12,'surfaces':out},ensure_ascii=False,separators=(',',':'))+'\n')
