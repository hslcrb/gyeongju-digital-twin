"""Barada Gampo-ro-facing public exterior under neutral light, no interiors."""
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
surface=g.from_asset(a.terrain,lambda n:'DSM' in n)
bpy.context.view_layer.update()
root=bpy.data.objects[m['focusNode']];root.matrix_world=Matrix.Scale(1000,4)@root.matrix_world
def pnt(u,v,z):return (x+u*uE+v*vE,y+u*uN+v*vN,h+z)
V=[];F=[];N=72
for j in range(N):
 for i in range(N):
  u,v=(i-35.5)*1.74,(j-39)*1.70;e,n,_=pnt(u,v,0)
  hit=surface.ray_cast((e,n,2500),(0,0,-1),4000)[0]
  if hit is None:raise ValueError((e,n))
  V.append(tuple(hit))
for j in range(N-1):
 for i in range(N-1):
  k=j*N+i;b=k+N;F.extend([(k,k+1,b),(k+1,b+1,b)])
me=bpy.data.meshes.new('Actual unaltered city datum');me.from_pydata(V,[],F);me.update();o=bpy.data.objects.new(me.name,me);bpy.context.collection.objects.link(o)
mat=bpy.data.materials.new('Neutral stone landscape witness, not delivered');mat.use_nodes=True
bs=mat.node_tree.nodes['Principled BSDF'];bs.inputs['Base Color'].default_value=(.27,.250,.215,1);bs.inputs['Roughness'].default_value=.91;me.materials.append(mat)
for k in me.polygons:k.use_smooth=True
# Preserve the real nearby Gampo road in the illustration rather than pose the building on a studio floor.
# Land and cropped-asphalt are render witnesses, not embedded in the new city GLB.
pre=set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath=str(a.terrain.resolve()))
added=set(bpy.data.objects)-pre
for q in added:
 if q.type!='MESH' or '아스팔트' not in q.name:continue
 vs=[(q.matrix_world @ v.co)*1000 for v in q.data.vertices]
 q.data.calc_loop_triangles();inds=[];vals=[];key={}
 for tr in q.data.loop_triangles:
  t=tr.vertices;k=[vs[j] for j in t]
  if min(v.x for v in k)>x+42 or max(v.x for v in k)<x-42 or min(v.y for v in k)>y+42 or max(v.y for v in k)<y-42:continue
  ii=[]
  for j in t:
   if j not in key:key[j]=len(vals);vals.append(vs[j])
   ii.append(key[j])
  inds.append(ii)
 if inds:
  rd=bpy.data.meshes.new('Actual Gampo road witness mesh');rd.from_pydata(vals,[],inds);rd.update()
  ob=bpy.data.objects.new(rd.name,rd);bpy.context.collection.objects.link(ob)
  mm=bpy.data.materials.new('Existing asphalt only, color normalized for neutral preview');mm.diffuse_color=(.10,.104,.105,1);rd.materials.append(mm)
for q in added:bpy.data.objects.remove(q,do_unlink=True)
# Fine external woodgrain is a renderer-only aid, native geometry and flat-color GLB remain identical.
for mat in bpy.data.materials:
 if not mat.name.startswith(('wood','stain','granite')) or not mat.use_nodes:continue
 nd=mat.node_tree.nodes;lk=mat.node_tree.links;bs=nd['Principled BSDF']
 tx=nd.new('ShaderNodeTexNoise');tx.inputs['Scale'].default_value=39;tx.inputs['Detail'].default_value=2.5
 uv=nd.new('ShaderNodeTexCoord');map0=nd.new('ShaderNodeVectorMath');map0.operation='MULTIPLY';map0.inputs[1].default_value=(2.3,3.7,.55) if mat.name.startswith('wood') else (1.6,1.6,1.6)
 lk.new(uv.outputs['Object'],map0.inputs[0]);lk.new(map0.outputs['Vector'],tx.inputs['Vector'])
 bump=nd.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.26;bump.inputs['Distance'].default_value=.014
 lk.new(tx.outputs['Fac'],bump.inputs['Height']);lk.new(bump.outputs['Normal'],bs.inputs['Normal'])
s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.samples=45;s.cycles.use_denoising=False
bpy.ops.object.camera_add();cam=bpy.context.object;cam.data.clip_end=130;s.camera=cam
bpy.ops.object.light_add(type='SUN');sun=bpy.context.object
sun.rotation_euler=Vector((.74,-.21,-1.10)).to_track_quat('-Z','Y').to_euler();sun.data.energy=3.2;sun.data.color=(1,.928,.839);sun.data.angle=.105
w=bpy.data.worlds.new('Harbor sun and ambient sky');w.use_nodes=True;s.world=w;bg=w.node_tree.nodes['Background'];bg.inputs[0].default_value=(.49,.65,.93,1)
bg.inputs[1].default_value=.87
s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=92;s.render.resolution_x=1300;s.render.resolution_y=780;s.render.resolution_percentage=100
for label,pos,target,lens in [
 ('gampo-barada-public-end',(2.12,-25.78,5.46),(.02,-.04,7.40),31),
 ('gampo-barada-public-oblique',(14.75,-24.90,4.82),(.02,.20,7.32),30)]:
 cam.location=pnt(*pos);cam.rotation_euler=(Vector(pnt(*target))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=lens
 s.render.filepath=str((a.out/(label+'.jpg')).resolve());bpy.ops.render.render(write_still=True)
