"""Two honest exterior-only Cycles witness renders on the actual city DSM."""
import argparse,importlib.util,json,math,sys
from pathlib import Path
import bpy
from mathutils import Matrix,Vector
p=argparse.ArgumentParser(description=__doc__)
for k in ('terrain','metrics','out','ground-script'):p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);a.out.mkdir(parents=True,exist_ok=True)
m=json.loads(a.metrics.read_text());x,y=m['hostWallCenterXYM'];h=m['visualBaseM'];(uE,uN),(vE,vN)=m['localAxes']
sp=importlib.util.spec_from_file_location('g',a.ground_script);g=importlib.util.module_from_spec(sp);sp.loader.exec_module(g)
bpy.context.scene.unit_settings.scale_length=1
surface=g.from_asset(a.terrain,lambda n:n.startswith('terrain'))
bpy.context.view_layer.update()
root=bpy.data.objects[m['focusNode']];root.matrix_world=Matrix.Scale(1000,4)@root.matrix_world
def pnt(u,v,z): return (x+u*uE+v*vE,y+u*uN+v*vN,h+z)
V=[];F=[];N=91
for j in range(N):
 for i in range(N):
  u,v=(i-45)*.50,(j-65)*.47
  e,n,_=pnt(u,v,0)
  hit=surface.ray_cast((e,n,2500),(0,0,-1),4000)[0]
  if hit is None:raise ValueError((e,n))
  V.append(tuple(hit))
for j in range(N-1):
 for i in range(N-1):
  k=j*N+i;b=k+N;F.extend([(k,k+1,b),(k+1,b+1,b)])
me=bpy.data.meshes.new('Reference city ground – no replacement');me.from_pydata(V,[],F);me.update();o=bpy.data.objects.new(me.name,me);bpy.context.collection.objects.link(o)
def clay(name,c):
 mat=bpy.data.materials.new(name);mat.use_nodes=True;nd=mat.node_tree.nodes;lk=mat.node_tree.links;B=nd['Principled BSDF']
 B.inputs['Base Color'].default_value=(*c,1);B.inputs['Roughness'].default_value=.89
 uv=nd.new('ShaderNodeTexCoord');T=nd.new('ShaderNodeTexNoise');T.inputs['Scale'].default_value=36;T.inputs['Detail'].default_value=3.1;lk.new(uv.outputs['Object'],T.inputs['Vector'])
 b=nd.new('ShaderNodeBump');b.inputs['Strength'].default_value=.28;b.inputs['Distance'].default_value=.022;lk.new(T.outputs['Fac'],b.inputs['Height']);lk.new(b.outputs['Normal'],B.inputs['Normal'])
 return mat
for name,c in [('pavement stage',(.189,.17,.153)),('street context stage',(.130,.122,.112)),('neutral floor stage',(.169,.156,.140))]:me.materials.append(clay(name,c))
for poly in me.polygons:
 u,v,z=poly.center;k=(u-x)*vE+(v-y)*vN
 poly.material_index=0 if -2.40<k<.01 else 1 if k< -2.40 else 2
 poly.use_smooth=True
# Micrograin for the editorial witness shots only, doesn't require any renderer-specific maps in GLB.
for name in ['brick0','brick1','brick2','brick3','brick4','brick5','mortar']:
 m0=bpy.data.materials[name];nd=m0.node_tree.nodes;lk=m0.node_tree.links;bs=nd['Principled BSDF']
 uv=nd.new('ShaderNodeTexCoord');T=nd.new('ShaderNodeTexNoise');T.inputs['Scale'].default_value=146
 T.inputs['Detail'].default_value=2.6;lk.new(uv.outputs['Object'],T.inputs['Vector'])
 b=nd.new('ShaderNodeBump');b.inputs['Strength'].default_value=.22;b.inputs['Distance'].default_value=.012;lk.new(T.outputs['Fac'],b.inputs['Height']);lk.new(b.outputs['Normal'],bs.inputs['Normal'])
s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.samples=24;s.cycles.use_denoising=False
bpy.ops.object.camera_add();cam=bpy.context.object;cam.data.clip_end=78;s.camera=cam
bpy.ops.object.light_add(type='SUN');sun=bpy.context.object
sun.rotation_euler=Vector((.67,-.47,-.73)).to_track_quat('-Z','Y').to_euler();sun.data.angle=.108
w=bpy.data.worlds.new('Two outdoor facade exposures');w.use_nodes=True;s.world=w;bg=w.node_tree.nodes['Background']
s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=93;s.render.resolution_x=1250;s.render.resolution_y=790;s.render.resolution_percentage=100
for label,e,t,lens,key,sky,amt in [
 ('hwangnam-sand-public-front',(-.20,-11.6,2.24),(0,-.16,1.89),47,2.82,(.51,.65,.89),.62),
 ('hwangnam-sand-public-oblique',(4.98,-8.42,2.64),(-.35,-.18,1.82),45,.88,(.36,.48,.79),.53)]:
 cam.location=pnt(*e);cam.rotation_euler=(Vector(pnt(*t))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=lens
 sun.data.energy=key;sun.data.color=(1,.904,.760) if key>2 else (1,.854,.675)
 bg.inputs[0].default_value=(*sky,1);bg.inputs[1].default_value=amt
 s.render.filepath=str((a.out/(label+'.jpg')).resolve());bpy.ops.render.render(write_still=True)
