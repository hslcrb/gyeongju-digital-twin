"""North Bomun verge and representative foliage; exact original triangle fit, water/path unchanged."""
import bpy,sys,math,json,os,random
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0,os.environ['BLENDER_VENDOR'])
from shapely import constrained_delaunay_triangles
from shapely.geometry import Point,Polygon,box
from shapely.ops import unary_union
from shapely.prepared import prep
data,source,O=map(Path,sys.argv[sys.argv.index('--')+1:sys.argv.index('--')+4])
D=json.loads(data.read_text());R=json.loads(source.read_text());G=next(r for k,r in R.items() if 'DSM' in k);W=next(r for k,r in R.items() if '28419792' in k)
bpy.ops.wm.read_factory_settings(use_empty=True)
BV=BVHTree.FromPolygons(G['v'],G['f'],all_triangles=True)
def sample(x,y):
 a,_,t,_=BV.ray_cast((x,y,1400),(0,0,-1),1800)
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
C=[group(n) for n in ['01 북쪽 마른 잔풀 틈','02 확인한 수관 포켓의 편집 가능한 잎과 뿌리','03 원 지형·보문호와 검수 카메라 (웹 제외)']]
X,Y=D['center'];Z=z(X,Y)
root=bpy.data.objects.new('bomun-north-verge-focus',None);C[0].objects.link(root);root.location=(X/1000,Y/1000,Z/1000)
root['shoreline_unchanged']=True;root['osm_lake_reference']=28419792;root['osm_existing_walk_reference']=441854114;root['osm_wood_reference']=1501239476
def material(n,rough):
 m=bpy.data.materials.new(n);m.use_nodes=True
 bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Roughness'].default_value=rough
 c=m.node_tree.nodes.new('ShaderNodeVertexColor');c.layer_name='Col';m.node_tree.links.new(c.outputs['Color'],bs.inputs['Base Color'])
 return m
sandM=material('보문호 북쪽 잔풀과 고운 흙',.94);grassM=material('보문호 북쪽 넓은잎형 수관',.91);context=material('원 DSM과 검수용 보문호',.86)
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
  v.append((*k,h+.006+fade*(.032+.016*math.sin(x*.47-y*.29)*math.cos(y*.35+x*.13))))
  shade=.94+.04*math.sin(y*.92+x*.15)+.045*math.cos(x*1.12-y*1.87)
  tint=(.96,.93,.83)
  rgb.append(tuple(a*(1-fade*.54)+a*b*shade*fade*.54 for a,b in zip(old,tint)))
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
 return mesh(n,v,f,rgb,1 if not isgrass else 0,sandM)
A=unary_union([inc(p) for p in D['tree']]); S=unary_union([inc(p) for p in D['grass']])
for j,p in enumerate(D['grass']):surface(f'BomunNorth_Verified_Dry_Verge_{j}',inc(p),True)
rng=random.Random(168522);v=[];f=[];c=[];tufts=0
for region in map(inc,D['grass']):
 a,b,d,e=region.bounds
 for _ in range(round(region.area*14)):
  x=rng.uniform(a,d);y=rng.uniform(b,e);p=Point(x,y)
  if p.distance(region.boundary)<.20 or not region.covers(p) or rng.random()>.60+.29*math.sin(x*.53-y*.37):continue
  tufts+=1
  for _ in range(rng.randint(4,8)):
   t=rng.random()*math.tau; h=rng.uniform(.08,.23);w=rng.uniform(.011,.029);dx=math.cos(t);dy=math.sin(t)
   a0=x+rng.uniform(-.045,.045);b0=y+rng.uniform(-.045,.045);g=z(a0,b0)+.025;i=len(v)
   v.extend([(a0+dy*w/2,b0-dx*w/2,g),(a0-dy*w/2,b0+dx*w/2,g),(a0+dx*h*.16,b0+dy*h*.16,g+h*.63),(a0+dx*h*.42,b0+dy*h*.42,g+h),(a0+dx*h*.13-dy*w*.37,b0+dy*h*.13+dx*w*.37,g+h*.56)])
   f.extend([(i,i+2,i+3),(i,i+1,i+2),(i+1,i+4,i+3),(i+1,i+3,i+2)])
   k=rng.uniform(.68,1.22); c.extend([(k*.18,k*.24,k*.068),(k*.25,k*.29,k*.072),(k*.29,k*.38,k*.091),(k*.40,k*.45,k*.12),(k*.20,k*.33,k*.087)])
mesh('BomunNorth_Folded_Grass_Blades',v,f,c,0,sandM,False)
def tube(v,f,a,b,r,n=6,r2=None):
 a=Vector(a);b=Vector(b)
 if (b-a).length<1e-6:return
 t=(b-a).normalized();u=t.cross(Vector((.237,.512,.817))).normalized();w=t.cross(u).normalized()
 I=len(v)
 for base,c in [(a,r),(b,r if r2 is None else r2)]:
  for j in range(n):v.append(tuple(base+(math.cos(j*math.tau/n)*u+math.sin(j*math.tau/n)*w)*c))
 f.extend((I+j,I+(j+1)%n,I+n+(j+1)%n,I+n+j) for j in range(n))
 f.extend([tuple(I+j for j in reversed(range(n))),tuple(I+n+j for j in range(n))])

