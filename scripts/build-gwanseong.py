"""Drape the verified beach interior on the existing DSM. No new water, shoreline or paths."""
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
C=[group(n) for n in ['01 건조한 모래와 자갈: 공개 해변 안','02 항공에서 읽은 해송 수관과 뿌리','03 원 지형·동해 및 Cycles 카메라 (웹 제외)']]
X,Y=D['target'];Z=z(X,Y)
root=bpy.data.objects.new('gwanseong-pine-edge-focus',None);C[0].objects.link(root);root.location=(X/1000,Y/1000,Z/1000)
root['shoreline_unchanged']=True;root['mapped_beach']=568437409
def material(n,rough):
 m=bpy.data.materials.new(n);m.use_nodes=True
 bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Roughness'].default_value=rough
 c=m.node_tree.nodes.new('ShaderNodeVertexColor');c.layer_name='Col';m.node_tree.links.new(c.outputs['Color'],bs.inputs['Base Color'])
 return m
sandM=material('관성 건조한 모래와 보이는 잔자갈',.94);grassM=material('관성 해송형 침엽수',.91);context=material('원 DSM과 검수용 불변 동해',.86)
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
  polycol=(.255,.318,.114) if isgrass else (.463,.376,.263)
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
S=unary_union([inc(p) for p in D['drySand']]);A=unary_union([inc(p) for p in D['woodland'].values()])
surface('Gwanseong_Landward_Sand_Surface_OSM568437409',S)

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
mesh('Gwanseong_Landward_Small_Pebble_Volumes',v,f,c,0,sandM,False)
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
 H=8.8+1.8*j;lea=1.40 if not j else -1.55
 def trunk(t):return Vector((lea*t*t,.50*math.sin(t*3),H*t))
 branch([trunk(s) for s in (0,.17,.32,.52,.68,.83,1)], [.315,.276,.215,.158,.092,.058,.023],6 if far else 8)
 topspec=[]
 for i in range(11):
  a=i*2.39996+rng.uniform(-.33,.34); u=Vector((math.cos(a),math.sin(a),0));w=Vector((-u[1],u[0],0));up=Vector((0,0,1))
  t=.48+(i/11)*.474; p=trunk(t); l=(3.75-1.65*(i/11)**1.9)*rng.uniform(.72,1.21)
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
   for l in range(53):
    aa=rg.random()*math.tau;rad=rg.random()**.55*rr*.59;root=end+Vector((math.cos(aa)*rad,math.sin(aa)*rad,rg.uniform(-.20,.34)*rr))
    a=aa+rg.uniform(-.8,.8);dd=Vector((math.cos(a),math.sin(a),rg.uniform(.39,1.4))).normalized()
    side=Vector((-dd.y,dd.x,0)).normalized();L=rg.uniform(.14,.275)*rr;W=L*rg.uniform(.063,.118)
    i=len(v);vv=[root-side*W,root+side*W,root+dd*L,root+dd*L*.43+Vector((0,0,W*.8))]
    v.extend([tuple(p) for p in vv]);f.extend([(i,i+1,i+3),(i+1,i+2,i+3),(i+2,i,i+3)])
    k=rg.uniform(.77,1.26);co.extend([(.077*k,.130*k,.040*k),(.082*k,.17*k,.048*k),(.127*k,.213*k,.068*k),(.102*k,.201*k,.064*k)])
 nm=f'GwanseongPine_{j}'
 g=bpy.data.meshes.new(nm);g.from_pydata([tuple(Vector(p)*.001) for p in v],[],f);g.update()
 colors=g.color_attributes.new(name='Col',domain='POINT',type='FLOAT_COLOR')
 for i,col in enumerate(co):colors.data[i].color=(*col,1)
 g.materials.append(grassM)
 return g
high=[prototype(j,False) for j in range(2)]
for i in range(2):
 m=prototype(i,True);o=bpy.data.objects.new(f'GardenFarPrototype_pine_{i}',m);C[1].objects.link(o);o.parent=root;o.hide_render=True;assets.append(o)
