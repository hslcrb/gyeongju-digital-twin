"""Smoke the saved Cafe Neung binary in Blender without external assets."""
import bpy,json
root=bpy.data.objects.get('cafe-neung-frontage-anchor')
assert root is not None and root['host_osm']==1480931707
meshes=[o for o in root.children if o.type=='MESH']
assert len(meshes)==48 and len(list(bpy.data.objects))==49
assert not list(bpy.data.libraries)
assert not any(f.filepath.endswith(('.ttf','.ttc','.otf')) for f in bpy.data.fonts)
assert not bpy.data.images or all(i.source not in ('FILE','SEQUENCE') for i in bpy.data.images)
for o in meshes:
 assert o.data.polygons and not o.data.validate(verbose=False),o.name
 o.data.calc_loop_triangles()
total=sum(len(o.data.loop_triangles) for o in meshes)
assert 30000<total<35000
print(json.dumps({'meshObjects':len(meshes),'triangles':total,'external':False}))
