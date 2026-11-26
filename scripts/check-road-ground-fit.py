"""Sample actual road faces against visible editable terrain using BVH."""
import bpy,sys,json
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from collections import defaultdict
bpy.ops.wm.open_mainfile(filepath=sys.argv[sys.argv.index('--')+1])
def tree(objs):
    verts=[]; faces=[]
    for o in objs:
        ii=len(verts); verts.extend(o.matrix_world@v.co for v in o.data.vertices)
        faces.extend(tuple(ii+i for i in p.vertices) for p in o.data.polygons)
    return BVHTree.FromPolygons(verts,faces)
col=bpy.data.collections
terrains=[
    tree([o for o in col['City · gyeongju'].objects if 'DSM' in o.name]),
    tree([o for o in col['City · gampo'].objects if 'DSM' in o.name]),
    tree([o for o in col['City · city-detail'].objects if o.name.startswith('terrain')]),
    tree(list(col['City · local terrain joins'].objects)),
]
top=Vector((0,0,-1))
r=defaultdict(lambda:[0,0,0,1000.,-1000.]); worst=[]
for coll in col:
    if not coll.name.startswith('City · road-network-'):continue
    for o in sorted(coll.objects,key=lambda o:o.name):
        if o.type!="MESH" or not o.name.startswith("Surface_"):continue
        vs=[o.matrix_world@v.co for v in o.data.vertices]
        for p in list(o.data.polygons)[::9]:
            co=sum((vs[i] for i in p.vertices),Vector())/len(p.vertices)
            ref=Vector((co.x,co.y,3000))
            zs=[c.z for t in terrains if (c:=t.ray_cast(ref,top,4000)[0]) is not None]
            if not zs:continue
            d=co.z-max(zs); v=r[coll.name]
            v[0]+=1; v[1]+=d<-.04; v[2]+=abs(d)<.10;v[3]=min(d,v[3]);v[4]=max(d,v[4])
            if d < -2:worst.append((round(d,2),round(co.x,1),round(co.y,1)))
print('ROAD_AUDIT',json.dumps(r,ensure_ascii=False),sorted(worst)[:10])
assert sum(q[0] for q in r.values()) > 60000, 'terrain hits must cover the city, not just detail patches'
assert sum(q[1] for q in r.values())/sum(q[0] for q in r.values()) < .005, 'road faces are buried under rendered terrain'
