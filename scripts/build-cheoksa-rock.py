"""Three closed naturally exposed rock bodies, resting on unmodified Gampo clipped DSM."""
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
D=json.loads(P.read_text());raw=json.loads(R.read_text());G=next(v for k,v in raw.items() if 'DSM' in k);W=next(v for k,v in raw.items() if '수심_없는' in k)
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
stone=mat('척사 북쪽 마른 노출 암반 · 정점광택 아님',.91);base=mat('참조용 감포 원 DSM와 기존 동해',.92)
def col(n):
 c=bpy.data.collections.new(n);bpy.context.scene.collection.children.link(c);return c
C=[col('01 척사마을 북쪽 자연 층리 단면'),col('02 검수용 원 지형·동해와 카메라 (웹 제외)')]
root=bpy.data.objects.new('cheoksa-north-rock-focus',None);C[0].objects.link(root);root.location=(X*.001,Y*.001,Z*.001);root['source_is_visual_approximation']=True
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
apron=poly(D['apron']);V=[];F=[];rgb=[];cache={};apronSource=[]
def apronNode(x,y):
 p=(round(x,6),round(y,6))
 if p in cache:return cache[p]
 h,i=sample(*p);pts=[G['v'][j] for j in G['f'][i]];colors=[G['rgb'][j] for j in G['f'][i]]
 (a,b,_),(c,d,_),(e,f,_)=pts;det=(c-a)*(f-b)-(d-b)*(e-a)
 u=((x-a)*(f-b)-(y-b)*(e-a))/det;v=((c-a)*(y-b)-(d-b)*(x-a))/det
 source=tuple((1-u-v)*a+u*b+v*c for a,b,c in zip(*colors))
 nn=tuple((1-u-v)*a+u*b+v*c for a,b,c in zip(*(G["normals"][j] for j in G["f"][i])))
 w=ease(apron.boundary.distance(Point(*p))/2.24)
 r=noise(*p,.81,.23);q=noise(*p,2.2,.22)
 V.append((*p,h+.008+w*(.014+r*.008)))
 apronSource.append((Vector(nn).normalized(),w))
 col0=(.253+r*.047+q*.026,.237+r*.041+q*.023,.196+r*.034+q*.018)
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
blend=mesh('CheoksaNorth_Mineral_Apron_Existing_Land_Only',V,F,rgb,0,stone);blend.visible_shadow=False
blend.data.normals_split_custom_set_from_vertices([a.lerp(v.normal, .8*w).normalized() for v,(a,w) in zip(blend.data.vertices,apronSource)])
for i,s in enumerate(D['rocks']):
 P=poly(s['ring']);V=[];F=[];shade=[];idx={};r=s['displayReliefM']
 def node(x,y):
  p=(round(x,6),round(y,6))
  if p in idx:return idx[p]
  b=z(*p);dx=x-X;dy=y-Y;d=P.boundary.distance(Point(*p))
  k=noise(*p,.55,.13+.2*i);soft=noise(*p,.19,.41);c=noise(*p,1.72,.11)
  j=dx*.58+dy*.81+soft*.67+.085*math.sin(dy*2.2)+.17*math.sin(dx*2.8+i)
  j2=dx*.86-dy*.47+.80*k
  # Thin dark cracks, plus continuous broad volcanic-looking terrace fragments without claiming a lithology.
  bands=[]
  for a,power in [(-11.05,.23),(-8.32,.25),(-4.52,.19),(-1.6,.32),(.4,.16),(2.27,.33),(5.62,.205),(6.65,.26),(10.7,.21),(14.1,.20)]:
   bands.append(power*math.exp(-abs((j-a)/(.19+.075*c))**1.35))
  fiss=max(bands)
  cross=.112*max(0,math.cos(j2*2.91+i+.15*soft))**7
  ridges=.14*abs(math.cos(j*1.52+1.2*(k-.6)+i*.71))**3
  rough=.11*(noise(*p,3.4,1.34+i*.21)-.6)
  rim=ease(d/(.98+.38*soft))
  h=b+.033+rim*r*clamp(.49+.22*soft+.30*k+.09*c-fiss-cross+ridges+rough)
  V.append((*p,h));g=.72+soft*.40+k*.27+c*.23-fiss*1.76-cross*1.95+ridges*.82+rough*1.65
  c0=tuple(max(.047,u*g) for u in (.401,.348,.296))
  near=(.253+.031*k,.237+.027*k,.196+.022*k)
  shade.append(tuple((1-rim*.97)*c0a+rim*.97*c0b for c0a,c0b in zip(near,c0)))
  idx[p]=len(V)-1;return idx[p]
 step=.25;a,b,c,d=P.bounds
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
 nm='CheoksaNorth_Exposed_Rock_'+s['id']
 obj=mesh(nm,V,fs,shade,0,stone);obj.data.set_sharp_from_angle(angle=.51)
 obj['nominal_relief_visual_m']=r
 metrics[s['id']]=dict(topFaces=len(F),closedFaces=len(fs),vertexCount=len(V),maxDisplayRelief=max(h-z(x,y) for x,y,h in V[:n]))
