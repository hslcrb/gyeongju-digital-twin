"""Bundle the Najeong campground and the independent editable reference kiosk."""
from pathlib import Path
import bpy,sys
from mathutils import Vector
booth,out=map(Path,sys.argv[sys.argv.index('--')+1:][:2])
s=bpy.context.scene
s.name='나정 오토캠핑장 · 세계 좌표 편집'
with bpy.data.libraries.load(str(booth),link=False) as (a,b):
    b.collections=a.collections
outer=bpy.data.collections.new('참고 · 현장 기반 안내실 (웹 도로 검증과 독립)')
s.collection.children.link(outer)
for c in b.collections:
    if c is not None and c.objects and any(o.name.startswith('NajeongCampInfo_') for o in c.objects):
        outer.children.link(c)
for l in list(bpy.data.collections):
    if l.users==0 and l not in (outer,):bpy.data.collections.remove(l)
for name in ('NajeongCampGrounds_WorldAnchor','NajeongCampInfo_WorldOriginMetersToKilometers'):
    assert bpy.data.objects.get(name),name
assert all(o.library is None for o in s.objects)
s['Location']='나정고운모래해변 오토캠핑장 · 경주 감포'
s['Source usage']='Source photographs and imagery excluded; road and ground operations not represented.'
s['Kiosk note']='Terrain-georeferenced editable kiosk. Road mesh conflict is separately verified by the web publishing gate.'
for scr in bpy.data.screens:
    for area in scr.areas:
        if area.type=='VIEW_3D':
            r=area.spaces.active.region_3d
            r.view_location=Vector((25.2454,-5.4109,.010))
            r.view_distance=.34
            r.view_rotation=Vector((1.0,-.30,-1.10)).to_track_quat('-Z','Y')
            area.spaces.active.clip_start=.00001
            area.spaces.active.clip_end=500.
bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=str(out.resolve()),compress=True)
print('NATIVE_BUNDLE',len([o for o in s.objects if o.type=='MESH']),len(bpy.data.libraries))
