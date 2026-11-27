"""Same-road, same-camera comparison; material context only for released host road surfaces."""
from argparse import ArgumentParser
import json,math,sys
from pathlib import Path
from mathutils import Matrix,Vector
import bpy
p=ArgumentParser(description=__doc__)
p.add_argument('model',type=Path)
p.add_argument('context',type=Path)
p.add_argument('out',type=Path)
a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
a.out.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str(a.model.resolve()))
sample=json.loads(a.context.read_text())
x,y,z=sample['center'];data=bpy.context.scene
asset=bpy.data.objects['TaggedRoadFeatures_RoadAnchor']
asset.matrix_world=Matrix.Translation(Vector((-x,-y,-z)))@Matrix.Scale(1000,4)
def get(name,col,rough):
 m=bpy.data.materials.new(name);m.diffuse_color=(*col,1);m.use_nodes=True
 bs=m.node_tree.nodes['Principled BSDF'];bs.inputs['Base Color'].default_value=m.diffuse_color;bs.inputs['Roughness'].default_value=rough
 return m
def mesh(n,V,F,mat):
 m=bpy.data.meshes.new(n);m.from_pydata(V,[],F);m.update()
 o=bpy.data.objects.new(n,m);bpy.context.scene.collection.objects.link(o);m.materials.append(mat);return o
colors={k:get(k,r,.88) for k,r in {'Asphalt':(.082,.083,.085),'Pavers':(.275,.231,.184),'Gravel':(.234,.203,.157),'Concrete':(.232,.239,.227)}.items()}
for f in sample['data']:
 kind=next((k for k in colors if k in f['name']),'Asphalt')
 mesh(f['name'],f['v'],f['f'],colors[kind])
mesh('Neutral context under projected highway surfaces',[(-120,-120,-1.95),(120,-120,-1.95),(120,120,-1.95),(-120,120,-1.95)],[(0,1,2,3)],get('Neutral context only',(.228,.258,.168),.99))
w=bpy.data.worlds.new('Render stage daylight');data.world=w;w.use_nodes=True
bg=w.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.62,.752,.97,1);bg.inputs[1].default_value=.77
sun=bpy.data.lights.new('Street shade','SUN');sun.energy=2.7;sun.color=(1,.918,.801);sun.angle=.14
so=bpy.data.objects.new(sun.name,sun);data.collection.objects.link(so);so.rotation_euler=(.50,-.46,-.32)
cam=bpy.data.cameras.new('Matched road documentary');co=bpy.data.objects.new(cam.name,cam);data.collection.objects.link(co);data.camera=co
u,v=sample['axis']
co.location=(9*u+4*v,9*v-4*u,11.4)
co.rotation_euler=(Vector((0,0,0.0))-co.location).to_track_quat('-Z','Y').to_euler();cam.lens=44;cam.clip_end=200
data.unit_settings.scale_length=1;data.render.engine='CYCLES';data.cycles.samples=32;data.cycles.use_denoising=False
data.render.image_settings.file_format='JPEG';data.render.image_settings.quality=93
data.render.resolution_x=1200;data.render.resolution_y=800;data.render.resolution_percentage=100
for label,shown in [('before',False),('after',True)]:
 for o in asset.children:o.hide_render=not shown
 data.render.filepath=str((a.out/f'wonhwa-tagged-road-{label}.jpg').resolve())
 bpy.ops.render.render(write_still=True)
