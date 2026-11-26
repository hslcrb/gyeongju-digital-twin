import bpy,sys,json
bpy.ops.wm.open_mainfile(filepath=sys.argv[sys.argv.index('--')+1])
s=bpy.context.scene;mm=[o for o in s.objects if o.type=='MESH']
o=bpy.data.objects['SportsCivic_WorldOriginMetersToKilometers']
assert len(mm)==48 and len(s.objects)==49 and all(i.parent==o for i in mm)
assert all(abs(x-.001)<1e-8 for x in o.scale)
assert all(abs(a-b)<6e-7 for a,b in zip(o.location,(.576527989,5.237376973,.05225996356)))
n=0
for ob in mm:
 assert not ob.data.validate(verbose=False),ob.name
 assert all(len(p.vertices)>=3 for p in ob.data.polygons)
 assert all(m.node_tree.nodes.get('Principled BSDF').inputs['Alpha'].default_value==1 for m in ob.data.materials if m.use_nodes)
 ob.data.calc_loop_triangles();n+=len(ob.data.loop_triangles)
assert n==16674
assert bpy.data.objects['SportsCivic_PublicNameSolidType'].type=='MESH'
print(json.dumps({'editable':len(mm),'tris':n,'noStudioContext':True,'scope':'public exterior only'}))
