"""Build the editable city in Blender metres, with all sources as named collections."""
import json
import re
import runpy
import sys
from pathlib import Path
from mathutils import Matrix
import bpy

source_dir,destination=map(Path,sys.argv[sys.argv.index('--')+1:])
root=Path(__file__).resolve().parent.parent
paths=sorted(source_dir.glob('*.glb'))
assert any(p.stem=='gyeongju' for p in paths),'regional GLB missing'
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.unit_settings.system='METRIC'
scene['source']='Existing Blender-derived GLBs georeferenced in km. Editable assembly scales them to metres.'
scene['limits']='Web compositing uses local surface substitution. Coarse terrain is retained here for editing.'
names={p.stem for p in paths}
road_tiles={f'road-network-{name}' for name in ('central','northwest','northeast','southwest','southeast')}
have_roads=road_tiles <= names
fallback_roads={
    'gyeongju':r'^(motorway|trunk|primary|secondary|tertiary|residential|unclassified|footway|service|pedestrian|living_street)',
    'city-detail':r'^(streets|street-joints)',
    'gampo':r'^(감포_도로|간선_중심선)',
}
for path in paths:
    if path.stem=='draken-mugunghwaho':
        helper=runpy.run_path(str(root/'scripts/assemble-draken-train.py'))
        helper['add_draken_train'](path,root)
        continue
    before=set(bpy.data.objects)
    authored=root/'models/gyeongju-world-park.blend'
    if path.stem=='gyeongju-world-park' and authored.is_file():
        with bpy.data.libraries.load(str(authored.resolve())) as (lib,loaded):
            loaded.objects=lib.objects
        added={obj for obj in loaded.objects if obj is not None}
    else:
        bpy.ops.import_scene.gltf(filepath=str(path.resolve()))
        added=set(bpy.data.objects)-before
    collection=bpy.data.collections.new('City · '+path.stem)
    scene.collection.children.link(collection)
    if path.stem=='road-below-grade':
        # Preserve the ground and underground separately; artists may enable this
        # collection and isolate it for a sectional view.
        collection.hide_viewport=True
        collection.hide_render=True
        collection['note']='Approximate roadbed depths; no survey or tunnel interiors'
    for obj in added:
        for old in tuple(obj.users_collection):old.objects.unlink(obj)
        collection.objects.link(obj)
        if obj.parent not in added:
            obj.matrix_world=Matrix.Scale(1000,4) @ obj.matrix_world
        pattern=fallback_roads.get(path.stem)
        if have_roads and pattern and re.match(pattern,obj.name):
            obj.hide_set(True)
            obj.hide_render=True
        if path.stem=='gyeongju'  and ((obj.name.startswith('첨성대_') and 'cheomseongdae' in names) or (obj.name.startswith('월정교_') and 'woljeonggyo' in names)):
            obj.hide_set(True)
            obj.hide_render=True
        if path.stem=='education-exteriors' and obj.name=='Education_geunhwa-girls-middle' and 'geunhwa-middle-exterior' in names:
            obj.hide_set(True)
            obj.hide_render=True
collection=bpy.data.collections.new('City · local terrain joins')
scene.collection.children.link(collection)
for p in json.loads((root/'src/world-ground.json').read_text()):
    if p['asset'][:-4] not in names:continue
    x0,z0,x1,z1=p['rect']; nx,nz=p['nx'],p['nz']; hs=p['heights']
    verts=[(1000*(x0+(x1-x0)*i/nx),-1000*(z0+(z1-z0)*j/nz),1000*hs[j*(nx+1)+i])
           for j in range(nz+1) for i in range(nx+1)]
    faces=[]
    for j in range(nz):
        for i in range(nx):
            a=j*(nx+1)+i; b=a+nx+1
            faces.extend(((a,b,b+1),(a,b+1,a+1)))
    mesh=bpy.data.meshes.new(p['asset']+' join')
    mesh.from_pydata(verts,[],faces)
    obj=bpy.data.objects.new(p['asset']+' join',mesh); collection.objects.link(obj)

for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':
            for space in area.spaces:
                if space.type=='VIEW_3D':
                    space.clip_end=450000
                    space.region_3d.view_distance=80000
bpy.context.view_layer.update()
destination=destination.resolve()
destination.parent.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=str(destination),compress=True)
print('Editable world:',len(paths),'source layers,',len(bpy.data.objects),'objects')
