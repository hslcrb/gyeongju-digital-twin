"""Exterior only: render the authored mesh in the project terrain datum."""
import argparse,json,sys
from pathlib import Path
import bpy
from mathutils import Matrix,Vector
p=argparse.ArgumentParser(description=__doc__)
for k in ('metrics','terrain','out'):p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
m=json.loads(a.metrics.read_text())
before=set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath=str(a.terrain.resolve()))
for ob in set(bpy.data.objects)-before:
 if ob.type=='MESH' and 'DSM' not in ob.name:bpy.data.objects.remove(ob,do_unlink=True)
for ob in bpy.context.scene.objects:
 if not ob.parent:ob.matrix_world=Matrix.Scale(1000,4)@ob.matrix_world
target=Vector((*m['centerXYM'],m['visualBaseM']+3.8))
bpy.ops.object.camera_add(location=target+Vector((38,-15,17)))
cam=bpy.context.object;cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=42;cam.data.clip_end=250
s=bpy.context.scene;s.camera=cam
bpy.ops.object.light_add(type='SUN',rotation=(.44,-.63,-.35));bpy.context.object.data.energy=2.9
s.world=bpy.data.worlds.new('Neutral review daylight');s.world.use_nodes=True
bg=s.world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.49,.59,.72,1);bg.inputs[1].default_value=.52
s.render.engine='CYCLES';s.cycles.samples=16;s.cycles.use_denoising=False
s.render.resolution_x=1160;s.render.resolution_y=760;s.render.resolution_percentage=100
s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=91;s.render.filepath=str(a.out.resolve())
bpy.ops.render.render(write_still=True)
