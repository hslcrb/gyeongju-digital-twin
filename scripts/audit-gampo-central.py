"""Audit pinned Songtae bridge candidate and nearby road surfaces in exact GLBs."""
import sys,json,math,gzip
from pathlib import Path
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
repo,src,out=map(Path,sys.argv[sys.argv.index('--')+1:])
d=json.load(gzip.open(repo/'data/road-detail.osm.odbl.json.gz'))
ids={1499253494,1499253493,182033522,1499891733,1499891735}
ways={i:[t,p] for i,t,p in d['ways'] if i in ids}
p,q=map(Vector,ways[1499253494][1][0]); v=(q-p).normalized(); n=Vector((-v.y,v.x))
mid=(p+q)/2
def gather(o):
    vs=[1000*(o.matrix_world@v.co) for v in o.data.vertices]
    o.data.calc_loop_triangles()
    fs=[]
    for f in o.data.loop_triangles:
        a,b,c=(vs[i] for i in f.vertices)
        med=(a+b+c)/3
        if abs(med.x-mid.x)<150 and abs(med.y-mid.y)<150:
            fs.append(tuple(f.vertices))
    return vs,fs
data={}
bridge_faces=[]
for fn in ['gyeongju','gampo','gampo-corridor','road-network-southeast','road-detail']:
    before=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=str((src/(fn+'.glb')).resolve()))
    current=set(bpy.data.objects)-before
    for o in sorted(current,key=lambda x:x.name):
        if o.type!='MESH':continue
        vs,fs=gather(o)
        if not fs:continue
        if o.name.startswith('DeckEdge_Bridge'):
            for f in o.data.loop_triangles:
                pts=[vs[i] for i in f.vertices]
                st=[[(v_.xy-mid).dot(v),(v_.xy-mid).dot(n),v_.z] for v_ in pts]
                if all(abs(x)<13 and abs(y)<6 for x,y,z in st):
                    bridge_faces.append([f.index,list(f.vertices),st])
        data[fn+':'+o.name]=BVHTree.FromPolygons(vs,fs,all_triangles=True),len(fs)
    for o in current:bpy.data.objects.remove(o,do_unlink=True)
    bpy.ops.outliner.orphans_purge(do_recursive=True)
rows=[]
for along in range(-35,41):
    for cross in (0,-3,-1,1,3):
        t=mid+along*v+cross*n
        intersections={}
        for k,(b,len_) in data.items():
            h=b.ray_cast((t.x,t.y,3000),(0,0,-1),4000)
            if h[0] is not None:intersections[k]=[h[0].z,h[2]]
        rows.append(dict(along=along,cross=cross,xy=list(t),hits=intersections))
out.write_text(json.dumps(dict(bridgeWay=1499253494,ways=ways,middle=list(mid),bridgeFaces=bridge_faces,axis=list(v),sources={k:l for k,(_,l) in data.items()},rows=rows)))
print('GAMPO CENTRAL',list(mid), [(k,n) for k,(_,n) in data.items()])
