"""Build a metre-world editable scene holding only only the corroborated southwest window."""
import sys
from pathlib import Path
from mathutils import Matrix
import bpy
source,output=map(Path,sys.argv[sys.argv.index('--')+1:])
if output.exists():raise FileExistsError(output)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.unit_settings.system='METRIC'
bpy.ops.import_scene.gltf(filepath=str(source.resolve()))
meshes=[o for o in scene.objects if o.type=='MESH']
if len(meshes)!=5 or sum(len(m.data.polygons) for m in meshes)!=76:
    raise ValueError('Expected only the verified public facade member')
for o in scene.objects:
    if o.parent is None:o.matrix_world=Matrix.Scale(1000,4)@o.matrix_world
scene.name='불국유치원 공식 대표 사진의 서남쪽 창'
scene['Scope']='Southwest public window detail only; append without duplicating the existing school.'
output.parent.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=str(output.resolve()),compress=True)
