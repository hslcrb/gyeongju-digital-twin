"""Existing Hwangseong pine grove, mapped trail surfaces, native low woodland cover."""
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
X,Y=D['targets']['fork']; Z=z(X,Y)
def coll(n):
 c=bpy.data.collections.new(n);bpy.context.scene.collection.children.link(c);return c
C=[coll(n) for n in ['01 황성공원 숲길','02 공개 길과 지면','03 편집 가능한 수관과 초본','04 검수용 기존 DSM·카메라 (비배포)']]
ROOT=bpy.data.objects.new('hwangseong-park-focus',None);C[0].objects.link(ROOT);ROOT.location=(X/1000,Y/1000,Z/1000);ROOT['osm_park']=545261145;ROOT['scope']='representative photographed woods, not surveyed tree inventory'
XPORT=[ROOT]; stats={};trees={}
def mat(n,rough=.83):
 m=bpy.data.materials.new(n);m.use_nodes=True;p=m.node_tree.nodes.get('Principled BSDF')
 a=m.node_tree.nodes.new('ShaderNodeVertexColor');a.layer_name='Col';m.node_tree.links.new(a.outputs['Color'],p.inputs['Base Color']);p.inputs['Roughness'].default_value=rough
 return m
turf=mat('잔디와 흙길 · 정점색'); pine=mat('침엽수·활엽수와 초본 정점색')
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
def tube(v,f,a,b,r,n=6,r2=None):
 a=Vector(a);b=Vector(b)
 if (b-a).length<1e-6:return
 t=(b-a).normalized();u=t.cross(Vector((.237,.512,.817))).normalized();w=t.cross(u).normalized()
 I=len(v)
 for base,c in [(a,r),(b,r if r2 is None else r2)]:
  for j in range(n):v.append(tuple(base+(math.cos(j*math.tau/n)*u+math.sin(j*math.tau/n)*w)*c))
 f.extend((I+j,I+(j+1)%n,I+n+(j+1)%n,I+n+j) for j in range(n))
 f.extend([tuple(I+j for j in reversed(range(n))),tuple(I+n+j for j in range(n))])
