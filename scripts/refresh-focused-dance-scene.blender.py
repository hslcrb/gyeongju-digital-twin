"""Replace only the academy scene in the existing five-scene delivery."""
from pathlib import Path
import sys
import bpy

standalone, out = [Path(x).resolve() for x in sys.argv[sys.argv.index('--')+1:]]
base = Path(bpy.data.filepath).resolve()
if out == base or out == standalone:
    raise RuntimeError('Use a different output path; the supplied sources stay unchanged')
numbered = [s for s in bpy.data.scenes if s.name.startswith('03 ')]
assert len(numbered)==1 and len(bpy.data.scenes)==5
edit = numbered[0]
others = {s.name: sum(o.type=='MESH' for o in s.objects) for s in bpy.data.scenes if s != edit}
with bpy.data.libraries.load(str(standalone),link=False) as (src,dst):
    assert len(src.scenes)==1
    dst.scenes=src.scenes
scene=dst.scenes[0]
assert any(o.name=='East_Academy_Observed_Korean_Main_Lettering' for o in scene.objects)
assert any(o.name=='3F_Public_Register_Envelope' for o in scene.objects)
bpy.data.scenes.remove(edit)
scene.name='03 프리미엄댄스학원 · 실사 대조 동쪽 외관'
scene['Unpacked editable source']=standalone.name
if bpy.context.window:bpy.context.window.scene=bpy.data.scenes[next(name for name in others if name.startswith('01 '))]
assert {s.name:sum(o.type=='MESH' for o in s.objects) for s in bpy.data.scenes if s!=scene}==others
for lib in list(bpy.data.libraries):
    assert not any(o.library==lib for s in bpy.data.scenes for o in s.objects)
    if not lib.users:bpy.data.libraries.remove(lib)
assert all(not getattr(o,'library',None) for s in bpy.data.scenes for o in s.objects)
out.parent.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
print('FOCUSED REPLACEMENT',len(bpy.data.scenes),[(s.name,sum(o.type=='MESH' for o in s.objects)) for s in bpy.data.scenes])
