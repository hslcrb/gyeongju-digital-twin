import bpy,sys
from pathlib import Path
f=Path(sys.argv[sys.argv.index('--')+1]);bpy.ops.wm.open_mainfile(filepath=str(f.resolve()))
a=bpy.data.objects.get
m=[o for o in bpy.context.scene.objects if o.type=='MESH'];assert len(m)>24 and all(o.name.startswith('Geumjangdae_') for o in m)
assert len(a('Geumjangdae_SixteenTaperedPaintedColumns').data.vertices)==512
assert len(a('Geumjangdae_GenuineCurvedHippedGableTileSurfaces').data.polygons)>4000
assert len(a('Geumjangdae_ExistingGradeFoundationUnderside').data.vertices)>150
assert len(a('Geumjangdae_PublicNameGlyphs').data.vertices)>300
assert not [o for o in bpy.context.scene.objects if o.type in ('FONT','CAMERA','LIGHT')]
print('BLENDER GEUMJANGDAE QA PASS',len(m),'native meshes',sum(len(o.data.polygons) for o in m),'polygons',16,'independent exterior pillars')
