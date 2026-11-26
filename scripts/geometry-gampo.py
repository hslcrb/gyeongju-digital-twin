"""Turn the source snapshots into an explicit, clipped geometry contract for Blender."""
import gzip, json, math
from pathlib import Path
import sys

from shapely import constrained_delaunay_triangles
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import linemerge, polygonize, unary_union

def members(g, type_name):
    if g.is_empty: return
    if g.geom_type == type_name:
        yield g
    elif hasattr(g, 'geoms'):
        for q in g.geoms: yield from members(q, type_name)

def triangles(g):
    for p in members(g, 'Polygon'):
        for t in constrained_delaunay_triangles(p).geoms:
            if t.area > 1e-5:
                points=list(t.exterior.coords)[:-1]
                yield points if t.exterior.is_ccw else points[::-1]

def read(p):
    return json.loads(gzip.decompress(p.read_bytes()))

root, path = map(Path, sys.argv[1:3])
osm=read(root/'gampo-osm.odbl.json.gz')
f=osm['features']
dsm=read(root/'gampo-dsm.json.gz')
x0,y0,x1,y1=dsm['extent']
step=dsm['step']
h=dsm['heights']
boundary=box(x0,y0,x1,y1)
coast=linemerge([LineString(coords) for _,coords in f['coastline']]).intersection(boundary)
regions=list(polygonize(unary_union([boundary.boundary,coast])))
if len(regions)<2:
    raise ValueError('Coastline failed to divide model extent')
land=unary_union([p for p in regions if p.intersection(LineString([(x0,y0),(x0,y1)])).length > 100])
if land.is_empty or land.area / boundary.area > .85 or land.area / boundary.area < .15:
    raise ValueError('Unexpected coast side or land coverage')

def height(x,y):
    u = max(0,min((x-x0)/step,len(h[0])-1.000001))
    v = max(0,min((y-y0)/step,len(h)-1.000001))
    i,j=int(u),int(v)
    a,b=u-i,v-j
    v00,v10,v01,v11=h[j][i],h[j][i+1],h[j+1][i],h[j+1][i+1]
    return (v00*(1-a)+v10*a)*(1-b)+(v01*(1-a)+v11*a)*b

def dsm_ground(x,y):
    # Make the mapped shoreline meet the visual water plane; this is not a tide datum.
    near=min(1,coast.distance(Point(x,y))/32)
    return max(.22,max(.22,height(x,y))*2*near)

class Mesh:
    def __init__(self):
        self.vertices=[]
        self.faces=[]
        self.index={}
    def face(self, points):
        face=[]
        for p in points:
            v=tuple(round(x,3) for x in p)
            if v not in self.index:
                self.index[v]=len(self.vertices)
                self.vertices.append(v)
            face.append(self.index[v])
        if len(set(face))==len(face):
            self.faces.append(face)
    def pack(self):
        return [self.vertices,self.faces]

mesh={k:Mesh() for k in ('land','sea','concrete','roads','walls','roofs','green')}
v=lambda x,y,z:(x,y,z)
def tri(g,m,z):
    for points in triangles(g):
        m.face([v(x,y,z(x,y)) for x,y in points])

# Cache the exact land triangles. Overlays use these surface planes to eliminate
# DSM/bilinear interpolation mismatch and visual road gaps.
facets={}
for j in range(y0,y1,step):
    for i in range(x0,x1,step):
        clip=land.intersection(box(i,j,i+step,j+step))
        if clip.is_empty: continue
        items=[]
        for points in triangles(clip):
            xyz=[(x,y,dsm_ground(x,y)) for x,y in points]
            mesh['land'].face(xyz)
            items.append((Polygon(points),xyz))
        facets[i,j]=items

def planes(g):
    a,b,c,d=g.bounds
    for i in range(max(x0,math.floor(a/step)*step),min(x1,math.floor(c/step)*step+step),step):
        for j in range(max(y0,math.floor(b/step)*step),min(y1,math.floor(d/step)*step+step),step):
            yield from facets.get((i,j),())

def plane_height(x,y,xyz):
    (ax,ay,az),(bx,by,bz),(cx,cy,cz)=xyz
    ux,uy,vx,vy=bx-ax,by-ay,cx-ax,cy-ay
    d=ux*vy-uy*vx
    b=((x-ax)*vy-(y-ay)*vx)/d
    c=(ux*(y-ay)-uy*(x-ax))/d
    return az+b*(bz-az)+c*(cz-az)

