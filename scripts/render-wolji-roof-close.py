"""Match-camera close proof for the actual Blender pavilion roof."""
import bpy,sys,json
from mathutils import Vector
from math import sin,cos
from pathlib import Path
layout,out=map(Path,sys.argv[sys.argv.index('--')+1:])
p=next(p for p in json.loads(layout.read_text())['pavilions'] if p['key']=='Middle')
scene=bpy.context.scene
target=bpy.data.objects['Wolji_Middle_HippedRoof']
top=max((target.matrix_world @ v.co).z for v in target.data.vertices)*1000
a=p['angle'];x,y=p['center'];ca,sa=cos(a),sin(a)
def local(u,v,w):return Vector((x+u*ca-v*sa,y+u*sa+v*ca,top+w))*.001
cam=bpy.data.objects['overview'];cam.location=local(-p['long']*.78,p['wide']*.26,5.2)
cam.rotation_euler=(local(-p['long']*.21,0,-.58)-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.lens=43;scene.camera=cam
scene.render.resolution_x=1062;scene.render.resolution_y=452
scene.render.engine='CYCLES';scene.cycles.samples=32;scene.cycles.use_denoising=False
scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=93
scene.render.filepath=str(out.resolve());bpy.ops.render.render(write_still=True)
