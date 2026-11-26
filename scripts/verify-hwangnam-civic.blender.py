import bpy,sys,json
path=sys.argv[sys.argv.index('--')+1]
bpy.ops.wm.open_mainfile(filepath=path)
scene=bpy.context.scene
assets=[o for o in scene.objects if o.type=='MESH']; nodes=list(scene.objects)
assert len(assets)==48 and len(nodes)==49
root=bpy.data.objects['HwangnamCivic_WorldOriginMetersToKilometers']
assert root.type=='EMPTY' and all(o.parent==root for o in assets)
assert all(abs(x-.001)<1e-8 for x in root.scale)
assert all(abs(v-a)<1e-7 for v,a in zip(root.location,(-.505294881864,.142966178803,.068683260779)))
n=0; polys=0; bounds=[100,-100]
for o in assets:
 assert not o.data.validate(verbose=False),o.name
 assert all(len(f.vertices)>=3 for f in o.data.polygons)
 assert all(len(i.material.name)>0 for i in o.material_slots)
 assert not any(m.use_nodes and m.node_tree.nodes.get('Principled BSDF').inputs['Alpha'].default_value<1 for m in o.data.materials)
 o.data.calc_loop_triangles();polys+=len(o.data.loop_triangles);n+=len(o.data.vertices)
 for v in o.data.vertices:
  y=(o.matrix_world@v.co).y
  bounds=[min(bounds[0],y),max(bounds[1],y)]
assert polys>105000 and polys<120000 and bounds[0]>.126 and bounds[1]<.157
print(json.dumps({'nativeEditableMeshes':len(assets),'nodes':len(nodes),'vertices':n,'nativeTriangles':polys,'cityCoordinateNorthKm':bounds,'renderContextExported':False}))
