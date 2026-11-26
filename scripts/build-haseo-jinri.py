"""Drape the verified beach interior on the existing DSM. No new water, shoreline or paths."""
import bpy,sys,math,json,os,random
from pathlib import Path
from mathutils import Vector
from mathutils.noise import fractal
from mathutils.bvhtree import BVHTree
sys.path.insert(0,os.environ['BLENDER_VENDOR'])
from shapely import constrained_delaunay_triangles
from shapely.geometry import Point,Polygon,LineString,box
from shapely.ops import unary_union
data,source,O=map(Path,sys.argv[sys.argv.index('--')+1:sys.argv.index('--')+4])
D=json.loads(data.read_text());R=json.loads(source.read_text());G=next(r for k,r in R.items() if 'DSM' in k);W=next(r for k,r in R.items() if '수평' in k)
bpy.ops.wm.read_factory_settings(use_empty=True)
BV=BVHTree.FromPolygons(G['v'],G['f'],all_triangles=True)
def sample(x,y):
 a,_,t,_=BV.ray_cast((x,y,120),(0,0,-1),240)
 assert a is not None,(x,y)
 return a.z,t
def z(x,y):return sample(x,y)[0]
def source_color(x,y,t):
 A,B,C=[G['v'][k] for k in G['f'][t]];cols=[G['rgb'][k] for k in G['f'][t]]
 det=(B[0]-A[0])*(C[1]-A[1])-(B[1]-A[1])*(C[0]-A[0])
 u=((x-A[0])*(C[1]-A[1])-(y-A[1])*(C[0]-A[0]))/det
 v=((B[0]-A[0])*(y-A[1])-(B[1]-A[1])*(x-A[0]))/det
 return tuple((1-u-v)*a+u*b+v*c for a,b,c in zip(*cols))
def inc(p):return Polygon(p['outer'],p['holes'])
def polys(s):return [g for g in getattr(s,'geoms',[s]) if g.geom_type=='Polygon' and g.area>.000002]
def smooth(t):
 t=max(0,min(1,t));return t*t*(3-2*t)
def group(n):
 C=bpy.data.collections.new(n);bpy.context.scene.collection.children.link(C);return C
C=[group(n) for n in ['01 건조한 모래와 자갈: 공개 해변 안','02 항공에서 읽은 좁은 배후 풀','03 원 지형·동해 및 Cycles 카메라 (웹 제외)']]
X,Y=D['target'];Z=z(X,Y)
root=bpy.data.objects.new('haseo-jinri-shingle-focus',None);C[0].objects.link(root);root.location=(X/1000,Y/1000,Z/1000)
root['shoreline_unchanged']=True;root['mapped_coast_reference']=1322778692
def material(n,rough):
 m=bpy.data.materials.new(n);m.use_nodes=True
 bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Roughness'].default_value=rough
 c=m.node_tree.nodes.new('ShaderNodeVertexColor');c.layer_name='Col';m.node_tree.links.new(c.outputs['Color'],bs.inputs['Base Color'])
 return m
sandM=material('하서 진리해변 건조한 모래와 보이는 잔자갈',.94);grassM=material('하서 진리해변 상부 지표의 낮은 풀',.94);context=material('원 DSM과 검수용 불변 동해',.86)
assets=[root];metrics={}
def p0(x,y,z):return ((x-X)/1000,(y-Y)/1000,(z-Z)/1000)
def mesh(n,v,f,rgb,k,m,smoothp=True,export=True):
 g=bpy.data.meshes.new(n);g.from_pydata([p0(*q) for q in v],[],f);g.update()
 col=g.color_attributes.new(name='Col',domain='POINT',type='FLOAT_COLOR')
 for i,c in enumerate(rgb):col.data[i].color=(*c,1)
 for p in g.polygons:p.use_smooth=smoothp
 ob=bpy.data.objects.new(n,g);C[k].objects.link(ob);ob.parent=root;g.materials.append(m)
 if export:assets.append(ob);metrics[n]=[len(v),len(f)]
 return ob
S=unary_union([inc(p) for p in D['sand']]);A=unary_union([inc(p) for p in D['green']]);line=LineString(D['stoneGradient'])
def grain(x,y,k):
 return fractal(Vector(((x-X)*k,(y-Y)*k,.72)),.94,2.17,2.5)
def groundup(x,y,g,d):
 bump=grain(x,y,.46)
 return g+.006 + smooth(d/4.2)*(.019+.017*bump)
