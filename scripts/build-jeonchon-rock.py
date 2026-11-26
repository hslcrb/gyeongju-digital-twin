"""Three closed naturally exposed rock bodies, resting on unmodified regional DSM."""
import sys,os,json,math
from pathlib import Path
import bpy
from mathutils import Vector
from mathutils.noise import fractal
from mathutils.bvhtree import BVHTree
sys.path.insert(0,os.environ['BLENDER_VENDOR'])
from shapely.geometry import Point,Polygon,box
from shapely import constrained_delaunay_triangles
from collections import Counter
P,R,O=map(Path,sys.argv[sys.argv.index('--')+1:sys.argv.index('--')+4])
D=json.loads(P.read_text());raw=json.loads(R.read_text());G=next(v for k,v in raw.items() if 'DSM' in k);W=next(v for k,v in raw.items() if '수평' in k)
bpy.ops.wm.read_factory_settings(use_empty=True)
bvh=BVHTree.FromPolygons(G['v'],G['f'],all_triangles=True)
def sample(x,y):
 p,_,i,_=bvh.ray_cast((x,y,300),(0,0,-1),700);assert p is not None,(x,y);return p.z,i
def z(x,y):return sample(x,y)[0]
X,Y=D['target'];Z=z(X,Y)
def mat(name,rough):
 m=bpy.data.materials.new(name);m.use_nodes=True;n=m.node_tree.nodes
 p=n.get('Principled BSDF');p.inputs['Roughness'].default_value=rough
 c=n.new('ShaderNodeVertexColor');c.layer_name='Col';m.node_tree.links.new(c.outputs['Color'],p.inputs['Base Color'])
 return m
stone=mat('전촌 외곽 마른 노출 암반 · 정점광택 아님',.91);base=mat('참조용 원 지역 DSM와 기존 동해',.92)
def col(n):
 c=bpy.data.collections.new(n);bpy.context.scene.collection.children.link(c);return c
C=[col('01 항구 입구 바깥의 편평한 자연 노출부'),col('02 검수용 원 지형·동해와 카메라 (웹 제외)')]
root=bpy.data.objects.new('jeonchon-outer-rock-exposure-focus',None);C[0].objects.link(root);root.location=(X*.001,Y*.001,Z*.001);root['source_is_visual_approximation']=True
slots=[root];metrics={}
def mesh(n,v,f,cols,layer,material,visible=True):
 g=bpy.data.meshes.new(n);g.from_pydata([((x-X)*.001,(y-Y)*.001,(h-Z)*.001) for x,y,h in v],[],f);g.update()
 c=g.color_attributes.new(name='Col',domain='POINT',type='FLOAT_COLOR')
 for i,a in enumerate(cols):c.data[i].color=(*a,1)
 for p in g.polygons:p.use_smooth=True
 ob=bpy.data.objects.new(n,g);C[layer].objects.link(ob);ob.parent=root;g.materials.append(material)
 if visible:slots.append(ob)
 return ob
def poly(p):return Polygon(p['outer'],p['holes'])
def polys(g):return [p for p in getattr(g,'geoms',[g]) if p.geom_type=='Polygon' and p.area>.0000002]
def clamp(x):return min(1,max(0,x))
def ease(x):x=clamp(x);return x*x*(3-2*x)
def noise(x,y,k,s):return fractal(Vector(((x-X)*k,(y-Y)*k,s)),.99,2.13,2.55)
apron=poly(D['apron']);V=[];F=[];rgb=[];cache={}
def apronNode(x,y):
 p=(round(x,6),round(y,6))
 if p in cache:return cache[p]
 h,i=sample(*p);pts=[G['v'][j] for j in G['f'][i]];colors=[G['rgb'][j] for j in G['f'][i]]
 (a,b,_),(c,d,_),(e,f,_)=pts;det=(c-a)*(f-b)-(d-b)*(e-a)
 u=((x-a)*(f-b)-(y-b)*(e-a))/det;v=((c-a)*(y-b)-(d-b)*(x-a))/det
 source=tuple((1-u-v)*a+u*b+v*c for a,b,c in zip(*colors))
 w=ease(apron.boundary.distance(Point(*p))/2.24)
 r=noise(*p,.81,.23);q=noise(*p,2.2,.22)
 V.append((*p,h+.006+w*(.012+r*.008)))
 col0=(.239+r*.054+q*.028,.221+r*.040+q*.017,.184+r*.031+q*.014)
 rgb.append(tuple(a*(1-w)+b*w for a,b in zip(source,col0)))
 cache[p]=len(V)-1;return cache[p]
