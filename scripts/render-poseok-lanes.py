"""Aerial Blender review of attached road-marking meshes."""
import argparse,json,sys
from pathlib import Path
import bpy
from mathutils import Matrix,Vector
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('--editable',type=Path,required=True)
p.add_argument('--metrics',type=Path,required=True)
p.add_argument('--paint',type=Path,required=True)
p.add_argument('--output',type=Path,required=True)
a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
for file in [a.editable/'city-detail.glb',a.editable/'road-network-central.glb',a.editable/'road-streetscape.glb',a.paint]:
    old=set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(file.resolve()))
    fresh=set(bpy.data.objects)-old
    for ob in fresh:
        if not ob.parent or ob.parent not in fresh: ob.matrix_world=Matrix.Scale(1000,4)@ob.matrix_world
        if file.name=='city-detail.glb' and ob.name.startswith(('streets','street-joints')): ob.hide_render=True
target=Vector(json.loads(a.metrics.read_text())['asphaltCenterM'])
bpy.ops.object.camera_add(location=target+Vector((26,-28,59)))
cam=bpy.context.object
cam.data.type='ORTHO'; cam.data.ortho_scale=64; cam.data.clip_end=800
cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler(); scene.camera=cam
bpy.ops.object.light_add(type='SUN',rotation=(.52,-.4,-.3))
bpy.context.object.data.energy=2.3
scene.world=bpy.data.worlds.new('Neutral daylight')
scene.world.use_nodes=True
scene.world.node_tree.nodes.get('Background').inputs[0].default_value=(.51,.61,.74,1)
scene.world.node_tree.nodes.get('Background').inputs[1].default_value=.52
scene.render.engine='CYCLES'; scene.cycles.samples=16; scene.cycles.use_denoising=False
scene.render.resolution_x=1200; scene.render.resolution_y=800; scene.render.resolution_percentage=100
scene.render.image_settings.file_format='JPEG'; scene.render.image_settings.quality=89
scene.render.filepath=str(a.output.resolve())
bpy.ops.render.render(write_still=True)
