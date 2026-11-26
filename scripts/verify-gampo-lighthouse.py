"""Open the generated city and baseline native Blends and test clearance, silhouette and visual scope."""
import bpy, math, sys, json
from mathutils import Vector,Matrix
from pathlib import Path
city,base=map(Path,sys.argv[sys.argv.index('--')+1:])
p=json.loads((city.parent/'gampo-south-breakwater-lighthouse-placement.json').read_text())
bpy.ops.wm.open_mainfile(filepath=str(city.resolve()))
scene=bpy.context.scene
c=bpy.data.collections['감포항 남방파제등대 | 공공 외관']
obs=list(c.objects)
assert len(obs)>=25 and len(scene.objects)==len(obs)
assert all(o.type=='MESH' and len(o.data.polygons)>0 for o in obs)
assert not any('렌더 전용' in o.name or '소파블록' in o.name for o in obs)
assert not any(n.type=='TEX_IMAGE' for o in obs for m in o.data.materials for n in m.node_tree.nodes)
assert not any(m.node_tree.nodes.get('Principled BSDF').inputs['Emission Strength'].default_value for o in obs for m in o.data.materials)
yaw=math.radians(p['yawInBlenderDegrees'])
xyz=p['glTFWorldAnchor']; x,d,y=xyz
T=Matrix.Translation((x,-y,d))@Matrix.Rotation(yaw,4,'Z')@Matrix.Diagonal((.001,.001,.001,1))
bpy.context.view_layer.update()
inv=[(o,o.matrix_world.inverted()) for o in obs]
def hit(o,I,P,D):
    h,v,*_=o.ray_cast(I@P, I.to_3x3()@D)
    return o.matrix_world@v if h else None
def cut_hits(x,z):
    a=T@Vector((x,-14,z));D=T.to_3x3()@Vector((0,1,0))
    return [o.name for o,I in inv if hit(o,I,a,D) is not None]
assert not cut_hits(0,3.67),cut_hits(0,3.67)
assert not cut_hits(0,7.21),cut_hits(0,7.21)
assert any('백색 벽' in k for k in cut_hits(1.87,6.72))
assert any('백색 벽' in k for k in cut_hits(0,11.72))
with bpy.data.libraries.load(str(base.resolve()),link=False) as (s,t):t.objects=[n for n in s.objects if 'OSM 면형 기반' in n and '방파제' in n]
shore=t.objects[0];scene.collection.objects.link(shore);bpy.context.view_layer.update();I=shore.matrix_world.inverted()
heights=[]
for i,j,_ in p['clearanceVettedDeckPointsLocalM']:
    a=T@Vector((i,j,1))
    h=hit(shore,I,a,Vector((0,0,-1)))
    assert h is not None
    heights.append(h.z*1000)
assert all(abs(z-3.2)<.001 for z in heights),heights
localmin = 1000;localmax=-1000; tri=0
for o in obs:
    o.data.calc_loop_triangles();tri+=len(o.data.loop_triangles)
    for v in o.data.vertices:
        z=(o.matrix_world@v.co).z
        localmin=min(z,localmin);localmax=max(z,localmax)
assert 15.98<(localmax-d)*1000<16.02
assert -.07<(localmin-d)*1000<-.023
assert tri<15000
print('QA PASS: meshes',len(obs),'triangles',tri,'deck points height',heights,'top above deck m',(localmax-d)*1000,'base embed m',(localmin-d)*1000,'2 central rays pass opening; 2 rays hit solid white tower wall; no preview environment, textures or working lights')
