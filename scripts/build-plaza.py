"""Photo-led public land paving only. No tunnel, water, entrances or streets."""
import math,os,sys,json
from pathlib import Path
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.noise import fractal
sys.path.insert(0,os.environ['BLENDER_VENDOR'])
from shapely.geometry import Polygon,Point,LineString,box
from shapely.ops import unary_union
from shapely import constrained_delaunay_triangles
D0,S0,O=map(Path,sys.argv[sys.argv.index('--')+1:sys.argv.index('--')+4]);D=json.loads(D0.read_text());R=json.loads(S0.read_text());G=next(v for k,v in R.items() if '절단한_DSM' in k)
bpy.ops.wm.read_factory_settings(use_empty=True)
def group(n):
 c=bpy.data.collections.new(n);bpy.context.scene.collection.children.link(c);return c
A=group('01 용오름광장 · 육지 포장');B=group('02 원 감포 지형과 바다 · 검수용')
bvh=BVHTree.FromPolygons(G['v'],G['f'],all_triangles=True)
def sample(x,y):
 v,_,k,_=bvh.ray_cast((x,y,250),(0,0,-1),520);assert v is not None,(x,y)
 return v.z,k
X,Y=D['target'];Z=sample(X,Y)[0]
O.mkdir(exist_ok=True,parents=True)
world=bpy.data.objects.new('YongoreumPlaza_WorldAnchor',None);A.objects.link(world);world.location=(X/1000,Y/1000,Z/1000);world['land_only']=True;world['original_surface_height_approx_only']=True
def mat(n,roughness):
 m=bpy.data.materials.new(n);m.use_nodes=True;r=m.node_tree.nodes.get('Principled BSDF');r.inputs['Roughness'].default_value=roughness
 c=m.node_tree.nodes.new('ShaderNodeVertexColor');c.layer_name='Col';m.node_tree.links.new(c.outputs['Color'],r.inputs['Base Color'])
 return m
landM=mat('감포광장 · 색 면 끝의 버텍스 보간',.89);seaM=mat('감포 기존 바다 표시 · 검수용',.50)
def polys(g):return [q for q in getattr(g,'geoms',[g]) if q.geom_type=='Polygon' and q.area>1e-8]
def sh(q):return Polygon(q['outer'],q['holes'])
def make(n,v,f,rgb,nn,c,m):
 g=bpy.data.meshes.new(n);g.from_pydata([((x-X)/1000,(y-Y)/1000,(z-Z)/1000) for x,y,z in v],[],f);g.update();g.materials.append(m)
 c0=g.color_attributes.new(name='Col',type='FLOAT_COLOR',domain='POINT')
 for a,b in zip(c0.data,rgb):a.color=(*b,1)
 for q in g.polygons:q.use_smooth=True
 if nn is not None:g.normals_split_custom_set_from_vertices(nn)
 o=bpy.data.objects.new(n,g);c.objects.link(o);o.parent=world;return o
def blend_attr(f,index,x,y):
 a,b,c=[G['v'][i] for i in f];co=[G[index][i] for i in f]
 den=(b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1])
 u=((x-a[0])*(c[1]-a[1])-(c[0]-a[0])*(y-a[1]))/den;v=((b[0]-a[0])*(y-a[1])-(x-a[0])*(b[1]-a[1]))/den
 return tuple((1-u-v)*p+u*q+v*r for p,q,r in zip(*co))
S=unary_union([sh(q) for q in D['base']]);zones={k:unary_union([sh(p) for p in z]) for k,z in D['zones'].items()};T=[Polygon([G['v'][j][:2] for j in f]) for f in G['f']]
colors={'chalk':(.49,.55,.52),'mist':(.34,.51,.56),'aqua':(.066,.430,.475),'deep':(.111,.278,.451),'terracotta':(.40,.237,.107)}
def mix(a,b,t):return tuple((1-t)*x+t*y for x,y in zip(a,b))
def ease(x):x=max(0,min(1,x));return x*x*(3-2*x)
XPORT=[world]
counts={}
for key,L in zones.items():
 if L.is_empty:continue
 V=[];F=[];C=[];N=[];M={}
 def at(x,y,i):
  s=(round(x,6),round(y,6))
  if s in M:return M[s]
  p=Point(x,y);f=G['f'][i];old=blend_attr(f,'rgb',x,y)
  normal=Vector(blend_attr(f,'normals',x,y)).normalized()
  h=blend_attr(f,'v',x,y)[2]
  edge=S.boundary.distance(p);t=ease(edge/(.80 if key=='terracotta' else .88))
  # Tiny exposed aggregate + paving surface, not any new topography.
  noise=fractal(Vector(((x-X)*1.25,(y-Y)*1.25,.318)),.9,2.13,2.3)
  phase=(.75*x-1.5*y)%1.6
  joint=math.exp(-(min(phase,1.6-phase)/.035)**2)*.041
  col=tuple(v*(.90+.12*noise-joint) for v in colors[key])
  V.append((x,y,h+.007+t*(.018+.0035*(noise-.6))))
  C.append(mix(old,col,t));N.append(normal);M[s]=len(V)-1;return len(V)-1
 for i,tri in enumerate(T):
  if tri.is_empty or tri.area<1e-8:continue
  for p in polys(tri.intersection(L)):
   a,b,c,d=p.bounds;step=1.05
   for k in range(math.floor(a/step),math.ceil(c/step)):
    for n in range(math.floor(b/step),math.ceil(d/step)):
     for q in polys(p.intersection(box(k*step,n*step,(k+1)*step,(n+1)*step))):
      for f in constrained_delaunay_triangles(q).geoms:
       ring=list(f.exterior.coords)[:-1]
       if not f.exterior.is_ccw:ring.reverse()
       a0=tuple(at(*v,i) for v in ring)
       if len(set(a0))==3:F.append(a0)
 if not F:continue
 n=make('YongoreumPlaza_Paving_'+key,V,F,C,N,A,landM);n['dry_surface_only']=True;XPORT.append(n);counts[key]=[len(V),len(F)]
