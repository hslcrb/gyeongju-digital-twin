"""Aerial-verified subset, physically draped on the already-published continuous grade."""
import bpy,math,sys,os,json
from pathlib import Path
from mathutils import Vector
if 'BLENDER_VENDOR' in os.environ:sys.path.insert(0,os.environ['BLENDER_VENDOR'])
from shapely.geometry import Polygon,Point
from shapely import constrained_delaunay_triangles
from shapely.ops import unary_union
plan,source,out=map(Path,sys.argv[sys.argv.index('--')+1:]);out.mkdir(exist_ok=True,parents=True)
D=json.loads(plan.read_text());C=json.loads(source.read_text());P=Polygon(D['polygon']);Q=Polygon(D['visibleEarthUnclosedAuditPolygon'])
assert P.is_valid and Q.is_valid and Q.covers(P)
grade,=[v for v in C['local'] if v['k']=='grade']
def projected(k):
 f=[]
 for s in C['local']:
  if s['k']!=k:continue
  for t in s['f']:
   q=Polygon([s['v'][i][:2] for i in t])
   if q.is_valid and q.area>1e-8:f.append(q)
 return unary_union(f)
B=projected('existing');R=projected('road')
assert P.distance(B)>7.5 and P.distance(R)>45
assert Q.intersection(B).area>1000
assert P.intersection(B).area==P.intersection(R).area==0
bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene
C0=bpy.data.collections.new('Partial north earth playing field only');scene.collection.children.link(C0)
V=[];F=[];color=[];sourcefaces=[];areas=0
cx,cy=P.centroid.x,P.centroid.y
def interp(a,b,c,x,y):
 ux,uy=b[0]-a[0],b[1]-a[1];vx,vy=c[0]-a[0],c[1]-a[1]
 det=ux*vy-uy*vx
 s=((x-a[0])*vy-(y-a[1])*vx)/det;t=(ux*(y-a[1])-uy*(x-a[0]))/det
 return [1-s-t,s,t]
def smooth(t):
 t=max(0,min(1,t));return t*t*(3.-2*t)
for f in grade['f']:
 gs=[grade['v'][i] for i in f];geom=Polygon([v[:2] for v in gs])
 if not geom.is_valid or geom.area<1e-8:continue
 ring=geom.intersection(P)
 if ring.area<1e-9:continue
 sourcefaces.append(f);areas+=ring.area
 for sub in constrained_delaunay_triangles(ring).geoms:
  n=len(V);pts=list(sub.exterior.coords)[:3]
  if (pts[1][0]-pts[0][0])*(pts[2][1]-pts[0][1])<(pts[1][1]-pts[0][1])*(pts[2][0]-pts[0][0]):pts.reverse()
  for x,y in pts:
   w=interp(*gs,x,y);h=sum(v[2]*u for v,u in zip(gs,w))
   base=[sum(grade['colors'][i][k]*u for i,u in zip(f,w)) for k in range(3)]
   gain=smooth(P.boundary.distance(Point(x,y))/3.1)
   variation=.029*math.sin(1.72*x+.79*y)+.021*math.sin(.31*x-.38*y)
   earth=(.362+variation,.242+variation*.8,.128+variation*.54)
   color.append(tuple(v+(e-v)*gain for v,e in zip(base,earth)))
   V.append(((x-cx)*.001,(y-cy)*.001,(h+.017)*.001))
  F.append((n,n+1,n+2))
assert abs(areas-P.area)<.001
def mat(name,c,vc=None):
 m=bpy.data.materials.new(name);m.use_nodes=True;m.diffuse_color=(*c,1.0)
 nt=m.node_tree;bs=nt.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(*c,1.);bs.inputs['Roughness'].default_value=.92
 if vc:
  attr=nt.nodes.new('ShaderNodeVertexColor');attr.layer_name=vc;nt.links.new(attr.outputs['Color'],bs.inputs['Base Color'])
 return m
