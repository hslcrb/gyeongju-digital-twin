"""Render the exact editable approach with the unchanged toll canopy as context."""
import bpy,sys
from pathlib import Path
from mathutils import Vector
toll,out=map(Path,sys.argv[sys.argv.index('--')+1:])
with bpy.data.libraries.load(str(toll.resolve()),link=False) as (source,target):
    target.collections=[name for name in source.collections if 'dong-toll' in name]
assert len(target.collections)==1
bpy.context.scene.collection.children.link(target.collections[0])
keep=('OSM 캐노피 원형 윤곽','측면 파시아 추정','현판 글자','형태 추정 명칭판')
original=target.collections[0]
for obj in [q for q in original.all_objects if q]:
    if obj.type=='MESH' and not any(term in obj.name for term in keep):
        bpy.data.objects.remove(obj,do_unlink=True)
assert sum(1 for o in original.all_objects if o and o.type=='MESH')==4
def rig(name,data):
    obj=bpy.data.objects.new(name,data);bpy.context.scene.collection.objects.link(obj);return obj
sun=rig('Comparison sun',bpy.data.lights.new('Comparison sun','SUN'))
sun.data.energy=2.35;sun.data.angle=.18;sun.rotation_euler=(.47,-.55,-.30)
world=bpy.data.worlds.new('Cloudless comparison sky');world.use_nodes=True
world.node_tree.nodes['Background'].inputs[0].default_value=(.43,.59,.75,1)
world.node_tree.nodes['Background'].inputs[1].default_value=.48
scene=bpy.context.scene;scene.world=world
cam=rig('East Gyeongju approach inspection',bpy.data.cameras.new('East Gyeongju approach inspection'))
cam.location=(20.414,-6.117,.258)
cam.rotation_euler=(Vector((20.247,-5.959,.130))-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.clip_start=.0002;cam.data.lens=46
scene.camera=cam;scene.render.engine='CYCLES';scene.cycles.samples=24;scene.cycles.use_denoising=False
scene.render.resolution_x=1072;scene.render.resolution_y=648
scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=87
scene.render.filepath=str(out.resolve())
bpy.ops.render.render(write_still=True)
