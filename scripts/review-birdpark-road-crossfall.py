"""Evaluate the named, pinned Gyeongju–Gampo road using its actual published DSM grid."""
from dataclasses import asdict
from pathlib import Path
import gzip, json, math, runpy, sys
source=Path(sys.argv[1])
d=json.loads(gzip.decompress((source/'gampo-corridor-osm.odbl.json.gz').read_bytes()))
g=json.loads(gzip.decompress((source/'gampo-corridor-dsm.json.gz').read_bytes()))
s=next(w for w in d['links'] if w['id']==1200047854)
height_grid=g['heights']
def terrain(x,y):
    c=max(0,min(len(height_grid[0])-1.000001,(x-g['x'])/g['step']))
    r=max(0,min(len(height_grid)-1.000001,(y-g['y'])/g['step']))
    i,j=int(c),int(r);u,v=c-i,r-j
    a,b,k,q=height_grid[j][i],height_grid[j][i+1],height_grid[j+1][i],height_grid[j+1][i+1]
    return 2*(a+(b-a)*u+(q-b)*v if u>=v else a+(q-k)*u+(k-a)*v)
calc=runpy.run_path(str(Path(__file__).with_name('road-cross-section.py')))['assess_road_section']
sections=[]
for a,b in zip(s['points'],s['points'][1:]):
    x,y=a;dx,dy=b[0]-x,b[1]-y
    dist=math.hypot(dx,dy)
    if not dist:continue
    n=math.ceil(dist/5)
    for i in range(n):
        xx,yy=x+dx*i/n,y+dy*i/n
        if not (4150 <= xx <= 5100 and 1600 <= yy <= 2420):continue
        r=calc(xx,yy,(dx,dy),8.4,terrain,grade=s['classification'])
        sections.append({'eastNorthMetres':[round(xx,2),round(yy,2)],**{k:round(v,3) if isinstance(v,float) else v for k,v in asdict(r).items()}})
print(json.dumps({'osmWay':s['id'],'name':s['name'],'source':'Existing corridor DSM; model applies 2× vertical exaggeration, not a grade survey','dsmSampleMetres':g['step'],'sections':sections},ensure_ascii=False,indent=2))
