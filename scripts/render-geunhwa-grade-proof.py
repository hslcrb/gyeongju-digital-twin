"""Matching rear angles with exact school, regional terrain and original road faces."""
import os,bpy,json,sys
from pathlib import Path
from mathutils import Vector
if os.getenv('BLENDER_VENDOR'):sys.path.insert(0,os.environ['BLENDER_VENDOR'])
from shapely.geometry import Polygon,box
from shapely import constrained_delaunay_triangles
mode,school,new,region,output=sys.argv[sys.argv.index('--')+1:]
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
bpy.ops.import_scene.gltf(filepath=str(Path(school).resolve()))
rect=[1310,4265,1530,4450] if mode=='after' else [1333,4295,1517,4424]
if mode=='after': bpy.ops.import_scene.gltf(filepath=str(Path(new).resolve()))
def mesh(name,verts,faces):
 m=bpy.data.meshes.new(name);m.from_pydata(verts,[],faces);o=bpy.data.objects.new(name,m);scene.collection.objects.link(o);return o
M=bpy.data.materials.new('regional proof terrain color');M.use_nodes=True
bs=M.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(.091,.128,.077,1);bs.inputs['Roughness'].default_value=.95
fixture=json.loads(Path(region).read_text())
for n,t in enumerate(fixture['terrain']['triangles']):
 polys=Polygon([(p[0],p[1]) for p in t]).difference(box(*rect))
 faces=[];v=[];a,b,c=t
 det=(b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1])
 def lerp(x,y):
  u=((x-a[0])*(c[1]-a[1])-(y-a[1])*(c[0]-a[0]))/det
  w=((b[0]-a[0])*(y-a[1])-(b[1]-a[1])*(x-a[0]))/det
  return a[2]+u*(b[2]-a[2])+w*(c[2]-a[2])
 for f in constrained_delaunay_triangles(polys).geoms:
  faces.append(tuple(range(len(v),len(v)+3)))
  for x,y in list(f.exterior.coords)[:3]:v.append((x/1000,y/1000,lerp(x,y)/1000))
 if faces:mesh('regional witnessed '+str(n),v,faces).data.materials.append(M)
if fixture.get('road'):
 road_material=bpy.data.materials.new('Original NE road geometry, proof asphalt')
 road_material.use_nodes=True; road_m=road_material.node_tree.nodes.get('Principled BSDF')
 road_m.inputs['Base Color'].default_value=(.042,.044,.042,1);road_m.inputs['Roughness'].default_value=.91
 verts=[];faces=[]
 for t in fixture['road']['triangles']:
  faces.append(tuple(range(len(verts),len(verts)+3)))
  for x,y,z in t:verts.append((x/1000,y/1000,z/1000))
 if faces:mesh('Published regional road review witness',verts,faces).data.materials.append(road_material)
bpy.ops.object.camera_add(location=(1.49,4.59,.210)); cam=bpy.context.object
cam.rotation_euler=(Vector((1.427,4.378,.090))-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.type='ORTHO';cam.data.ortho_scale=.17*980/660;cam.data.clip_start=.005;scene.camera=cam
bpy.ops.object.light_add(type='SUN',location=(1.1,4.6,.5));sun=bpy.context.object
sun.rotation_euler=(Vector((1.427,4.378,.090))-sun.location).to_track_quat('-Z','Y').to_euler()
sun.data.energy=2.1;sun.data.angle=.15
scene.world=bpy.data.worlds.new('light');scene.world.color=(.5,.52,.57)
scene.render.engine='CYCLES';scene.cycles.samples=18;scene.cycles.use_denoising=False
scene.render.resolution_x=980;scene.render.resolution_y=660;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=89;scene.render.filepath=str(Path(output).resolve())
bpy.ops.render.render(write_still=True)
