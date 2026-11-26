"""True negative-space rays, height and packed visual terrain seam in Blender."""
from pathlib import Path
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
import json,sys,math,bpy
MODEL,PACK=map(Path,sys.argv[sys.argv.index('--')+1:])
a=json.loads((MODEL.parent/'gyeongju-tower-placement.json').read_text())
s=json.loads(PACK.read_text())
bpy.ops.wm.open_mainfile(filepath=str(MODEL.resolve()));D=bpy.context.scene
bpy.context.view_layer.update()
t=bpy.data.collections['경주타워 공개 외피 | 지지체 시스템 없음']
g=bpy.data.collections['지형 접합 및 공개 앞마당']
assert len(t.objects)>30 and len(g.objects)==8 and all(o.type=='MESH' for o in D.objects)
assert not any('렌더 전용' in o.name or '경로' in o.name or '엘리베이터' in o.name for o in D.objects)
assert not any(n.type=='TEX_IMAGE' for o in D.objects for m in o.data.materials for n in m.node_tree.nodes)
x,z,y=a['worldAnchor']; E,N=x*1000,-y*1000
gT=Matrix.Translation((x,-y,z))@Matrix.Rotation(math.radians(a['footprintModelYawDeg']),4,'Z')@Matrix.Diagonal((.001,.001,.001,1))
oI=[(o,o.matrix_world.inverted()) for o in t.objects]
def hit(o,T,P,R,limit):
    d=T.to_3x3()@R
    h,p,*_=o.ray_cast(T@P,d.normalized(),distance=d.length*limit)
    return o.matrix_world@p if h else None
def proof(localx,localz,direction):
    P=gT@Vector((localx,-direction*24,localz));R=gT.to_3x3()@Vector((0,direction,0))
    return [o.name for o,T in oI if hit(o,T,P,R,55) is not None]
for direction in [-1,1]:
    for mz in [2.5,5.3,14.1,22.4,29.7,36.1,42.1,47.2,52.0,56.4,58.3,61.5,64.1,67.2,69.06]:
        assert not proof(0,mz,direction),(direction,mz,proof(0,mz,direction))
    assert proof(0,73.6,direction)
    assert proof(15.7,37.2,direction)
    for Z,w,u in a['nineEaveProfile']:
        X=(w+u)*.5
        assert not proof(X,Z+.11,direction),(Z,X,'crest closed')
        assert proof(X,Z-1.26,direction),(Z,X,'lower flank open')
mx=max((o.matrix_world@v.co).z for o in t.objects for v in o.data.vertices)
assert abs((mx-z)*1000-82.)<.005,(mx-z)*1000
p=g.objects.get('GyeongjuTower terrain fitted pad · packed DSM rim')
b=BVHTree.FromPolygons(s['v'],s['f'],all_triangles=True)
x0,y0,x1,y1=a['terrainCutWorldXZ'];e=[]
for v in p.data.vertices:
    P=p.matrix_world@v.co
    if min(abs(P.x-x0),abs(P.x-x1),abs(P.y+y0),abs(P.y+y1))>1.2e-6:continue
    q=b.ray_cast((P.x*1000-E,P.y*1000-N,450),(0,0,-1),700)[0]
    assert q
    e.append(abs(q.z-P.z*1000))
assert len(e)>270 and max(e)<.006,(len(e),max(e))
tris=0
for o in D.objects:o.data.calc_loop_triangles();tris+=len(o.data.loop_triangles)
assert tris<94000
print('TOWER BLENDER QA PASS',json.dumps({'modelHeightM':(mx-z)*1000,'throughAxisRaysOpen':30,'eavePairRays':36,'rimVertexSamples':len(e),'maxRimToPackedDsmM':max(e),'objects':len(D.objects),'triangles':tris}))
