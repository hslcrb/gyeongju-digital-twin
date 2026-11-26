"""Drape the verified beach interior on the existing DSM. No new water, shoreline or paths."""
import bpy,sys,math,json,os,random
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0,os.environ['BLENDER_VENDOR'])
from shapely import constrained_delaunay_triangles
from shapely.geometry import Point,Polygon,box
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
root=bpy.data.objects.new('bonggil-landward-sandscape-focus',None);C[0].objects.link(root);root.location=(X/1000,Y/1000,Z/1000)
root['shoreline_unchanged']=True;root['mapped_beach']=564995117
def material(n,rough):
 m=bpy.data.materials.new(n);m.use_nodes=True
 bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Roughness'].default_value=rough
 c=m.node_tree.nodes.new('ShaderNodeVertexColor');c.layer_name='Col';m.node_tree.links.new(c.outputs['Color'],bs.inputs['Base Color'])
 return m
sandM=material('봉길 건조한 모래와 보이는 잔자갈',.94);grassM=material('봉길 상부 지표의 낮은 풀',.94);context=material('원 DSM과 검수용 불변 동해',.86)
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
def surface(n,S,isgrass=False):
 v=[];f=[];rgb=[];idx={}
 def point(x,y):
  k=(round(x,6),round(y,6))
  if k in idx:return idx[k]
  h,a=sample(*k);old=source_color(*k,a);d=S.boundary.distance(Point(k))
  fade=smooth(d/(.68 if isgrass else 5.4))
  v.append((*k,h+.0055+fade*(.022+.014*math.sin(x*.52-y*.27)*math.cos(y*.33+x*.13))))
  shade=.94+.04*math.sin(y*.92+x*.15)+.045*math.cos(x*1.12-y*1.87)
  polycol=(.255,.318,.114) if isgrass else (.415,.351,.250)
  rgb.append(tuple(a*(1-fade)+b*shade*fade for a,b in zip(old,polycol)))
  k0=len(v)-1;idx[k]=k0;return k0
 for face in G['f']:
  mask=Polygon([G['v'][i][:2] for i in face]).intersection(S)
  for q in polys(mask):
   a,b,c,d=q.bounds
   step=.46 if isgrass else 1.45
   for j in range(math.floor(a/step),math.ceil(c/step)):
    for i in range(math.floor(b/step),math.ceil(d/step)):
     for row in polys(q.intersection(box(j*step,i*step,(j+1)*step,(i+1)*step))):
      for tri in constrained_delaunay_triangles(row).geoms:
       if tri.is_empty:continue
       ring=list(tri.exterior.coords)[:-1]
       if not tri.exterior.is_ccw:ring.reverse()
       ids=tuple(point(*p) for p in ring)
       if len(set(ids))==3:f.append(ids)
 return mesh(n,v,f,rgb,1 if isgrass else 0,grassM if isgrass else sandM)
S=unary_union([inc(p) for p in D['sand']]);A=unary_union([inc(p) for p in D['grass']])
surface('Bonggil_Landward_Sand_Surface_OSM564995117',S)
surface('Bonggil_Photo_Observed_Backshore_Herb_Surface',A,True)
# A finite handful of anchored true pebble volumes + individual blade meshes, not extending the shoreline.
rng=random.Random(31299107);v=[];f=[];c=[]
def addpebble(x,y,i):
 a=rng.uniform(.038,.13);b=a*rng.uniform(.55,1.17);h=a*rng.uniform(.40,.78);n=7;q=len(v);angle=rng.random()*math.tau;g=z(x,y)+.040
 for z0,k in [(-.20,.85),(.19,1),(.87,.66)]:
  for j in range(n):
   u=j/n*math.tau;p0=a*math.cos(u)*k*rng.uniform(.89,1.12);p1=b*math.sin(u)*k
   v.append((x+math.cos(angle)*p0-math.sin(angle)*p1,y+math.sin(angle)*p0+math.cos(angle)*p1,g+z0*h));col=rng.uniform(.68,1.18);c.append((.26*col,.235*col,.20*col))
 for k in [0,1]:
  for j in range(n):f.append((q+k*n+j,q+k*n+(j+1)%n,q+(k+1)*n+(j+1)%n,q+(k+1)*n+j))
 f.append(tuple(q+2*n+j for j in range(n)));f.append(tuple(q+j for j in reversed(range(n))))