for f in G['f']:
 area=Polygon([G['v'][i][:2] for i in f]).intersection(apron)
 for q in polys(area):
  ax,ay,bx,by=q.bounds;step=.51
  for i in range(math.floor(ax/step),math.ceil(bx/step)):
   for j in range(math.floor(ay/step),math.ceil(by/step)):
    for p in polys(q.intersection(box(i*step,j*step,(i+1)*step,(j+1)*step))):
     for tri in constrained_delaunay_triangles(p).geoms:
      pp=list(tri.exterior.coords)[:-1]
      if not tri.exterior.is_ccw:pp.reverse()
      t=tuple(apronNode(*a) for a in pp)
      if len(set(t))==3:F.append(t)
blend=mesh('Jeonchon_Outer_Mineral_Apron_Existing_Land_Only',V,F,rgb,0,stone);blend.visible_shadow=False
for i,s in enumerate(D['rocks']):
 P=poly(s['ring']);V=[];F=[];shade=[];idx={};r=s['displayReliefM']
 def node(x,y):
  p=(round(x,6),round(y,6))
  if p in idx:return idx[p]
  b=z(*p);dx=x-X;dy=y-Y;d=P.boundary.distance(Point(*p))
  k=noise(*p,.55,.13+.2*i);soft=noise(*p,.19,.41);c=noise(*p,1.72,.11)
  j=dx*.86-dy*.50+soft*.82
  # Thin dark cracks, plus continuous broad volcanic-looking terrace fragments without claiming a lithology.
  bands=[]
  for a,power in [(-12,.28),(-7.6,.25),(-3.5,.19),(.8,.25),(4,.30),(9.03,.21),(13.6,.30),(17.4,.19)]:
   bands.append(power*math.exp(-abs((j-a)/(.13+.07*c))**1.65))
  fiss=max(bands)
  h=b+.057+ease(d/(1.55+.13*soft))*r*clamp(.69+.21*soft+.18*k+.06*c-fiss)
  V.append((*p,h));g=.83+soft*.32+k*.24+c*.19-fiss*1.37
  shade.append((max(.072,.311*g),max(.073,.261*g),max(.068,.208*g)))
  idx[p]=len(V)-1;return idx[p]
 step=.42;a,b,c,d=P.bounds
 for j in range(math.floor(a/step),math.ceil(c/step)):
  for k in range(math.floor(b/step),math.ceil(d/step)):
   for row in polys(P.intersection(box(j*step,k*step,(j+1)*step,(k+1)*step))):
    for f in constrained_delaunay_triangles(row).geoms:
     q=list(f.exterior.coords)[:-1]
     if not f.exterior.is_ccw:q.reverse()
     pp=tuple(node(*a) for a in q)
     if len(set(pp))==3:F.append(pp)
 n=len(V);edges=Counter(tuple(sorted((a,b))) for f in F for a,b in zip(f,f[1:]+f[:1]));sides=[]
 for f in F:
  for a,b in zip(f,f[1:]+f[:1]):
   if edges[tuple(sorted((a,b)))]==1:sides.append((b,a,a+n,b+n))
 V.extend((x,y,z(x,y)-.36) for x,y,_ in V[:n]);shade.extend((.151,.125,.10) for _ in range(n))
 fs=F+sides+[tuple(j+n for j in reversed(f)) for f in F]
 nm='Jeonchon_Outer_Exposed_Rock_'+s['id']
 obj=mesh(nm,V,fs,shade,0,stone);obj.data.set_sharp_from_angle(angle=.73)
 obj['nominal_relief_visual_m']=r
 metrics[s['id']]=dict(topFaces=len(F),closedFaces=len(fs),vertexCount=len(V),maxDisplayRelief=max(h-z(x,y) for x,y,h in V[:n]))
