import json,math,xml.etree.ElementTree as ET
from pathlib import Path
from shapely.geometry import Polygon,Point,LineString,box
from shapely.ops import unary_union
from shapely.strtree import STRtree
root=Path(__file__).resolve().parent.parent
r=json.loads((root/'data/bomun-north-shore-terrain.json').read_text())
g,w=(next(v for k,v in r.items() if key in k) for key in ('DSM','28419792'))
z0=w['v'][0][2]
F=111320*math.cos(math.radians(35.832))
def world(lo,la):return [(lo-129.211)*F,(la-35.832)*111132]
def px(x,y):
 a=(225209+x/256)/2**18;b=(103075+y/256)/2**18
 return world(a*360-180,math.degrees(math.atan(math.sinh(math.pi*(1-2*b)))))
import sys
OSM_SOURCE=Path(sys.argv[1]) if len(sys.argv)>1 else root.parent/'night-bomun-north/ref/bomun.osm'
O=ET.parse(OSM_SOURCE).getroot()
N={n.get('id'):world(float(n.get('lon')),float(n.get('lat'))) for n in O.findall('node')}
def way(i):
 W=O.find(f'way[@id="{i}"]')
 return [N[n.get('ref')] for n in W.findall('nd')]
OSM=Polygon(way(28419792));TRACK=LineString(way(441854114))
WATER=unary_union([Polygon([w['v'][i][:2] for i in p]) for p in w['f']])
D=[Polygon([g['v'][i][:2] for i in p]) for p in g['f']]
def z(x,y):
 p=Point(x,y)
 for i,P in enumerate(D):
  if not P.covers(p):continue
  a,b,c=[g['v'][j] for j in g['f'][i]]
  v0=(b[0]-a[0],b[1]-a[1]);v1=(c[0]-a[0],c[1]-a[1]);v2=(x-a[0],y-a[1]);d=v0[0]*v1[1]-v1[0]*v0[1]
  u=(v2[0]*v1[1]-v1[0]*v2[1])/d;v=(v0[0]*v2[1]-v2[0]*v0[1])/d
  return a[2]+u*(b[2]-a[2])+v*(c[2]-a[2])
# Confirmed imagery water, conservatively 3–5 pixels west of visually obvious wet/dry boundary.
row=[(53,218),(69,240),(86,260),(98,280),(112,300),(122,320),(137,340),(148,350),(162,365),(170,378),(184,400),(196,422),(220,450),(259,480),(297,511),(339,545),(355,568)]
photoWater=Polygon([px(-680,row[0][1]),*[px(*q) for q in row],px(-680,row[-1][1])])
REG=box(5850,1760,6082,1905)
sub=REG.intersection(photoWater).intersection(OSM.buffer(-2)).intersection(WATER.buffer(-1.5)).difference(TRACK.buffer(8))
rows=[]
for x in range(5850,6083,2):
 for y in range(1760,1906,2):
  if sub.covers(Point(x,y)):
   rows.append([x,y,round(z(x,y)-z0,5)])
print('water',z0,'region',sub.bounds,'area',sub.area,'pathDistance',TRACK.distance(sub),'samples',len(rows),'occluded',sum(x[2]>0 for x in rows),'minmax',min(q[2] for q in rows),max(q[2] for q in rows))
for transect in [1890,1865,1840,1820]:
 v=[q for q in rows if transect-2<=q[1]<=transect+2];print(transect,(min(q[0] for q in v),max(q[0] for q in v),min(q[2] for q in v),max(q[2] for q in v)) if v else None)
def poly(q):return dict(outer=list(q.exterior.coords),holes=[list(p.coords) for p in q.interiors])
def polys(g):return [p for p in getattr(g,'geoms',[g]) if p.geom_type=='Polygon' and not p.is_empty]
B18_SOURCE=Path(sys.argv[2]) if len(sys.argv)>2 else root.parent/'night-bomun-north/data/bomun-north.odbl.json'
guard=json.loads(B18_SOURCE.read_text())
a=unary_union([Polygon(p['outer'],p['holes']) for key in ['tree','grass'] for p in guard[key]])
print('B18 clearance',a.distance(REG))
assert a.distance(REG)>12
localWet=sub
V=lambda f:json.dumps(f,separators=(',',':'))
out=dict(cut=list(REG.bounds),surfaceZ=z0,allowed=[poly(p) for p in polys(localWet)],lake=[poly(p) for p in polys(WATER.intersection(REG.buffer(45)))],osm=[poly(p) for p in polys(OSM.intersection(REG.buffer(45)))],photoWater=[poly(p) for p in polys(photoWater.intersection(REG.buffer(20)))],mappedPath=list(TRACK.intersection(REG.buffer(180)).coords),dryB18Clearance=a.distance(REG),photoTracePx=row,originTiles=[18,225209,103075],terrainStats=[len(rows),sum(x[2]>0 for x in rows),min(q[2] for q in rows),max(q[2] for q in rows)])
(root/'data/bomun-north-shore.odbl.json').write_text(V(out)+'\n')
(root/'src/bomun-north-shore-cut.json').write_text(V([(REG.bounds[0]+.25)/1000,(-REG.bounds[3]+.25)/1000,(REG.bounds[2]-.25)/1000,(-REG.bounds[1]-.25)/1000])+'\n')