def mesh(name,V,F,materials,coll,cols=None):
 me=bpy.data.meshes.new(name);me.from_pydata(V,[],F);me.update()
 o=bpy.data.objects.new(name,me);coll.objects.link(o)
 for m in materials:me.materials.append(m)
 if cols:
  vals=me.color_attributes.new(name='EarthVertex',type='FLOAT_COLOR',domain='POINT')
  for dst,src in zip(vals.data,cols):dst.color=(*src,1.0)
 return o
o=mesh('Geunhwa_Public_Earthen_Field_Inset',V,F,[mat('Aerial appearance only, estimated earth colour',(.35,.25,.12),'EarthVertex')],C0,color)
o.location=(cx*.001,cy*.001,0);o['scope']=D['scope'];o['approximateAreaM2']=P.area
scene['scope']='Positive georeferenced subset only. Original school and roads unmodified.'
bpy.ops.wm.save_as_mainfile(filepath=str(out/'geunhwa-earth-field.blend'),compress=True)
o.select_set(True);bpy.context.view_layer.objects.active=o
bpy.ops.export_scene.gltf(filepath=str(out/'geunhwa-earth-field-raw.glb'),export_format='GLB',use_selection=True,export_extras=True)
Q0=bpy.data.collections.new('Current source triangles for before/after only');scene.collection.children.link(Q0)
groundmat=mat('Actual background terrain shade',(.26,.27,.20),'EarthVertex')
othermat=mat('Existing local published geometry (QA color)',(.51,.44,.40));roadmat=mat('Existing road (QA color)',(.115,.119,.12))
for q in C['local']:
 if q['k']=='base' or q['asset']=='education-exteriors.glb':continue
 mesh('QA '+q['name'],[[x*.001,y*.001,z*.001] for x,y,z in q['v']],q['f'],
  [{'grade':groundmat,'existing':othermat,'road':roadmat}[q['k']]],Q0,q['colors'] if q['k']=='grade' else None)
scene.world=bpy.data.worlds.new('Observer daylight');scene.world.use_nodes=True
scene.world.node_tree.nodes.get('Background').inputs[0].default_value=(.58,.68,.79,1)
scene.world.node_tree.nodes.get('Background').inputs[1].default_value=.72
bpy.ops.object.light_add(type='SUN');sun=bpy.context.object;sun.rotation_euler=(.44,-.41,-.6);sun.data.energy=2.15;sun.data.angle=.20
bpy.ops.object.camera_add();cam=bpy.context.object;scene.camera=cam
cz=sum(q[2] for q in V)/len(V);cam.location=(cx*.001+.062,cy*.001+.072,cz+.070)
target=Vector((cx*.001-.012,cy*.001-.012,cz+.001));cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.lens=49;cam.data.clip_start=.0001;cam.data.clip_end=1
scene.render.engine='CYCLES';scene.cycles.samples=19;scene.cycles.use_denoising=False
scene.render.resolution_x=1000;scene.render.resolution_y=650;scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=92
res=dict(earthenInsetAreaM2=P.area,widerVisibleAuditAreaM2=Q.area,buildingOverlapM2=P.intersection(B).area,fullObservedOverlapM2=Q.intersection(B).area,
 roadOverlapM2=P.intersection(R).area,insetDistanceToRoadM=P.distance(R),insetDistanceToBuildingM=P.distance(B),surfaceOffsetM=.017,gradeTriangles=len(sourcefaces),insetTriangles=len(F),minY=min(v[2] for v in V),maxY=max(v[2] for v in V),assetSeal=C['scanned'])
(out/'geunhwa-earth-field-fit.json').write_text(json.dumps(res,indent=2)+'\n')
for label in ['before','after']:
 o.hide_render=label=='before';scene.render.filepath=str(out/('geunhwa-earth-field-'+label+'.jpg'));bpy.ops.render.render(write_still=True)
