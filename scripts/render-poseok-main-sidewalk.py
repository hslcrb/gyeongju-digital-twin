"""Matched original Cycles images with exact decoded city context, not photo overlays."""
import bpy,sys,json
from pathlib import Path
from mathutils import Vector,Matrix
host,out=map(Path,sys.argv[sys.argv.index('--')+1:])
s=bpy.context.scene;active=list(s.objects)
for ob in active:ob.matrix_world=Matrix.Scale(1000,4)@ob.matrix_world
for asset,data in json.loads(host.read_text()).items():
    if asset not in ('city-detail.glb','road-network-central.glb'):continue
    for m in data['meshes']:
        name=m['o']
        if name.startswith(('streets','street-joints')):continue
        ma=bpy.data.materials.new(name);ma.use_nodes=True
        node=ma.node_tree.nodes.get('Principled BSDF')
        node.inputs['Base Color'].default_value=(*m['c'],1);node.inputs['Roughness'].default_value=.95
        facets=m['t']
        mesh=bpy.data.meshes.new(name)
        mesh.from_pydata([p for q in facets for p in q],[],[(3*i,3*i+1,3*i+2) for i in range(len(facets))])
        mesh.materials.append(ma);mesh.update()
        ob=bpy.data.objects.new(name,mesh);s.collection.objects.link(ob)
bpy.ops.object.camera_add(location=(-110.5,708.0,80.84));cam=bpy.context.object;s.camera=cam
def look(point):cam.rotation_euler=(Vector(point)-cam.location).to_track_quat('-Z','Y').to_euler()
look((-112.1,699.4,79.22))
cam.data.lens=22;cam.data.clip_start=.09;cam.data.clip_end=750
bpy.ops.object.light_add(type='SUN',rotation=(.61,-.44,.65));ob=bpy.context.object;ob.data.angle=.10;ob.data.energy=2.4;ob.data.color=(1,.95,.88)
w=bpy.data.worlds.new('Identical neutral sky');s.world=w;w.use_nodes=True
bg=w.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.52,.62,.79,1);bg.inputs[1].default_value=.73
s.render.engine='CYCLES';s.cycles.samples=18;s.cycles.use_denoising=False
s.render.resolution_x=1060;s.render.resolution_y=710;s.render.resolution_percentage=100
s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=90
out.mkdir(exist_ok=True,parents=True)
def shot(slug):
    s.render.filepath=str((out/f'poseok-main-sidewalk-{slug}.jpg').resolve());bpy.ops.render.render(write_still=True)
for mode in ('before','after'):
    for ob in active:ob.hide_render=mode=='before'
    shot(mode)
cam.location=(-111.1,703.72,79.67);look((-112.7,702.10,79.24));cam.data.lens=29;shot('close')