def prototype(j,far=False):
 rng=random.Random(72598+905*j);v=[];f=[];co=[]
 def branch(ps,rr,n=6):
  for k in range(1,len(ps)):
   i=len(v);tube(v,f,ps[k-1],ps[k],rr[k-1],n,rr[k]);co.extend([(.119,.067,.034) if (m%3) else (.165,.082,.044) for m in range(len(v)-i)])
 H=5.7+1.75*j;lea=1.40 if not j else -1.55
 def trunk(t):return Vector((lea*t*t,.50*math.sin(t*3),H*t))
 branch([trunk(s) for s in (0,.17,.32,.52,.68,.83,1)], [.315,.276,.215,.158,.092,.058,.023],6 if far else 8)
 topspec=[]
 for i in range(11):
  a=i*2.39996+rng.uniform(-.33,.34); u=Vector((math.cos(a),math.sin(a),0));w=Vector((-u[1],u[0],0));up=Vector((0,0,1))
  t=.39+(i/11)*.57; p=trunk(t); l=(2.8-1.44*(i/11)**1.62)*rng.uniform(.72,1.21)
  elbow=p+u*.51*l+up*(.085*l); tip=p+u*l+up*(.58+.35*(i/11));branch([p,elbow,tip],[.108*(1-i/17),.065,.014],4 if far else 6)
  for j0 in range(3):
   pt=elbow.lerp(tip,(j0+.2)/3.0)
   for sgn in (-1,1):
    end=pt+(u*rng.uniform(.25,.63)+w*sgn*rng.uniform(.39,.96)+up*rng.uniform(.37,.81))*(1-i/21)
    topspec.append((end,u,w,1-i*.023))
    if not far:branch([pt,pt.lerp(end,.40),end],[.035,.020,.004],4)
 for end,u,w,rr in topspec:
  seed=int(end.x*6005+end.y*1257+end.z*6039)
  rg=random.Random(seed)
  if True:
   # Bowed open fans at actual near twig ends. No opaque spheres or photo cutouts.
   W=rr*rg.uniform(.88,1.40)
   for a in (.12,1.03,2.12,2.86):
    d=Vector((math.cos(a),math.sin(a),.17));s=Vector((-d.y,d.x,0));pt=end-d*.45*W
    i=len(v);v.extend([tuple(pt-s*.20*W),tuple(pt+d*.49*W-s*.42*W),tuple(pt+d*W+Vector((0,0,W*.32))),tuple(pt+d*.46*W+s*.41*W),tuple(pt+d*.48*W+Vector((0,0,W*.18)))])
    f.extend([(i,i+1,i+4),(i+1,i+2,i+4),(i+2,i+3,i+4),(i+3,i,i+4)]);co.extend([(.089,.156,.051),(.106,.210,.062),(.142,.253,.081),(.109,.209,.067),(.094,.188,.064)])
  if not far:
   for l in range(31):
    aa=rg.random()*math.tau;rad=rg.random()**.55*rr*.59;root=end+Vector((math.cos(aa)*rad,math.sin(aa)*rad,rg.uniform(-.20,.34)*rr))
    a=aa+rg.uniform(-.8,.8);dd=Vector((math.cos(a),math.sin(a),rg.uniform(.39,1.4))).normalized()
    side=Vector((-dd.y,dd.x,0)).normalized();L=rg.uniform(.19,.38)*rr;W=L*rg.uniform(.20,.43)
    i=len(v);vv=[root-side*W,root+side*W,root+dd*L,root+dd*L*.43+Vector((0,0,W*.8))]
    v.extend([tuple(p) for p in vv]);f.extend([(i,i+1,i+3),(i+1,i+2,i+3),(i+2,i,i+3)])
    k=rg.uniform(.77,1.26);co.extend([(.077*k,.130*k,.040*k),(.082*k,.17*k,.048*k),(.127*k,.213*k,.068*k),(.102*k,.201*k,.064*k)])
 nm=f'BomunNorthCanopy_{j}'
 g=bpy.data.meshes.new(nm);g.from_pydata([tuple(Vector(p)*.001) for p in v],[],f);g.update()
 colors=g.color_attributes.new(name='Col',domain='POINT',type='FLOAT_COLOR')
 for i,col in enumerate(co):colors.data[i].color=(*col,1)
 g.materials.append(grassM)
 return g
high=[prototype(j,False) for j in range(2)]
for i in range(2):
 m=prototype(i,True);o=bpy.data.objects.new(f'GardenFarPrototype_pine_{i}',m);C[1].objects.link(o);o.parent=root;o.hide_render=True;assets.append(o)
