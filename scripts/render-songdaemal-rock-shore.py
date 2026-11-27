"""Optional fixed-camera Cycles QA; source material while browser cycles wave clocks."""
import math,sys
from pathlib import Path
import bpy
from mathutils import Vector
host,previous,out=map(Path,sys.argv[sys.argv.index('--')+1:])
out.mkdir(parents=True,exist_ok=True)
def imported(path):
 old=set(bpy.context.scene.objects)
 bpy.ops.import_scene.gltf(filepath=str(path.resolve()))
 return set(bpy.context.scene.objects)-old
S=bpy.context.scene
candidate={x for x in S.objects if x.type=='MESH'}
assert len(candidate)==5
imported(host)
legacy={x for x in imported(previous) if x.name.startswith('shore-rocks')}
assert len(legacy)==19
S.render.engine='CYCLES'; S.cycles.samples=10;S.cycles.use_denoising=False;S.cycles.samples=16
S.render.image_settings.file_format='JPEG';S.render.image_settings.quality=93
S.render.resolution_x=730;S.render.resolution_y=520
S.world=bpy.data.worlds.new('경주 오전 바다 승인 검수');S.world.use_nodes=True
sky=S.world.node_tree.nodes.get('Background');sky.inputs[0].default_value=(.55,.66,.87,1);sky.inputs[1].default_value=.48
sun=bpy.data.lights.new('Offshore Sun','SUN');sun.energy=2.35;sun.angle=.08
sunO=bpy.data.objects.new(sun.name,sun);S.collection.objects.link(sunO)
sunO.rotation_euler=Vector((-.51,-.40,-.68)).to_track_quat('-Z','Y').to_euler()
d=bpy.data.cameras.new('같은 위치에서 보는 검수');d.lens=36;d.clip_start=.0001;d.clip_end=14
cam=bpy.data.objects.new(d.name,d);S.collection.objects.link(cam)
cam.location=(27.188,-2.857,.037);target=Vector((27.126,-2.810,.004))
cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();S.camera=cam
for label,old in [('before',True),('after',False)]:
 for o in candidate:o.hide_render=old
 for o in legacy:o.hide_render=not old
 S.render.filepath=str((out/('songdaemal-rock-cycles-'+label+'.jpg')).resolve());bpy.ops.render.render(write_still=True)