# Photo-observed brown bank guard on dry land, respecting the existing canal footprint.
r=LineString(D['rail']); vv=[];ff=[];cc=[]
def beam(P,Q,width,height,color):
 P=Vector(P);Q=Vector(Q);v=(Q-P).normalized();n=Vector((-v.y,v.x,0)).normalized()
 k=Vector((0,0,1));e=n.cross(v).normalized()
 if n.length<1e-6:n=Vector((1,0,0));e=Vector((0,1,0))
 i=len(vv)
 for a in [P,Q]:
  vv.extend(tuple(a+n*u*width*.5+e*w*height*.5) for u,w in [(-1,-1),(1,-1),(1,1),(-1,1)])
 ff.extend([tuple(i+j for j in t) for t in [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]])
 cc.extend([tuple(v*(.91+.035*(j%4)) for v in color) for j in range(8)])
def at_d(d):
 q=r.interpolate(d);return q.x,q.y,sample(q.x,q.y)[0]
number=round(r.length/2.54)
ps=[at_d(i*r.length/number) for i in range(number+1)]
for x,y,z in ps:
 beam((x,y,z-.012),(x,y,z+1.13),.125,.125,(.177,.073,.031))
 beam((x,y,z+1.13),(x,y,z+1.147),.156,.156,(.226,.111,.055))
for p,q in zip(ps,ps[1:]):
 for z in (.31,.64,.99):
  beam((p[0],p[1],p[2]+z),(q[0],q[1],q[2]+z),.078,.074,(.223,.108,.045))
railM=mat('공개 수변의 갈색 난간 · 근사',.84)
rail=make('YongoreumPlaza_Dry_Canal_Railing',vv,ff,cc,None,A,railM)
for f in rail.data.polygons:f.use_smooth=False
XPORT.append(rail)
counts['landwardRail']=[len(vv),len(ff)]
make('Reference_only_Gampo_Existing_DSM',G['v'],G['f'],G['rgb'],G['normals'],B,landM)
for name,g in R.items():
 if ('수심' in name or '방파제' in name or '아스팔트' in name) and len(g['v']):
  vv=g['v'];cc=[(.027,.130,.165)]*len(vv) if '수심' in name else g['rgb']
  make('Reference_only_'+name,vv,g['f'],cc,g['normals'],B,seaM if '수심' in name else landM)
bpy.ops.object.select_all(action='DESELECT')
for o in XPORT:o.select_set(True)
bpy.context.view_layer.objects.active=world
bpy.ops.export_scene.gltf(filepath=str(O/'gampo-yongoreum-plaza.raw.glb'),use_selection=True,export_format='GLB',export_yup=True,export_extras=True,export_vertex_color='MATERIAL')
S0=bpy.context.scene;S0.render.engine='CYCLES';S0.cycles.samples=22;S0.cycles.use_denoising=False;S0.render.image_settings.file_format='JPEG';S0.render.image_settings.quality=93;S0.render.resolution_x=1140;S0.render.resolution_y=720
S0.world=bpy.data.worlds.new('감포 사광·주간');S0.world.use_nodes=True;b=S0.world.node_tree.nodes.get('Background');b.inputs[0].default_value=(.56,.69,.86,1);b.inputs[1].default_value=.45
l=bpy.data.lights.new('낮 긴 그림자','SUN');l.energy=3.00;l.angle=.12;o=bpy.data.objects.new(l.name,l);B.objects.link(o);o.rotation_euler=Vector((-.50,.57,-.68)).to_track_quat('-Z','Y').to_euler()
def cam(n,a,t,l):
 d=bpy.data.cameras.new(n);d.clip_start=.00015;d.clip_end=5;d.lens=l;o=bpy.data.objects.new(n,d);B.objects.link(o);o.location=Vector(a)*.001;o.rotation_euler=(Vector(t)*.001-o.location).to_track_quat('-Z','Y').to_euler();return o
c,d=D['close'];zc=sample(c,d)[0]
frames=[('overview',cam('현재 공개 광장의 물결 모양 색띠',(X+87,Y-42,Z+87),(X-3,Y+1,Z+.15),36)),('details',cam('마른 포장과 인접 기존 바다',(c-21,d-24,zc+9),(c-9,d+8,zc+.45),39))]
S0.camera=frames[0][1]
bpy.ops.wm.save_as_mainfile(filepath=str(O/'gampo-yongoreum-plaza.blend'),compress=True)
(O/'gampo-yongoreum-plaza-metrics.json').write_text(json.dumps(dict(anchor=[X,Y,Z],close=[c,d,zc],surfaces=counts,squareM=S.area),ensure_ascii=False,indent=2)+'\n')
if '--render' in sys.argv:
 for n,o in frames:
  S0.camera=o;S0.render.filepath=str(O/f'gampo-yongoreum-plaza-{n}.jpg');bpy.ops.render.render(write_still=True)
