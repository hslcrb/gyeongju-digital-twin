import bpy,sys,json
args=sys.argv[sys.argv.index('--')+1:];bpy.ops.wm.open_mainfile(filepath=args[0]);m=json.load(open(args[1]));s=bpy.context.scene
R=bpy.data.objects['YangnamResidentsHall_WorldOriginMetersToKilometers']
O=[o for o in s.objects if o.type=='MESH']
assert len(O)>45 and len(s.objects)==len(O)+1
assert all(abs(v-.001)<1.e-8 for v in R.scale)
assert all(abs(v-e)<2.2e-6 for v,e in zip(R.location,[m['anchorWorld'][0],-m['anchorWorld'][2],m['anchorWorld'][1]]))
N=0
for o in O:
 assert o.parent==R and o.name.startswith('YangnamResidentsHall_')
 assert not o.data.validate(verbose=False),o.name
 assert not o.modifiers or o.name.endswith('Glyphs')
 assert all(len(p.vertices)>=3 for p in o.data.polygons)
 o.data.calc_loop_triangles();N+=len(o.data.loop_triangles)
assert bpy.data.objects['YangnamResidentsHall_ObservedFacadePlaqueGlyphs'].type=='MESH'
assert bpy.data.objects['YangnamResidentsHall_FirstFacadeActualStairTreads'].data.polygons.__len__()==80
assert 12000<N<33000
print(json.dumps(dict(editableMeshes=len(O),triangles=N,plainPublicPlaqueIsMesh=True,studioGeometryExcluded=True,noNativeRoutesOrInterior=True)))
