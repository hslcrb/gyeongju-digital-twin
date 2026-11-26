import bpy,sys,json
A=sys.argv[sys.argv.index('--')+1:]
bpy.ops.wm.open_mainfile(filepath=A[0]); s=bpy.context.scene
P=json.load(open(A[1])); meshes=[o for o in s.objects if o.type=='MESH']
r=bpy.data.objects['OedongMarket_WorldOriginMetersToKilometers']
assert len(meshes)==11 and len(s.objects)==12 and all(o.parent==r for o in meshes)
assert all(abs(v-.001)<1.e-8 for v in r.scale)
assert all(abs(v-e)<2.e-6 for v,e in zip(r.location,[P['anchorWorld'][0],-P['anchorWorld'][2],P['anchorWorld'][1]]))
names=[o.name for o in meshes]
assert all(name.startswith('OedongMarket_') for name in names)
for label in ('WhiteNotchedOuterMembrane','OpaqueShadowSoffit','RaisedCircularClerestoryCap','VisibleStreetFrontSteelSpaceTruss','GroundedExteriorVisiblePostPads'):
 assert 'OedongMarket_'+label in names
tri=0
for o in meshes:
 assert not o.data.validate(verbose=False),o.name
 assert not o.modifiers
 assert all(len(p.vertices)>=3 for p in o.data.polygons)
 assert all(m.node_tree.nodes.get('Principled BSDF').inputs['Alpha'].default_value==1 for m in o.data.materials if m.use_nodes)
 o.data.calc_loop_triangles();tri+=len(o.data.loop_triangles)
assert tri==15512,tri
print(json.dumps({'editableMeshes':len(meshes),'triangles':tri,'externalAssemblyOnly':True,'noDuplicatedTerrainOrStudioObjects':True}))
