"""Build a metre-world editable scene holding only the one corroborated facade member."""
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
if len(meshes)!=1 or 'EastRibbonPublicChevron' not in meshes[0].name:
    raise ValueError('Expected only the verified public facade member')
m=meshes[0]
if len(m.data.polygons)!=24:
    raise ValueError('Unexpected geometry in standalone delta')
for o in scene.objects:
    if o.parent is None:o.matrix_world=Matrix.Scale(1000,4)@o.matrix_world
scene.name='근화여중 공개 외피에서 확인한 흰 V자 메시'
scene['Scope']='One published exterior detail only; append without duplicating the existing school.'
output.parent.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=str(output.resolve()),compress=True)
