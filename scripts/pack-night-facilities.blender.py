"""Pack the first overnight exterior and coastal source models as one editable .blend."""
import sys
from pathlib import Path
import bpy

root=Path(__file__).resolve().parents[1]
out=Path(sys.argv[sys.argv.index('--')+1]).resolve()
bpy.ops.wm.read_factory_settings(use_empty=True)
empty=bpy.context.scene
models=[
 ('hwangseong-elementary-exterior.blend','01 · 황성초 본관'),
 ('bulguk-kindergarten-exterior.blend','02 · 불국유치원'),
 ('premium-dance-building.blend','03 · 프리미엄댄스학원 2층'),
 ('gyeongju-museum-exterior.blend','04 · 국립경주박물관'),
 ('silla-great-bell.blend','05 · 신라대종 종각'),
 ('gampo-nature-coast.blend','06 · 감포 해안 원본 (파도 효과는 웹에서 적용)'),
]
made=[]
for model,display in models:
    with bpy.data.libraries.load(str(root/'models'/model),link=False) as (src,dst):
        assert len(src.scenes)==1,(model,src.scenes)
        dst.scenes=src.scenes
    scene=dst.scenes[0]
    assert scene and any(obj.type=='MESH' for obj in scene.objects)
    scene.name=display
    scene['Unpacked editable source']=model
    made.append(scene)
if bpy.context.window:bpy.context.window.scene=made[0]
bpy.data.scenes.remove(empty)
bpy.ops.file.pack_all()
for lib in list(bpy.data.libraries):
    linked=[(name,ob.name) for name in ('scenes','collections','objects','meshes','materials','images','worlds') for ob in getattr(bpy.data,name) if ob.library==lib]
    print('Appended-library metadata:',lib.name,'actual linked dependencies:',linked)
    if not linked and lib.users==0:bpy.data.libraries.remove(lib)
    elif linked:raise RuntimeError('Pack must contain local assets, got real linked data: '+str(linked))
assert not any(o.library for scene in made for o in scene.objects)
out.parent.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
print([(s.name,sum(o.type=='MESH' for o in s.objects)) for s in made])
