"""Render a close mesh QA frame with the base city and road assets, in metres."""
import argparse, json, math, sys
from pathlib import Path
import bpy
from mathutils import Matrix, Vector

p=argparse.ArgumentParser(description=__doc__)
p.add_argument('--terrain',type=Path,required=True)
p.add_argument('--output',type=Path,required=True)
p.add_argument('--detail',choices=('junction','plaque'),default='junction')
a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
scene=bpy.context.scene
for filename in ('city-detail.glb','road-network-central.glb'):
    fp=a.terrain/filename
    if not fp.exists():continue
    old=set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(fp.resolve()))
    fresh=set(bpy.data.objects)-old
    for ob in fresh:
        if not ob.parent or ob.parent not in fresh:ob.matrix_world=Matrix.Scale(1000,4)@ob.matrix_world
        if 'road-network-central' in filename: continue
        if ob.name.startswith(('streets','street-joints')) and (a.terrain/'road-network-central.glb').exists():
            ob.hide_render=True
asset=next(o for o in scene.objects if o.get('osm_way')==202234976)
base=Vector(asset.location)
side=Vector((0,-1,.0))
side.rotate(asset.rotation_euler)
camera_data=bpy.data.cameras.new("Curated streetscape mesh QA")
cam=bpy.data.objects.new("Curated streetscape mesh QA",camera_data)
scene.collection.objects.link(cam)
if a.detail=='plaque':
    cam.location=base+side*1.44+Vector((0,0,.11))
    target=base
    cam.data.lens=54
else:
    head=min((obj for obj in scene.objects if obj.name.startswith('Kit · Korean 1.065')),
             key=lambda obj: (obj.location-base).length)
    target=(head.location+base)*.5+Vector((0,0,-1.25))
    cam.location=target+side*10.4+Vector((4.2,1.3,1.85))
    cam.data.lens=33
cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.clip_end=750
scene.camera=cam
sun_data=bpy.data.lights.new("Sun for geometry review","SUN")
sun_data.energy=2.3
sun_data.angle=.20
sun=bpy.data.objects.new("Sun for geometry review",sun_data)
scene.collection.objects.link(sun)
sun.rotation_euler=(.65,-.44,-.35)
scene.world=bpy.data.worlds.new('Neutral daylight')
scene.world.use_nodes=True
scene.world.node_tree.nodes.get('Background').inputs[0].default_value=(.47,.58,.73,1)
scene.world.node_tree.nodes.get('Background').inputs[1].default_value=.42
scene.render.engine='CYCLES'
scene.cycles.samples=24
scene.cycles.use_denoising=False
scene.render.resolution_x=1280
scene.render.resolution_y=800
scene.render.resolution_percentage=100
scene.render.image_settings.file_format='JPEG'
scene.render.image_settings.quality=91
scene.render.filepath=str(a.output.resolve())
bpy.ops.render.render(write_still=True)
