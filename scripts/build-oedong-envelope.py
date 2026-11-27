"""Exact mapped plan + OSM-tagged envelope only. Blender proof shares the same camera/lighting."""
import bpy,sys,math,json,os,statistics
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import tessellate_polygon
if 'BLENDER_VENDOR' in os.environ:sys.path.insert(0,os.environ['BLENDER_VENDOR'])
from shapely.geometry import Polygon,Point
from shapely.ops import unary_union
plan,context,destination=map(Path,sys.argv[sys.argv.index('--')+1:sys.argv.index('--')+4]);destination.mkdir(exist_ok=True,parents=True)
D=json.loads(plan.read_text());C=json.loads(context.read_text())
land,= [v for v in C['geometry'] if v['kind']=='terrain']
A=D['anchor'];P=Polygon(D['footprint']);assert P.is_valid and P.area>1
ground=BVHTree.FromPolygons(list(map(Vector,land['v'])),land['f'],all_triangles=True)
def elev(xy):
 hit=ground.ray_cast(Vector((*xy,900)),Vector((0,0,-1)))[0]
 if hit is None:raise ValueError('No active regional mesh below '+str(xy))
 return hit.z
bounds=P.bounds;c=P.representative_point()
spot=[(x,y) for x in range(math.floor(bounds[0]),math.ceil(bounds[2]),2) for y in range(math.floor(bounds[1]),math.ceil(bounds[3]),2) if P.contains(Point(x,y))]
base=statistics.median(map(elev,spot));H=D['taggedHeightMetres'];assert H==15
ring=list(P.exterior.coords)[:-1];area=sum(x*b-y*a for (x,y),(a,b) in zip(ring,ring[1:]+ring[:1]))
if area<0:ring.reverse()
skin=[]
for v,q in zip(ring,ring[1:]+ring[:1]):
 n=math.ceil(math.dist(v,q)/.55)
 skin.extend(tuple(v[k]+(q[k]-v[k])*i/n for k in (0,1)) for i in range(n))
Zr=base+H
clearance=1e20;foot=min(map(elev,[*skin,*spot]))-.18
for i,(p,q) in enumerate(zip(skin,skin[1:]+skin[:1])):
 for t in [.25,.50,.75]:
  xy=[p[k]+(q[k]-p[k])*t for k in (0,1)]
  clearance=min(clearance,elev(xy)-foot)
assert clearance>.10
nearestRoad=nearestOther=None
for kind in ('road','other'):
 t=[]
 for s in C['geometry']:
  if s['kind']!=kind:continue
  for f in s['f']:
   q=Polygon([s['v'][i][:2] for i in f])
   if q.is_valid and q.area>.00001:t.append(q)
 d=unary_union(t)
 if t:
  assert P.intersection(d).area<1e-7,(kind,P.intersection(d).area)
  if kind=='road':nearestRoad=P.distance(d)
  else:nearestOther=P.distance(d)
assert nearestRoad is not None and nearestRoad>1
bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene
def coll(n):
 c=bpy.data.collections.new(n);scene.collection.children.link(c);return c
unit=coll('01 · OSM w845876438 / mapped envelope only')
qa=coll('90 · Existing world cutout / QA only')
def mat(n,rgb):
 m=bpy.data.materials.new(n);m.use_nodes=True;m.diffuse_color=(*rgb,1)
 bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(*rgb,1);bs.inputs['Roughness'].default_value=.92
 return m
wall=mat('cement_block tag · neutral unverified finish',(.43,.429,.403))
roof=mat('roof:colour=green · illustrative palette',(.054,.205,.098))
def obj(n,v,f,m,c,xform=None):
 me=bpy.data.meshes.new(n);me.from_pydata(v,[],f);me.update()
 ob=bpy.data.objects.new(n,me);c.objects.link(ob)
 for k in m:me.materials.append(k)
 if xform:ob.location=xform
 return ob