sp=0
for _ in range(530):
 a,b,u,w=S.bounds;x=rng.uniform(a,u);y=rng.uniform(b,w)
 p=Point(x,y)
 if not S.covers(p) or S.boundary.distance(p)<2 or rng.random()>.50+.39*math.sin(x*.18+y*.085):continue
 addpebble(x,y,sp);sp+=1
mesh('Bonggil_Landward_Small_Pebble_Volumes',v,f,c,0,sandM,False)
v=[];f=[];c=[];tufts=0
a,b,u,w=A.bounds
for k in range(240):
 x=rng.uniform(a,u);y=rng.uniform(b,w);p=Point(x,y)
 if not A.covers(p) or A.boundary.distance(p)<.22 or rng.random()>.75:continue
 tufts+=1
 for j in range(6):
  angle=rng.uniform(0,math.tau);rad=rng.uniform(.008,.059);L=rng.uniform(.09,.22);W0=rng.uniform(.009,.018)
  dx=math.cos(angle);dy=math.sin(angle);x0=x+dx*rad;y0=y+dy*rad;h=z(x0,y0)+.025
  n=len(v);v.extend([(x0-dy*W0,y0+dx*W0,h),(x0+dy*W0,y0-dx*W0,h),(x0+.48*L*dx,y0+.48*L*dy,h+.95*L),(x0+.13*L*dx,y0+.13*L*dy,h+.61*L)]);f.extend([(n,n+1,n+3),(n+1,n+2,n+3),(n+2,n,n+3)])
  shade=rng.uniform(.72,1.25);c.extend([(.135*shade,.175*shade,.056*shade),(.150*shade,.222*shade,.054*shade),(.32*shade,.33*shade,.088*shade),(.178*shade,.264*shade,.072*shade)])
mesh('Bonggil_Backshore_Photo_Folded_Leaf_Blades',v,f,c,1,grassM,False)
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
bpy.ops.export_scene.gltf(filepath=str(O/'bonggil-landward-sandscape.glb'),use_selection=True,export_format='GLB',export_extras=True,export_yup=True,export_vertex_color='MATERIAL')
Sce=bpy.context.scene;Sce.render.engine='CYCLES';Sce.cycles.samples=32;Sce.cycles.use_denoising=False
Sce.render.image_settings.file_format='JPEG';Sce.render.image_settings.quality=94;Sce.render.resolution_x=1110;Sce.render.resolution_y=720
Sce.world=bpy.data.worlds.new('동해 해안 하늘');Sce.world.use_nodes=True;BG=Sce.world.node_tree.nodes.get('Background');BG.inputs[0].default_value=(.45,.68,.92,1);BG.inputs[1].default_value=.42
sun=bpy.data.lights.new('동해 사광','SUN');sun.energy=3.35;sun.angle=.13;ob=bpy.data.objects.new('동해 사광',sun);C[2].objects.link(ob);ob.rotation_euler=Vector((-.55,.44,-.71)).to_track_quat('-Z','Y').to_euler()
def cam(n,a,b,l):
 d=bpy.data.cameras.new(n);d.clip_start=.00014;d.clip_end=5;d.lens=l;ob=bpy.data.objects.new(n,d);C[2].objects.link(ob)
 ob.location=Vector(a)*.001;ob.rotation_euler=(Vector(b)*.001-ob.location).to_track_quat('-Z','Y').to_euler();return ob
a,b=D['duneView']
if A.covers(Point(a,b))==False:a,b=A.representative_point().coords[0]
q=z(a,b)
cams=[('shore',cam('기존 해안 배경과 육지의 모래·자갈',(X+61,Y-66,Z+36),(X+30,Y+3,Z-1),36)),('grass',cam('여러 갈래 잎과 해변 경계의 작은 대조',(a-2,b-5,q+1.62),(a+3,b+2,q+.36),37))]
Sce.camera=cams[0][1];bpy.ops.wm.save_as_mainfile(filepath=str(O/'bonggil-landward-sandscape.blend'),compress=True)
(O/'bonggil-metrics.json').write_text(json.dumps(dict(root=[X,Y,Z],viewElevationNatural=[z(*D['sandsView'])/2,q/2],grassView=[a,b],pebbles=sp,tufts=tufts,seaSceneDatumM=W['v'][0][2],mesh=metrics),ensure_ascii=False,indent=2)+'\n')
if '--render' in sys.argv:
 for n,cam0 in cams:
  Sce.camera=cam0;Sce.render.filepath=str(O/f'bonggil-{n}.jpg');bpy.ops.render.render(write_still=True)
