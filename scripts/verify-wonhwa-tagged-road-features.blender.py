"""Reopen the native authoring file: all road paint is closed polygonal geometry."""
import bpy,bmesh,sys,json
a=sys.argv[sys.argv.index('--')+1]
bpy.ops.wm.open_mainfile(filepath=a)
root=bpy.data.objects['TaggedRoadFeatures_RoadAnchor']
assert len(bpy.data.libraries)==0
assert len(root.children)==6 and all(m.type=='MESH' for m in root.children)
tri=sum(len(o.data.loop_triangles) for o in root.children if o.data.calc_loop_triangles() is None)
for o in root.children:
 assert not o.data.validate(verbose=False),o.name
 bm=bmesh.new();bm.from_mesh(o.data)
 assert all(e.is_manifold for e in bm.edges),o.name
 bm.free()
print(json.dumps({'native':len(root.children),'triangles':tri,'allManifold':True,'noExternal':True}))
