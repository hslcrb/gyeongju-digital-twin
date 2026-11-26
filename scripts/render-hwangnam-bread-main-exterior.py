"""Render two verified Cycles witness views of the same facade on actual city DSM."""
import argparse,importlib.util,json,math,sys
from pathlib import Path
import bpy
from mathutils import Matrix,Vector
p=argparse.ArgumentParser(description=__doc__)
for k in ('terrain','metrics','out','ground-script'):p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);a.out.mkdir(parents=True,exist_ok=True)
m=json.loads(a.metrics.read_text());x,y=m['frontXYM'];h=m['visualBaseM']
sp=importlib.util.spec_from_file_location('g',a.ground_script);g=importlib.util.module_from_spec(sp);sp.loader.exec_module(g)
bpy.context.scene.unit_settings.scale_length=1
surface=g.from_asset(a.terrain,lambda n:n.startswith('terrain'))
bpy.context.view_layer.update()
root=bpy.data.objects[m['focusNode']];root.matrix_world=Matrix.Scale(1000,4)@root.matrix_world
V=[];F=[];N=76
for j in range(N):
 for i in range(N):
  u,v=x+(i-37.5)*1.75,y+(j-42)*1.84
  hit=surface.ray_cast((u,v,2500),(0,0,-1),4000)[0]
  if hit is None:raise ValueError((u,v))
  V.append(tuple(hit))
for j in range(N-1):
 for i in range(N-1):
  c=j*N+i;b=c+N;F.extend([(c,c+1,b),(c+1,b+1,b)])
me=bpy.data.meshes.new('Existing City Terrain Witness');me.from_pydata(V,[],F);me.update();o=bpy.data.objects.new(me.name,me);bpy.context.collection.objects.link(o)
def turf(n,c):
 mat=bpy.data.materials.new(n);mat.use_nodes=True;nd=mat.node_tree.nodes;lk=mat.node_tree.links;B=nd.get('Principled BSDF')
 B.inputs['Base Color'].default_value=(*c,1);B.inputs['Roughness'].default_value=.92
 uv=nd.new('ShaderNodeTexCoord');T=nd.new('ShaderNodeTexNoise');T.inputs['Scale'].default_value=27;T.inputs['Detail'].default_value=3.0
 lk.new(uv.outputs['Object'],T.inputs['Vector']);b=nd.new('ShaderNodeBump');b.inputs['Strength'].default_value=.24;b.inputs['Distance'].default_value=.028;lk.new(T.outputs['Fac'],b.inputs['Height']);lk.new(b.outputs['Normal'],B.inputs['Normal'])
 return mat
me.materials.append(turf('Neutral asphalt-like witness finish',(.202,.195,.173)))
me.materials.append(turf('Neutral paving-like witness finish',(.258,.245,.217)))
me.materials.append(turf('Muted context ground',(.309,.298,.269)))
for poly in me.polygons:
 u,v,z=poly.center;poly.use_smooth=True
 poly.material_index=0 if v<y-3 and v>y-39+.38*(u-x) else 1 if v<y+5 else 2
s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.samples=38;s.cycles.use_denoising=False
bpy.ops.object.camera_add();cam=bpy.context.object;cam.data.clip_end=165;s.camera=cam
bpy.ops.object.light_add(type='SUN');sun=bpy.context.object
sun.rotation_euler=Vector((-.42,.64,-.83)).to_track_quat('-Z','Y').to_euler();sun.data.energy=3.12;sun.data.color=(1,.949,.861);sun.data.angle=.098
w=bpy.data.worlds.new('Hwangnam facade late spring sky');w.use_nodes=True;s.world=w;nd=w.node_tree.nodes;lk=w.node_tree.links;bg=nd.get('Background')
bg.inputs[0].default_value=(.51,.67,.93,1);bg.inputs[1].default_value=.66
s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=93;s.render.resolution_x=1310;s.render.resolution_y=780;s.render.resolution_percentage=100
for label,eye,target,lens in [
 ('hwangnam-bread-public-front',(x+1,y-49,h+6),(x,y,h+4.7),48),
 ('hwangnam-bread-public-oblique',(x+27,y-44,h+9.1),(x+.3,y+.6,h+4.6),50)]:
 cam.location=eye;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=lens
 s.render.filepath=str((a.out/(label+'.jpg')).resolve())
 bpy.ops.render.render(write_still=True)
