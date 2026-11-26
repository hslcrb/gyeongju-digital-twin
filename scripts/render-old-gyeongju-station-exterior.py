"""Model renders, without inserting reference photos or surrounding proxy structures."""
import argparse,json,sys
from pathlib import Path
import bpy
from mathutils import Matrix,Vector
p=argparse.ArgumentParser(description=__doc__)
for key in ('terrain','metrics','out'):p.add_argument('--'+key,type=Path,required=True)
a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);a.out.mkdir(parents=True,exist_ok=True)
m=json.loads(a.metrics.read_text());before=set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath=str(a.terrain.resolve()))
for o in set(bpy.data.objects)-before:
 if o.type=='MESH' and not o.name.startswith('terrain'):bpy.data.objects.remove(o,do_unlink=True)
for o in bpy.context.scene.objects:
 if not o.parent:o.matrix_world=Matrix.Scale(1000,4)@o.matrix_world
s=bpy.context.scene;bpy.ops.object.camera_add();cam=bpy.context.object;s.camera=cam;cam.data.clip_end=880
bpy.ops.object.light_add(type='SUN',rotation=(.15,-.58,-.78));sun=bpy.context.object
sun.data.energy=2.7;sun.data.color=(1,.91,.82);sun.data.angle=.11
s.world=bpy.data.worlds.new('Diffuse daytime QA');s.world.use_nodes=True
bg=s.world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.48,.63,.81,1);bg.inputs[1].default_value=.64
s.render.engine='CYCLES';s.cycles.samples=15;s.cycles.use_denoising=False
s.render.resolution_x=1240;s.render.resolution_y=835;s.render.resolution_percentage=100;s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=91
x,y=m['centerXYM'];h=m['visualBaseM']
for n,t,l,lens in [('old-gyeongju-station-exterior',(x-14,y-6,h+2.8),(x-72,y-9,h+8),39),
                   ('old-gyeongju-station-aerial',(x-16,y-10,h+3.8),(x-100,y-75,h+73),42)]:
 cam.location=l;cam.rotation_euler=(Vector(t)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=lens
 s.render.filepath=str((a.out/(n+'.jpg')).resolve());bpy.ops.render.render(write_still=True)
