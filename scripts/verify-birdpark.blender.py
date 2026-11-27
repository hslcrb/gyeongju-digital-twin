import bpy,sys,json
path=sys.argv[sys.argv.index('--')+1]
bpy.ops.wm.open_mainfile(filepath=path)
scene=bpy.context.scene
assets=[o for o in scene.objects if o.type=='MESH']
root=bpy.data.objects['BirdPark_WorldOriginMetersToKilometers']
assert root.type=='EMPTY' and all(o.parent==root for o in assets)
assert all(abs(x-.001)<1e-8 for x in root.scale)
assert all(abs(v-a)<1e-6 for v,a in zip(root.location,(4.60377036806,1.96948457668,.15720768160)))
assert len(scene.objects)==len(assets)+1 and not bpy.data.libraries
assert 70 <= len(assets) <= 78
verts=0;n=0
for o in assets:
 assert not o.data.validate(verbose=False),o.name
 assert all(len(f.vertices)>=3 for f in o.data.polygons)
 assert all(len(i.material.name)>0 for i in o.material_slots)
 assert not any(m.use_nodes and m.node_tree.nodes.get('Principled BSDF').inputs['Alpha'].default_value<1 for m in o.data.materials)
 o.data.calc_loop_triangles();n+=len(o.data.loop_triangles);verts+=len(o.data.vertices)
assert 59500 <= n < 65000
print(json.dumps({'editableMeshes':len(assets),'tris':n,'verts':verts,'noRenderContext':True}))