def ground(x,y):
    p=Point(x,y)
    for l,xyz in planes(p.buffer(.005)):
        if l.covers(p) or l.distance(p)<.00001:
            return plane_height(x,y,xyz)
    return dsm_ground(x,y)

def drape(g, m, dz):
    if g.is_empty:return
    for l,xyz in planes(g):
        if l.intersects(g):
            tri(g.intersection(l),m,lambda x,y:plane_height(x,y,xyz)+dz)

tri(boundary.difference(land),mesh['sea'],lambda *_:0)
counts={}
def count(k):
    counts[k]=counts.get(k,0)+1

for id,points in f['breakwater']:
    clipped=Polygon(points).buffer(0).intersection(boundary)
    for p in members(clipped,'Polygon'):
        if p.area<3:continue
        count('breakwaters')
        # Constant design-height band, not a measured crest.
        z=3.2
        tri(p,mesh['concrete'],lambda *_:z)
        for a,b in zip(p.exterior.coords,p.exterior.coords[1:]):
            mesh['concrete'].face([v(*a,0),v(*b,0),v(*b,z),v(*a,z)])

for id,levels,points in f['buildings']:
    clipped=Polygon(points).buffer(0).intersection(land).intersection(boundary)
    for p in members(clipped,'Polygon'):
        if p.area<14:continue
        center=p.representative_point()
        z=ground(center.x,center.y)+.42
        top=z+levels*3.7
        count('buildings')
        tri(p,mesh['roofs'],lambda *_:top)
        for a,b in zip(p.exterior.coords,p.exterior.coords[1:]):
            mesh['walls'].face([v(*a,min(z,ground(*a)-.05)),v(*b,min(z,ground(*b)-.05)),v(*b,top),v(*a,top)])

road_patches=[]
for id,kind,points in f['roads']:
    width={'primary':8.4,'primary_link':6.3,'secondary':7.8,'tertiary':6.5,
           'residential':4.9,'service':3.7,'pedestrian':3.2}.get(kind,4.2)
    line=LineString(points).intersection(boundary)
    for l in members(line,'LineString'):
        if l.length<5:continue
        count('roads')
        road_patches.append(l.buffer(width/2,cap_style=2,join_style=1,quad_segs=3))
# Joining overlapping source footprints prevents layers and doubled internal road edges.
road_top=unary_union(road_patches).intersection(land)
drape(road_top,mesh['roads'],.24)
road_mesh=mesh['roads']
road_top_faces=list(road_mesh.faces)
road_top_vertices=list(road_mesh.vertices)
road_edges={}
for face in road_top_faces:
    for a,b in zip(face,face[1:]+face[:1]):
        key=(min(a,b),max(a,b))
        if key in road_edges:road_edges[key]=None
        else:road_edges[key]=(a,b)
def down(p):
    x,y,z=p
    return (x,y,z-.55)
for face in road_top_faces:
    road_mesh.face([down(road_top_vertices[i]) for i in reversed(face)])
for edge in road_edges.values():
    if not edge:continue
    a,b=(road_top_vertices[i] for i in edge)
    road_mesh.face((b,a,down(a),down(b)))
counts['roadTopTriangles']=len(road_top_faces)
counts['roadSideFaces']=sum(edge is not None for edge in road_edges.values())

for id,points in f['green']:
    clipped=Polygon(points).buffer(0).intersection(land)
    for p in members(clipped,'Polygon'):
        if p.area<20:continue
        drape(p,mesh['green'],.045)
        count('green')
lights=[]
for id,label,(x,y) in f['lights']:
    if boundary.covers(Point(x,y)):
        lights.append([id,label,[x,y,ground(x,y)]])
counts['lighthouse']=len(lights)
area=round(land.area)
if counts.get('breakwaters',0) < 6 or not lights or area<=0:
    raise ValueError(f'Incomplete harbor model: {counts}, area={area}')
result={'extent':dsm['extent'],'landSquareMeters':area,'coastLengthMeters':round(coast.length),
        'counts':counts,'lights':lights,'meshes':{k:m.pack() for k,m in mesh.items()}}
path.write_bytes(gzip.compress(json.dumps(result,separators=(',',':'),ensure_ascii=False).encode(),mtime=0))
print({k:result[k] for k in ('extent','landSquareMeters','coastLengthMeters','counts')})

