"""Render an orthographic review image from the Blender-baked city road meshes."""
from pathlib import Path
import sys
import bpy
from mathutils import Vector

source,output=map(Path,sys.argv[sys.argv.index('--')+1:])
bpy.ops.wm.open_mainfile(filepath=str(source.resolve()))
scene=bpy.context.scene
roads=[o for o in scene.objects if o.type=='MESH' and o.name.startswith(('Surface_', 'Underground_'))]
for o in scene.objects:
    o.hide_render=o not in roads
# Style only this review, not the deliverable. Ground and buried segments remain separate.
main=bpy.data.materials.new('Coverage review / surface')
main.diffuse_color=(.22,.60,.77,1)
covered=bpy.data.materials.new('Coverage review / below-grade')
covered.diffuse_color=(1,.56,.15,1)
for o in roads:
    o.data.materials.clear()
    underground=o.name.startswith('Underground_')
    o.data.materials.append(covered if underground else main)
    if underground:
        # Make the underlying road geometry legible in this analytical bird's-eye view.
        o.location.z=2.0
corners=[o.matrix_world @ Vector(v) for o in roads for v in o.bound_box]
x0,x1=min(v.x for v in corners),max(v.x for v in corners)
y0,y1=min(v.y for v in corners),max(v.y for v in corners)
cam=bpy.data.cameras.new('Gyeongju road completeness')
camera=bpy.data.objects.new(cam.name,cam)
scene.collection.objects.link(camera)
camera.location=((x0+x1)/2,(y0+y1)/2,80)
cam.type='ORTHO'
cam.ortho_scale=1.035*max(x1-x0,y1-y0)
cam.clip_end=200
scene.camera=camera
scene.render.engine='BLENDER_WORKBENCH'
shading=scene.display.shading
shading.light='FLAT'
shading.color_type='MATERIAL'
shading.show_shadows=False
shading.show_cavity=False
shading.show_specular_highlight=False
shading.background_type='WORLD'
world=bpy.data.worlds.new('Road map / night ink')
world.color=(.010,.017,.027)
scene.world=world
scene.render.resolution_x=1500
scene.render.resolution_y=1500
scene.render.resolution_percentage=100
scene.render.image_settings.file_format='JPEG'
scene.render.image_settings.quality=94
scene.render.filepath=str(output.resolve())
bpy.ops.render.render(write_still=True)