def tree(j,kind,far=False):
 rng=random.Random(72598+905*j);v=[];f=[];co=[]
 def branch(ps,rr,n=7):
  # Shared rings, not intersecting segments: continuous trunk and shaded bark ridges.
  I=len(v);ps=[Vector(p) for p in ps]
  for ix,(pt,rad) in enumerate(zip(ps,rr)):
   d=(ps[min(ix+1,len(ps)-1)]-ps[max(ix-1,0)]).normalized()
   u=d.cross(Vector((.237,.512,.817))).normalized();w=d.cross(u).normalized()
   for k in range(n):
    a=math.tau*k/n
    rr0=rad*(1+.09*math.sin(a*3+.2)+.06*math.cos(a*7+.35))
    v.append(tuple(pt+(math.cos(a)*u+math.sin(a)*w)*rr0))
    c=.81+.12*math.cos(a*3+.2)+.08*math.sin(a*7+.35)+.07*math.sin(ix*.57+k*8.1)
    co.append((.162*c,.089*c,.043*c))
  for ix in range(len(ps)-1):
   for k in range(n):
    j=(k+1)%n;s=I+ix*n;f.append((s+k,s+j,s+n+j,s+n+k))
  f.append(tuple(reversed(range(I,I+n))));f.append(tuple(range(I+(len(ps)-1)*n,I+len(ps)*n)))
 H=(14.9+1.45*j) if kind=='pine' else (10.8+1.75*j);lea=2.20 if not j else -1.75
 def trunk(t):return Vector((lea*t*t,.50*math.sin(t*3),H*t))
 branch([trunk(s) for s in (0,.17,.32,.52,.68,.83,1)], [.37,.31,.235,.177,.103,.059,.025],7 if far else 12)
 topspec=[]
 for i in range(11):
  a=i*2.39996+rng.uniform(-.33,.34); u=Vector((math.cos(a),math.sin(a),0));w=Vector((-u[1],u[0],0));up=Vector((0,0,1))
  t=.48+(i/11)*.474; p=trunk(t); l=(4.7-2.1*(i/11)**1.75)*rng.uniform(.72,1.21)
  elbow=p+u*.51*l+up*(.085*l); tip=p+u*l+up*(.58+.35*(i/11));branch([p,elbow,tip],[.108*(1-i/17),.065,.014],4 if far else 6)
  for j0 in range(3):
   pt=elbow.lerp(tip,(j0+.2)/3.0)
   for sgn in (-1,1):
    end=pt+(u*rng.uniform(.25,.63)+w*sgn*rng.uniform(.39,.96)+up*rng.uniform(.37,.81))*(1-i/21)
    topspec.append((end,u,w,1-i*.023))
    if not far:branch([pt,pt.lerp(end,.40),end],[.035,.020,.004],4)
 bark_faces=len(f)
 for end,u,w,rr in topspec:
  seed=int(end.x*6005+end.y*1257+end.z*6039)
  rg=random.Random(seed)
  if True:
   # Bowed open fans at actual near twig ends. No opaque spheres or photo cutouts.
   W=rr*rg.uniform(1.06,1.56)*(1.2 if kind=='broad' else 1)
   for a in (.18,1.18,2.27):
    d=Vector((math.cos(a),math.sin(a),.17));s=Vector((-d.y,d.x,0));pt=end-d*.45*W
    i=len(v);v.extend([tuple(pt-s*.20*W),tuple(pt+d*.49*W-s*.42*W),tuple(pt+d*W+Vector((0,0,W*.43 if kind=='broad' else W*.30))),tuple(pt+d*.46*W+s*.41*W),tuple(pt+d*.48*W+Vector((0,0,W*.18)))])
    f.extend([(i,i+1,i+4),(i+1,i+2,i+4),(i+2,i+3,i+4),(i+3,i,i+4)]);co.extend([(.089,.156,.051),(.106,.210,.062),(.142,.253,.081),(.109,.209,.067),(.094,.188,.064)])
  if not far:
   for l in range(29):
    aa=rg.random()*math.tau;rad=rg.random()**.55*rr*.59;root=end+Vector((math.cos(aa)*rad,math.sin(aa)*rad,rg.uniform(-.20,.34)*rr))
    a=aa+rg.uniform(-.8,.8);dd=Vector((math.cos(a),math.sin(a),rg.uniform(.39,1.4))).normalized()
    side=Vector((-dd.y,dd.x,0)).normalized();L=rg.uniform(.16,.30)*rr;W=L*(rg.uniform(.26,.41) if kind=='broad' else rg.uniform(.065,.115))
    i=len(v);vv=[root-side*W,root+side*W,root+dd*L,root+dd*L*.43+Vector((0,0,W*.8))]
    v.extend([tuple(p) for p in vv]);f.extend([(i,i+1,i+3),(i+1,i+2,i+3),(i+2,i,i+3)])
    k=rg.uniform(.77,1.26);co.extend([(.077*k,.130*k,.040*k),(.082*k,.17*k,.048*k),(.127*k,.213*k,.068*k),(.102*k,.201*k,.064*k)])
 nm=f'Hwangseong_{kind}_{j}'
 M=make(nm,[tuple(Vector(p)*.001) for p in v],f,co,None,False,False,True,pine)
 for face in M.polygons:
  if face.index<bark_faces:face.use_smooth=True
 return M
def tuft(j,far=False):
 rng=random.Random(742341+j*76);v=[];f=[];co=[]
 def g(p,ff,clr):
  k=len(v);v.extend(p);f.extend(tuple(k+i for i in q) for q in ff);co.extend(clr)
 for k in range(4 if far else 11):
  a=k*2.4+rng.uniform(-.17,.17);u=Vector((math.cos(a),math.sin(a),0));s=Vector((-u.y,u.x,0));up=Vector((0,0,1));base=u*rng.uniform(.01,.10)
  h=rng.uniform(.23,.42);ll=rng.uniform(.18,.37);ti=base+u*ll+up*h*.56
  rr=base+u*ll*.49+up*h*.96;w=rng.uniform(.014,.024);join=base+u*.025+up*h*.49
  g([base,join-s*w,rr-s*w*.6,ti,rr+s*w*.55,join+s*w,rr+up*.018],[(0,1,5),(1,2,6),(1,6,5),(5,6,4),(2,3,6),(6,3,4)],[(.063,.164,.043),(.075,.185,.055),(.108,.224,.071),(.150,.268,.078),(.101,.218,.063),(.076,.196,.052),(.108,.234,.072)])
 for k in range(2 if far else 3):
  a=k*2.4+j*.73;x=math.cos(a)*.11;y=math.sin(a)*.11;h=.43+.055*k;z0=.22
  k0=len(v);tube(v,f,(x,y,0),(x,y,h),.006,4,.003);co.extend([(.082,.163,.045)]*(len(v)-k0))
  for i in range(4 if far else 9):
   t=.325+(h-.295)*i/(4 if far else 9);r=(.033-.002*i*.40);s=math.sin(i*2.1);c=math.cos(i*2.1)
   for j0 in range(2 if far else 3):
    b=j0*math.tau/(2 if far else 3);ca,sa=math.cos(b),math.sin(b)
    ctr=(x+(ca+c*.26)*r*.31,y+(sa+s*.31)*r*.31,t)
    p=[ctr,(ctr[0]+ca*r-sa*r*.48,ctr[1]+sa*r+ca*r*.48,t+.009),
       (ctr[0]+ca*r*.84,ctr[1]+sa*r*.84,t+.029),(ctr[0]+ca*r+sa*r*.48,ctr[1]+sa*r-ca*r*.48,t+.011)]
    g(p,[(0,1,2),(0,2,3)],[(.201,.077,.306),(.290,.114,.406),(.485,.222,.581),(.285,.115,.386)])
 return make(f'Hwangseong_tuft_{j}',[tuple(Vector(p)*.001) for p in v],f,co,None,False,False,True,pine)