forest=A
# Keep the original DSM grass beneath the planted woods; no false strips or new trail geometry.
inside=prep(forest.buffer(-1.2))
guard=unary_union([inc(q) for q in D['guardArea']])
radius=[max(math.hypot(v.co.x,v.co.y) for v in mesh0.vertices)*1000 for mesh0 in high]
protectedDistance=[]
def candidates():
 rng=random.Random(20261217);a,b,c,d=forest.bounds;s=5.2
 for i in range(math.floor(a/s),math.ceil(c/s)):
  for j in range(math.floor(b/s),math.ceil(d/s)):
   x=(i+rng.uniform(.15,.84))*s;y=(j+rng.uniform(.15,.84))*s;p=Point(x,y)
   if not inside.covers(p):continue
   prob=.70+.18*math.sin(x*.071+y*.15)+.08*math.cos(x*.22+y*.075)
   if rng.random()>prob:continue
   sy=rng.uniform(.72,1.36);yield x,y,rng.randrange(2),sy,rng.uniform(.81,1.17),rng.uniform(0,math.tau)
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
 o=bpy.data.objects.new(f'Pine_{j}_{len(placements)}',high[j]);C[1].objects.link(o);o.parent=p;o.location=Vector(p0(x,y,z(x,y)-.075))-p.location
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
mesh('Reference_only_Existing_East_Sea_QA_Surface',wv,wf,[(.040,.135,.19)]*len(wv),2,context,True,False)
O.mkdir(parents=True,exist_ok=True)
bpy.ops.object.select_all(action='DESELECT')
for ob in assets:ob.select_set(True)
bpy.context.view_layer.objects.active=root
bpy.ops.export_scene.gltf(filepath=str(O/'gwanseong-pine-edge.glb'),use_selection=True,export_format='GLB',export_gpu_instances=True,export_extras=True,export_yup=True,export_vertex_color='MATERIAL')
Sce=bpy.context.scene;Sce.render.engine='CYCLES';Sce.cycles.samples=32;Sce.cycles.use_denoising=False
Sce.render.image_settings.file_format='JPEG';Sce.render.image_settings.quality=94;Sce.render.resolution_x=1110;Sce.render.resolution_y=720
Sce.world=bpy.data.worlds.new('동해 해안 하늘');Sce.world.use_nodes=True;BG=Sce.world.node_tree.nodes.get('Background');BG.inputs[0].default_value=(.45,.68,.92,1);BG.inputs[1].default_value=.42
sun=bpy.data.lights.new('동해 사광','SUN');sun.energy=3.35;sun.angle=.13;ob=bpy.data.objects.new('동해 사광',sun);C[2].objects.link(ob);ob.rotation_euler=Vector((-.55,.44,-.71)).to_track_quat('-Z','Y').to_euler()
def cam(n,a,b,l):
 d=bpy.data.cameras.new(n);d.clip_start=.00014;d.clip_end=5;d.lens=l;ob=bpy.data.objects.new(n,d);C[2].objects.link(ob)
 ob.location=Vector(a)*.001;ob.rotation_euler=(Vector(b)*.001-ob.location).to_track_quat('-Z','Y').to_euler();return ob
a,b=D['detailView'];q=z(a,b)
cams=[('shore',cam('사구 쪽 낮은 모래 지표와 바다 너머 해송',(X+37,Y-36,Z+22),(X-8,Y+11,Z+5.4),44)),('pines',cam('해송 잎과 뿌리의 접지',(a+14,b-14,z(a+14,b-14)+3.6),(a-3,b+4,q+5.2),36))]
Sce.camera=cams[0][1];bpy.ops.wm.save_as_mainfile(filepath=str(O/'gwanseong-pine-edge.blend'),compress=True)
(O/'gwanseong-metrics.json').write_text(json.dumps(dict(root=[X,Y,Z],viewElevationNatural=[Z/2,q/2],pebbles=sp,trees=len(placements),spatialBatches=len(batch),placements=placements,minCrownProjectedMarginM=min(protectedDistance),seaSceneDatumM=W['v'][0][2],mesh=metrics),ensure_ascii=False,indent=2)+'\n')
if '--render' in sys.argv:
 for n,cam0 in cams:
  Sce.camera=cam0;Sce.render.filepath=str(O/f'gwanseong-{n}.jpg');bpy.ops.render.render(write_still=True)
