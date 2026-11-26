"""Render the authored exterior in daytime dusk colors for source QA."""
import argparse,sys
from pathlib import Path
import bpy
from mathutils import Matrix,Vector
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('--city',type=Path,required=True);p.add_argument('--out',type=Path,required=True)
a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);a.out.mkdir(parents=True,exist_ok=True)
before=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=str(a.city.resolve()))
for o in set(bpy.data.objects)-before:
 if o.type=='MESH' and not o.name.startswith(('terrain','footprint','structures','blocks','canopy')):bpy.data.objects.remove(o,do_unlink=True)
for o in bpy.context.scene.objects:
 if not o.parent:o.matrix_world=Matrix.Scale(1000,4)@o.matrix_world
s=bpy.context.scene
bpy.ops.object.camera_add();cam=bpy.context.object;cam.data.clip_end=900;s.camera=cam
bpy.ops.object.light_add(type='SUN',rotation=(.73,-.68,-.28));light=bpy.context.object;light.data.energy=2.72;light.data.color=(1,.88,.71);light.data.angle=.14
s.world=bpy.data.worlds.new('Warm review daylight');s.world.use_nodes=True
bg=s.world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.53,.64,.83,1);bg.inputs[1].default_value=.54
s.render.engine='CYCLES';s.cycles.samples=20;s.cycles.use_denoising=False
s.render.resolution_x=1260;s.render.resolution_y=790;s.render.resolution_percentage=100
s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=90
for file,target,loc,lens in [('daereungwon-exterior',(90,650,90),(271,387,421),33),
    ('daereungwon-mounds',(70,765,95),(259,731,121),34)]:
 cam.location=loc;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=lens
 s.render.filepath=str((a.out/(file+'.jpg')).resolve());bpy.ops.render.render(write_still=True)
