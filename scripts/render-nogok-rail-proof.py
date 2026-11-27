"""QA cameras over actual regional terrain, southwest pavement and exact legacy rail faces."""
import json,sys
from pathlib import Path
import bpy
from mathutils import Vector
mode,context,proof,output=sys.argv[sys.argv.index('--')+1:]; aft=mode=='after'
R=json.loads(Path(context).read_text());D=json.loads(Path(proof).read_text())
if not aft:bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
def material(n,c):
 m=bpy.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes.get('Principled BSDF')
 b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=.91;return m
def context_mesh(name,tri,mat):
 f=[];v=[]
 for t in tri:
  f.append(tuple(range(len(v),len(v)+3)));v.extend([tuple(x/1000 for x in p) for p in t])
 m=bpy.data.meshes.new(name);m.from_pydata(v,[],f);m.materials.append(mat);o=bpy.data.objects.new(name,m);scene.collection.objects.link(o)
region=R['regional']['objects']
context_mesh('Published region witness',region['경주시_전역_·_Copernicus_DSM']['triangles'],material('regional green',(.155,.208,.109)))
proof_ids=set(D['replacedFaceIds']) if aft else set()
context_mesh('Published rail witness',[t for i,t in zip(region['rail']['faceIds'],region['rail']['triangles']) if i not in proof_ids],material('legacy dark rail ribbon',(.095,.075,.068)))
for n,v in R['roadPath']['objects'].items():
 context_mesh(n,v['triangles'],material(n,(.050,.053,.052) if 'Asphalt' in n else (.17,.17,.15)))
bpy.ops.object.camera_add(location=(-.638,-10.176,.188));cam=bpy.context.object
cam.rotation_euler=(Vector((-.651,-10.070,.135))-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.type='ORTHO';cam.data.ortho_scale=.101*980/660;cam.data.clip_start=.001;scene.camera=cam
bpy.ops.object.light_add(type='SUN',location=(-1.1,-10.26,1));sun=bpy.context.object
sun.rotation_euler=(Vector((-.651,-10.07,.135))-sun.location).to_track_quat('-Z','Y').to_euler()
sun.data.energy=2.1;sun.data.angle=.13
scene.world=bpy.data.worlds.new('Light');scene.world.color=(.50,.53,.56)
scene.render.engine='CYCLES';scene.cycles.samples=18;scene.cycles.use_denoising=False
scene.render.resolution_x=980;scene.render.resolution_y=660;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=88;scene.render.filepath=str(Path(output).resolve())
bpy.ops.render.render(write_still=True)
