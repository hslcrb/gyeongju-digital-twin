"""Reusable primitives for a mapped rocky coast. Coordinates are display metres."""
import math
from shapely import constrained_delaunay_triangles
from shapely.geometry import box,Point,Polygon
from shapely.geometry.polygon import orient

def clamp(x,a=0,b=1):return max(a,min(b,x))
def smooth(x):
 x=clamp(x); return x*x*(3-2*x)

def polygons(g):
 if g.geom_type=='Polygon':
  if g.area>1e-8:yield g
 else:
  for child in getattr(g,'geoms',()):yield from polygons(child)

def tessellate(area,step):
 """Constrained cells keep the traced edge. Return shared XY topology."""
 a,b,c,d=area.bounds; v=[]; f=[]; ids={}
 def vertex(x,y):
  q=(round(x,4),round(y,4))
  if q not in ids:ids[q]=len(v);v.append(q)
  return ids[q]
 for i in range(math.floor(a/step),math.ceil(c/step)):
  for j in range(math.floor(b/step),math.ceil(d/step)):
   for cell in polygons(area.intersection(box(i*step,j*step,(i+1)*step,(j+1)*step))):
    for tri in constrained_delaunay_triangles(cell).geoms:
     index=[vertex(x,y) for x,y in orient(tri).exterior.coords[:-1]]
     if len(set(index))==3:f.append(tuple(index))
 return v,f

def rock(area,relief,ground,seed=0,dry=False,step=.47):
 """Closed, individually traceable rock shell. No new extent or bathymetry."""
 from collections import Counter
 p,f=tessellate(area,step)
 a=area.centroid; rim=area.boundary
 v=[]; colors=[]
 for x,y in p:
  u=x-a.x; t=y-a.y; r=rim.distance(Point(x,y))
  base=ground(x,y)
  wet=min(2.8,max(-.32,base if base is not None else -.24))
  if dry:wet=min(5.8,max(-.20,base if base is not None else -.20))
  p1=u*.8+t*.34+.09*math.sin(t*1.26+seed)+seed
  p2=u*-.16+t*.51+.07*math.sin(u*.88)
  joint=math.exp(-(math.sin(math.pi*p1)/.28)**2)
  cleft=math.exp(-(math.sin(math.pi*p2)/.30)**2)
  slab=.5+.50*math.sin(.51*u-.28*t+seed+1.4*math.sin(.17*t))
  detail=.022*math.sin(7.9*u+4.1*t)+.034*math.sin(3.3*t-.97*u+4.*seed)
  taper=smooth(r/(2.95 if dry else 2.20))
  coast_edge=.016 if base is not None else -.09
  crest=max(0.,math.sin(.59*u-.30*t+seed+.88*math.sin(.15*t)))**2
  shape=wet+coast_edge+taper*((.33 if dry else .47)*crest+relief*(.53+.40*slab)-.16*joint-.125*cleft+detail)
  v.append((x,y,shape))
  sediment=max(0.,math.sin(1.45*u-.26*t+seed))
  line=min(.48,.31*joint+.17*cleft)
  lamina=.46+.19*math.sin(5.22*(shape-.076*u+.026*t))+.14*slab
  rust=(.31+.48*sediment)*smooth((shape+.10)/.90)
  C=[(.177+.175*lamina,.143+.132*lamina,.114+.105*lamina),
     (.329+.13*lamina,.23+.102*lamina,.13+.083*lamina)]
  colors.append(tuple((C[0][j]*(1-rust)+C[1][j]*rust)*(1-line) for j in range(3)))
 # Join only boundary vertices at the bottom: no invisible duplicate of
 # thousands of interior top vertices. Preserve all boundary subdivisions.
 E=Counter(tuple(sorted((i,j))) for g in f for i,j in zip(g,g[1:]+g[:1]))
 edges=[(i,j) for g in f for i,j in zip(g,g[1:]+g[:1]) if E[tuple(sorted((i,j)))]==1]
 links=dict(edges)
 assert len(links)==len(edges)
 start=next(iter(links)); ring=[start]; nxt=links[start]
 while nxt!=start:
  assert len(ring)<len(links)
  ring.append(nxt);nxt=links[nxt]
 assert len(ring)==len(links)
 bottom={};basez=min(-.50,min(z for x,y,z in v)-.15)
 for i in ring:
  bottom[p[i]]=len(v);v.append((*p[i],basez));colors.append(tuple(c*.56 for c in colors[i]))
 for tri in constrained_delaunay_triangles(Polygon([p[i] for i in ring])).geoms:
  f.append(tuple(bottom[(round(x,4),round(y,4))] for x,y in reversed(list(orient(tri).exterior.coords)[:-1])))
 for i,j in edges:f.append((j,i,bottom[p[i]],bottom[p[j]]))
 counts=Counter(tuple(sorted((i,j))) for g in f for i,j in zip(g,g[1:]+g[:1]))
 assert max(counts.values())==min(counts.values())==2
 return v,f,colors

def wash(ocean,rocks,width=17):
 """The water patch must be a subset of existing ocean triangles."""
 valid=ocean.intersection(rocks.buffer(width,resolution=5))
 v,f=tessellate(valid,1.9)
 def graded(x,y):
  distance=rocks.boundary.distance(Point(x,y))
  # Packed green channel, consumed by the existing ocean shore-optics material.
  return .116+.081*(1-smooth(distance/width))**1.5
 rim=ocean.boundary
 return [(x,y,.18) for x,y in v],f,[(clamp(rim.distance(Point(x,y))/56),graded(x,y),.18) for x,y in v]
