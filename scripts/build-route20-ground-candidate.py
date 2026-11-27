"""Exact packed Route 20 pavement reveal for fallback only; leave NE ownership intact."""
from pathlib import Path
import sys,os,json,math
import bpy
from mathutils import Vector
if os.getenv('BLENDER_VENDOR'):sys.path.insert(0,os.getenv('BLENDER_VENDOR'))
from shapely.geometry import Polygon,box,Point
from shapely.ops import nearest_points
from shapely import constrained_delaunay_triangles
S,O=map(Path,sys.argv[sys.argv.index('--')+1:]); O.mkdir(exist_ok=True,parents=True);d=json.loads(S.read_text())
region=d['gyeongju'];host=d['gyeongju-expressways'];ne=d['road-network-northeast']
assert region['sha256']=='b2e79981c04bf62e4ec4c8206dc733eb985987b83d953fd7ea3ad4bec4c8b880'
assert host['sha256']=='160af6b9eb1894a47432bfa744ffccc2e9d21786cde2cd4cb50a09acc26a643d'
assert ne['sha256']=='9663e1fa14e3753f79ddcd7f87b9f9ad77d6d199f97d0bf2f627c9e0e8e5830a'
rect=[4198,24051,4347,24196]
study=box(4238,24083,4311,24146)
ext=box(*rect)
T=next(iter(region['types'].values()));R=sum(host['types'].values(),[])
def interp(t,x,y,details=False):
 a,b,c=t;u,v=b[0]-a[0],b[1]-a[1];p,q=c[0]-a[0],c[1]-a[1];det=u*q-v*p
 if abs(det)<1e-9:return None
 dx,dy=x-a[0],y-a[1];j,k=(dx*q-dy*p)/det,(u*dy-v*dx)/det
 if min(j,k,1-j-k)<-1e-6:return None
 return tuple(a[i]+j*(b[i]-a[i])+k*(c[i]-a[i]) for i in range(2,len(a))) if details else a[2]+j*(b[2]-a[2])+k*(c[2]-a[2])
def ground(x,y):
 v=next((z for t in T if (z:=interp(t,x,y)) is not None),None)
 assert v is not None,(x,y)
 return v
witnesses=[]
for tri in R:
 p=Polygon([v[:2] for v in tri]).intersection(study)
 if p.is_empty or p.area<.015:continue
 if p.geom_type!='Polygon':continue
 # No other road family is a cutting datum, even if it happens to overlap.
 if not any(ground(x,y)>interp(tri,x,y)-.36 for x,y in p.exterior.coords):continue
 witnesses.append((p,tri))
assert len(witnesses)>15
def smooth(q):
 q=min(1,max(0,q));return q*q*(3-2*q)
def new_height(x,y):
 coords=next(v for t in T if (v:=interp(t,x,y,True)) is not None);previous,c=coords[0],coords[1:];q=Point(x,y);highest=0.
 for p,tri in witnesses:
  near=p.distance(q)
  if near>=18:continue
  X=nearest_points(p,q)[0];support=interp(tri,X.x,X.y)
  height=max(0,ground(X.x,X.y)-support+.58)
  highest=max(highest,height*(1-smooth((near-2.5)/15.5)))
 return previous-highest,c,highest
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene;scene.unit_settings.system='METRIC'
verts=[];faces=[];keys={};colors=[];normals=[]
def put(x,y):
 k=(round(x,5),round(y,5))
 if k not in keys:
  z,c,loss=new_height(x,y);keys[k]=len(verts);verts.append((x,y,z));colors.append((*c[:3],1.));normals.append((Vector(c[3:]).normalized(),smooth(loss/.55)))
 return keys[k]
for t in T:
 footprint=Polygon([p[:2] for p in t]).intersection(ext)
 if footprint.area<1e-6:continue
 for x in range(rect[0],rect[2],2):
  for y in range(rect[1],rect[3],2):
   p=footprint.intersection(box(x,y,min(x+2,rect[2]),min(y+2,rect[3])))
   if p.area<1e-6:continue
   for f in constrained_delaunay_triangles(p).geoms:
    a,b,c=list(f.exterior.coords)[:3]
    if (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])<0:b,c=c,b
    faces.append((put(*a),put(*b),put(*c)))
me=bpy.data.meshes.new('Expressway20_DSM_Approach_Inlay');me.from_pydata(verts,[],faces);me.update()
ob=bpy.data.objects.new(me.name,me);scene.collection.objects.link(ob);ob.scale=(.001,)*3
m=bpy.data.materials.new('regional slope color candidate');m.use_nodes=True;b=m.node_tree.nodes.get('Principled BSDF')
col=me.color_attributes.new(name='COLOR_0',type='FLOAT_COLOR',domain='POINT')
for c,v in zip(col.data,colors):c.color=v
vc=m.node_tree.nodes.new('ShaderNodeVertexColor');vc.layer_name=col.name
m.node_tree.links.new(vc.outputs['Color'],b.inputs['Base Color'])
b.inputs['Roughness'].default_value=.87;me.materials.append(m)
for f in me.polygons:f.use_smooth=True
me.normals_split_custom_set_from_vertices([v.lerp(me.vertices[i].normal,w).normalized() for i,(v,w) in enumerate(normals)])
scene['scope']='Fallback only. Full Northeast roads physically overlap; activation with full road network not validated.'
bpy.ops.wm.save_as_mainfile(filepath=str((O/'route20-ground-candidate.blend').resolve()),compress=True)
bpy.ops.export_scene.gltf(filepath=str((O/'route20-ground-candidate.glb').resolve()),export_format='GLB',export_extras=True)
print({'extent':rect,'sampleWindow':study.bounds,'witnesses':len(witnesses),'verts':len(verts),'faces':len(faces)})
