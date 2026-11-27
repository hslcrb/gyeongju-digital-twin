"""Render the exact regional/road witness meshes with matching camera before/after."""
from pathlib import Path
import os,json,bpy,sys
from mathutils import Vector
if 'BLENDER_VENDOR' in os.environ:sys.path.insert(0,os.environ['BLENDER_VENDOR'])
from shapely import constrained_delaunay_triangles
from shapely.geometry import Polygon,box
mode,input,out=sys.argv[sys.argv.index('--')+1:]
r=json.loads(Path(input).read_text())
title='after' if mode=='after' else 'before'
a,b,c,d=r['rect'] if mode=='after' else [-2981,3143,-2863,3248]
body=box(-3400,2700,-2400,3750).difference(box(a,b,c,d))
def mat(n,c):
 m=bpy.data.materials.new(n);m.diffuse_color=(*c,1);m.use_nodes=True
 m.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(*c,1)
 m.node_tree.nodes.get('Principled BSDF').inputs['Roughness'].default_value=.93
 return m
scene=bpy.context.scene
for obj in list(bpy.data.objects):
 if 'Context' in obj.name or (mode=='after' and obj.name.startswith('Hwarang_Mapped_VisitorApproach_')):
  bpy.data.objects.remove(obj,do_unlink=True)
def make(name,T,m,shape=None):
 vx=[];faces=[]
 for t in T:
  p,q,s=t;ax=q[0]-p[0];ay=q[1]-p[1];bx=s[0]-p[0];by=s[1]-p[1];D=ax*by-ay*bx
  if not D:continue
  def lift(x,y):
   dx=x-p[0];dy=y-p[1];u=(dx*by-dy*bx)/D;v=(ax*dy-ay*dx)/D
   return (x/1000,y/1000,(p[2]+u*(q[2]-p[2])+v*(s[2]-p[2]))/1000)
  poly=Polygon([z[:2] for z in t]);clip=poly.intersection(shape) if shape is not None else poly
  for tri in constrained_delaunay_triangles(clip).geoms:
   if tri.area<.002:continue
   ring=list(tri.exterior.coords)[:-1]
   if not tri.exterior.is_ccw:ring.reverse()
   n=len(vx)
   vx.extend(lift(*t) for t in ring);faces.append((n,n+1,n+2))
 g=bpy.data.meshes.new(name);g.from_pydata(vx,[],faces);g.update()
 o=bpy.data.objects.new(name,g);scene.collection.objects.link(o);o.data.materials.append(m)
 return o
make('Published terrain · matching cut by variant',r['terrain']['triangles'],mat('Context ground',(.16,.24,.096)),body)
make('Published central road · exactly same indices in both compositions',r['road']['triangles'],mat('Context road',(.075,.078,.071)))
scene.render.engine='CYCLES';scene.cycles.samples=24;scene.cycles.use_denoising=False
scene.render.resolution_x=980;scene.render.resolution_y=660;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=91
scene.world.use_nodes=True;scene.world.node_tree.nodes['Background'].inputs[0].default_value=(.43,.57,.72,1)
scene.world.node_tree.nodes['Background'].inputs[1].default_value=.34
for o in bpy.data.objects:
 if o.type=='LIGHT' and o.data.type=='SUN':
  o.rotation_euler=(.50,-.55,-.30);o.data.energy=2.4
cam=bpy.data.objects.new('Grade road A/B eye',bpy.data.cameras.new('Grade road A/B optics'));scene.collection.objects.link(cam)
cam.location=(-2.711,3.066,.298);target=Vector((-2.927,3.197,.181))
cam.rotation_euler=(target-Vector(cam.location)).to_track_quat('-Z','Y').to_euler()
cam.data.type='ORTHO';cam.data.ortho_scale=.265;cam.data.clip_start=.001;cam.data.clip_end=5;scene.camera=cam
scene.render.filepath=str(Path(out).resolve())
bpy.ops.render.render(write_still=True)
