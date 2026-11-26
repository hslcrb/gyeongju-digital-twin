"""Apply four deterministic forecast samples to one locally editable Blender sky preset."""
import argparse
import json
import sys
from pathlib import Path
import bpy

p=argparse.ArgumentParser(description=__doc__)
p.add_argument('catalogue',type=Path)
p.add_argument('optics',type=Path)
p.add_argument('output',type=Path)
p.add_argument('--render',action='store_true')
a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
if a.output.exists() or a.output.suffix!='.blend':
    raise ValueError('Expected a new output .blend')
examples=json.loads(a.optics.read_text())
if set(examples)!={'clear','fog','rain','snow'}:
    raise ValueError('Expected the four documented optical fixtures')
bpy.ops.wm.read_factory_settings(use_empty=True)
empty=bpy.context.scene
with bpy.data.libraries.load(str(a.catalogue.resolve()),link=False) as (src,dst):
    if 'night-11' not in src.scenes:raise ValueError('Missing exact original night preset')
    dst.scenes=['night-11']
original=dst.scenes[0]
made={}
for label,values in examples.items():
    if set(values)!={'veil','depth','starTransmission','scatter'} or not all(0<=v<=1 for v in values.values()):
        raise ValueError('Invalid optical terms: '+label)
    scene=original.copy();scene.name='Night optical study · '+label;scene.use_fake_user=True
    world=original.world.copy();world.name='Forecast veil · '+label;scene.world=world
    for k,v in values.items():world[k]=v
    world['Scope']='Optical comparison only; not an observation, and the geographic stars and fog are applied on the web.'
    t=world.node_tree;n,l=t.nodes.new,t.links.new
    bg=next(x for x in t.nodes if x.type=='BACKGROUND')
    color=bg.inputs['Color'].links[0].from_socket
    coord=n('ShaderNodeTexCoord');coord.location=(-710,-420)
    split=n('ShaderNodeSeparateXYZ');split.location=(-515,-396);l(coord.outputs['Normal'],split.inputs[0])
    def math(op,x,y,pos):
        q=n('ShaderNodeMath');q.operation=op;q.location=pos
        for i,v in enumerate((x,y)):
            if isinstance(v,(float,int)):q.inputs[i].default_value=v
            else:l(v,q.inputs[i])
        return q.outputs[0]
    z=math('ABSOLUTE',split.outputs['Z'],0,(-330,-393))
    horizon=math('POWER',math('SUBTRACT',1,z,(-140,-394)),5,(50,-389))
    gradient=math('MULTIPLY_ADD',horizon,.36,(239,-375))
    gradient.node.inputs[2].default_value=.52
    factor=math('MULTIPLY',gradient,values['veil'],(425,-364))
    haze=n('ShaderNodeMixRGB');haze.label='Night sky veil';haze.location=(600,-170)
    l(factor,haze.inputs[0]);l(color,haze.inputs[1]);haze.inputs[2].default_value=(.108,.128,.165,1)
    halo=n('ShaderNodeMixRGB');halo.blend_type='ADD';halo.label='Horizon scattering';halo.location=(817,-157)
    l(math('MULTIPLY',horizon,values['scatter'],(607,-396)),halo.inputs[0]);l(haze.outputs[0],halo.inputs[1]);halo.inputs[2].default_value=(.047,.031,.022,1)
    l(halo.outputs[0],bg.inputs['Color']);bg.location=(1020,10)
    out=next(x for x in t.nodes if x.type=='OUTPUT_WORLD');out.location=(1240,10)
    scene.render.resolution_x=640;scene.render.resolution_y=364;scene.render.resolution_percentage=100
    scene.cycles.samples=16
    made[label]=scene
bpy.context.window.scene=made['clear']
bpy.data.scenes.remove(empty);bpy.data.scenes.remove(original)
bpy.context.window.scene=made['clear']
bpy.ops.file.pack_all()
assert not any(i.filepath and i.source=='FILE' and not i.packed_file for i in bpy.data.images)
a.output.parent.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=str(a.output.resolve()),compress=True)
if a.render:
    for label,scene in made.items():
        bpy.context.window.scene=scene
        scene.render.filepath=str(a.output.resolve().parent/('night-optical-'+label+'.jpg'))
        bpy.ops.render.render(write_still=True)
