"""Before/after of the exact same view with only the new stonewall toggled."""
import bpy,sys
from pathlib import Path
from mathutils import Vector,Matrix
root,out=map(Path,sys.argv[sys.argv.index('--')+1:]);out.mkdir(exist_ok=True,parents=True)
wall=[o for o in bpy.context.scene.objects if o.type=='MESH' and o.name.startswith('DaereungwonWall_')]
assert len(wall)==4
for n in ('city-detail.glb','daereungwon-exterior.glb','road-network-central.glb'):
 bpy.ops.import_scene.gltf(filepath=str((root/n).resolve()))
for o in bpy.context.scene.objects:
 if not o.parent:o.matrix_world=Matrix.Scale(1000,4)@o.matrix_world
s=bpy.context.scene
bpy.ops.object.camera_add();cam=bpy.context.object;cam.data.clip_start=.07;cam.data.clip_end=1500;s.camera=cam
bpy.ops.object.light_add(type='SUN',rotation=(.70,-.51,-.43));light=bpy.context.object
light.data.energy=3.4;light.data.color=(1,.89,.77);light.data.angle=.09
s.world=bpy.data.worlds.new('Late morning · neutral open sky');s.world.use_nodes=True
bg=s.world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.55,.69,.93,1);bg.inputs[1].default_value=.66
s.render.engine='CYCLES';s.cycles.samples=20;s.cycles.use_denoising=False
s.render.resolution_x=1280;s.render.resolution_y=832;s.render.resolution_percentage=100
s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=93
bpy.context.view_layer.update()
terrain=next(o for o in bpy.context.scene.objects if o.type=='MESH' and o.name.startswith('terrain'))
def ground(x,y):
 from mathutils.bvhtree import BVHTree
 if not hasattr(ground,'tree'):
  dg=bpy.context.evaluated_depsgraph_get(); ground.tree=BVHTree.FromObject(terrain,dg)
 inv=terrain.matrix_world.inverted(); q=inv@Vector((x,y,1300)); hit=ground.tree.ray_cast(q,Vector((0,0,-1)))[0]
 if hit is None:raise RuntimeError((x,y))
 return (terrain.matrix_world@hit).z
def point(eye,focus,lens):
 cam.location=(*eye[:2],ground(*eye[:2])+eye[2]);target=(*focus[:2],ground(*focus[:2])+focus[2])
 cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=lens
point((81.1668550141854, 519.1245445666465, 4.2),(77.72740272278278, 528.1871141765952, 1.02),28)
for show,name in [(False,'before'),(True,'after')]:
 for o in wall:o.hide_render=not show
 s.render.filepath=str((out/f'daereungwon-stonewall-{name}.jpg').resolve());bpy.ops.render.render(write_still=True)
point((-4.540049418789978, 619.6670774923422, 2.15),(3.968795146608385, 615.0238497182726, 1.02),33)
s.render.filepath=str((out/'daereungwon-stonewall-context.jpg').resolve());bpy.ops.render.render(write_still=True)
