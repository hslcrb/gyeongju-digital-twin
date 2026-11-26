"""Blender Cycles two real Songdaemal geometry views with the base coastal context."""
import argparse,json,sys
from pathlib import Path
import bpy
from mathutils import Matrix,Vector
p=argparse.ArgumentParser(description=__doc__)
for k in ('metrics','terrain','out'):p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);a.out.mkdir(parents=True,exist_ok=True)
m=json.loads(a.metrics.read_text());before=set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath=str(a.terrain.resolve()))
for o in set(bpy.data.objects)-before:
 if o.type=='MESH' and not ('DSM' in o.name or ('동해' in o.name and '평면' in o.name)):bpy.data.objects.remove(o,do_unlink=True)
for o in bpy.context.scene.objects:
 if not o.parent:o.matrix_world=Matrix.Scale(1000,4)@o.matrix_world
s=bpy.context.scene;bpy.ops.object.camera_add();cam=bpy.context.object;cam.data.clip_end=830;s.camera=cam
bpy.ops.object.light_add(type='SUN',rotation=(.30,-.56,-.22));sun=bpy.context.object;sun.data.energy=2.62;sun.data.color=(1,.91,.79);sun.data.angle=.16
s.world=bpy.data.worlds.new('East Sea daylight for actual render');s.world.use_nodes=True
bg=s.world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.33,.53,.72,1);bg.inputs[1].default_value=.62
s.render.engine='CYCLES';s.cycles.samples=22;s.cycles.use_denoising=False;s.render.resolution_x=1320;s.render.resolution_y=850;s.render.resolution_percentage=100;s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=92
x,y=m['centerXYM'];old=m['towerParts'][0];u,v=old['centerXYM'];h=old['visualBaseM']
for n,t,l,lens in [('songdaemal-lighthouse-shore',(x+8,y-35,14),(x+108,y-100,99),39),
                   ('songdaemal-lighthouse-towers',(u+1,v+18,h+11),(u+77,v-20,h+29),45)]:
 cam.location=l;cam.rotation_euler=(Vector(t)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=lens
 s.render.filepath=str((a.out/(n+'.jpg')).resolve());bpy.ops.render.render(write_still=True)
