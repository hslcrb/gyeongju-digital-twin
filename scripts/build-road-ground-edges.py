"""Proof geometry: add grounded erosion shoulders beside verified exact road edges."""
import argparse, collections, gzip, hashlib, json, math, os, runpy, sys
from pathlib import Path
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
if os.environ.get("BLENDER_VENDOR"):sys.path.insert(0,os.environ["BLENDER_VENDOR"])
from shapely.geometry import Polygon
from shapely.strtree import STRtree

args=argparse.ArgumentParser(description=__doc__)
for key in ('repo','decoded','out'): args.add_argument(key,type=Path)
a=args.parse_args(sys.argv[sys.argv.index('--')+1:])
repo=a.repo.resolve(); decoded=a.decoded.resolve(); out=a.out.resolve();out.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
helpers=runpy.run_path(str(repo/'scripts/road-ground.py'))
ground=helpers['make_level'](decoded,repo/'src/world-ground.json',lambda *_:float('nan'))
down=Vector((0,0,-1))
# Rural, non-urban working candidates in the road catalogue. No side infrastructure
# type is inferred from a highway class or used to adjust an existing deck.
pinned={'14','31','904','929','945'}
weights={'primary':12.5,'secondary':10.,'tertiary':7.}
srcpath=repo/'data/road-detail.osm.odbl.json.gz'
src=json.loads(gzip.decompress(srcpath.read_bytes()))
grid=collections.defaultdict(list)
def add_seg(p,q,d):
    cells=(range(math.floor((min(p[0],q[0])-40)/70),math.floor((max(p[0],q[0])+40)/70)+1),
           range(math.floor((min(p[1],q[1])-40)/70),math.floor((max(p[1],q[1])+40)/70)+1))
    for i in cells[0]:
        for j in cells[1]:grid[i,j].append((p,q,d))
for oid,t,parts in src['ways']:
    for ps in parts:
        kind=t['highway']
        public=(kind in weights and t.get('ref') in pinned and t.get('access','yes') in ('yes','permissive','public')
                and t.get('layer','0')=='0' and t.get('tunnel','no')=='no' and t.get('bridge','no')=='no'
                and t.get('sidewalk','no')=='no' and t.get('junction') is None)
        w=weights.get(kind,0.)
        if public:
            try:w=float(t.get('width',w))
            except ValueError:public=False
        for p,q in zip(ps,ps[1:]):
            if math.dist(p,q)>.10:add_seg(p,q,(oid,t.get('ref'),w,public))

def match_edge(p,q):
    mid=(p+q)*.5
    if not (15000<mid.x<26500 and -17000<mid.y<-3500):return
    axis=(q-p); length=axis.xy.length
    if length<1.15 or length>33:return
    cand=[];blocked=[]
    for m,n,(oid,ref,w,ok) in grid.get((math.floor(mid.x/70),math.floor(mid.y/70)),()):
        d=Vector((n[0]-m[0],n[1]-m[1]))
        r=mid.xy-Vector(m);u=r.dot(d)/d.length_squared
        dist=(r-min(1,max(0,u))*d).length
        if dist<2.5 and not ok:return
        if ok and 0.025<u<.975 and abs(dist-w/2)<.65 and abs(d.dot(axis.xy)/(d.length*length))>.98:
            cand.append((abs(dist-w/2),oid,ref))
    if not cand or len({x[1] for x in cand})!=1:return
    return min(cand)[1:]

files=['road-network-'+x+'.glb' for x in ('central','northeast','northwest','southeast','southwest')]
files+=['gyeongju.glb','gampo.glb','city-detail.glb','gampo-corridor.glb','road-streetscape.glb','road-detail.glb','gyeongju-expressways.glb']
sha=lambda path:hashlib.file_digest(path.open('rb'),'sha256').hexdigest()
digests={f:sha(repo/'assets'/f) for f in files}
allverts=[]; alltris=[];edges=[]
for name in files:
    if name=='road-detail.glb':continue
    before=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=str(decoded/name))
    added=set(bpy.data.objects)-before
    for o in sorted(added,key=lambda x:x.name):
        if o.type!='MESH' or 'DSM' in o.name or o.name.startswith('terrain'):continue
        vs=[1000*(o.matrix_world@v.co) for v in o.data.vertices]
        o.data.calc_loop_triangles()
        groups=collections.defaultdict(list)
        for f in o.data.loop_triangles:
            ids=tuple(f.vertices)
            ps=[vs[i] for i in ids]
            if min(p.x for p in ps)>26545 or max(p.x for p in ps)<14955 or min(p.y for p in ps)>-3455 or max(p.y for p in ps)<-17045:continue
            tri=tuple(len(allverts)+i for i in range(3))
            allverts.extend(ps);alltris.append(tri)
            if name!='road-network-southeast.glb' or not o.name.startswith('Surface_Public_Asphalt'):continue
            # Meshopt and GLTF may split vertices for reasons unrelated to topology.
            key=lambda p:tuple(round(x,3) for x in p)
            for i,j,k in ((0,1,2),(1,2,0),(2,0,1)):
                p,q,r=ps[i],ps[j],ps[k]
                groups[tuple(sorted((key(p),key(q))))].append((p,q,r))
        edges.extend((v[0],o.name) for v in groups.values() if len(v)==1)
    for o in added:bpy.data.objects.remove(o,do_unlink=True)
    bpy.ops.outliner.orphans_purge(do_recursive=True)
