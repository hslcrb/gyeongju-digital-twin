import bpy,sys,json
path=sys.argv[sys.argv.index('--')+1]
bpy.ops.wm.open_mainfile(filepath=path)
scene=bpy.context.scene
assets=[o for o in scene.objects if o.type=='MESH']
root=bpy.data.objects['LifelongFamily_WorldOriginMetersToKilometers']
assert root.type=='EMPTY' and all(o.parent==root for o in assets)
assert all(abs(x-.001)<1e-8 for x in root.scale)
assert bpy.data.objects['LifelongFamily_PublicSignLetters'].type=='MESH'
assert all(o.name.startswith('LifelongFamily_') for o in assets)
assert len(scene.objects)==len(assets)+1
n=0;polys=0
for o in assets:
 assert not o.data.validate(verbose=False),o.name
 assert all(len(f.vertices)>=3 for f in o.data.polygons)
 assert all(len(i.material.name)>0 for i in o.material_slots)
 assert not any(m.use_nodes and m.node_tree.nodes.get('Principled BSDF').inputs['Alpha'].default_value<1 for m in o.data.materials)
 o.data.calc_loop_triangles();polys+=len(o.data.loop_triangles);n+=len(o.data.vertices)
assert 185000<polys<230000
print(json.dumps({'nativeEditableMeshes':len(assets),'nodes':len(scene.objects),'vertices':n,'nativeTriangles':polys,'renderContextExported':False}))
