"""Render exact local Gampo owner with/without the 12 orphan regional bridge faces."""
import json,sys
from pathlib import Path
import bpy
from mathutils import Vector
source,proof,out=map(Path,sys.argv[sys.argv.index('--')+1:])
d=json.loads(proof.read_text())
out.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
origin=Vector((*d['centre'],9))
def mesh(name,vs,fs,color,collection=None):
    mat=bpy.data.materials.new(name);mat.diffuse_color=(*color,1)
    mat.use_nodes=True
    shader=mat.node_tree.nodes.get('Principled BSDF')
    shader.inputs['Base Color'].default_value=(*color,1);shader.inputs['Roughness'].default_value=.87
    data=bpy.data.meshes.new(name);data.from_pydata(vs,[],fs);data.update()
    ob=bpy.data.objects.new(name,data);(collection or bpy.context.collection).objects.link(ob)
    ob.data.materials.append(mat)
    return ob
prior=set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath=str(source.resolve()))
created=set(bpy.data.objects)-prior
for o in sorted(created,key=lambda o:o.name):
    if o.type!='MESH':continue
    colors={
        'DSM':(.22,.30,.14),
        '도로_아스팔트':(.115,.127,.128),
        '근사 벽체':(.39,.35,.27),
        '근사 지붕':(.175,.175,.15)
    }
    accepted=[(s,col) for s,col in colors.items() if s in o.name]
    if not accepted:continue
    o.data.calc_loop_triangles()
    vs=[1000*(o.matrix_world@v.co)-origin for v in o.data.vertices]
    fs=[]
    for tri in o.data.loop_triangles:
        verts=[vs[k] for k in tri.vertices]
        if min(v.x for v in verts)<=58 and max(v.x for v in verts)>=-58 and min(v.y for v in verts)<=58 and max(v.y for v in verts)>=-58:
            fs.append(tuple(tri.vertices))
    if not fs:continue
    ids=sorted({i for f in fs for i in f});index={k:j for j,k in enumerate(ids)}
    mesh('Source: '+o.name,[vs[k] for k in ids],[tuple(index[i] for i in f) for f in fs],accepted[0][1])
for o in created:bpy.data.objects.remove(o,do_unlink=True)
bpy.ops.outliner.orphans_purge(do_recursive=True)
legacy=bpy.data.collections.new('Before only · exact 12 regional triangles')
bpy.context.scene.collection.children.link(legacy)
pts=[Vector(p)-origin for tri in d['faces'] for p in tri]
side=mesh('Orphaned regional bridge deck edges',pts,[tuple(range(k,k+3)) for k in range(0,36,3)],(.115,.127,.128),legacy)
side['source_ids']=d['remove']
scene=bpy.context.scene
world=bpy.data.worlds.new('Neutral comparison sky');scene.world=world;world.use_nodes=True
world.node_tree.nodes.get('Background').inputs[0].default_value=(.52,.64,.77,1)
world.node_tree.nodes.get('Background').inputs[1].default_value=.45
bpy.ops.object.light_add(type='SUN',rotation=(.48,-.49,.35));bpy.context.object.data.energy=2.3
bpy.ops.object.camera_add(location=(15,-23,14))
camera=bpy.context.object
camera.rotation_euler=(-camera.location).to_track_quat('-Z','Y').to_euler()
camera.data.type='ORTHO';camera.data.ortho_scale=38;scene.camera=camera
scene.render.engine='CYCLES';scene.cycles.samples=24;scene.cycles.use_denoising=False
scene.render.resolution_x=1120;scene.render.resolution_y=680;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=91
for state in ('before','after'):
    legacy.hide_render=state=='after'
    scene.render.filepath=str(out/f'gampo-central-edge-{state}.jpg')
    bpy.ops.render.render(write_still=True)
legacy.hide_viewport=True
scene['coordinate_contract']='Local metres around exact recorded city GLB anchor'
scene['purpose']='Matched render of exact model ownership correction, not as-built reconstruction'
bpy.ops.wm.save_as_mainfile(filepath=str(out/'gampo-central-edge-review.blend'))
