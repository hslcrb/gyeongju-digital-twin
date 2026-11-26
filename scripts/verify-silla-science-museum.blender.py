import bpy,sys
from pathlib import Path
f=Path(sys.argv[sys.argv.index('--')+1]);bpy.ops.wm.open_mainfile(filepath=str(f.resolve()))
o=bpy.data.objects.get
meshes=[x for x in bpy.context.scene.objects if x.type=='MESH'];assert len(meshes)>=28 and all(a.name.startswith('SillaScience_') for a in meshes)
assert len(o('SillaScience_ArchInnerVoussoirs').data.vertices)==144
assert len(o('SillaScience_ArchOuterStoneJointRing').data.vertices)==144
assert len(o('SillaScience_ExistingGradeOvalPublicStoneForecourt').data.vertices)==1054
assert len(o('SillaScience_PublicName_HanjaSolidLetters').data.vertices)>2000
assert len(o('SillaScience_PhotoGuardianLeftSculpt').data.vertices)>1000
assert not [x for x in bpy.context.scene.objects if x.type in ('FONT','CAMERA','LIGHT')]
print('BLENDER SILLA SCIENCE QA PASS',len(meshes),'native meshes',sum(len(x.data.polygons) for x in meshes),'faces; opaque public opening')
