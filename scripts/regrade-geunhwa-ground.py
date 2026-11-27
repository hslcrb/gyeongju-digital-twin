"""Build only the supporting Geunhwa grade. Does not export or move any road."""
from pathlib import Path
import sys,os,json,math
import bpy
from mathutils import Vector
if 'BLENDER_VENDOR' in os.environ: sys.path.insert(0,os.environ['BLENDER_VENDOR'])
from shapely.geometry import Polygon,box,LineString,Point
from shapely import constrained_delaunay_triangles
from shapely.ops import nearest_points

C,B,O=map(Path,sys.argv[sys.argv.index('--')+1:]); O.mkdir(exist_ok=True,parents=True)
d=json.loads(C.read_text()); src=json.loads(B.read_text())
assert d['extent']==src['rect'] and src['terrain']['sha256']=='b2e79981c04bf62e4ec4c8206dc733eb985987b83d953fd7ea3ad4bec4c8b880'
x0,y0,x1,y1=d['extent']; outer=box(x0,y0,x1,y1)
roads=[(LineString(d[k]['centerline']),w) for k,w in [('approach',7),('arterial',15),('bridge',8)]]
T=src['terrain']['triangles']; plan=box(1384,4382,1470,4394)
# Existing documented exterior datum; include physical foreground's flat area
# without raising it or moving any rectangle of existing road.
pad=box(1376.66,4366.4,1476.8,4394.1)
datum=91.575
# Crossfall is kept low along the render's actual broad southern margin.
def smooth(t):
 t=max(0,min(1,t));return t*t*(3-2*t)
def interp(t,x,y):
 a,b,c=t; u,v=b[0]-a[0],b[1]-a[1]; p,q=c[0]-a[0],c[1]-a[1]
 det=u*q-v*p
 if abs(det)<1e-8:return None
 dx,dy=x-a[0],y-a[1];j,k=(dx*q-dy*p)/det,(u*dy-v*dx)/det
 if min(j,k,1-j-k)<-1e-6:return None
 return tuple(a[i]+j*(b[i]-a[i])+k*(c[i]-a[i]) for i in range(2,len(a)))
def base(x,y):
 return next(v for t in T if (v:=interp(t,x,y)) is not None)
def paved_tip():
 q=src.get('road')
 if not q:return []
 if q['sha256']!='9663e1fa14e3753f79ddcd7f87b9f9ad77d6d199f97d0bf2f627c9e0e8e5830a':raise ValueError('Exact NE road required')
 wanted=box(1377.55,4305.55,1393.62,4314.96)
 result=[]
 for t in q['triangles']:
  poly=Polygon([(v[0],v[1]) for v in t])
  if not poly.is_valid or not poly.intersects(wanted):continue
  points=[*[(v[0],v[1]) for v in t],(poly.centroid.x,poly.centroid.y)]
  if any(base(x,y)[0]-interp(t,x,y)[0]>.06 for x,y in points):
   result.append((poly,t))
 return result
tip=paved_tip()
if src.get('road') and not tip: raise ValueError('Missing exact buried driveway evidence')
def lower_tip(probe,x,y):
 if not (1360<x<1410 and 4288<y<4332):return 0.
 loss=0.
 for poly,t in tip:
  dist=poly.distance(probe)
  if dist>=10:continue
  p=nearest_points(poly,probe)[0]
  h=interp(t,p.x,p.y)[0]
  loss=max(loss,(max(0,base(p.x,p.y)[0]-h)+.38)*(1-smooth((dist-1.9)/8.1)))
 return loss
def point(x,y):
 z,r,g,blue,nx,ny,nz=base(x,y); p=Point(x,y)
 near=min(x-x0,x1-x,y-y0,y1-y);b=smooth(near/26)
 route=min(smooth((line.distance(p)-w)/13) for line,w in roads)
 mix=(1-smooth(pad.distance(p)/50))*b*route
 loss=lower_tip(p,x,y)
 return z+(datum-z)*mix-loss,(r,g,blue),(nx,ny,nz),max(smooth(near/25)*route,smooth(loss/.24))

bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene;scene.unit_settings.system='METRIC'
cache={}; verts=[];uvcol=[]; normals=[]; faces=[]
def add(x,y):
 k=round(x,6),round(y,6)
 if k not in cache:
  z,color,normal,w=point(x,y);cache[k]=len(verts);verts.append((x,y,z));uvcol.append((*color,1.));normals.append((Vector(normal).normalized(),w))
 return cache[k]
for t in T:
 span=Polygon([(p[0],p[1]) for p in t]).intersection(outer)
 if span.is_empty or span.area<1e-6:continue
 for x in range(x0,x1,3):
  for y in range(y0,y1,3):
   cell=span.intersection(box(x,y,min(x+3,x1),min(y+3,y1)))
   if cell.is_empty or cell.area<1e-6:continue
   for f in constrained_delaunay_triangles(cell).geoms:
    a,b,c=list(f.exterior.coords)[:3]
    if (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])<0:b,c=c,b
    faces.append(tuple(add(*p) for p in (a,b,c)))
m=bpy.data.meshes.new('Geunhwa_DSM_ContinuousApproach');m.from_pydata(verts,[],faces);m.update()
o=bpy.data.objects.new(m.name,m);scene.collection.objects.link(o);o.scale=(.001,)*3
for p in m.polygons:p.use_smooth=True
m.normals_split_custom_set_from_vertices([v.lerp(m.vertices[i].normal,w).normalized() for i,(v,w) in enumerate(normals)])
color=m.color_attributes.new(name='COLOR_0',type='FLOAT_COLOR',domain='POINT')
for c,v in zip(color.data,uvcol):c.color=v
mat=bpy.data.materials.new('Published regional DSM colors');mat.use_nodes=True;nodes=mat.node_tree.nodes
bs=nodes.get('Principled BSDF');bs.inputs['Roughness'].default_value=.87
vertex=nodes.new('ShaderNodeVertexColor');vertex.layer_name=color.name;mat.node_tree.links.new(vertex.outputs['Color'],bs.inputs['Base Color'])
m.materials.append(mat)
scene['scope']='Ground-only Blender asset. No road duplication, revision, or synthetic road authority.'
o['approach_osm_way']='1238003411';o['regional_sha256']=src['terrain']['sha256'];o['extent']=d['extent']
bpy.ops.wm.save_as_mainfile(filepath=str((O/'geunhwa-continuous-grade.blend').resolve()),compress=True)
bpy.ops.export_scene.gltf(filepath=str((O/'geunhwa-continuous-grade.glb').resolve()),export_format='GLB',export_extras=True)
print(f'GEUNHWA {len(verts)} vertices, {len(faces)} triangles, {len(tip)} verified terminating pavement-face witnesses')
