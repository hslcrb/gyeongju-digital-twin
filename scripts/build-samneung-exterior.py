"""Native Samneung exterior. Five closed mound bodies, public approach, and location-anchored pine meshes."""
import bpy,sys,math,json,os,random
from pathlib import Path
from collections import Counter
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0,os.environ['BLENDER_VENDOR'])
from shapely import constrained_delaunay_triangles
from shapely.geometry import Point,Polygon,LineString,box
from shapely.prepared import prep
from shapely.ops import unary_union
D0,T0,OUT=map(Path,sys.argv[sys.argv.index('--')+1:sys.argv.index('--')+4])
D=json.loads(D0.read_text());G=next(iter(json.loads(T0.read_text()).values()))
bpy.ops.wm.read_factory_settings(use_empty=True)
BV=BVHTree.FromPolygons(G['v'],G['f'],all_triangles=True)
def z(x,y):
 p=BV.ray_cast((x,y,1400),(0,0,-1),1800)[0]
 assert p is not None,(x,y)
 return p.z
X,Y=D['target']; Z=z(X,Y)
def coll(n):
 c=bpy.data.collections.new(n);bpy.context.scene.collection.children.link(c);return c
C=[coll(n) for n in ['01 삼릉 외부 봉분 세 기','02 공개 길과 잔디 지면','03 편집 가능한 송림','04 검수용 기존 DSM·카메라 (비배포)']]
ROOT=bpy.data.objects.new('samneung-exterior-focus',None);C[0].objects.link(ROOT);ROOT.location=(X/1000,Y/1000,Z/1000);ROOT['osm_park']=793392343;ROOT["mounds"]=3
XPORT=[ROOT]; stats={};trees={}
def mat(n,rough=.83):
 m=bpy.data.materials.new(n);m.use_nodes=True;p=m.node_tree.nodes.get('Principled BSDF')
 a=m.node_tree.nodes.new('ShaderNodeVertexColor');a.layer_name='Col';m.node_tree.links.new(a.outputs['Color'],p.inputs['Base Color']);p.inputs['Roughness'].default_value=rough
 return m
turf=mat('잔디와 흙길 · 정점색'); pine=mat('카키색 침엽수 · 정점색')
p0=lambda x,y,q:((x-X)/1000,(y-Y)/1000,(q-Z)/1000)
def tone(col,x,y,q,a=.16):
 f=1+a*(.55*math.sin(x*.29-y*.13)+.3*math.cos(x*2.5+y*3.61)+.15*math.sin(x*6.8-y*8.91))
 return tuple(v*f for v in col)
def make(n,v,f,c,idx=0,export=True,smooth=False,local=False,mat_=turf):
 m=bpy.data.meshes.new(n);m.from_pydata(v if local else [p0(*p) for p in v],[],f);m.update();m.materials.append(mat_)
 col=m.color_attributes.new(name='Col',type='FLOAT_COLOR',domain='POINT')
 for a,b in zip(col.data,c):a.color=(*b,1)
 if smooth:
  for face in m.polygons:face.use_smooth=True
 if idx is None:return m
 ob=bpy.data.objects.new(n,m);C[idx].objects.link(ob);ob.parent=ROOT
 if export:XPORT.append(ob);stats[n]=[len(v),len(f)]
 return ob
def polys(p):return [o for o in getattr(p,'geoms',[p]) if o.geom_type=='Polygon' and o.area>.001]
def cover(n,shape,offset,color,size=4,skirt=False):
 v=[];f=[];co=[];refs={}
 def idx(x,y):
  q=(round(x,6),round(y,6))
  if q not in refs:refs[q]=len(v);v.append((*q,z(*q)+offset));co.append(tone(color,*v[-1]))
  return refs[q]
 for p in polys(shape):
  a,b,c,d=p.bounds
  for x in range(math.floor(a),math.ceil(c),size):
   for y in range(math.floor(b),math.ceil(d),size):
    for q in polys(p.intersection(box(x,y,x+size,y+size))):
     for tt in constrained_delaunay_triangles(q).geoms:
      pp=list(tt.exterior.coords)[:-1]
      if not tt.exterior.is_ccw:pp.reverse()
      ids=tuple(idx(*k) for k in pp)
      if len(set(ids))==3:f.append(ids)
  if skirt:
   ring=list(p.exterior.coords)
   if not p.exterior.is_ccw:ring.reverse()
   for a,b in zip(ring,ring[1:]):
    aa,bb=idx(*a),idx(*b);k=len(v);v.extend([(*a,z(*a)-.10),(*b,z(*b)-.10)]);co.extend([tone(color,*v[-2]),tone(color,*v[-1])]);f.append((aa,k,k+1,bb))
 return make(n,v,f,co,1)
