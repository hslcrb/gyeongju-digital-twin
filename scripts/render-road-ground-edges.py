"""Matched Cycles silhouettes with exact host pavement and local terrain sampling."""
import argparse,json,math,runpy,sys
from pathlib import Path
import bpy
from mathutils import Vector
p=argparse.ArgumentParser(description=__doc__)
for name in ('repo','source','decoded','out'):p.add_argument(name,type=Path)
a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
def local(v):return tuple(v[i]-origin[i] for i in range(3))
def assemble(name,verts,faces,color):
    m=bpy.data.meshes.new(name);m.from_pydata(verts,[],faces);m.update()
    o=bpy.data.objects.new(name,m);bpy.context.collection.objects.link(o)
    mat=bpy.data.materials.new(name);mat.diffuse_color=(*color,1);m.materials.append(mat)
    return o
data=json.loads((a.source/'data/road-ground-edges.fit.json').read_text())
api=runpy.run_path(str(a.repo/'scripts/road-ground.py'))
for route in ('945','14','904'):
    runs=[r for r in data['edges'] if r['route']==route]
    if not runs: continue
    def amplitude(r):
        row=r['rows'];return sum(p[0][2]-p[-1][2] for p in row)/len(row)
    run=max(runs,key=lambda r:r['metres']*amplitude(r))
    m=run['rows'][len(run['rows'])//2]
    origin=Vector(m[0])
    outward=(Vector(m[-1])-origin);outward.z=0;outward.normalize()
    axis=outward.cross(Vector((0,0,1)))
    bpy.ops.wm.open_mainfile(filepath=str(a.source/'models/road-ground-edges.blend'))
    layer=bpy.data.objects['Southeast_Road_Grounded_Edges']
    layer.scale=(1000,1000,1000);layer.location=-origin
    g=api['make_level'](a.decoded,a.repo/'src/world-ground.json',lambda *_:float('nan'))
    def height(x,y):return g(x,y)
    verts=[]
    for y in range(-45,46):
        for x in range(-45,46):verts.append((x,y,height(origin.x+x,origin.y+y)-origin.z))
    fs=[]
    for y in range(90):
        for x in range(90):
            i=y*91+x;fs.extend(((i,i+1,i+92),(i,i+92,i+91)))
    terrain=assemble('Local ground from rendered DSM',verts,fs,(.155,.203,.095))
    before=set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(a.decoded/'road-network-southeast.glb'))
    for ob in set(bpy.data.objects)-before:
        if ob.type=='MESH' and ob.name.startswith('Surface_Public_Asphalt'):
            ob.data.calc_loop_triangles()
            v=[Vector(local((ob.matrix_world@p.co)*1000)) for p in ob.data.vertices]
            faces=[]
            for tri in ob.data.loop_triangles:
                x,y,z=(v[i] for i in tri.vertices)
                c=(x+y+z)/3
                if abs(c.x)<55 and abs(c.y)<55:faces.append(tuple(tri.vertices))
            used=sorted({i for f in faces for i in f}); index={n:i for i,n in enumerate(used)}
            if faces:assemble("Exact southeast asphalt", [v[i] for i in used],[tuple(index[i] for i in f) for f in faces],(.095,.105,.103))
        bpy.data.objects.remove(ob,do_unlink=True)
    sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.samples=22;sc.cycles.use_denoising=False
    sc.render.resolution_x=1120;sc.render.resolution_y=620;sc.render.resolution_percentage=100
    sc.world=bpy.data.worlds.new('Review sky');sc.world.use_nodes=True
    sc.world.node_tree.nodes.get('Background').inputs[0].default_value=(.58,.71,.84,1)
    sc.world.node_tree.nodes.get('Background').inputs[1].default_value=.46
    bpy.ops.object.light_add(type='SUN',rotation=(.76,-.55,.35));bpy.context.object.data.energy=2.5
    bpy.ops.object.camera_add(location=outward*13+axis*7+Vector((0,0,6)))
    cam=bpy.context.object;cam.rotation_euler=(-cam.location+Vector((0,0,-.25))).to_track_quat('-Z','Y').to_euler()
    cam.data.type='ORTHO';cam.data.ortho_scale=23;sc.camera=cam
    sc.render.image_settings.file_format='JPEG';sc.render.image_settings.quality=89
    print(f'render route {route} way {run["way"]} anchor {tuple(origin)}')
    for state in ('before','after'):
        layer.hide_render=(state=='before')
        sc.render.filepath=str(a.out/f'road-ground-edges-{route}-{state}.jpg')
        bpy.ops.render.render(write_still=True)
