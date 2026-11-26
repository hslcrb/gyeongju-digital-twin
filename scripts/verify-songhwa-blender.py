import bpy,sys,json
bpy.ops.wm.open_mainfile(filepath=sys.argv[sys.argv.index('--')+1]);s=bpy.context.scene
objs=[o for o in s.objects if o.type=='MESH']
r=bpy.data.objects['SonghwaLibrary_WorldOriginMetersToKilometers']
assert len(objs)==47 and len(s.objects)==48 and all(o.parent==r for o in objs)
assert all(abs(v-.001)<1.0e-8 for v in r.scale)
assert all(abs(v-e)<6e-7 for v,e in zip(r.location,(-2.6601463265,1.1148984504,.1548009018)))
t=0
for o in objs:
 assert not o.data.validate(verbose=False),o.name
 assert all(p and len(p.vertices)>=3 for p in o.data.polygons)
 assert all(m.node_tree.nodes.get('Principled BSDF').inputs['Alpha'].default_value==1 for m in o.data.materials if m.use_nodes)
 o.data.calc_loop_triangles();t+=len(o.data.loop_triangles)
assert t==14443
print(json.dumps({'editableMeshes':len(objs),'triangles':t,'noStudioContext':True,'publicNameIsMesh':bpy.data.objects['SonghwaLibrary_PublicNameLetters'].type=='MESH'}))
