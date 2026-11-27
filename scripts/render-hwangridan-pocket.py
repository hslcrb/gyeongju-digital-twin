"""Matched lens and surroundings render; no overlay textures from site/reference photos."""
import bpy,sys,json
from pathlib import Path
from mathutils import Vector,Matrix
d,o=map(Path,sys.argv[sys.argv.index('--')+1:]);o.mkdir(exist_ok=True,parents=True)
s=bpy.context.scene; active=[x for x in s.objects if x.type=='MESH']
assert 14<=len(active)<25
for asset,data in json.loads(d.read_text()).items():
 for m in data['meshes']:
  n=m['o']
  if asset=='gyeongju.glb' and ('DSM' in n or n.startswith(('residential','living_street','service','footway'))):continue
  if asset=='city-detail.glb' and n.startswith(('streets','street-joints')):continue
  mat=bpy.data.materials.new(n);mat.use_nodes=True
  node=mat.node_tree.nodes.get('Principled BSDF')
  node.inputs['Base Color'].default_value=(*m['c'],1)
  node.inputs['Roughness'].default_value=.9
  t=m['t']; mesh=bpy.data.meshes.new(n)
  mesh.from_pydata([[v*.001 for v in q] for tri in t for q in tri],[],[(3*i,3*i+1,3*i+2) for i in range(len(t))]);mesh.update();mesh.materials.append(mat)
  ob=bpy.data.objects.new(n,mesh);s.collection.objects.link(ob)
for x in s.objects:
 if not x.parent:x.matrix_world=Matrix.Scale(1000,4)@x.matrix_world
bpy.ops.object.camera_add(location=(153.9,265.4,87.45));cam=bpy.context.object;s.camera=cam
cam.rotation_euler=(Vector((167.1,275.3,85.0))-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.lens=32;cam.data.clip_start=.12;cam.data.clip_end=2400
bpy.ops.object.light_add(type='SUN',rotation=(.68,-.64,-.14));sun=bpy.context.object;sun.data.angle=.085;sun.data.energy=3.65;sun.data.color=(1,.947,.86)
w=bpy.data.worlds.new('Identical sky in both images');s.world=w;w.use_nodes=True
bg=w.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.55,.68,.86,1);bg.inputs[1].default_value=.70
s.render.engine='CYCLES';s.cycles.use_denoising=False;s.cycles.samples=26
s.render.resolution_x=1160;s.render.resolution_y=780;s.render.resolution_percentage=100
s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=93
def render(n):
 s.render.filepath=str((o/f'hwangridan-pocket-{n}.jpg').resolve());bpy.ops.render.render(write_still=True)
for mode in ('before','after'):
 for x in active:x.hide_render=mode=='before'
 render(mode)
cam.location=(165.10,271.70,85.48);cam.data.lens=29
cam.rotation_euler=(Vector((168.71,276.3,84.96))-cam.location).to_track_quat('-Z','Y').to_euler();render('material-detail')
