"""Render two geometric verification angles against project regional terrain."""
import argparse,importlib.util,json,sys,math
from pathlib import Path
import bpy
from mathutils import Matrix,Vector
p=argparse.ArgumentParser(description=__doc__)
for k in ('metrics','terrain','out','ground-script'):p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);a.out.mkdir(parents=True,exist_ok=True)
m=json.loads(a.metrics.read_text())
tool=importlib.util.spec_from_file_location('ground',a.ground_script);mod=importlib.util.module_from_spec(tool);tool.loader.exec_module(mod)
ground=mod.from_asset(a.terrain,lambda n:'DSM' in n)
bpy.context.view_layer.update()
for o in bpy.context.scene.objects:
 if not o.parent:o.matrix_world=Matrix.Scale(1000,4)@o.matrix_world
# A translucent-free diagnostic context, re-sampled from the same project DSM.
# This is render staging only; the asset does not ship duplicate background terrain.
x,y=m['centerXYM'];h=m['visualBaseM'];n=150;v=[];f=[]
for j in range(n+1):
 for i in range(n+1):
  u=x+(i-n/2)*3;q=y+(j-n/2)*3; hit=ground.ray_cast((u,q,1500),(0,0,-1),2000)[0]
  v.append((u,q,hit.z if hit else h-.75))
for j in range(n):
 for i in range(n):
  b=j*(n+1)+i;t=b+n+1;f.extend(((b,b+1,t),(t,b+1,t+1)))
me=bpy.data.meshes.new('regional DSM verification context');me.from_pydata(v,[],f);me.update()
o=bpy.data.objects.new(me.name,me);bpy.context.collection.objects.link(o)
materials=[(.165,.199,.069),(.176,.208,.075),(.190,.222,.088),(.200,.225,.093),(.208,.234,.108)]
for i,colour in enumerate(materials):
 mat=bpy.data.materials.new('terrain verification '+str(i));mat.diffuse_color=(*colour,1);mat.use_nodes=True;mat.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(*colour,1);me.materials.append(mat)
for q in me.polygons:
 x0,y0,z0=q.center
 q.use_smooth=True;q.material_index=int(max(0,min(4,2+(math.sin(x0*.059+y0*.066)+math.cos(y0*.044-x0*.037))*.87)))
s=bpy.context.scene;bpy.ops.object.camera_add();cam=bpy.context.object;cam.data.clip_end=820;s.camera=cam
bpy.ops.object.light_add(type='SUN',rotation=(.88,-.57,-.55));l=bpy.context.object;l.data.energy=2.56;l.data.color=(1,.92,.79);l.data.angle=.12
s.world=bpy.data.worlds.new('Soft low autumn light');s.world.use_nodes=True
bg=s.world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.54,.63,.72,1);bg.inputs[1].default_value=.54
s.render.engine='CYCLES';s.cycles.samples=20;s.cycles.use_denoising=False;s.render.resolution_x=1260;s.render.resolution_y=820;s.render.resolution_percentage=100;s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=92
x,y=m['centerXYM'];h=m['visualBaseM']
pag=m['visibleGroups'][0];p,q=pag['xy'];z=pag['visualBaseM']
for name,look,loc,lens in [('hwangnyong-ruins-layout',(x,y,h+.1),(x+60,y-80,h+120),38),
                          ('hwangnyong-ruins-pagoda-stones',(p,q+6,z+.45),(p+17,q-28,z+6.9),32)]:
 cam.location=loc;cam.rotation_euler=(Vector(look)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=lens
 s.render.filepath=str((a.out/(name+'.jpg')).resolve());bpy.ops.render.render(write_still=True)
