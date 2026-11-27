"""Append six locally editable exterior scenes into one portable Blender file."""
import sys
from pathlib import Path
import bpy
root=Path(__file__).resolve().parent.parent
out=Path(sys.argv[sys.argv.index('--')+1]).resolve()
if out.suffix!='.blend' or out.exists():
    raise ValueError('Choose a new .blend path')
bpy.ops.wm.read_factory_settings(use_empty=True)
empty=bpy.context.scene
model_dir=root/'models'
sources=[
 ('01 · 경주시청', 'gyeongju-cityhall-campus.blend'),
 ('02 · 대릉원 서남 돌담길', 'daereungwon-stonewall.blend'),
 ('03 · 경주타워 · 음각', 'gyeongju-tower-city.blend'),
 ('04 · 황룡원 중도타워 · 양각', 'gyeongju-jungdo-tower-exterior.blend'),
 ('05 · 화랑전시관 · 지형 정합', 'hwarang-village-grade.blend'),
 ('06 · 프리미엄댄스학원 · 동쪽 외관', 'premium-dance-building.blend'),
]
added=[]
for label,name in sources:
    p=model_dir/name
    with bpy.data.libraries.load(str(p),link=False) as (src,dst):
        if not src.scenes: raise ValueError('No source scenes: '+name)
        if len(src.scenes)!=1: raise ValueError('Unexpected ambiguous source: '+name)
        dst.scenes=list(src.scenes)
    scene=dst.scenes[0]
    if not scene or not any(o.type=='MESH' for o in scene.objects):raise ValueError('No editable geometry in '+name)
    scene.name=label
    scene['editable_native_source']=name
    added.append(scene)
bpy.context.window.scene=added[0]
bpy.data.scenes.remove(empty)
bpy.ops.file.pack_all()
for pool in ('scenes','collections','objects','meshes','materials','images'):
    linked=[x.name for x in getattr(bpy.data,pool) if x.library]
    if linked: raise RuntimeError(pool+': '+str(linked))
missing=[(i.name,i.filepath,i.users) for i in bpy.data.images if i.source=='FILE' and i.filepath and not i.packed_file]
if missing:raise RuntimeError('External images '+str(missing))
bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
print([(s.name,sum(o.type=='MESH' for o in s.objects)) for s in added])
