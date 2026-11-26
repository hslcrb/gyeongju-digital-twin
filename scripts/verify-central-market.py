"""Usage: blender -b --python verify-central-market.py -- city-detail.blend central-market-city.blend"""
import sys, math
from mathutils import Vector
import bpy
terrain, project = sys.argv[sys.argv.index('--')+1:]
bpy.ops.wm.open_mainfile(filepath=project)
scene=bpy.context.scene
with bpy.data.libraries.load(terrain,link=False) as (s,d): d.objects=['terrain/land']
terrain=d.objects[0];scene.collection.objects.link(terrain)
bpy.context.view_layer.update()
T=terrain.matrix_world.inverted(); down=T.to_3x3()@Vector((0,0,-1))
mk=bpy.data.collections['경주 중앙시장 | Public exteriors']
errors=[]
for o in mk.objects:
    assert o.type=='MESH'
    assert len(o.data.polygons)>0
    assert not any(m and any(n.type=='TEX_IMAGE' for n in m.node_tree.nodes) for m in o.data.materials)
    assert not any(x in o.name.lower() for x in ['road','crosswalk','studio'])
    if 'apron' not in o.name:continue
    for v in list(o.data.vertices)[::11]:
        x,y,z=o.matrix_world@v.co
        ok,p,*_=terrain.ray_cast(T@Vector((x,y,2)),down)
        assert ok
        errors.append((z-(terrain.matrix_world@p).z)*1000)
assert len(errors)>350
assert all(abs(e-.034)<.0006 for e in errors), (min(errors),max(errors))
assert len(mk.objects)>55
assert sum('front lettering' in o.name for o in mk.objects)==1
assert sum('public entry' in o.name.lower() for o in mk.objects)==1
triangle_count=0
for o in mk.objects:
    o.data.calc_loop_triangles()
    triangle_count+=len(o.data.loop_triangles)
assert triangle_count<38000
print('QA: authored mesh objects',len(mk.objects),'triangles',triangle_count,
      'terrain apron points sampled',len(errors),'apron clearance [m]',min(errors),max(errors),
      'no images or studio backdrop/roads')
