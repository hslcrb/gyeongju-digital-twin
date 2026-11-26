"""Pack independently editable overnight station, heritage and civic scenes."""
import sys
from pathlib import Path
import bpy

files = list(map(Path,sys.argv[sys.argv.index('--')+1:]))
if len(files)!=6:raise ValueError('Expected station, Wolji, Bunhwangsa, market, Gyerim and output')
labels=('01 경주역 외관','02 동궁과 월지','03 분황사 모전석탑','04 중앙시장 북편','05 계림 숲길')
bpy.ops.wm.read_factory_settings(use_empty=True)
empty=bpy.context.scene
all_scenes=[]
for file,label in zip(files[:-1],labels):
    with bpy.data.libraries.load(str(file.resolve()),link=False) as (src,dst):
        if len(src.scenes)!=1:raise ValueError((file,src.scenes))
        dst.scenes=src.scenes
    scene=dst.scenes[0]
    scene.name=label
    assert any(o.type=='MESH' for o in scene.objects),label
    scene['Scope']='Editable visual reconstruction; consult night progress and each scene source notes.'
    all_scenes.append(scene)
bpy.context.window.scene=all_scenes[1]
bpy.data.scenes.remove(empty)
bpy.ops.file.pack_all()
for name in ('scenes','collections','objects','meshes','materials','images','worlds'):
    assert not any(o.library for o in getattr(bpy.data,name)),name
outfile=files[-1].resolve()
outfile.parent.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=str(outfile),compress=True)
print('Packed',[(scene.name,sum(o.type=='MESH' for o in scene.objects)) for scene in all_scenes])