mesh('Reference_only_Existing_Regional_DSM',G['v'],G['f'],G['rgb'],1,base,False)
# Clip original sea only for the offline QA frame, no web export and y unchanged.
V=[];F=[]
view=box(X-130,Y-145,X+210,Y+170)
for fs in W['f']:
 q=Polygon([W['v'][i][:2] for i in fs]).intersection(view)
 for p in polys(q):
  for t in constrained_delaunay_triangles(p).geoms:
   q=list(t.exterior.coords)[:-1]
   if not t.exterior.is_ccw:q.reverse()
   n=len(V);V.extend((x,y,W['v'][fs[0]][2]) for x,y in q);F.append((n,n+1,n+2))
mesh('Reference_only_Original_East_Sea',V,F,[(.035,.111,.17)]*len(V),1,base,False)
bpy.ops.object.select_all(action='DESELECT')
for ob in slots:ob.select_set(True)
bpy.context.view_layer.objects.active=root;O.mkdir(exist_ok=True)
bpy.ops.export_scene.gltf(filepath=str(O/'jeonchon-outer-rock-exposure.glb'),use_selection=True,export_format='GLB',export_extras=True,export_yup=True,export_vertex_color='MATERIAL')
sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.samples=32;sc.cycles.use_denoising=False
sc.render.image_settings.file_format='JPEG';sc.render.image_settings.quality=94;sc.render.resolution_x=1120;sc.render.resolution_y=720
sc.world=bpy.data.worlds.new('동해 해안 하늘');sc.world.use_nodes=True
B=sc.world.node_tree.nodes.get('Background');B.inputs[0].default_value=(.46,.65,.87,1);B.inputs[1].default_value=.41
sun=bpy.data.lights.new('낮 편광','SUN');sun.energy=3.15;sun.angle=.10;ob=bpy.data.objects.new('낮 편광',sun);C[1].objects.link(ob);ob.rotation_euler=Vector((-.37,.65,-.71)).to_track_quat('-Z','Y').to_euler()
def cam(n,a,k,f):
 d=bpy.data.cameras.new(n);d.lens=f;d.clip_start=.00018;d.clip_end=4;ob=bpy.data.objects.new(n,d);C[1].objects.link(ob)
 ob.location=Vector(a)*.001;ob.rotation_euler=(Vector(k)*.001-ob.location).to_track_quat('-Z','Y').to_euler();return ob
c,d=D['close'];q=z(c,d)
cams=[('cape',cam('소규모 암반 사이 실제 지형 접면',(X+28,Y-38,Z+16),(X+3,Y+3,Z+.20),41)),('seams',cam('마른 암반의 간격과 굴곡',(c+6,d-10,z(c+6,d-10)+3.2),(c-.7,d+1.1,q+.45),44))]
sc.camera=cams[0][1]
bpy.ops.wm.save_as_mainfile(filepath=str(O/'jeonchon-outer-rock-exposure.blend'),compress=True)
(O/'jeonchon-rock-metrics.json').write_text(json.dumps(dict(anchor=[X,Y,Z],eyeNaturalElevation=[Z/2,q/2],rock=metrics),ensure_ascii=False,indent=2)+'\n')
if '--render' in sys.argv:
 for n,ob in cams:
  sc.camera=ob;sc.render.filepath=str(O/f'jeonchon-rock-{n}.jpg');bpy.ops.render.render(write_still=True)