if not alltris or not edges:raise RuntimeError('actual host or blocking layers absent')
roads=BVHTree.FromPolygons(allverts,alltris,all_triangles=True)
covers=[]
for tri in alltris:
    poly=Polygon([(allverts[k].x,allverts[k].y) for k in tri])
    if poly.is_valid and poly.area>.00001:covers.append(poly)
index=STRtree(covers)
def hit(x,y):return roads.ray_cast((x,y,3000),down,4000)[0]
def move(p,outward,d):return p.x+outward.x*d,p.y+outward.y*d
stats=collections.Counter(edges=len(edges)); selected=[]; caps=[]
for (p,q,r),mesh in edges:
    tag=match_edge(p,q)
    if not tag:continue
    stats['matched']+=1
    d=(q-p).xy.normalized(); n=Vector((-d.y,d.x))
    if (r-p).xy.dot(n)>0:n=-n
    length=(q-p).xy.length
    # Leave a tapered end rather than produce open ends on excluded road joins.
    # There is no geometry in the swept road interior.
    rows=[]; probes=0
    for i in range(math.ceil(length/.65)+1):
        s=i/math.ceil(length/.65)
        v=p.lerp(q,s)
        ext=move(v,n,1.10)
        g=ground(*ext); edgeground=ground(v.x,v.y)
        inside=hit(*move(v,n,-.13))
        if not math.isfinite(g+edgeground) or not inside or abs(inside.z-v.z)>.12:
            break
        if not .13<=v.z-g<=.92 or abs(v.z-edgeground)>.92:break
        if any(hit(*move(v,n,t)) is not None for t in (.071,.36,.70,1.08)):break
        # Asphalt fascia is thin; the graded aggregate behind it reaches terrain.
        x0,y0=v.x,v.y;x1,y1=move(v,n,.16)
        if any(not math.isfinite(ground(*move(v,n,t))) for t in (.07,.31,.58,.85)):break
        rows.append(((x0,y0,v.z),(x1,y1,max(g+.08,v.z-.16)),(*ext,g-.032)))
        probes+=4
    if len(rows)!=math.ceil(length/.65)+1:stats['mismatch_or_overlapping_ground']+=1;continue
    # AT-EDGE numerics: test the real whole exterior footprint, except the
    # 25 mm numerical tolerance at the shared packed seam.
    shape=Polygon([move(p,n,.025),move(q,n,.025),move(q,n,1.10),move(p,n,1.10)])
    if any(covers[int(k)].intersection(shape).area>.0001 for k in index.query(shape,predicate='intersects')):
        stats['continuous_projection_overlap']+=1;continue
    selected.append(dict(way=tag[0],route=tag[1],source=mesh,metres=length,checks=probes,rows=rows))
if not selected:raise RuntimeError('no independently verified edge')
print('edge audit',stats,'selected',len(selected),'runs',collections.Counter(v['route'] for v in selected))
out_hash=sha(srcpath)
print('grounded edge metres',sum(r['metres'] for r in selected))
(out/'road-ground-edges.fit.json').write_text(json.dumps({'roadSha256':digests,'sourceSha256':out_hash,'statistics':dict(stats),'edges':selected},separators=(',',':')))
blue=(.094,.085,.068,1)
dirt=(.149,.116,.073,1)
def mat(name,color):
    m=bpy.data.materials.new(name);m.diffuse_color=color;m.use_nodes=True
    bs=m.node_tree.nodes.get('Principled BSDF')
    bs.inputs['Base Color'].default_value=color;bs.inputs['Roughness'].default_value=.94
    return m
am,bm=mat('Muted mineral asphalt edge',blue),mat('Graded soil and aggregate',dirt)
vs=[];fs=[];mis=[]
for run in selected:
    rows=run['rows']; start=len(vs)
    for row in rows:vs.extend([tuple(x*.001 for x in p) for p in row])
    d=Vector(rows[-1][0])-Vector(rows[0][0]);outward=Vector(rows[0][-1])-Vector(rows[0][0])
    flip=d.cross(outward).z<0
    for j in range(len(rows)-1):
        k=start+3*j
        for m,f in enumerate(((k,k+3,k+4,k+1),(k+1,k+4,k+5,k+2))):
            fs.append(f[::-1] if flip else f);mis.append(m)
mesh=bpy.data.meshes.new('Road profile and graded toe')
mesh.from_pydata(vs,[],fs);mesh.update()
mesh.materials.append(am); mesh.materials.append(bm)
for f,i in zip(mesh.polygons,mis):f.material_index=i
ob=bpy.data.objects.new('Southeast_Road_Grounded_Edges',mesh);bpy.context.collection.objects.link(ob)
bpy.ops.wm.save_as_mainfile(filepath=str(out/'road-ground-edges.blend'))
bpy.ops.export_scene.gltf(filepath=str(out/'road-ground-edges-raw.glb'),export_format='GLB')