def surface(n,patch):
 v=[];f=[];rgb=[];idx={}
 def point(x,y):
  k=(round(x,6),round(y,6))
  if k in idx:return idx[k]
  h,a=sample(*k);old=source_color(*k,a);pt=Point(k);d=patch.boundary.distance(pt);fade=smooth(d/6.)
  v.append((*k,groundup(*k,h,d)))
  m=grain(*k,.42);b=grain(*k,.107);p=grain(*k,.83)
  st=smooth(1.-line.distance(pt)/(8.7+4.1*b)) 
  g=smooth(A.boundary.distance(pt)/1.8)*smooth(.7+.39*m) if A.covers(pt) else 0 
  base=(.46,.354,.231); dark=(.24,.204,.154); herbs=(.229,.258,.093)
  co=tuple((1-st*.63)*c+st*.63*v for c,v in zip(base,dark)); co=tuple((1-g*.65)*c+g*.65*v for c,v in zip(co,herbs))
  shade=.96+.16*m+.12*b+.046*p
  rgb.append(tuple(o*(1-fade)+n*fade*shade for o,n in zip(old,co)))
  k0=len(v)-1;idx[k]=k0;return k0
 for face in G['f']:
  mask=Polygon([G['v'][i][:2] for i in face]).intersection(patch)
  for q in polys(mask):
   a,b,c,d=q.bounds;step=1.23
   for j in range(math.floor(a/step),math.ceil(c/step)):
    for i in range(math.floor(b/step),math.ceil(d/step)):
     for row in polys(q.intersection(box(j*step,i*step,(j+1)*step,(i+1)*step))):
      for tri in constrained_delaunay_triangles(row).geoms:
       aa=list(tri.exterior.coords)[:-1]
       if not tri.exterior.is_ccw:aa.reverse()
       ids=tuple(point(*z) for z in aa)
       if len(set(ids))==3:f.append(ids)
 return mesh(n,v,f,rgb,0,sandM)
surface('HaseoJinri_Dry_Shingle_Surface_Existing_Land',S)
# A finite handful of anchored true pebble volumes + individual blade meshes, not extending the shoreline.
rng=random.Random(31299107);v=[];f=[];c=[]
def addpebble(x,y,i,small=False):
 a=rng.uniform(.019,.061) if small else rng.uniform(.025,.143);b=a*rng.uniform(.52,1.15);h=a*rng.uniform(.33,.73);n=8;q=len(v);angle=rng.random()*math.tau;g=groundup(x,y,z(x,y),S.boundary.distance(Point(x,y)))
 for z0,k in [(-.27,.72),(.20,1),(.69,.80),(.91,.49)]:
  for j in range(n):
   u=j/n*math.tau;p0=a*math.cos(u)*k*rng.uniform(.89,1.12);p1=b*math.sin(u)*k
   v.append((x+math.cos(angle)*p0-math.sin(angle)*p1,y+math.sin(angle)*p0+math.cos(angle)*p1,g+z0*h));col=rng.uniform(.68,1.18);c.append((.26*col,.235*col,.20*col))
 for k in [0,1,2]:
  for j in range(n):f.append((q+k*n+j,q+k*n+(j+1)%n,q+(k+1)*n+(j+1)%n,q+(k+1)*n+j))
 f.append(tuple(q+3*n+j for j in range(n)));f.append(tuple(q+j for j in reversed(range(n))))
sp=0
for _ in range(1580):
 a,b,u,w=S.bounds;x=rng.uniform(a,u);y=rng.uniform(b,w)
 p=Point(x,y)
 if not S.covers(p) or S.boundary.distance(p)<2 or rng.random()>(.13+.70*smooth(1-line.distance(p)/(13+3*grain(x,y,.15)))):continue
 addpebble(x,y,sp);sp+=1
# Coarse-grain fan in the documented narrow shingle line, not a tiled repeating texture.
baseX,baseY=D['stoneView'];space=[]
for _ in range(870):
 dx=rng.uniform(-12,13);dy=rng.uniform(-10,10)
 x=baseX+dx;y=baseY+dy;pt=Point(x,y)
 if not S.covers(pt) or S.boundary.distance(pt)<1.5 or line.distance(pt)>6.5+.8*grain(x,y,.51):continue
 if any((x-u)**2+(y-w)**2<.082**2 for u,w in space):continue
 if rng.random()>.45+.27*grain(x,y,.26):continue
 addpebble(x,y,sp,True);sp+=1;space.append((x,y))