n=len(ring)
# Solid but completely buried closure. Its grade is strictly below all
# sampled terrain. Keep exact 22-ring boundary at both planes, no T joints.
pts=[Vector((x*.001,y*.001,H*.001)) for x,y in ring]
v=[(x*.001,y*.001,(foot-base)*.001) for x,y in ring]+pts
f=[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
cap=[tuple(tri) for tri in tessellate_polygon([pts])]
rfaces=[tuple(n+i for i in tri) for tri in cap]
o=obj('Seongu_OSM845876438_Envelope',v,f+[tri[::-1] for tri in cap]+rfaces,[wall,roof],unit,(A[0]*.001,A[1]*.001,base*.001))
for face in o.data.polygons:
 if face.index>=n+len(cap):face.material_index=1
assert all(face.normal.z>0 for face in list(o.data.polygons)[n+len(cap):])
import bmesh
bm=bmesh.new();bm.from_mesh(o.data)
assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0
bm.free()
for k,v in {'osmWay':D['osmWay'],'snapshot':D['snapshot'],'buildingLevelsTag':D['levels'],'heightTagM':H,'scope':D['scope'],'materialTag':D['tags']['building:material'],'roofColorTag':D['tags']['roof:colour']}.items():o[k]=v
scene['source_license']=D['license'];scene['purpose']='OSM exterior-envelope GIS pilot, no facade reconstruction'
# Save a single focused source with actual in-world origin and no QA/environment dependencies.
bpy.ops.wm.save_as_mainfile(filepath=str((destination/'oedong-seongu-envelope.blend').resolve()),compress=True)
o.select_set(True);bpy.context.view_layer.objects.active=o
bpy.ops.export_scene.gltf(filepath=str((destination/'oedong-seongu-envelope-raw.glb').resolve()),export_format='GLB',use_selection=True,export_extras=True)
earth=mat('QA existing DSM muted colour',(.28,.321,.193));asphalt=mat('QA actual road triangles',(.12,.123,.123));other=mat('QA nearby proxy triangles',(.43,.42,.33))
roadCanonical=any(g['asset']=='road-network-southeast.glb' and g['kind']=='road' for g in C['geometry'])
for g in C['geometry']:
 if roadCanonical and g['asset']=='gyeongju.glb' and g['kind']=='road':continue
 obj('QA '+g['node'],[[(A[0]+x)*.001,(A[1]+y)*.001,z*.001] for x,y,z in g['v']],g['f'],[{'terrain':earth,'road':asphalt,'other':other}[g['kind']]],qa)
def rig(n,d):
 ob=bpy.data.objects.new(n,d);qa.objects.link(ob);return ob
wo=bpy.data.worlds.new('Same diffuse daylight');wo.use_nodes=True
wo.node_tree.nodes.get('Background').inputs[0].default_value=(.62,.72,.85,1);wo.node_tree.nodes.get('Background').inputs[1].default_value=.65;scene.world=wo
sun=rig('Fixed day',bpy.data.lights.new('Fixed day','SUN'));sun.data.energy=2.1;sun.data.angle=.12;sun.rotation_euler=(.48,-.34,-.65)
cam=rig('Fixed context camera',bpy.data.cameras.new('Fixed context camera'));cam.location=((A[0]-54)*.001,(A[1]-77)*.001,(base+59)*.001)
target=Vector((A[0]*.001,A[1]*.001,(base+3.5)*.001));cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.clip_start=.0001;cam.data.clip_end=10;cam.data.lens=47;scene.camera=cam
scene.render.engine='CYCLES';scene.cycles.samples=24;scene.cycles.use_denoising=False
scene.render.resolution_x=1000;scene.render.resolution_y=644;scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=92
metrics=dict(footprintPlanAreaM2=P.area,vertices=len(ring),terrainHeightM=[min(map(elev,spot)),base,max(map(elev,spot))],groundProbeCount=len(spot),foundationRayCount=3*len(skin),minBurialM=clearance,roadNearestM=nearestRoad,roadOverlapM2=0,otherGeometryOverlapM2=0,nearestOtherGeometryInWindowM=nearestOther,reviewedAssets=C['actual'],sourceAssetsScanned=C['scanned'],unparsedAssets=C['unsupported'],roofTriangles=len(rfaces),bottomClosureWorldM=foot,roofTopWorldM=Zr,streetWorldTarget=[*A,base+H*.5])
(destination/'oedong-seongu-envelope-fit.json').write_text(json.dumps(metrics,indent=2)+'\n')
for label in ['before','after']:
 o.hide_render=label=='before';scene.render.filepath=str((destination/f'oedong-seongu-envelope-{label}.jpg').resolve());bpy.ops.render.render(write_still=True)
