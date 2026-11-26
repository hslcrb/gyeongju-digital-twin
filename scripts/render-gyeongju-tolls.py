"""Render all four authored models with their regional terrain, without old toll geometry."""
import argparse,json,sys
from pathlib import Path
import bpy
from mathutils import Matrix,Vector
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('--metrics',type=Path,required=True);p.add_argument('--terrain',type=Path,required=True)
p.add_argument('--out',type=Path,required=True)
a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);a.out.mkdir(parents=True,exist_ok=True)
metrics=json.loads(a.metrics.read_text())
for o in list(bpy.data.objects):
    if not o.name.startswith('toll-focus') and not (o.parent and o.parent.name.startswith('toll-focus')):
        bpy.data.objects.remove(o,do_unlink=True)
scene=bpy.context.scene
bpy.ops.import_scene.gltf(filepath=str(a.terrain.resolve()))
for o in list(bpy.context.scene.objects):
    if o.type=='MESH' and 'DSM' not in o.name and not (o.parent and o.parent.name.startswith('toll-focus')):
        bpy.data.objects.remove(o,do_unlink=True)
for o in bpy.context.scene.objects:
    if not o.parent:
        o.matrix_world=Matrix.Scale(1000,4)@o.matrix_world
bpy.ops.object.camera_add();cam=bpy.context.object;scene.camera=cam;cam.data.clip_end=420
bpy.ops.object.light_add(type='SUN',rotation=(.64,-.32,-.5));bpy.context.object.data.energy=2.65
scene.world=bpy.data.worlds.new('Neutral review daylight');scene.world.use_nodes=True
scene.world.node_tree.nodes.get('Background').inputs[0].default_value=(.54,.61,.71,1)
scene.world.node_tree.nodes.get('Background').inputs[1].default_value=.56
scene.render.engine='CYCLES';scene.cycles.samples=22;scene.cycles.use_denoising=False
scene.render.resolution_x=1180;scene.render.resolution_y=780;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=90
for i,m in enumerate(metrics):
    x,y=m['centerXYM'];target=Vector((x,y,m['visualGroundM']+2))
    distances=[(-57,-43,38),(-17,-44,28),(45,-13,29),(-18,-45,27)]
    cam.location=target+Vector(distances[i]);cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.lens=44 if i==0 else 47
    scene.render.filepath=str((a.out/(m['id']+'-exterior.jpg')).resolve())
    bpy.ops.render.render(write_still=True)
