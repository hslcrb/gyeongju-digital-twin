"""Two actual Cycles views of the public outdoor museum context."""
import argparse,json,sys
from pathlib import Path
import bpy
from mathutils import Matrix,Vector
p=argparse.ArgumentParser(description=__doc__)
for k in ('metrics','terrain','out'):p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);a.out.mkdir(parents=True,exist_ok=True)
m=json.loads(a.metrics.read_text());prev=set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath=str(a.terrain.resolve()))
for o in set(bpy.data.objects)-prev:
 if o.type=='MESH' and 'DSM' not in o.name:bpy.data.objects.remove(o,do_unlink=True)
for o in bpy.context.scene.objects:
 if not o.parent:o.matrix_world=Matrix.Scale(1000,4)@o.matrix_world
s=bpy.context.scene;bpy.ops.object.camera_add();cam=bpy.context.object;cam.data.clip_end=660;s.camera=cam
bpy.ops.object.light_add(type='SUN',rotation=(.55,-.64,-.22));l=bpy.context.object;l.data.energy=2.78;l.data.color=(1,.89,.75);l.data.angle=.16
s.world=bpy.data.worlds.new('Warm diffuse lakeside daylight');s.world.use_nodes=True
bg=s.world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.48,.6,.75,1);bg.inputs[1].default_value=.58
s.render.engine='CYCLES';s.cycles.samples=20;s.cycles.use_denoising=False;s.render.resolution_x=1260;s.render.resolution_y=830;s.render.resolution_percentage=100;s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=91
x,y=m['centerXYM'];h=m['visualBaseM']
for n,t,l,lens in [('solgeo-museum-lakeside',(x+15,y+18,h+2),(x+98,y-68,h+60),41),
   ('solgeo-museum-approach',(x+5,y+22,h+2),(x-78,y+7,h+59),42)]:
 cam.location=l;cam.rotation_euler=(Vector(t)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=lens
 s.render.filepath=str((a.out/(n+'.jpg')).resolve());bpy.ops.render.render(write_still=True)