mesh('HaseoJinri_Landward_Rounded_Pebble_Shells',v,f,c,0,sandM,True)
rng=random.Random(8522908);v=[];f=[];c=[];tufts=0
a,b,u,w=A.bounds
for k in range(520):
 x=rng.uniform(a,u);y=rng.uniform(b,w);p=Point(x,y)
 if not A.covers(p) or A.boundary.distance(p)<.22 or rng.random()>.75:continue
 tufts+=1
 for j in range(6):
  angle=rng.uniform(0,math.tau);rad=rng.uniform(.008,.059);L=rng.uniform(.045,.15);W0=rng.uniform(.009,.018)
  dx=math.cos(angle);dy=math.sin(angle);x0=x+dx*rad;y0=y+dy*rad;h=groundup(x0,y0,z(x0,y0),S.boundary.distance(Point(x0,y0)))-.009
  n=len(v);v.extend([(x0-dy*W0,y0+dx*W0,h),(x0+dy*W0,y0-dx*W0,h),(x0+.48*L*dx,y0+.48*L*dy,h+.95*L),(x0+.13*L*dx,y0+.13*L*dy,h+.61*L)]);f.extend([(n,n+1,n+3),(n+1,n+2,n+3),(n+2,n,n+3)])
  shade=rng.uniform(.72,1.25);c.extend([(.135*shade,.175*shade,.056*shade),(.150*shade,.222*shade,.054*shade),(.32*shade,.33*shade,.088*shade),(.178*shade,.264*shade,.072*shade)])
mesh('HaseoJinri_Backshore_Photo_Folded_Leaf_Blades',v,f,c,1,grassM,False)
mesh('Reference_only_Original_Copernicus_DSM',G['v'],G['f'],G['rgb'],2,context,True,False)
# Restrict QA-only original ocean to a local preview crop without moving its surface.
viewBox=box(X-275,Y-290,X+460,Y+280)
wv=[];wf=[]
for f0 in W['f']:
 q=Polygon([W['v'][i][:2] for i in f0]).intersection(viewBox)
 for p in polys(q):
  for tri in constrained_delaunay_triangles(p).geoms:
   aa=list(tri.exterior.coords)[:-1]
   if not tri.exterior.is_ccw:aa.reverse()
   j=len(wv);wv.extend((x,y,W['v'][f0[0]][2]) for x,y in aa);wf.append((j,j+1,j+2))
mesh('Reference_only_Existing_East_Sea_QA_Surface',wv,wf,[(.040,.135,.19)]*len(wv),2,context,True,False)
O.mkdir(parents=True,exist_ok=True)
bpy.ops.object.select_all(action='DESELECT')
for ob in assets:ob.select_set(True)
bpy.context.view_layer.objects.active=root
bpy.ops.export_scene.gltf(filepath=str(O/'haseo-jinri-shingle.glb'),use_selection=True,export_format='GLB',export_extras=True,export_yup=True,export_vertex_color='MATERIAL')
Sce=bpy.context.scene;Sce.render.engine='CYCLES';Sce.cycles.samples=32;Sce.cycles.use_denoising=False
Sce.render.image_settings.file_format='JPEG';Sce.render.image_settings.quality=94;Sce.render.resolution_x=1110;Sce.render.resolution_y=720
Sce.world=bpy.data.worlds.new('동해 해안 하늘');Sce.world.use_nodes=True;BG=Sce.world.node_tree.nodes.get('Background');BG.inputs[0].default_value=(.45,.68,.92,1);BG.inputs[1].default_value=.42
sun=bpy.data.lights.new('동해 사광','SUN');sun.energy=3.35;sun.angle=.13;ob=bpy.data.objects.new('동해 사광',sun);C[2].objects.link(ob);ob.rotation_euler=Vector((-.55,.44,-.71)).to_track_quat('-Z','Y').to_euler()
def cam(n,a,b,l):
 d=bpy.data.cameras.new(n);d.clip_start=.00014;d.clip_end=5;d.lens=l;ob=bpy.data.objects.new(n,d);C[2].objects.link(ob)
 ob.location=Vector(a)*.001;ob.rotation_euler=(Vector(b)*.001-ob.location).to_track_quat('-Z','Y').to_euler();return ob
a,b=D['stoneView'];q=z(a,b)
cams=[('shore',cam('하서 진리해변 마른 몽돌 모래 띠',(X+48,Y-58,Z+31),(X-8,Y+10,Z),36)),('pebbles',cam('마른 둥근 표면과 낮은 풀의 경계',(a+3,b-5,z(a+3,b-5)+.98),(a-5,b+6,q+.20),45))]
Sce.camera=cams[0][1];bpy.ops.wm.save_as_mainfile(filepath=str(O/'haseo-jinri-shingle.blend'),compress=True)
(O/'haseo-jinri-metrics.json').write_text(json.dumps(dict(root=[X,Y,Z],viewElevationNatural=[Z/2,q/2],pebbles=sp,tufts=tufts,seaSceneDatumM=W['v'][0][2],mesh=metrics),ensure_ascii=False,indent=2)+'\n')
if '--render' in sys.argv:
 for n,cam0 in cams:
  Sce.camera=cam0;Sce.render.filepath=str(O/f'haseo-jinri-{n}.jpg');bpy.ops.render.render(write_still=True)
