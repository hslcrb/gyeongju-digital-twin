"""Reopen and join the three on-site edits, all mesh objects and textures local."""
import sys
from pathlib import Path
import bpy

root=Path(__file__).resolve().parent.parent
dst=Path(sys.argv[sys.argv.index('--')+1]).resolve()
if dst.suffix.lower()!='.blend' or dst.exists():
    raise ValueError('Choose a fresh .blend output')
sources=[
    ('najeong-auto-campground.blend','나정 캠핑장 · 야영면과 편집용 안내실'),
    ('gyeongju-sipwonppang-frontage.blend','황리단길 · 포석로 1083 십원빵'),
    ('gampo-public-market-exterior-city.blend','감포공설시장 · 간판과 차양'),
]
bpy.ops.wm.read_factory_settings(use_empty=True)
empty=bpy.context.scene
scenes=[]
for filename,label in sources:
    with bpy.data.libraries.load(str(root/'models'/filename),link=False) as (source,imported):
        imported.scenes=list(source.scenes)
    for i,s in enumerate(imported.scenes):
        assert s and any(o.type=='MESH' for o in s.objects),filename
        s.name=label if not i else f'{label} {i+1}'
        s['Follow-up source']=filename
        scenes.append(s)
bpy.context.window.scene=scenes[0]
bpy.data.scenes.remove(empty)
bpy.ops.file.pack_all()
assert all(not item.library for key in ('objects','scenes','meshes','materials') for item in getattr(bpy.data,key))
bpy.ops.wm.save_as_mainfile(filepath=str(dst),compress=True)
