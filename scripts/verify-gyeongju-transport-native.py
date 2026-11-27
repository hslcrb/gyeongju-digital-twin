"""Read back a delivered .blend, inspect named mesh geometry and external dependencies."""
import bpy,json,sys
m=list(o for o in bpy.context.scene.objects if o.type=='MESH')
assert m and all(o.parent is not None for o in m)
assert not list(bpy.data.libraries)
assert not any(f.filepath.endswith(('.ttc','.ttf','.otf')) for f in bpy.data.fonts)
assert not bpy.data.images or all(i.source not in ('FILE','SEQUENCE') or i.packed_file is not None for i in bpy.data.images)
stats={'meshes':len(m),'verts':0,'triangles':0}
for o in m:
 o.data.calc_loop_triangles()
 assert o.data.polygons and not o.data.validate(verbose=False),o.name
 stats['verts']+=len(o.data.vertices)
 stats['triangles']+=len(o.data.loop_triangles)
assert stats['triangles']<220000
print(json.dumps(stats))
