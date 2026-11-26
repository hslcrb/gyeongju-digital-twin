"""Render the real decoded before/after local and regional mesh attributes, same camera and light."""
import bpy,json,sys,math
from pathlib import Path
from mathutils import Vector
A=sys.argv[sys.argv.index('--')+1:]
D=json.loads(Path(A[0]).read_text());O=Path(A[1]);O.mkdir(exist_ok=True,parents=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene
RECT=D['rect'];XC=10.920;ZC=RECT[1];Y0=.528
def pos(p):return ((p[0]-XC)*1000,-(p[2]-ZC)*1000,(p[1]-Y0)*1000)
def normal(p):return (p[0],-p[2],p[1])
def addGeo(name,data,clipNorth=False):
 shape=data['vertices'];color=data['color'];norm=data['norm']
 V=[];C=[];N=[];F=[];seen={}
 def push(p,c,n):
  key=(tuple(p),tuple(c),tuple(n))
  if key not in seen:
   seen[key]=len(V);V.append(pos(p));C.append(c);N.append(Vector(normal(n)).normalized())
  return seen[key]
 def lerp(A,B,t):return [list((1-t)*a+t*b for a,b in zip(U,V)) for U,V in zip(A,B)]
 for tr in data['tri']:
  points=[shape[i] for i in tr]
  if all(p[0]<XC-.056 for p in points) or all(p[0]>XC+.056 for p in points) or all(p[2]<ZC-.038 for p in points) or all(p[2]>ZC+.038 for p in points):continue
  P=[(shape[i],color[i],norm[i]) for i in tr]
  if clipNorth:
   Q=[];a=P[-1];ina=a[0][2]<=ZC
   for b in P:
    inb=b[0][2]<=ZC
    if ina!=inb:Q.append(lerp(a,b,(ZC-a[0][2])/(b[0][2]-a[0][2])))
    if inb:Q.append(b)
    a,ina=b,inb
   P=Q
  if len(P)<3:continue
  I=[push(*tri) for tri in P]
  F.extend([(I[0],I[i],I[i+1]) for i in range(1,len(I)-1) if len({I[0],I[i],I[i+1]})==3])
 m=bpy.data.meshes.new(name);m.from_pydata(V,[],F);m.update();ob=bpy.data.objects.new(name,m);S.collection.objects.link(ob)
 for p in m.polygons:p.use_smooth=True
 vc=m.color_attributes.new(name='Exact decoded linear RGB',type='FLOAT_COLOR',domain='POINT')
 for i,c in enumerate(C):vc.data[i].color=(*c,1)
 m.normals_split_custom_set_from_vertices(N)
 mat=bpy.data.materials.new(name+' · packed values');mat.use_nodes=True;nodes=mat.node_tree.nodes
 n=nodes.new('ShaderNodeVertexColor');n.layer_name=vc.name;sh=nodes.get('Principled BSDF')
 sh.inputs['Roughness'].default_value=data['roughness'];mat.node_tree.links.new(n.outputs['Color'],sh.inputs['Base Color'])
 m.materials.append(mat);return ob
O0=addGeo('A · 기존 불국사 상세 지면',D['old'])
O1=addGeo('B · 이음 매칭된 불국사 상세 지면',D['new'])
regional=addGeo('같은 경주 광역 지면 · 동일 런타임 접합면',D['rg'],True)
O1.hide_render=True;O1.hide_set(True)
cam=bpy.data.objects.new('고정 북쪽 접합 검수 카메라',bpy.data.cameras.new('고정 북쪽 접합 검수 카메라'));S.collection.objects.link(cam)
p=(1,-21.6,44);target=(0,-1.4,-3.1)
cam.location=p;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';cam.data.ortho_scale=58;S.camera=cam
sun=bpy.data.objects.new('동일 낮은 사광',bpy.data.lights.new('동일 낮은 사광','SUN'));S.collection.objects.link(sun)
sun.data.energy=2.3;sun.data.angle=math.radians(2.2);sun.rotation_euler=Vector((-.57,.70,-.43)).to_track_quat('-Z','Y').to_euler()
W=bpy.data.worlds.new('동일 중성 배경');W.use_nodes=True;W.node_tree.nodes['Background'].inputs[0].default_value=(.66,.736,.82,1);W.node_tree.nodes['Background'].inputs[1].default_value=.23;S.world=W
S.render.engine='CYCLES';S.cycles.samples=36;S.cycles.use_denoising=False;S.cycles.seed=12344;S.cycles.use_animated_seed=False
S.render.resolution_x=1080;S.render.resolution_y=740;S.render.resolution_percentage=100
S.render.image_settings.file_format='JPEG';S.render.image_settings.quality=94;S.view_settings.view_transform='AgX';S.view_settings.exposure=0
S['scope']='Decoded terrain only, trees and temple are intentionally not displayed in this diagnostic studio. The actual deliverable does not touch them.'
S['comparison']='Switch A and B visibility; regional object, positions, topology, camera, lighting and material stay fixed.'
S['worldSampleOriginKilometers']=[XC,Y0,ZC]
# Project actual shoulder sites on either side for a reproducible render comparison.
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view
bpy.context.view_layer.update()
BV0=BVHTree.FromPolygons([v.co for v in O0.data.vertices],[list(p.vertices) for p in O0.data.polygons],all_triangles=True)
BVR=BVHTree.FromPolygons([v.co for v in regional.data.vertices],[list(p.vertices) for p in regional.data.polygons],all_triangles=True)
px=[]
for i in range(25):
 x=-23+46*i/24; pair=[]
 for foliage,b in [(-.62,BV0),(.62,BVR)]:
  h=b.ray_cast(Vector((x,foliage,300)),Vector((0,0,-1)))[0];assert h
  p=world_to_camera_view(S,cam,h)
  assert .04<p.x<.96 and .10<p.y<.90
  pair.append([p.x*S.render.resolution_x,(1-p.y)*S.render.resolution_y])
 px.append(pair)
(O/'diagnostic-pixels.json').write_text(json.dumps(px)+'\n')
bpy.ops.wm.save_as_mainfile(filepath=str((O/'bulguksa-terrain-seam-review.blend').resolve()),compress=True)
for tag,ob in [('before',O0),('after',O1)]:
 for q in (O0,O1):q.hide_render=(q!=ob);q.hide_set(q!=ob)
 S.render.filepath=str((O/('bulguksa-seam-'+tag+'.jpg')).resolve())
 bpy.ops.render.render(write_still=True)