forest=A
# Keep the original DSM beneath the mapped canopy; no false strips or new trail geometry.
inside=prep(forest.buffer(-1.2))
guard=unary_union([inc(q) for q in D['protect']])
radius=[max(math.hypot(v.co.x,v.co.y) for v in mesh0.vertices)*1000 for mesh0 in high]
protectedDistance=[]
def candidates():
 rng=random.Random(20261217);a,b,c,d=forest.bounds;s=3.88
 for i in range(math.floor(a/s),math.ceil(c/s)):
  for j in range(math.floor(b/s),math.ceil(d/s)):
   x=(i+rng.uniform(.15,.84))*s;y=(j+rng.uniform(.15,.84))*s;p=Point(x,y)
   if not inside.covers(p):continue
   prob=.70+.18*math.sin(x*.071+y*.15)+.08*math.cos(x*.22+y*.075)
   if rng.random()>min(.96,prob+.24):continue
   sy=rng.uniform(.61,1.25);yield x,y,rng.randrange(2),sy,rng.uniform(.74,1.12),rng.uniform(0,math.tau)
batch={}; placements=[]
for x,y,j,s,w,ang in candidates():
 clearance=Point(x,y).distance(guard)
 maxWidth=(clearance-.35)/(radius[j]*s)
 if maxWidth<.57:continue
 w=min(w,maxWidth)
 protectedDistance.append(clearance-radius[j]*s*w)
 k=(j,math.floor(x/19),math.floor(y/19))
 if k not in batch:
  o=bpy.data.objects.new('초화묶음_0_pine_%d_%d_%d'%k,None);C[1].objects.link(o);o.parent=root;o.location=p0((k[1]+.5)*19,(k[2]+.5)*19,Z);batch[k]=o;assets.append(o)
 p=batch[k]
 o=bpy.data.objects.new(f'Canopy_{j}_{len(placements)}',high[j]);C[1].objects.link(o);o.parent=p;o.location=Vector(p0(x,y,z(x,y)-.075))-p.location
 o.rotation_euler=(0,0,ang);o.scale=(s*w,s*w,s);assets.append(o);placements.append([x,y,z(x,y),j,s,w,ang])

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
mesh('Reference_only_Existing_Bomun_Lake_QA_Surface',wv,wf,[(.040,.135,.19)]*len(wv),2,context,True,False)
O.mkdir(parents=True,exist_ok=True)
bpy.ops.object.select_all(action='DESELECT')
for ob in assets:ob.select_set(True)
bpy.context.view_layer.objects.active=root
bpy.ops.export_scene.gltf(filepath=str(O/'bomun-north-verge.raw.glb'),export_format='GLB',use_selection=True,export_gpu_instances=True,export_extras=True,export_vertex_color='MATERIAL',export_yup=True)
metrics.update(dict(center=[X,Y,Z],view=[*D['view'],z(*D['view'])],treeArea=A.area,grassArea=S.area,bladeTufts=tufts,trees=placements,spatialBatches=len(batch),guardMinimum=min(protectedDistance)))
(O/'bomun-north-metrics.json').write_text(json.dumps(metrics,ensure_ascii=False,indent=2)+'\n')
S=bpy.context.scene;S.render.engine='CYCLES';S.cycles.samples=24;S.cycles.use_denoising=False
S.render.image_settings.file_format='JPEG';S.render.image_settings.quality=92;S.render.resolution_x=1200;S.render.resolution_y=720
S.world=bpy.data.worlds.new('호안 주광');S.world.use_nodes=True;bg=S.world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.58,.69,.90,1);bg.inputs[1].default_value=.46
sun=bpy.data.lights.new('호안 사광','SUN');sun.energy=3.15;sun.angle=.13;ob=bpy.data.objects.new('호안 사광',sun);C[2].objects.link(ob);ob.rotation_euler=Vector((.68,.41,-.61)).to_track_quat('-Z','Y').to_euler()
S.view_settings.view_transform='AgX'
def cam(n,a,b,l):
 d=bpy.data.cameras.new(n);d.clip_start=.00015;d.clip_end=5;d.lens=l;o=bpy.data.objects.new(n,d);C[2].objects.link(o);o.location=Vector(a)*.001;o.rotation_euler=(Vector(b)*.001-o.location).to_track_quat('-Z','Y').to_euler();return o
cx,cy=D['view']
cams=[('overview',cam('북쪽 실제 호수의 원래 지형을 보는 각도',(X-29,Y-30,Z+15),(X+2,Y+9,Z+2),29)),('verge',cam('짧은 잔풀의 표면과 가지 구조',(cx+3,cy-3,z(cx+3,cy-3)+.85),(cx+1,cy+12,z(cx+1,cy+12)+.83),37))]
S.camera=cams[0][1];bpy.ops.wm.save_as_mainfile(filepath=str(O/'bomun-north-verge.blend'),compress=True)
if '--render' in sys.argv:
 for n,c in cams:
  S.camera=c;S.render.filepath=str(O/f'bomun-north-verge-{n}.jpg');bpy.ops.render.render(write_still=True)
