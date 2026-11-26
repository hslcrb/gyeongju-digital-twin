"""Cycles previews of the new owned sign composited on the original packed shop."""
import argparse,importlib.util,math,sys
from pathlib import Path
import bpy
from mathutils import Matrix,Vector
p=argparse.ArgumentParser(description=__doc__)
for k in ('base','terrain','ground-script','out'):p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);a.out.mkdir(parents=True,exist_ok=True)
bpy.context.scene.unit_settings.scale_length=1
bpy.ops.import_scene.gltf(filepath=str(a.base.resolve()))
old=bpy.data.objects['shop_hwangnam-jjondeugi']
new=bpy.data.objects['hwangnam-jjondeugi-sign-v2']
bpy.context.view_layer.update()
localref=Matrix.Scale(1000,4)@old.matrix_world.copy()
old.matrix_world=localref
new.matrix_world=Matrix.Scale(1000,4)@new.matrix_world.copy()
hidden={'StoreSign','SignBacking_Steel','Icon_Chili'}
for ob in bpy.data.objects:
 if ob==new or ob==old:continue
 if ob.parent==new:continue
 if ob.parent==old:
  if ob.name.split('.')[0] in hidden:ob.hide_render=True
 elif ob.type=='MESH':ob.hide_render=True
sp=importlib.util.spec_from_file_location('ground',a.ground_script);g=importlib.util.module_from_spec(sp);sp.loader.exec_module(g)
surf=g.from_asset(a.terrain,lambda n:n.startswith('terrain'))
V=[];F=[];N=34
def loc(u,v,z):return localref @ Vector((u,v,z))
for j in range(N):
 for i in range(N):
  uv=loc((i-16.5)*.54,(j-27)*.62,0)
  m=surf.ray_cast((uv.x,uv.y,3000),(0,0,-1),4000)[0]
  if not m:raise ValueError(tuple(uv))
  V.append(tuple(m))
for j in range(N-1):
 for i in range(N-1):
  k=j*N+i;F.extend([(k,k+1,k+N),(k+1,k+N+1,k+N)])
me=bpy.data.meshes.new('Real unaltered city ground witness');me.from_pydata(V,[],F);me.update()
o=bpy.data.objects.new(me.name,me);bpy.context.collection.objects.link(o)
mat=bpy.data.materials.new('Terrain preview mineral color');mat.diffuse_color=(.307,.289,.248,1);me.materials.append(mat)
# Original glTF texture shading is kept simple; these are material-only light checks, not photography.
s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.samples=46;s.cycles.use_denoising=False
bpy.ops.object.camera_add();cam=bpy.context.object;cam.data.clip_end=95;s.camera=cam
w=bpy.data.worlds.new('Overcast spring daylight in Poseok-ro');w.use_nodes=True;s.world=w;bg=w.node_tree.nodes['Background']
bg.inputs['Color'].default_value=(.56,.68,.90,1);bg.inputs['Strength'].default_value=.68
bpy.ops.object.light_add(type='SUN');sun=bpy.context.object
sun.data.energy=2.35;sun.data.color=(1,.94,.86);sun.data.angle=.12
sun.rotation_euler=(loc(.4,.82,-1.0)-loc(0,0,0)).to_track_quat('-Z','Y').to_euler()
# A subtle area bounce stands in for sky reflection; geometry unaffected.
bpy.ops.object.light_add(type='AREA');ar=bpy.context.object;ar.location=loc(.2,-5.1,5.4);ar.rotation_euler=(loc(0,0,1.8)-ar.location).to_track_quat('-Z','Y').to_euler();ar.data.energy=103;ar.data.size=4.5;ar.data.color=(1,.88,.74)
s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=93;s.render.resolution_x=1310;s.render.resolution_y=780;s.render.resolution_percentage=100
for label,eye,focus,lens in [
 ('hwangnam-jjondeugi-sign-front',(-.82,-11.33,2.23),(.05,-.12,1.91),43),
 ('hwangnam-jjondeugi-sign-oblique',(-.29,-4.95,1.94),(1.84,-.13,2.655),46)]:
 cam.location=loc(*eye);cam.rotation_euler=(loc(*focus)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=lens
 s.render.filepath=str((a.out/(label+'.jpg')).resolve());bpy.ops.render.render(write_still=True)
