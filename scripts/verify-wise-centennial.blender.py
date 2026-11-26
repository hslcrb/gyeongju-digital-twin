import bpy,sys,json
bpy.ops.wm.open_mainfile(filepath=sys.argv[sys.argv.index('--')+1]);scene=bpy.context.scene
meshes=[o for o in scene.objects if o.type=='MESH']
root=bpy.data.objects['WiseCentennial_WorldOriginMetersToKilometers']
assert len(meshes)==57 and len(scene.objects)==58
assert all(o.parent==root and o.name.startswith('WiseCentennial_') for o in meshes)
assert all(abs(x-.001)<1e-8 for x in root.scale)
patch=bpy.data.objects['WiseCentennial_ConditionalRegionalDSMInset']
assert patch.data.color_attributes['COLOR_0'] and patch.data.has_custom_normals
n=0
for o in meshes:
 assert not o.data.validate(verbose=False),o.name
 assert all(len(f.vertices)>=3 for f in o.data.polygons)
 o.data.calc_loop_triangles();n+=len(o.data.loop_triangles)
assert n==50752
print(json.dumps({'nativeEditableMeshes':len(meshes),'nativeTriCount':n,'insetCustomColorsAndNormals':True,'worldUnitsKilometres':True}))
