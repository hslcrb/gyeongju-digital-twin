"""Pack the complete current scene-asset set into one self-contained '.blend'."""
import bpy
import sys
from pathlib import Path

root=Path(__file__).resolve().parents[1]
out=Path(sys.argv[sys.argv.index('--')+1]).resolve()
bpy.ops.wm.read_factory_settings(use_empty=True)
empty=bpy.context.scene
parts=[
 ('bulguksa.blend','01 · 불국사 외부'),
 ('gampo-nature-coast.blend','02 · 감포 해안과 자연'),
 ('gyeongju-forest-leaf-lod.blend','03 · 숲 거리별 잎 메시'),
 ('gyeongju-admin-boundary-guides.blend','04 · 행정 경계 지도 레이어'),
]
scenes=[]
for filename,title in parts:
    with bpy.data.libraries.load(str(root/'models'/filename),link=False) as (src,dst):
        if len(src.scenes)!=1:raise ValueError('Expected one source scene: '+filename)
        dst.scenes=src.scenes
    scene=dst.scenes[0]
    assert scene is not None and any(o.type=='MESH' for o in scene.objects)
    scene.name=title
    scene['Model source filename']=filename
    scenes.append(scene)
if bpy.context.window:bpy.context.window.scene=scenes[0]
bpy.data.scenes.remove(empty)
bpy.ops.file.pack_all()
assert all(ob.library is None for scene in scenes for ob in scene.objects)
out.parent.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
for scene in scenes:print(scene.name, sum(o.type=='MESH' for o in scene.objects), 'editable mesh objects')