lawn=Polygon(D['lawn']); mp=[Polygon(m['outline']) for m in D['mounds']]
PATH=unary_union([LineString(x).buffer(3.14*.5,cap_style='flat',quad_segs=6) for k,a in D['paths'].items() for x in a])
pass  # keep the existing web paths, mapped public lines are geometry exclusions only
cover('Samneung_Lawn_Clearings_No_Mound_Overlap',lawn.difference(unary_union(mp)).difference(PATH),.086,(.222,.302,.084),4)
# The real regional mesh is included in the .blend only to make build camera QA self-contained.
make('검수용_기존_경주_DSM',G['v'],G['f'],[tone((.172,.255,.071),*p,.08) for p in G['v']],3,False,True)
crest=[]
def mound1(row,q,i):
 pts=list(q.exterior.coords)[:-1]
 if not q.exterior.is_ccw:pts.reverse()
 base=sorted(z(*p) for p in pts)[len(pts)//2]
 cx,cy,h=row['peaks'][0];n0=len(pts)
 ring=[tuple(a+(b-a)*r/5 for a,b in zip(pts[j],pts[(j+1)%n0])) for j in range(n0) for r in range(5)]
 lev=[z(*p) for p in ring];N=len(ring);K=32
 v=[];f=[]
 for j in range(K):
  t=1-j/K
  for (x,y),g in zip(ring,lev):
   u=cx+(x-cx)*t;w=cy+(y-cy)*t;a=math.atan2(y-cy,x-cx)
   zz=base+(g-base)*t**4+h*(1-t*t)**1.30+(.18*math.sin(3*a+.7)+.09*math.cos(4*a))*t*(1-t)+.115
   v.append((u,w,zz))
 v.append((cx,cy,base+h+.115))
 for j in range(K-1):
  for k in range(N):
   kk=(k+1)%N;f.append((j*N+k,j*N+kk,(j+1)*N+kk,(j+1)*N+k))
 f.extend(((K-1)*N+k,(K-1)*N+(k+1)%N,K*N) for k in range(N))
 a0=len(v);v.extend((x,y,g-.72) for (x,y),g in zip(ring,lev))
 f.extend((k,a0+k,a0+(k+1)%N,(k+1)%N) for k in range(N));f.append(tuple(reversed(range(a0,a0+N))))
 name='Samneung_Mound_'+row['id'];ob=make(name,v,f,[tone((.221-.007*i,.295-.003*i,.085),*p,.10) for p in v],smooth=True)
 ob['survey']=False;ob['reference_height']=h;crest.append([row['id'],base,max(p[2] for p in v)])
for i,(m,p) in enumerate(zip(D['mounds'],mp)):mound1(m,p,i)
def tube(v,f,a,b,r,n=6,r2=None):
 a=Vector(a);b=Vector(b)
 if (b-a).length<1e-6:return
 t=(b-a).normalized();u=t.cross(Vector((.237,.512,.817))).normalized();w=t.cross(u).normalized()
 I=len(v)
 for base,c in [(a,r),(b,r if r2 is None else r2)]:
  for j in range(n):v.append(tuple(base+(math.cos(j*math.tau/n)*u+math.sin(j*math.tau/n)*w)*c))
 f.extend((I+j,I+(j+1)%n,I+n+(j+1)%n,I+n+j) for j in range(n))
 f.extend([tuple(I+j for j in reversed(range(n))),tuple(I+n+j for j in range(n))])
# Three low exterior granite table forms visible west of the lower mound in KHS front photo.
stone=mat('상석 · 거친 화강석',.91)
for j in range(3):
 cx,cy,_=D['mounds'][0]['peaks'][0];x=cx-12.9;y=cy+(j-1)*3.35;g=z(x,y)
 vs=[];fs=[];cs=[]
 def boxstone(x,y,z0,a,b,h,gray,c,num):
  k=len(vs)
  for l in (0,1):
   for q,(mx,my) in enumerate([(-1,-1),(1,-1),(1,1),(-1,1)]):
    vs.append((x+mx*a/2,y+my*b/2,z0+l*h));f=.89+.13*(l+q%2)/2;cs.append(tuple(f*v for v in gray))
  fs.extend([tuple(k+i for i in q) for q in ((0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7))])
 for o in [-.50,.50]:
  boxstone(x,y+o,g,.64,.31,.36,(.27,.25,.21),.0,0)
 boxstone(x,y,g+.34,.83,1.64,.26,(.52,.50,.45),.0,1)
 make(f'Samneung_Public_West_Granite_Table_{j+1}',vs,fs,cs,1,mat_=stone)
# Two representative pine silhouettes authored from public image form, not stem survey.
# One structure per tree: rotate/scale the identical near/far variants at the identical positions.
def prototype(j,far=False):
 rng=random.Random(72598+905*j);v=[];f=[];co=[]
 def branch(ps,rr,n=6):
  for k in range(1,len(ps)):
   i=len(v);tube(v,f,ps[k-1],ps[k],rr[k-1],n,rr[k]);co.extend([(.119,.067,.034) if (m%3) else (.165,.082,.044) for m in range(len(v)-i)])
 H=12.0+2.1*j;lea=2.18 if not j else -1.84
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
 nm=f'SamneungPine_{j}'
 return make(nm,[tuple(Vector(p)*.001) for p in v],f,co,None,False,False,True,pine)
high=[prototype(j,False) for j in range(2)]
for i in range(2):
 m=prototype(i,True);o=bpy.data.objects.new(f'GardenFarPrototype_pine_{i}',m);C[2].objects.link(o);o.parent=ROOT;o.hide_render=True;XPORT.append(o)
forest=unary_union([Polygon(s['outer'],s['holes']) for s in D['woodland'].values()]).difference(lawn.buffer(2.8)).difference(PATH.buffer(1.75))
# Keep the original DSM grass beneath the planted woods; no false strips or new trail geometry.
inside=prep(forest.buffer(-1.2))
def candidates():
 rng=random.Random(20261217);a,b,c,d=forest.bounds;s=6.35
 for i in range(math.floor(a/s),math.ceil(c/s)):
  for j in range(math.floor(b/s),math.ceil(d/s)):
   x=(i+rng.uniform(.15,.84))*s;y=(j+rng.uniform(.15,.84))*s;p=Point(x,y)
   if not inside.covers(p):continue
   prob=.70+.18*math.sin(x*.071+y*.15)+.08*math.cos(x*.22+y*.075)
   if rng.random()>prob:continue
   sy=rng.uniform(.72,1.36);yield x,y,rng.randrange(2),sy,rng.uniform(.81,1.17),rng.uniform(0,math.tau)
batch={}; placements=[]
for x,y,j,s,w,ang in candidates():
 k=(j,math.floor(x/19),math.floor(y/19))
 if k not in batch:
  o=bpy.data.objects.new('초화묶음_0_pine_%d_%d_%d'%k,None);C[2].objects.link(o);o.parent=ROOT;o.location=p0((k[1]+.5)*19,(k[2]+.5)*19,Z);batch[k]=o;XPORT.append(o)
 p=batch[k]
 o=bpy.data.objects.new(f'Pine_{j}_{len(placements)}',high[j]);C[2].objects.link(o);o.parent=p;o.location=Vector(p0(x,y,z(x,y)-.12))-p.location
 o.rotation_euler=(0,0,ang);o.scale=(s*w,s*w,s);XPORT.append(o);placements.append([x,y,z(x,y),j,s,w,ang])
OUT.mkdir(exist_ok=True,parents=True)
bpy.ops.object.select_all(action='DESELECT')
for o in XPORT:o.select_set(True)
bpy.context.view_layer.objects.active=ROOT
bpy.ops.export_scene.gltf(filepath=str(OUT/'samneung-exterior.raw.glb'),export_format='GLB',use_selection=True,export_gpu_instances=True,export_extras=True,export_vertex_color='MATERIAL',export_yup=True)
(OUT/'samneung-exterior-metrics.json').write_text(json.dumps(dict(origin=[X,Y,Z],viewElevationNatural=[z(*D[k])/2 for k in ('moundView','publicPathView')],moundCrests=crest,trees=len(placements),spatialBatches=len(batch),placements=placements,meshStats=stats),ensure_ascii=False,indent=2)+'\n')
S=bpy.context.scene;S.render.engine='CYCLES';S.cycles.samples=27;S.cycles.use_denoising=False;S.render.image_settings.file_format='JPEG';S.render.image_settings.quality=92;S.render.resolution_x=1190;S.render.resolution_y=710
S.world=bpy.data.worlds.new('가벼운 주광');S.world.use_nodes=True;bg=S.world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.45,.66,.91,1);bg.inputs[1].default_value=.38
sun=bpy.data.lights.new('낮의 사광','SUN');sun.energy=3.1;sun.angle=.13;o=bpy.data.objects.new('낮의 사광',sun);C[3].objects.link(o);o.rotation_euler=Vector((.61,.34,-.62)).to_track_quat('-Z','Y').to_euler()
S.view_settings.view_transform='AgX'
def cam(n,a,b,l):
 d=bpy.data.cameras.new(n);d.clip_start=.00018;d.clip_end=4;d.lens=l;o=bpy.data.objects.new(n,d);C[3].objects.link(o);o.location=Vector(a)*.001;o.rotation_euler=(Vector(b)*.001-o.location).to_track_quat('-Z','Y').to_euler();return o
cx,cy=D['publicPathView']
cams=[('overview',cam('잔디 공터와 세 봉분', (X-58,Y-64,Z+53),(X+1,Y,Z+2),43)),('lawn',cam('산책로에서 본 삼릉',(X-28,Y-47,z(X-28,Y-47)+11.0),(X+1,Y+1,Z+3.2),31)),('pines',cam('송림과 흙길',(cx-9,cy-12,z(cx-9,cy-12)+2.4),(cx+4,cy-1,z(cx+4,cy-1)+5),32))]
S.camera=cams[0][1];bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'samneung-exterior.blend'),compress=True)
if '--render' in sys.argv:
 for n,c in cams:
  S.camera=c;S.render.filepath=str(OUT/f'samneung-{n}.jpg');bpy.ops.render.render(write_still=True)
