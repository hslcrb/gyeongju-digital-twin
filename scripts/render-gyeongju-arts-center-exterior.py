"""Render two exterior QA angles in the project's rendered terrain datum."""
import argparse,sys,json
from pathlib import Path
import bpy
from mathutils import Matrix,Vector
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('--terrain',type=Path,required=True);p.add_argument('--metrics',type=Path,required=True);p.add_argument('--out',type=Path,required=True)
a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);a.out.mkdir(parents=True,exist_ok=True)
m=json.loads(a.metrics.read_text())
before=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=str(a.terrain.resolve()))
for o in set(bpy.data.objects)-before:
 if o.type=='MESH' and 'DSM' not in o.name:bpy.data.objects.remove(o,do_unlink=True)
for o in bpy.context.scene.objects:
 if not o.parent:o.matrix_world=Matrix.Scale(1000,4)@o.matrix_world
s=bpy.context.scene;bpy.ops.object.camera_add();cam=bpy.context.object;cam.data.clip_end=780;s.camera=cam
bpy.ops.object.light_add(type='SUN',rotation=(.56,-.63,.20));sun=bpy.context.object
sun.data.energy=2.4;sun.data.color=(1,.87,.72);sun.data.angle=.075
s.world=bpy.data.worlds.new('Gyeongju Exterior QA daylight');s.world.use_nodes=True
bg=s.world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.42,.55,.71,1);bg.inputs[1].default_value=.62
s.render.engine='CYCLES';s.cycles.samples=21;s.cycles.use_denoising=False
s.render.resolution_x=1280;s.render.resolution_y=850;s.render.resolution_percentage=100;s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=92
base=m['visualBaseM'];x,y=m['mainGroundXYM'];fx,fy=m['fountainXYM']
for name,at,pos,lens in [
 ('gyeongju-arts-center-facade',(x-15,y-53,base+16),(fx-12,fy-84,base+21),45),
 ('gyeongju-arts-center-exterior',(x+16,y-28,base+11),(x+130,y-159,base+104),42)
]:
 target=Vector(at);cam.location=pos;cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=lens
 s.render.filepath=str((a.out/(name+'.jpg')).resolve());bpy.ops.render.render(write_still=True)
