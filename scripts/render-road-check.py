"""Render one road/lighting check in the existing downtown context."""
import argparse
import sys
from pathlib import Path
import bpy
from mathutils import Vector
root=Path(__file__).resolve().parent.parent
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('output',type=Path)
args=parser.parse_args(sys.argv[sys.argv.index('--')+1:])
args.output.parent.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str(root/'models/road-detail.blend'))
s=bpy.context.scene
with bpy.data.libraries.load(str(root/'models/city-detail.blend')) as (old,new):
    new.objects=[n for n in old.objects if n.startswith(('building-facades','flat-roof','mapped-or-inferred','mapped-wall','mapped-green','terrain','mapped-trees'))]
for o in new.objects:
    if o is not None:s.collection.objects.link(o)
world=bpy.data.worlds.new('Afternoon pale sky')
s.world=world; world.use_nodes=True
bg=world.node_tree.nodes.get('Background'); bg.inputs['Color'].default_value=(.29,.43,.63,1); bg.inputs['Strength'].default_value=.50
sun=bpy.data.lights.new('Late afternoon','SUN'); sun.energy=2.6;sun.angle=.12
sun_obj=bpy.data.objects.new('Late afternoon',sun);s.collection.objects.link(sun_obj);sun_obj.rotation_euler=(.47,-.24,-.57)
s.render.engine='CYCLES';s.cycles.samples=18; s.cycles.use_denoising=False
s.render.resolution_x=1360;s.render.resolution_y=760;s.render.resolution_percentage=100;s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=90
cam=bpy.data.cameras.new('Street geometry review'); obj=bpy.data.objects.new('Street geometry review',cam);s.collection.objects.link(obj);s.camera=obj
obj.location=(.667,.391,.185)
obj.rotation_euler=(Vector((.738,.573,.093))-obj.location).to_track_quat('-Z','Y').to_euler()
cam.lens=43;cam.clip_start=.00001;cam.clip_end=2
s.render.filepath=str(args.output.resolve())
bpy.ops.render.render(write_still=True)
