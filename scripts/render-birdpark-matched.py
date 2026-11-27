"""Equal-camera, equal-light editorial comparisons of B17 and updated maker scenes."""
import argparse,sys,math
from pathlib import Path
import bpy
from mathutils import Vector
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('--blend-old',type=Path,required=True);p.add_argument('--blend-update',type=Path,required=True)
p.add_argument('--out',type=Path,required=True)
p.add_argument('--only',choices=('before','after'))
a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
a.out.mkdir(parents=True,exist_ok=True)
def pose(o,eye,aim):
 o.location=eye;o.rotation_euler=(Vector(aim)-o.location).to_track_quat('-Z','Y').to_euler()
views=[
 ('public-approach',(-2.8,-47.1,5.15),(4.7,.0,9.6),34),
 ('split-entry',(6.25,-23.1,4.12),(5.60,-4.9,4.7),41),
 ('side-shell',(64,56,15.8),(5,46,8.7),34),
]
for label,fn in [('before',a.blend_old),('after',a.blend_update)]:
 if a.only and a.only!=label:continue
 bpy.ops.wm.open_mainfile(filepath=str(fn.resolve()))
 s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.samples=28;s.cycles.use_denoising=False
 s.render.resolution_x=1200;s.render.resolution_y=825;s.render.resolution_percentage=100
 s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=92
 s.view_settings.view_transform='AgX'
 world=bpy.data.worlds.new('Before and after neutral blue daylight');world.use_nodes=True;s.world=world
 bg=world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.51,.70,.98,1);bg.inputs[1].default_value=.62
 sun=next(o for o in s.objects if o.type=='LIGHT' and o.data.type=='SUN')
 sun.rotation_euler=(math.radians(26),math.radians(-22),math.radians(-22));sun.data.energy=2.6;sun.data.angle=.185;sun.data.color=(1,.963,.883)
 cam=next(o for o in s.objects if o.type=='CAMERA')
 for nid,eye,aim,lens in views:
  pose(cam,eye,aim);cam.data.lens=lens;s.camera=cam
  s.render.filepath=str(a.out/f'birdpark-{nid}-{label}.jpg')
  bpy.ops.render.render(write_still=True)
