"""Matched public façade comparison; immutable decoded GLB for the before view."""
import argparse,json,sys
from pathlib import Path
import bpy
from mathutils import Matrix,Vector
p=argparse.ArgumentParser(description=__doc__)
for k in ['before','after','metrics','terrain','out']:p.add_argument('--'+k,type=Path,required=True)
p.add_argument('--kind',choices=['station','toll'],required=True)
a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
row=json.loads(a.metrics.read_text());m=row if a.kind=='station' else row[0]
for stage in ('before','after'):
 if stage=='after':bpy.ops.wm.open_mainfile(filepath=str(a.after.resolve()))
 else:
  bpy.ops.wm.read_factory_settings(use_empty=True)
  bpy.ops.import_scene.gltf(filepath=str(a.before.resolve()))
 old=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=str(a.terrain.resolve()))
 for ob in set(bpy.data.objects)-old:
  if ob.type=='MESH' and 'DSM' not in ob.name:bpy.data.objects.remove(ob,do_unlink=True)
 for ob in bpy.context.scene.objects:
  if not ob.parent:ob.matrix_world=Matrix.Scale(1000,4)@ob.matrix_world
 if a.kind=='station':
  E,N=m['frontUnitEN']
  target=Vector((*m['centerXYM'],m['visualBaseM']+4.8))+Vector((E*12,N*12,0))
  eye=target+Vector((E*86+N*8,N*86-E*8,10.5));lens=35
 else:
  target=Vector((*m['centerXYM'],m['visualGroundM']+3.6));eye=target+Vector((-53,-52,29));lens=40
 bpy.ops.object.camera_add(location=eye);cam=bpy.context.object;cam.rotation_euler=(target-eye).to_track_quat('-Z','Y').to_euler();cam.data.lens=lens;cam.data.clip_end=600
 s=bpy.context.scene;s.camera=cam
 bpy.ops.object.light_add(type='SUN',rotation=(.44,-.63,-.35));bpy.context.object.data.energy=2.7;bpy.context.object.data.angle=.104
 if a.kind=="station":
  bpy.ops.object.light_add(type="AREA",location=target+Vector((E*47,N*47,19)))
  fill=bpy.context.object;fill.data.energy=49500;fill.data.shape="DISK";fill.data.size=43
  fill.rotation_euler=(target-fill.location).to_track_quat("-Z","Y").to_euler()
 s.world=bpy.data.worlds.new('Neutral review daylight');s.world.use_nodes=True
 bg=s.world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.52,.65,.85,1);bg.inputs[1].default_value=.61
 s.render.engine='CYCLES';s.cycles.samples=24;s.cycles.use_denoising=False
 s.render.resolution_x=1120;s.render.resolution_y=780;s.render.resolution_percentage=100
 s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=92
 a.out.mkdir(parents=True,exist_ok=True)
 s.render.filepath=str((a.out/f'gyeongju-{a.kind}-public-{stage}.jpg').resolve())
 bpy.ops.render.render(write_still=True)
