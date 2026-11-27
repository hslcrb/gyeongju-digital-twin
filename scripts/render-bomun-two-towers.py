"""Editorial two-tower Blender proof. Cameras/lighting are synthetic; no terrain model."""
import sys
from pathlib import Path
import bpy
from mathutils import Vector
g,j,out=map(lambda x:Path(x).resolve(),sys.argv[sys.argv.index('--')+1:])
bpy.ops.wm.open_mainfile(filepath=str(g))
s=bpy.context.scene
with bpy.data.libraries.load(str(j),link=False) as (source,target): target.scenes=source.scenes[:1]
jungdo=target.scenes[0]
anchor=jungdo['coordinate_origin_world_metres']
yaw=jungdo['world_rotation_degrees']
# This append does not insert preview camera, lamps or its stand-in landscape.
for o in jungdo.objects:
    if o.type!='MESH' or o.name.startswith('Preview'):continue
    s.collection.objects.link(o)
    o.location=tuple(v*.001 for v in anchor)
    o.scale=(.001,)*3
    from math import radians
    o.rotation_euler.z=radians(yaw)
# Normalize for dependable shadow/camera math, preserving inter-tower coordinates.
for o in s.objects:
    o.location=(o.location.x*1000-7066.130724219952,o.location.y*1000+64.06759800012114,o.location.z*1000-238.3155212402344)
    o.scale*=1000
bpy.context.view_layer.update()
assert sum(o.type=='MESH' for o in s.objects)>80
world=bpy.data.worlds.new('보문 두 탑 비교용 배경');world.use_nodes=True;s.world=world
ns=world.node_tree.nodes;bg=ns.get('Background');sky=ns.new('ShaderNodeTexSky');sky.sky_type='NISHITA'
from math import radians
sky.sun_elevation=radians(24);sky.sun_rotation=radians(135);sky.sun_disc=False
bg.inputs[1].default_value=.34;world.node_tree.links.new(sky.outputs['Color'],bg.inputs[0])
# Position coordinates relative to the Expo tower, in real project metres.
cam=bpy.data.objects.new('Synthetic geographic comparison',bpy.data.cameras.new('Comparison Lens'))
s.collection.objects.link(cam);s.camera=cam
cam.location=(53,-325,25);target=Vector((34,-25,41))
cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=67;cam.data.clip_end=1300
lamp=bpy.data.objects.new('Editorial Sun',bpy.data.lights.new('Editorial Sun','SUN'));s.collection.objects.link(lamp)
lamp.rotation_euler=Vector((.31,.69,-.65)).to_track_quat('-Z','Y').to_euler()
lamp.data.energy=2.8;lamp.data.angle=.09;lamp.data.color=(1.,.90,.80)
s.render.engine='CYCLES';s.cycles.samples=19;s.cycles.use_denoising=False
s.render.resolution_x=1500;s.render.resolution_y=850;s.render.resolution_percentage=100
s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=92
s.view_settings.view_transform='AgX';s.render.filepath=str(out)
bpy.ops.render.render(write_still=True)
