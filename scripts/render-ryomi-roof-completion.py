import bpy,sys,json
from pathlib import Path
from mathutils import Vector
sc=bpy.context.scene
root=bpy.data.objects['ryomi-hanok-front-focus']
m=root.location
def norm(p):
 return (m.x+p[0]/1000,m.y+p[1]/1000,m.z+p[2]/1000)
if '--' in sys.argv:
 context=Path(sys.argv[sys.argv.index('--')+1])
 for cat,label in [('building-facades','Walls'),('mapped-or-inferred-pitch','Proxy roof'),('terrain','Terrain')]:
  faces=[a for a in json.loads(context.read_text()) if a['id'].startswith(cat)]
  if not faces:continue
  mesh=bpy.data.meshes.new('Host '+label)
  mesh.from_pydata([p for a in faces for p in a['t']],[],[(i,i+1,i+2) for i in range(0,len(faces)*3,3)])
  obj=bpy.data.objects.new(mesh.name,mesh);sc.collection.objects.link(obj)
  mat=bpy.data.materials.new(mesh.name);mat.use_nodes=True
  mat.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(*(faces[0]['rgb'] or [.19,.2,.19]),1)
  mesh.materials.append(mat)
cam=bpy.data.objects.new('roof verification',bpy.data.cameras.new('roof verification'))
sc.collection.objects.link(cam); sc.camera=cam
cam.location=norm((16,27,18)); cam.rotation_euler=(Vector(norm((0,2.9,2.6)))-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.lens=52; cam.data.clip_start=.0001;cam.data.clip_end=10
sc.world=bpy.data.worlds.new('verification sky');sc.world.use_nodes=True
bg=sc.world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.55,.60,.72,1);bg.inputs[1].default_value=.7
sun=bpy.data.objects.new('review light',bpy.data.lights.new('review light','SUN'))
sc.collection.objects.link(sun);sun.data.energy=2.1;sun.rotation_euler=(.37,-.39,-.7)
sc.render.engine='CYCLES';sc.cycles.samples=12;sc.cycles.use_denoising=False
sc.render.resolution_x=760;sc.render.resolution_y=480;sc.render.resolution_percentage=100
sc.render.image_settings.file_format='JPEG';sc.render.image_settings.quality=86
add=[o for o in root.children if o.name.startswith('Ryomi_Inferred_')]
assert len(add)==3
for label in ('before','after'):
 for o in add: o.hide_render=label=='before'
 sc.render.filepath=str(Path(f'ryomi-roof-{label}.jpg').resolve());bpy.ops.render.render(write_still=True)
