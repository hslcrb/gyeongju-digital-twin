import bpy,sys,json
a=sys.argv[sys.argv.index('--')+1:];bpy.ops.wm.open_mainfile(filepath=a[0]);m=json.load(open(a[1]));s=bpy.context.scene
P=bpy.data.objects['NajeongCampInfo_WorldOriginMetersToKilometers']
M=[o for o in s.objects if o.type=='MESH']
assert len(M)>=25 and len(s.objects)==len(M)+1
assert all(o.parent==P and o.name.startswith('NajeongCampInfo_') for o in M)
assert all(abs(t-.001)<1.e-8 for t in P.scale)
assert all(abs(v-e)<2.2e-6 for v,e in zip(P.location,[m['anchorWorld'][0],-m['anchorWorld'][2],m['anchorWorld'][1]]))
want=['ObservedFrontKoreanLetters','ObservedSideKoreanLetters','BowedRedFacadeCanopy','GroundedThinPlinthBottom']
assert all('NajeongCampInfo_'+n in bpy.data.objects for n in want)
N=0
for o in M:
 assert not o.data.validate(verbose=False),o.name
 assert not o.modifiers
 o.data.calc_loop_triangles();N+=len(o.data.loop_triangles)
assert 1200<N<14500
print(json.dumps(dict(editableMeshes=len(M),triangles=N,bothFixedNamesAreMeshes=True,noStudioContextInWorld=True)))
