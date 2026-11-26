"""Cycles QA views of the actual authored exterior, on the unmodified city grid."""
import argparse,importlib.util,json,math,sys
from pathlib import Path
import bpy
from mathutils import Matrix,Vector
p=argparse.ArgumentParser(description=__doc__)
for k in ('terrain','metrics','out','ground-script'):p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);a.out.mkdir(parents=True,exist_ok=True)
m=json.loads(a.metrics.read_text());x,y=m['centerXYM'];h=m['visualBaseM'];e,_,n0=m['frontThree'];n=-n0
sp=importlib.util.spec_from_file_location('g',a.ground_script);g=importlib.util.module_from_spec(sp);sp.loader.exec_module(g)
bpy.context.scene.unit_settings.scale_length=1
surface=g.from_asset(a.terrain,lambda k:k.startswith('terrain'))
bpy.context.view_layer.update()
root=bpy.data.objects[m['focusNode']];root.matrix_world=Matrix.Scale(1000,4)@root.matrix_world
V=[];F=[];N=67
def qv(ix,iy):return (x+(ix-N//2)*.52,y+(iy-N//2)*.52)
for j in range(N):
 for i in range(N):
  u,v=qv(i,j);hit=surface.ray_cast((u,v,2500),(0,0,-1),4000)[0]
  if hit is None:raise ValueError((u,v))
  V.append(tuple(hit))
for j in range(N-1):
 for i in range(N-1):
  a0=j*N+i;b0=a0+N;F.extend([(a0,a0+1,b0),(a0+1,b0+1,b0)])
me=bpy.data.meshes.new('Unmodified City ground staging');me.from_pydata(V,[],F);me.update();o=bpy.data.objects.new(me.name,me);bpy.context.collection.objects.link(o)
for k,col in [('paving stage',(.278,.272,.241)),('far stage',(.224,.224,.207)),('alley stage',(.242,.258,.260))]:
 mat=bpy.data.materials.new(k);mat.use_nodes=True;B=mat.node_tree.nodes.get('Principled BSDF');B.inputs['Base Color'].default_value=(*col,1)
 B.inputs['Roughness'].default_value=.91;me.materials.append(mat)
for poly in me.polygons:
 u,v,z=poly.center;poly.use_smooth=True
 off=(u-x)*e+(v-y)*n
 poly.material_index=2 if 2.55<off<7.3 else 0 if off>-3 else 1
s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.samples=30;s.cycles.use_denoising=False
bpy.ops.object.camera_add();cam=bpy.context.object;cam.data.clip_end=75;s.camera=cam
bpy.ops.object.light_add(type='SUN',rotation=(.60,.37,-.70));sun=bpy.context.object;sun.rotation_euler=Vector((-.48,-.63,-.73)).to_track_quat('-Z','Y').to_euler();sun.data.energy=3.18;sun.data.color=(1,.942,.865);sun.data.angle=.093
s.world=bpy.data.worlds.new('North arcade late morning');s.world.use_nodes=True
bg=s.world.node_tree.nodes['Background'];bg.inputs[0].default_value=(.456,.64,.97,1);bg.inputs[1].default_value=.72
def place(u,v,z):return (x-e*u+n*v,y-n*u-e*v,h+z)
# The positive facade normal faces north; the negative "u" direction in pose goes north.
s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=93
s.render.resolution_x=1230;s.render.resolution_y=820;s.render.resolution_percentage=100
for label,pos,target,lens in [
 ('seongdong-market-front',place(-11.5,-.56,2.48),place(0,0,2.53),40),
 ('seongdong-market-sign-oblique',place(-6.3,2.60,3.11),place(.10,0,4.30),44)]:
 cam.location=pos;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=lens
 s.render.filepath=str((a.out/(label+'.jpg')).resolve());bpy.ops.render.render(write_still=True)