def sh(rec):return Polygon(rec['outer'],rec['holes'])
stand=[sh(q['rings']) for q in D['stands']]; bottom=[sh(q['rings']) for q in D['understory']]
bytype={'hard':[],'neutral':[]}
for v in D['paths'].values():
 for l in v['lines']:bytype['hard' if v['surface']=='asphalt' else 'neutral'].append(LineString(l).buffer(v['width']*.5,cap_style='flat',quad_segs=6))
paths={k:unary_union(v) for k,v in bytype.items()}
allpath=unary_union(list(paths.values()))
cover('Hwangseong_OSM_Asphalt_Path',paths['hard'],.238,(.122,.146,.137),4,True)
cover('Hwangseong_OSM_Neutral_Path',paths['neutral'].difference(paths['hard'].buffer(.035)),.233,(.41,.315,.218),4,True)
for i,(row,rec) in enumerate(zip(D['stands'],stand)):
 cover(f'Hwangseong_Shared_Canopy_Map_{i+1}',rec,.088,(.095,.163,.057) if row['kind']=='pine' else (.139,.186,.066),5)
for i,p in enumerate(bottom):cover(f'Hwangseong_Liriope_Photo_Style_{i+1}',p,.132,(.164,.180,.087),3)
make('검수용_경주_기존_지형',G['v'],G['f'],[tone((.151,.242,.080),*p,.08) for p in G['v']],3,False,True)
stock={(k,j):(tuft(j) if k=='tuft' else tree(j,k)) for k in ('pine','broad','tuft') for j in range(2)}
for k,j in stock:
 m=tuft(j,True) if k=='tuft' else tree(j,k,True)
 ob=bpy.data.objects.new(f'GardenFarPrototype_{k}_{j}',m);C[2].objects.link(ob);ob.parent=ROOT;ob.hide_render=True;XPORT.append(ob)
rng=random.Random(78148); batches={}; placed=[];counts=Counter()
def plant(kind,j,x,y,s,w):
 n=44. if kind!='tuft' else 26.
 key=(kind,j,math.floor(x/n),math.floor(y/n))
 if key not in batches:
  ob=bpy.data.objects.new('초화묶음_0_%s_%d_%d_%d'%key,None);C[2].objects.link(ob);ob.parent=ROOT;ob.location=p0((key[2]+.5)*n,(key[3]+.5)*n,Z);XPORT.append(ob);batches[key]=ob
 p=batches[key];o=bpy.data.objects.new(f'Pine_{j}_{len(placed)}',stock[(kind,j)]);C[2].objects.link(o);o.parent=p
 z0=z(x,y)+(.13 if kind=='tuft' else -.11)
 o.location=Vector(p0(x,y,z0))-p.location
 o.rotation_euler=(0,0,rng.uniform(0,math.tau));o.scale=(s*w,s*w,s)
 XPORT.append(o); counts[kind]+=1;placed.append((x,y,kind,j,s,w))
