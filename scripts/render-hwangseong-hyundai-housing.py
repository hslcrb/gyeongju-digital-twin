"""Matched before/after views. Nights have only a neutral illustrative sky and moon."""
import bpy,sys
from pathlib import Path
from mathutils import Vector,Matrix
d,o=map(Path,sys.argv[sys.argv.index('--')+1:]);o.mkdir(exist_ok=True,parents=True)
edited=[x for x in bpy.context.scene.objects if x.type=='MESH' and x.name.startswith('HwangseongHyundai_')]
assert len(edited)==4
for asset in ('gyeongju.glb','road-network-central.glb'):
 old=set(bpy.context.scene.objects);bpy.ops.import_scene.gltf(filepath=str((d/asset).resolve()))
 for x in set(bpy.context.scene.objects)-old:
  if '수평면' in x.name or '외곽선' in x.name or x.name.startswith('Water'):
   x.hide_render=True
for x in bpy.context.scene.objects:
 if not x.parent:x.matrix_world=Matrix.Scale(1000,4)@x.matrix_world
s=bpy.context.scene
bpy.ops.object.camera_add(location=(31.4,3695.0,132.4));cam=bpy.context.object;s.camera=cam
cam.rotation_euler=(Vector((126.2,3787.5,88.1))-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.lens=34;cam.data.clip_start=.14;cam.data.clip_end=2800
bpy.ops.object.light_add(type='SUN',rotation=(.53,-.61,-1.1));sun=bpy.context.object;sun.data.angle=.115
world=bpy.data.worlds.new('Housing matched proof');s.world=world;world.use_nodes=True
bg=world.node_tree.nodes.get('Background')
s.render.engine='CYCLES';s.cycles.use_denoising=False;s.cycles.samples=21
s.render.resolution_x=1240;s.render.resolution_y=820;s.render.resolution_percentage=100
s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=94
for light in ('day','night'):
 if light=='day':
  world.color=(.6,.7,.81)
  bg.inputs[0].default_value=(.59,.76,.98,1);bg.inputs[1].default_value=.68
  sun.data.energy=3.05;sun.data.color=(1,.926,.842);sun.rotation_euler=(.55,-.66,-.65)
 else:
  bg.inputs[0].default_value=(.026,.048,.108,1);bg.inputs[1].default_value=.58
  sun.data.energy=.44;sun.data.color=(.56,.69,1.);sun.rotation_euler=(.44,-.71,-.66)
 for mode in ('before','after'):
  for x in edited:x.hide_render=mode=='before'
  s.render.filepath=str((o/f'hwangseong-hyundai1-{light}-{mode}.jpg').resolve());bpy.ops.render.render(write_still=True)
