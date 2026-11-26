"""Render only two exterior views of the school website's documented rounded bay."""
import argparse,json,sys
from pathlib import Path
import bpy
from mathutils import Matrix,Vector
p=argparse.ArgumentParser(description=__doc__)
for k in ('metrics','out'):p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
m=json.loads(a.metrics.read_text());a.out.mkdir(parents=True,exist_ok=True)
S=bpy.context.scene
old=(m['centerXYM'][0],m['centerXYM'][1],m['visualBaseM'])
X=Matrix.Translation(-Vector(old)) @ Matrix.Scale(1000,4)
for edit in S.objects:
 if edit.parent is None:edit.matrix_world=X@edit.matrix_world
bpy.ops.object.camera_add()
cam=bpy.context.object;S.camera=cam
cam.data.clip_end=90
bpy.ops.object.light_add(type='SUN')
sun=bpy.context.object
sun.rotation_euler=Vector((22,15,-26)).to_track_quat('-Z','Y').to_euler()
sun.data.energy=2.4;sun.data.angle=.10
bpy.ops.object.light_add(type='SUN')
fill=bpy.context.object
fill.rotation_euler=Vector((12,-16,-21)).to_track_quat('-Z','Y').to_euler()
fill.data.energy=.38;fill.data.color=(.73,.90,1.);fill.data.angle=.25
S.world=bpy.data.worlds.new('Exterior study light')
S.world.use_nodes=True
n=S.world.node_tree.nodes;nodes=S.world.node_tree
sky=n.new('ShaderNodeTexSky');sky.sky_type='HOSEK_WILKIE'
sky.sun_direction=Vector((-.54,-.38,.75));sky.turbidity=2.4
n['Background'].inputs['Strength'].default_value=.52
nodes.links.new(sky.outputs[0],n['Background'].inputs['Color'])
S.render.engine='CYCLES';S.cycles.samples=20
S.cycles.use_denoising=bool(getattr(bpy.app.build_options,'openimagedenoise',False))
S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast'
S.view_settings.exposure=.55
S.render.resolution_percentage=100
S.render.image_settings.file_format='JPEG';S.render.image_settings.quality=93
shots=[
 ('facade',(-40,-24,13.7),(-3.8,4.15,4.55),35,1460,960),
 ('detail',(-24,-17,7.65),(-8.7,-3.12,6.15),52,1310,980)]
for name,pos,target,lens,w,h in shots:
 cam.location=pos;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler()
 cam.data.lens=lens
 S.render.resolution_x=w;S.render.resolution_y=h
 S.render.filepath=str((a.out/('bulguk-kindergarten-southwest-'+name+'.jpg')).resolve())
 bpy.ops.render.render(write_still=True)