mesh('Reference_only_Existing_Gampo_DSM',G['v'],G['f'],G['rgb'],1,base,False)
for key,value in raw.items():
 if ('방파제' in key or '아스팔트' in key) and value['v']:
  ob=mesh('Reference_only_'+key,value['v'],value['f'],value['rgb'],1,base,False)
  ob['qa_only_existing_gampo_asset']=True
# Clip original sea only for the offline QA frame, no web export and y unchanged.
V=[];F=[]
view=box(X-185,Y-274,X+245,Y+185)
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
bpy.ops.export_scene.gltf(filepath=str(O/'cheoksa-north-rock.glb'),use_selection=True,export_format='GLB',export_extras=True,export_yup=True,export_vertex_color='MATERIAL')
sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.samples=24;sc.cycles.use_denoising=False
sc.render.image_settings.file_format='JPEG';sc.render.image_settings.quality=94;sc.render.resolution_x=1120;sc.render.resolution_y=720
sc.world=bpy.data.worlds.new('동해 해안 하늘');sc.world.use_nodes=True
B=sc.world.node_tree.nodes.get('Background');B.inputs[0].default_value=(.46,.65,.87,1);B.inputs[1].default_value=.41
sun=bpy.data.lights.new('낮 편광','SUN');sun.energy=3.15;sun.angle=.10;ob=bpy.data.objects.new('낮 편광',sun);C[1].objects.link(ob);ob.rotation_euler=Vector((-.37,.65,-.71)).to_track_quat('-Z','Y').to_euler()
def cam(n,a,k,f):
 d=bpy.data.cameras.new(n);d.lens=f;d.clip_start=.00018;d.clip_end=4;ob=bpy.data.objects.new(n,d);C[1].objects.link(ob)
 ob.location=Vector(a)*.001;ob.rotation_euler=(Vector(k)*.001-ob.location).to_track_quat('-Z','Y').to_euler();return ob
c,d=D['close'];q=z(c,d)
cams=[('cape',cam('소규모 암반 사이 실제 지형 접면',(X+35,Y-19,Z+19),(X-1,Y+4,Z+.20),35)),('seams',cam('마른 암반의 간격과 굴곡',(c+13,d-11,q+5.5),(c-1.2,d+2.1,q+.18),48))]
sc.camera=cams[0][1]
bpy.ops.wm.save_as_mainfile(filepath=str(O/'cheoksa-north-rock.blend'),compress=True)
(O/'cheoksa-north-rock-metrics.json').write_text(json.dumps(dict(anchor=[X,Y,Z],eyeNaturalElevation=[Z/2,q/2],rock=metrics),ensure_ascii=False,indent=2)+'\n')
if '--render' in sys.argv:
 for n,ob in cams:
  sc.camera=ob;sc.render.filepath=str(O/f'cheoksa-north-rock-{n}.jpg');bpy.ops.render.render(write_still=True)
