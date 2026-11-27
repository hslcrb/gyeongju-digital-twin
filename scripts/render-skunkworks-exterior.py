"""World-hosted before/after with the exact owned Blender triangles swapped."""
import bpy,sys,json
from pathlib import Path
from mathutils import Vector,Matrix
host,mask,out=map(Path,sys.argv[sys.argv.index('--')+1:]);out.mkdir(exist_ok=True,parents=True)
selected=json.loads(mask.read_text())['trianglesByMesh']; s=bpy.context.scene
authored=[x for x in s.objects if x.type=='MESH']; baseline=[]
assert len(authored)>=22
for asset,data in json.loads(host.read_text()).items():
 for m in data['meshes']:
  n=m['o']
  if asset=='gyeongju.glb' or (asset=='city-detail.glb' and n.startswith(('streets','street-joints'))):continue
  mat=bpy.data.materials.new(asset+n);mat.use_nodes=True
  node=mat.node_tree.nodes.get('Principled BSDF')
  node.inputs['Base Color'].default_value=(*m['c'],1);node.inputs['Roughness'].default_value=.88
  cut=set(selected.get(n,[])) if asset=='city-detail.glb' else set()
  for resident in (True,False):
   tri=[t for t,j in zip(m['t'],m['ordinal']) if (j in cut)!=resident]
   if not tri:continue
   mesh=bpy.data.meshes.new(n);mesh.from_pydata([[v*.001 for v in q] for t in tri for q in t],[],[(3*i,3*i+1,3*i+2) for i in range(len(tri))]);mesh.update();mesh.materials.append(mat)
   ob=bpy.data.objects.new(n+(' retained' if resident else ' target proxy'),mesh);s.collection.objects.link(ob)
   if not resident:baseline.append(ob)
assert baseline
for x in s.objects:
 if not x.parent:x.matrix_world=Matrix.Scale(1000,4)@x.matrix_world
bpy.ops.object.camera_add(location=(-99.7,383.8,81.25));cam=bpy.context.object;s.camera=cam
cam.rotation_euler=(Vector((-95.25,401.9,80.64))-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.lens=27;cam.data.clip_start=.13;cam.data.clip_end=160
bpy.ops.object.light_add(type='SUN',rotation=(.78,-.52,-.27));sun=bpy.context.object;sun.data.angle=.085;sun.data.energy=3.35;sun.data.color=(1,.938,.821)
w=bpy.data.worlds.new('Identical spring light and sky');s.world=w;w.use_nodes=True
bg=w.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.52,.69,.91,1);bg.inputs[1].default_value=.76
s.render.engine='CYCLES';s.cycles.use_denoising=False;s.cycles.samples=23
s.render.resolution_x=1260;s.render.resolution_y=810;s.render.resolution_percentage=100
s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=93
def render(n):
 s.render.filepath=str((out/f'skunkworks-{n}.jpg').resolve());bpy.ops.render.render(write_still=True)
for mode in ('before','after'):
 for x in authored:x.hide_render=mode=='before'
 for x in baseline:x.hide_render=mode!='before'
 render(mode)
cam.location=(-93.0,394.2,81.38);cam.data.lens=27
cam.rotation_euler=(Vector((-94.2,405.7,81.1))-cam.location).to_track_quat('-Z','Y').to_euler();render('courtyard')