for i,(p,row) in enumerate(zip(stand,D['stands'])):
 a,b,c,d=p.bounds;s=7.1 if row['kind']=='pine' else 10.2
 pp=prep(p.buffer(-.74).difference(allpath.buffer(1.15)))
 for x in range(math.floor(a/s),math.ceil(c/s)):
  for y in range(math.floor(b/s),math.ceil(d/s)):
   xx=(x+rng.uniform(.06,.94))*s;yy=(y+rng.uniform(.09,.91))*s
   if not pp.covers(Point(xx,yy)):continue
   chance=row['density']*(.91+.14*math.sin(xx*.058-yy*.11)+.1*math.cos(xx*.28+yy*.13))
   if rng.random()>chance:continue
   kind=row['kind'] if row['kind']=='pine' else ('broad' if rng.random()<.79 else 'pine')
   plant(kind,rng.randrange(2),xx,yy,rng.uniform(.70,1.37),rng.uniform(.77,1.16))
for i,p in enumerate(bottom):
 a,b,c,d=p.bounds;s=1.31;inside=prep(p.buffer(-.16).difference(allpath.buffer(.37)))
 for x in range(math.floor(a/s),math.ceil(c/s)):
  for y in range(math.floor(b/s),math.ceil(d/s)):
   xx=(x+rng.uniform(.10,.90))*s; yy=(y+rng.uniform(.10,.90))*s
   if not inside.covers(Point(xx,yy)) or rng.random()>.59+.19*math.sin(xx*.198+yy*.295):continue
   plant('tuft',rng.randrange(2),xx,yy,rng.uniform(.69,1.23),rng.uniform(.79,1.17))
OUT.mkdir(exist_ok=True,parents=True);bpy.ops.object.select_all(action='DESELECT')
for o in XPORT:o.select_set(True)
bpy.context.view_layer.objects.active=ROOT
bpy.ops.export_scene.gltf(filepath=str(OUT/'hwangseong-park-woodland.raw.glb'),export_format='GLB',use_selection=True,export_gpu_instances=True,export_extras=True,export_vertex_color='MATERIAL',export_yup=True)
(OUT/'hwangseong-park-woodland-metrics.json').write_text(json.dumps(dict(origin=[X,Y,Z],naturalElevations={k:z(*p)/2 for k,p in D['targets'].items()},distinctPositions=dict(counts),spatialBatches=len(batches),planting=placed,meshStats=stats),ensure_ascii=False,indent=2)+'\n')
S=bpy.context.scene;S.render.engine='CYCLES';S.cycles.samples=32;S.cycles.use_denoising=False;S.render.image_settings.file_format='JPEG';S.render.image_settings.quality=92;S.render.resolution_x=1150;S.render.resolution_y=690
S.world=bpy.data.worlds.new('연한 숲 자연광');S.world.use_nodes=True;bg=S.world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.38,.618,.91,1);bg.inputs[1].default_value=.50
sun=bpy.data.lights.new('황성공원 늦여름 햇살','SUN');sun.energy=2.85;sun.angle=.12;o=bpy.data.objects.new('황성공원 늦여름 햇살',sun);C[3].objects.link(o);o.rotation_euler=Vector((.72,-.34,-.55)).to_track_quat('-Z','Y').to_euler()
S.view_settings.view_transform='AgX'
def cam(n,a,b,l):
 d=bpy.data.cameras.new(n);d.clip_start=.00017;d.clip_end=4;d.lens=l;o=bpy.data.objects.new(n,d);C[3].objects.link(o);o.location=Vector(a)*.001;o.rotation_euler=(Vector(b)*.001-o.location).to_track_quat('-Z','Y').to_euler();return o
x1,y1=D['targets']['mature'];gx,gy=X,Y
cams=[('overview',cam('가까이서 본 수관 무리', (x1+116,y1-106,z(x1,y1)+91),(x1+27,y1-14,z(x1,y1)+7),44)),
      ('walk',cam('OSM 산책로와 여름 하층',(gx-23,gy-7,z(gx-23,gy-7)+2.56),(gx+12,gy+16,z(gx+12,gy+16)+2.7),31)),
      ('needles',cam('실제 바늘잎과 활엽 잎', (x1-4,y1-5,z(x1-4,y1-5)+4.8),(x1+15,y1+29,z(x1+15,y1+29)+7.9),40))]
S.camera=cams[0][1];bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'hwangseong-park-woodland.blend'),compress=True)
if '--render' in sys.argv:
 for n,c in cams:
  S.camera=c;S.render.filepath=str(OUT/f'hwangseong-park-{n}.jpg');bpy.ops.render.render(write_still=True)
