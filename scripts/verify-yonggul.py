"""Verify georeferencing, authored rock topology and terrain rim in reopened Blender."""
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import bpy,bmesh,sys,json,math
MODEL,BASE,PACKED=map(Path,sys.argv[sys.argv.index('--')+1:])
bpy.ops.wm.open_mainfile(filepath=str(MODEL.resolve()))
scene=bpy.context.scene
with bpy.data.libraries.load(str(BASE.resolve()),link=False) as (s,d):
    d.objects=[n for n in s.objects if n=='Terrain_GampoNature_암벽']
src=d.objects[0]
scene.collection.objects.link(src)
bpy.context.view_layer.update()
note=json.loads((MODEL.parent/'gampo-yonggul-exterior-placement.json').read_text())
P=bpy.data.objects['YonggulTerrainPatch · 북쪽/서쪽 DSM 접합']
def ray(o,p,n,maxlen=1.):
    I=o.matrix_world.inverted(); D=(I.to_3x3()@Vector(n)); length=maxlen*D.length
    h,v,*_=o.ray_cast(I@Vector(p),D.normalized(),distance=length)
    return o.matrix_world@v if h else None
packed=json.loads(PACKED.read_text()); precise=BVHTree.FromPolygons(packed['v'],packed['f'],all_triangles=True,epsilon=0)
x0,z0,x1,z1=note['terrainCutWorldXZ'];e=[];native=[]
E,N=25872.74766300386,-4436.522798400221
for v in P.data.vertices:
    p=P.matrix_world@v.co
    if min(abs(p.x-x0),abs(p.x-x1),abs(p.y+z0),abs(p.y+z1))>1.3e-6: continue
    q,*_=precise.ray_cast((p.x*1000-E,p.y*1000-N,150),(0,0,-1),350)
    if q is not None and q.z>.25: e.append(abs(q.z-p.z*1000))
    native_q=ray(src,(p.x,p.y,1),(0,0,-1))
    if native_q is not None and native_q.z>.00025 and q is not None: native.append(abs(native_q.z-p.z)*1000)
assert len(e)>195 and max(e)<.021,(len(e),max(e))
details={}
for n,key in [('사룡굴','saryong'),('단용굴','danyong')]:
    o=next(x for x in bpy.data.objects if x.name.startswith(n+' | 사진 기반'))
    b=bmesh.new();b.from_mesh(o.data)
    nEdges=sum(not r.is_manifold for r in b.edges); b.free()
    assert nEdges==0,(n,nEdges)
    data=note[key];a,_,z=data['anchorWorld'];ang=math.radians(data['openingAxisDeg']);d=(math.cos(ang),math.sin(ang),0)
    start=(a-d[0]*.004,-z-d[1]*.004,.00162 if key=='saryong' else .00121)
    center=ray(o,start,d,maxlen=.0122)
    above=ray(o,(start[0],start[1],.0059 if key=='saryong' else .0039),d,maxlen=.012)
    ground=ray(P,(a,-z,.1),(0,0,-1))
    old=ray(src,(a,-z,.1),(0,0,-1))
    assert center is None,(n,center)
    assert above is not None,(n,above)
    assert ground is not None and ground.z<.0007,(n,ground)
    assert old is not None and old.z> .006
    details[key]={'apertureRayOpen':True,'aboveApertureRockHit':True,'originalDsmMAtMouth':round(old.z*1000,3),'replacementInletBedMForRender':round(ground.z*1000,3)}
objects=[o for o in scene.objects if o!=src]
assert not any(o.type!='MESH' or '렌더 전용' in o.name for o in objects)
assert not any(n.type=='TEX_IMAGE' for o in objects for a in o.data.materials for n in a.node_tree.nodes)
assert not any('open' in o.name.lower() and 'route' in o.name.lower() for o in objects)
tri=0
for o in objects:o.data.calc_loop_triangles();tri+=len(o.data.loop_triangles)
assert 10000<tri<91000,tri
print('YONGGUL VERIFIED',json.dumps({'objects':len(objects),'triangles':tri,'rimPoints':len(e),'maxPackedPrepRimErrorM':max(e),'maxOriginalNativeVsPackedRimDiffM':max(native),**details},ensure_ascii=False))
