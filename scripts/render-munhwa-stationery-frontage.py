"""Munhwa Storefront contact previews on the unmodified city DSM."""
import argparse,importlib.util,json,math,sys
from pathlib import Path
import bpy
from mathutils import Matrix,Vector
p=argparse.ArgumentParser(description=__doc__)
for k in ('terrain','metrics','out','ground-script'):p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);a.out.mkdir(parents=True,exist_ok=True)
m=json.loads(a.metrics.read_text());x,y=m['frontNodeXYM'];h=m['visualBaseM'];(uE,uN),(vE,vN)=m['localAxes']
sp=importlib.util.spec_from_file_location('g',a.ground_script);g=importlib.util.module_from_spec(sp);sp.loader.exec_module(g)
bpy.context.scene.unit_settings.scale_length=1
surface=g.from_asset(a.terrain,lambda n:n.startswith('terrain'))
bpy.context.view_layer.update()
root=bpy.data.objects[m['focusNode']];root.matrix_world=Matrix.Scale(1000,4)@root.matrix_world
def pnt(u,v,z):return (x+u*uE+v*vE,y+u*uN+v*vN,h+z)
V=[];F=[];N=72
for j in range(N):
 for i in range(N):
  u,v=(i-35.5)*.68,(j-48)*.69;e,n,_=pnt(u,v,0)
  hit=surface.ray_cast((e,n,2500),(0,0,-1),4000)[0]
  if hit is None:raise ValueError((e,n))
  V.append(tuple(hit))
for j in range(N-1):
 for i in range(N-1):
  k=j*N+i;b=k+N;F.extend([(k,k+1,b),(k+1,b+1,b)])
me=bpy.data.meshes.new('Actual unaltered city datum');me.from_pydata(V,[],F);me.update();o=bpy.data.objects.new(me.name,me);bpy.context.collection.objects.link(o)
mat=bpy.data.materials.new('Neutral stone landscape witness, not delivered');mat.use_nodes=True
bs=mat.node_tree.nodes['Principled BSDF'];bs.inputs['Base Color'].default_value=(.287,.275,.249,1);bs.inputs['Roughness'].default_value=.91;me.materials.append(mat)
for k in me.polygons:k.use_smooth=True
# Fine external woodgrain is a renderer-only aid, native geometry and flat-color GLB remain identical.
for mat in bpy.data.materials:
 if not mat.name.startswith(('wood','stain','granite')) or not mat.use_nodes:continue
 nd=mat.node_tree.nodes;lk=mat.node_tree.links;bs=nd['Principled BSDF']
 tx=nd.new('ShaderNodeTexNoise');tx.inputs['Scale'].default_value=39;tx.inputs['Detail'].default_value=2.5
 uv=nd.new('ShaderNodeTexCoord');map0=nd.new('ShaderNodeVectorMath');map0.operation='MULTIPLY';map0.inputs[1].default_value=(2.3,3.7,.55) if mat.name.startswith('wood') else (1.6,1.6,1.6)
 lk.new(uv.outputs['Object'],map0.inputs[0]);lk.new(map0.outputs['Vector'],tx.inputs['Vector'])
 bump=nd.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.26;bump.inputs['Distance'].default_value=.014
 lk.new(tx.outputs['Fac'],bump.inputs['Height']);lk.new(bump.outputs['Normal'],bs.inputs['Normal'])
s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.samples=48;s.cycles.use_denoising=False
bpy.ops.object.camera_add();cam=bpy.context.object;cam.data.clip_end=130;s.camera=cam
bpy.ops.object.light_add(type='SUN');sun=bpy.context.object
sun.rotation_euler=Vector((-.56,.78,-.83)).to_track_quat('-Z','Y').to_euler();sun.data.energy=3.2;sun.data.color=(1,.928,.839);sun.data.angle=.105
w=bpy.data.worlds.new('Natural light in Munhwa public exterior');w.use_nodes=True;s.world=w;bg=w.node_tree.nodes['Background'];bg.inputs[0].default_value=(.49,.65,.93,1)
bg.inputs[1].default_value=.87
s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=92;s.render.resolution_x=1300;s.render.resolution_y=780;s.render.resolution_percentage=100
for label,pos,target,lens in [
 ('munhwa-stationery-south-hanok',(1.84,-13.28,3.28),(0,-.04,1.95),40),
 ('munhwa-stationery-alley-sign',(10.11,-10.36,2.55),(3.64,-5.52,1.19),46)]:
 cam.location=pnt(*pos);cam.rotation_euler=(Vector(pnt(*target))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=lens
 s.render.filepath=str((a.out/(label+'.jpg')).resolve());bpy.ops.render.render(write_still=True)
