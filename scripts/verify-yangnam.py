"""Validate packed terrain seam and truly closed polygonal, non-parallel stone sections."""
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from pathlib import Path
import bpy,bmesh,sys,json,math,collections
MODEL,DSM,MAP=map(Path,sys.argv[sys.argv.index('--')+1:])
bpy.ops.wm.open_mainfile(filepath=str(MODEL.resolve()))
scene=bpy.context.scene
base=json.loads(DSM.read_text());layout=json.loads(MAP.read_text())
note=json.loads((MODEL.parent/'yangnam-columnar-fan-placement.json').read_text())
axes=json.loads((MODEL.parent/'yangnam-columnar-fan-axes.json').read_text())
top=next(o for o in scene.objects if o.name.startswith('Yangnam regional coastline'))
assert len(scene.objects)>=9 and all(o.type=='MESH' for o in scene.objects)
assert not any('렌더 전용' in o.name or '렌더용' in o.name for o in scene.objects)
assert not bpy.data.images or all(i.type=='RENDER_RESULT' for i in bpy.data.images)
E,N=layout['projectOriginEN'];x0,z0,x1,z1=note['terrainCutWorldXZ']
src=BVHTree.FromPolygons(base['v'],base['f'],all_triangles=True)
def scalar(b,x,y):
    v=b.ray_cast((x,y,150),(0,0,-1),350)[0]
    return v.z if v is not None else None
e=[]
for v in top.data.vertices:
    p=top.matrix_world@v.co
    if min(abs(p.x-x0),abs(p.x-x1),abs(p.y+z0),abs(p.y+z1))>1.4e-6:continue
    z=scalar(src,p.x*1000-E,p.y*1000-N)
    if z is not None:e.append(abs(z-p.z*1000))
assert len(e)>275 and max(e)<.007,(len(e),max(e))
p=layout['modeledFanPivot'];c=layout['coreXY']
def inside(P,x,y):
    b=False
    for a,d in zip(P,P[1:]):
        if (a[1]>y)!=(d[1]>y) and x<a[0]+(d[0]-a[0])*((y-a[1])/(d[1]-a[1])):b=not b
    return b
assert inside(c,p[0],p[1])
fan=[a for a in axes if any(s in a['zone'] for s in ['펼친','부채 하단','젖은 방사'])]
assert len(fan)>=115
bears=[]
for a in fan:
    x,y,z=a['start']; u,v,w=a['end']
    assert inside(c,x,y) and inside(c,u,v)
    rel=(x-p[0],y-p[1]);L=math.hypot(u-x,v-y);base=math.hypot(*rel)
    assert (rel[0]*(u-x)+rel[1]*(v-y))/(L*base)>.997
    bears.append(math.degrees(math.atan2(v-y,u-x)))
spread=max(bears)-min(bears)
tilted=sum(abs(a['tiltDeg'])<=38 for a in fan)
assert spread>155 and tilted/len(fan)>.88,(spread,tilted,len(fan))
bins=collections.Counter(a['sides'] for a in fan)
assert all(k in bins for k in [4,5,6,7]) and (bins[5]+bins[6])/len(fan)>.66
closed=0;tri=0
for o in scene.objects:
    assert len(o.data.polygons)>0
    o.data.calc_loop_triangles();tri+=len(o.data.loop_triangles)
    if o.name.startswith('EC2'):
        b=bmesh.new();b.from_mesh(o.data)
        assert all(k.is_manifold for k in b.edges),o.name
        b.free();closed+=1
assert closed>=5 and tri<83000
coarse=scalar(src,51,-7.7)
def ray(o,x,y):
    T=o.matrix_world.inverted();hit,v,*_=o.ray_cast(T@Vector(((E+x)*.001,(N+y)*.001,.150)),T.to_3x3()@Vector((0,0,-1)))
    return (o.matrix_world@v).z*1000 if hit else None
corr=ray(top,51,-7.7);gap=ray(top,31,-8)
assert coarse>6 and corr<-.81 and gap<-.72,(coarse,corr,gap)
# The inland threshold keeps mapped-road terrain and tower area base from being revised.
for x,y in [(-26,0),(-20,48),(-72,-32),(-83,-57)]:
    assert abs(ray(top,x,y)-scalar(src,x,y))<.035,(x,y,ray(top,x,y),scalar(src,x,y))
print('YANGNAM NATIVE QA PASS',json.dumps({'meshes':len(scene.objects),'triangles':tri,'rimSamples':len(e),'rimMaxErrorM':max(e),'allColumns':len(axes),'radialColumns':len(fan),'radialAzimuthSpreadDegrees':spread,'radialLowTiltRatio':tilted/len(fan),'nSidedSectionCounts':dict(bins),'manifoldEC2MeshGroups':closed,'coarseObstructionAtPivotM':coarse,'opticalCarveBelowSeaM':corr},ensure_ascii=False))
