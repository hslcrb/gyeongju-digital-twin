"""Bake small terrain joins from the pinned regional elevation grid."""
import gzip
import json
import math
from pathlib import Path
root=Path(__file__).resolve().parent.parent
grid=json.load(gzip.open(root/'data/gyeongju-scene.json.gz'))['grid']

def surface(x,z):
    cx=(x*1000-grid['x'])/grid['step']
    cy=(-z*1000-grid['y'])/grid['step']
    i,j=math.floor(cx),math.floor(cy)
    u,v=cx-i,cy-j
    rows=grid['heights']; a,b,c,d=rows[j][i],rows[j][i+1],rows[j+1][i],rows[j+1][i+1]
    return (a+(b-a)*u+(d-b)*v if u>=v else a+(d-c)*u+(c-a)*v)/500

def weight(x,z,inner,outer):
    x0,z0,x1,z1=inner
    a,b,c,d=outer
    v=max((x0-x)/(x0-a),(x-x1)/(c-x1),(z0-z)/(z0-b),(z-z1)/(d-z1),0)
    return 1-min(1,v)**2*(3-2*min(1,v))

joins=[]
for asset,outer,inner,datum,color in [
  ('geunhwa-middle-exterior.glb',(1.333,-4.424,1.517,-4.295),(1.3765,-4.395,1.4774,-4.333),.09135,'#859a75'),
  ('woljeonggyo.glb',(.586,.251,.700,.356),(.603,.270,.683,.339),.09177,'#919876'),
]:
    nx,nz=32,26
    h=[]
    for j in range(nz+1):
        for i in range(nx+1):
            x=outer[0]+(outer[2]-outer[0])*i/nx
            z=outer[1]+(outer[3]-outer[1])*j/nz
            w=weight(x,z,inner,outer)
            h.append(round(surface(x,z)*(1-w)+datum*w+.000055,7))
    joins.append(dict(asset=asset,rect=outer,nx=nx,nz=nz,heights=h,color=color))
(root/'src/world-ground.json').write_text(json.dumps(joins,separators=(',',':'))+'\n')
