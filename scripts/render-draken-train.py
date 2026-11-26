"""Render the exact adapted rolling stock and its round-trip SVG insignia."""
from argparse import ArgumentParser
from pathlib import Path
import sys
import bpy
from mathutils import Vector

p=ArgumentParser(description=__doc__)
p.add_argument('--stock',type=Path,required=True)
p.add_argument('--out',type=Path,required=True)
a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
bpy.ops.wm.open_mainfile(filepath=str(a.stock.resolve()))
scene=bpy.context.scene
# Stage is deliberately not saved or included in the georeferenced city.
bpy.data.objects['DrakenLocomotive'].location=(0,-7.0,0)
bpy.data.objects['DrakenCoach'].location=(0,15.0,0)
scene.world=bpy.data.worlds.new('Overcast blue')
scene.world.use_nodes=True
bg=scene.world.node_tree.nodes.get('Background')
bg.inputs['Color'].default_value=(.56,.67,.82,1)
bg.inputs['Strength'].default_value=.48

def area(name,point,target,power,size,color):
    d=bpy.data.lights.new(name,'AREA')
    d.energy=power
    d.shape='DISK'
    d.size=size
    d.color=color
    o=bpy.data.objects.new(name,d)
    scene.collection.objects.link(o)
    o.location=point
    o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
area('Key',(6,-11,17),(0,0,1),6000,13,(1,.89,.77))
area('Flank',(13,11,12),(0,4,2),4300,14,(.72,.85,1))
area('Rim',(-6,-3,10),(0,2,1),5200,13,(.66,.78,1))

def material(name,color,roughness,metal=0):
    m=bpy.data.materials.new(name)
    m.use_nodes=True
    bs=m.node_tree.nodes.get('Principled BSDF')
    bs.inputs['Base Color'].default_value=(*color,1)
    bs.inputs['Metallic'].default_value=metal
    bs.inputs['Roughness'].default_value=roughness
    return m
floor=material('Stage Floor / black slate',(.075,.087,.108),.76)
beam=material('Rail / worn steel',(.27,.30,.33),.39,.46)
timber=material('Sleepers / dark timber',(.071,.044,.024),.88)

def box(name,loc,size,mat):
    bpy.ops.mesh.primitive_cube_add(size=2,location=loc)
    o=bpy.context.object
    o.name=name
    o.scale=tuple(x*.5 for x in size)
    o.data.materials.append(mat)
box('Ground',(0,0,-.19),(1200,1200,.38),floor)
for side in (-1,1):
    box('Rail',(side*.718,2,.147),( .14,98,.10),beam)
for j in range(-56,57):
    box('Sleeper',(0,j*.67,.040),(2.90,.19,.080),timber)
d=bpy.data.cameras.new('Flank detail')
o=bpy.data.objects.new(d.name,d)
scene.collection.objects.link(o)
o.location=(25,-28,9)
o.rotation_euler=(Vector((0,-.7,2.08))-o.location).to_track_quat('-Z','Y').to_euler()
d.lens=34
scene.camera=o
scene.render.engine='CYCLES'
scene.cycles.samples=28
scene.cycles.use_denoising=False
scene.render.resolution_x=1520
scene.render.resolution_y=870
scene.render.resolution_percentage=100
scene.render.image_settings.file_format='JPEG'
scene.render.image_settings.quality=94
scene.view_settings.view_transform='AgX'
a.out.parent.mkdir(parents=True,exist_ok=True)
scene.render.filepath=str(a.out.resolve())
bpy.ops.render.render(write_still=True)
