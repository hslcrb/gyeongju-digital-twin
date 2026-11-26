"""Actual cropped map geometry; no underwater/hydraulic geometry or newly designated routes."""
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
P,T,OUT=map(Path,sys.argv[sys.argv.index('--')+1:sys.argv.index('--')+4])
D=json.loads(P.read_text());G=next(iter(json.loads(T.read_text()).values()))
bpy.ops.wm.read_factory_settings(use_empty=True)
BX=BVHTree.FromPolygons(G['v'],G['f'],all_triangles=True)
def xyz(x,y):
 w=BX.ray_cast((x,y,400),(0,0,-1),900)
 assert w[0] is not None,(x,y)
 return w[0].z,w[2]
def src(x,y):return xyz(x,y)[0]
def mix(a,b,t):return a+(b-a)*t
def unit(x):return max(0,min(1,x))
def ease(v):v=unit(v);return v*v*(3-2*v)
def include(r):return Polygon(r['outer'],r['holes'])
VBOX=box(*D['rectM']);OLDWATER=unary_union([include(q) for q in D['water']]);SOUTH=unary_union([include(q) for q in D['extensionWater']]);WATER=unary_union([OLDWATER,SOUTH]);SAND=unary_union([include(q) for q in D['sand']])
LAND=unary_union([include(q) for q in D['land']]);DRY=VBOX.difference(WATER.union(SAND))
X,Y=D['targets']['grass'];Z=src(X,Y);W=56.48  # arbitrary scene-display seam aligner, not a real gauge height
xmin,ymin,xmax,ymax=D['rectM']
# Distance to actual interior wet/dry boundaries; cut ends will keep their source grade.
UPDOWN=LineString([(xmin,ymin),(xmax,ymin)]).union(LineString([(xmin,ymax),(xmax,ymax)]))
riverside=WATER.boundary.difference(UPDOWN.buffer(.018)).difference(SAND.buffer(.025))
def opt(x,y):return .009*math.sin(x*.27+y*.063)+.008*math.sin(x*.67-y*.121)
def terrain(x,y):
 old=src(x,y);p=Point(x,y);strip=7.7 if x<-1100 else 4.15
 b=1-ease(riverside.distance(p)/strip)
 cap=ease(min(x-xmin,xmax-x,y-ymin,ymax-y)/13.)
 return mix(old,W+.072,b*cap)
def sourceZ(x,y,tri):
 a,b,c=[G['v'][i] for i in G['f'][tri]]
 det=(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
 u=((x-a[0])*(c[1]-a[1])-(y-a[1])*(c[0]-a[0]))/det
 v=((b[0]-a[0])*(y-a[1])-(b[1]-a[1])*(x-a[0]))/det
 return (1-u-v)*a[2]+u*b[2]+v*c[2]
def sourceColor(x,y,tri):
 a,b,c=[G['v'][i] for i in G['f'][tri]];A,B,C=[G['color'][i] for i in G['f'][tri]]
 det=(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
 p=((x-a[0])*(c[1]-a[1])-(y-a[1])*(c[0]-a[0]))/det
 q=((b[0]-a[0])*(y-a[1])-(b[1]-a[1])*(x-a[0]))/det
 return tuple((1-p-q)*aa+p*bb+q*cc for aa,bb,cc in zip(A,B,C))
def tint(c,x,y,z,s=.14):
 f=1+s*(.47*math.sin(x*.19+y*.42)+.23*math.sin(x*1.01-y*2.1)+.30*math.sin(x*5.01+y*2.37))
 return tuple(max(.001,v*f) for v in c)
def pebbles(x,y,h):
 b=riverside.distance(Point(x,y))
 inner=ease(b/2.2);m=.035*(math.sin(x*.82)*math.sin(y*.48))
 return tint((.475+m,.403+m*.82,.273+m*.31),x,y,h,.24*inner)
def coll(n):
 c=bpy.data.collections.new(n);bpy.context.scene.collection.children.link(c);return c
C=[coll(n) for n in ['01 기존 지형이 이어지는 실제 둔치','02 적용 구간 물과 드러난 모래톱','03 편집 가능한 억새 군락과 버드나무형 수목','04 Cycles 원 지형 비교와 카메라 (웹에서 제외)']]
root=bpy.data.objects.new('seocheon-left-bank-focus',None);C[0].objects.link(root);root.location=(X/1000,Y/1000,Z/1000);root['no_hydrology']=True
ex=[root];stats={}
def material(name,rough=.87,metal=0):
 m=bpy.data.materials.new(name);m.use_nodes=True;n=m.node_tree.nodes
 p=n.get('Principled BSDF');p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal
 a=n.new('ShaderNodeVertexColor');a.layer_name='Col';m.node_tree.links.new(a.outputs['Color'],p.inputs['Base Color']);return m
basemat=material('DSM의 동일한 육지 정점색')
turf=material('둔치 표토와 은은한 식생 정점색')
wetmat=material('서천 국소 수면 광택 · 고정 시각 표현',.28,.19)
sandmat=material('항공영상에서 드러난 모래톱')
veg=material('갈대형 이삭·좁은 잎과 가지',.92)
def local(x,y,z):return ((x-X)*.001,(y-Y)*.001,(z-Z)*.001)
def make(n,vs,fs,cc,idx,mat,smooth=False,export=True,custom=False):
 m=bpy.data.meshes.new(n);m.from_pydata(vs if custom else [local(*p) for p in vs],[],fs);m.update();m.materials.append(mat)
 c=m.color_attributes.new(name='Col',type='FLOAT_COLOR',domain='POINT')
 for a,k in zip(c.data,cc):a.color=(*k,1)
 for f in m.polygons:f.use_smooth=smooth
 if idx is None:return m
 o=bpy.data.objects.new(n,m);C[idx].objects.link(o);o.parent=root
 if export:ex.append(o);stats[n]=dict(vertices=len(vs),faces=len(fs))
 return o
def polys(s):return [o for o in getattr(s,'geoms',[s]) if o.geom_type=='Polygon' and o.area>.00004]
def cutdraft():
 # Intersect the exact decoded regional triangles with the dry swept rectangle before subdivision.
 # Splitting on their original edges ensures edge and interior plane are reproduced, not a smoothed approximation.
 v=[];f=[];c=[];d={}
 def at(x,y,tri):
  k=(round(x,7),round(y,7))
  if k not in d:d[k]=len(v);v.append((*k,terrain(*k)));c.append(sourceColor(*k,tri))
  return d[k]
 for tri,face in enumerate(G['f']):
  q=Polygon([G['v'][i][:2] for i in face]).intersection(DRY)
  for p in polys(q):
   x0,y0,x1,y1=p.bounds
   for x in range(math.floor(x0/2.8),math.ceil(x1/2.8)):
    for y in range(math.floor(y0/2.8),math.ceil(y1/2.8)):
     h=p.intersection(box(2.8*x,2.8*y,2.8*(x+1),2.8*(y+1)))
     for s in polys(h):
      for tr in constrained_delaunay_triangles(s).geoms:
       k=list(tr.exterior.coords)[:-1]
       if not tr.exterior.is_ccw:k.reverse()
       p0=tuple(at(*r,tri) for r in k)
       if len(set(p0))==3:f.append(p0)
 return make('Seocheon_Local_Bank_Paired_DSM',v,f,c,0,basemat,False)
cutdraft()
def surface(name,S,z,c,i,mat,step=4,skirt=False,smooth=True):
 v=[];f=[];co=[];seen={}
 def at(x,y):
  q=(round(x,6),round(y,6))
  if q not in seen:seen[q]=len(v);t=(*q,z(*q));v.append(t);co.append(c(*t))
  return seen[q]
 for s in polys(S):
  a,b,d,e=s.bounds
  for u in range(math.floor(a/step),math.ceil(d/step)):
   for v0 in range(math.floor(b/step),math.ceil(e/step)):
    q=s.intersection(box(u*step,v0*step,(u+1)*step,(v0+1)*step))
    for rr in polys(q):
     for t in constrained_delaunay_triangles(rr).geoms:
      aa=list(t.exterior.coords)[:-1]
      if not t.exterior.is_ccw:aa.reverse()
      ii=tuple(at(*k) for k in aa)
      if len(set(ii))==3:f.append(ii)
  if skirt:
   p=list(s.exterior.coords)
   if not s.exterior.is_ccw:p.reverse()
   for a,b in zip(p,p[1:]):
    w,z0=at(*a),at(*b);k=len(v)
    v.extend([(*a,W+.045),(*b,W+.045)]);co.extend([c(*a,W),c(*b,W)]);f.append((w,k,k+1,z0))
 return make(name,v,f,co,i,mat,smooth)
def cap_blend(x,y):return ease(min(y-ymin,ymax-y)/30.)
def surface_cap(x,y,h):return mix(src(x,y),h,cap_blend(x,y))
def cap_tint(color,x,y,z):
 old=sourceColor(x,y,xyz(x,y)[1])
 return tuple(mix(b,a,cap_blend(x,y)) for a,b in zip(color,old))
def color_water(x,y,z):return cap_tint(tint(tuple(mix(u,v,ease(riverside.distance(Point(x,y))/12)) for u,v in zip((.077,.152,.123),(.060,.145,.164))),x,y,z,.082),x,y,z)
for name,SLOT in [('Seocheon_Local_Water_Visible_Only',OLDWATER),('Seocheon_Local_Water_Visible_Only_SouthJoin',SOUTH)]:
 surface(name,SLOT,lambda x,y:surface_cap(x,y,W+opt(x,y)),color_water,1,wetmat,3,False,True)
surface('Seocheon_Local_ExposedSand_Airphoto_Only',SAND,lambda x,y:surface_cap(x,y,W+.055+ease(SAND.boundary.distance(Point(x,y))/5)*(.29+.075*math.sin(x*.113+y*.061))),lambda x,y,z:cap_tint(pebbles(x,y,z),x,y,z),1,sandmat,2.7,False,True)
PLOTS=[include(k['rings']) for k in D['vegetation']]
for i,g in enumerate(PLOTS):
 surface(f'Seocheon_Grass_Stable_Ground_Tint_{i+1}',g,lambda x,y:terrain(x,y)+.044,
  lambda x,y,z:tuple(mix(b,a,.60*ease(g.boundary.distance(Point(x,y))/5)) for a,b in zip(tint(((.238,.248,.108),(.196,.230,.100),(.177,.237,.094),(.232,.248,.115))[i],x,y,z,.24),sourceColor(x,y,xyz(x,y)[1]))),0,turf,4,False,True)
# Visually grounded exposed bank top: no projected sandy bottom, no weir, no installed new path.
marsh=LAND.intersection(riverside.buffer(5.8)).difference(unary_union(PLOTS))
surface('Seocheon_West_Bank_Damp_Grass_Above_Water',marsh,lambda x,y:terrain(x,y)+.031,
 lambda x,y,z:tint((.120,.194,.083),x,y,z,.2),0,turf,3.5)
# Copy unaltered neighbourhood DSM outside the displayed replace window for native render only.
vv=[];ff=[];colors=[]
for tri,inds in enumerate(G['f']):
 tr=Polygon([G['v'][i][:2] for i in inds]).difference(VBOX)
 for p in polys(tr):
  for u in constrained_delaunay_triangles(p).geoms:
   q=list(u.exterior.coords)[:-1]
   if not u.exterior.is_ccw:q.reverse()
   k=len(vv);vv.extend((x,y,sourceZ(x,y,tri)) for x,y in q);colors.extend(sourceColor(x,y,tri) for x,y in q);ff.append((k,k+1,k+2))
make('검수용_지역지형_같은_외곽',vv,ff,colors,3,basemat,export=False)
def reed(j,far=False):
 rng=random.Random(92083+j*7433);vv=[];ff=[];cc=[]
 def push(v,f,c):
  k=len(vv);vv.extend(tuple(x) for x in v);ff.extend(tuple(k+a for a in q) for q in f);cc.extend(c)
 def tube(pts,rs,n,c):
  kk=len(vv)
  for i,(s,r) in enumerate(zip(pts,rs)):
   for a in range(n):
    t=math.tau*a/n;vv.append(tuple(s+Vector((r*math.cos(t),r*math.sin(t),0))));cc.append(c)
  ff.extend((kk+i*n+a,kk+i*n+(a+1)%n,kk+(i+1)*n+(a+1)%n,kk+(i+1)*n+a) for i in range(len(pts)-1) for a in range(n))
 for k in range(5):
  a=(k*2.4)+rng.uniform(-.2,.21);d=Vector((math.cos(a),math.sin(a),0));s=Vector((-d.y,d.x,0));up=Vector((0,0,1))
  h=rng.uniform(.96,1.56);l=rng.uniform(.19,.46);core=d*rng.uniform(.021,.15)
  top=core+up*h+d*l;mid=core+up*h*.51+d*.43*l;bell=top-up*.27*d.length
  if not far:
   leafrng=random.Random(61471+761*j+163*k)
   tube([core,mid,bell,top],[.010,.008,.004,.0025],5,(.263,.225,.081))
   for t in (.19,.32,.54,.67):
    p=core.lerp(top,t);dr=Vector((math.cos(a+t*12),math.sin(a+t*12),.19));cr=dr.cross(up);L=leafrng.uniform(.29,.55);g=p+dr*L*.46+up*.16;end=p+dr*L+up*.035;w=leafrng.uniform(.024,.038)
    push([p,g-cr*w,end,g+cr*w,g+up*.022],[(0,1,4),(1,2,4),(2,3,4),(3,0,4)],[(.133,.169,.059),(.235,.249,.097),(.322,.308,.102),(.198,.215,.076),(.27,.29,.119)])
  else: push([core-s*.012,core+s*.012,bell+s*.013,bell-s*.013],[(0,1,2),(0,2,3)],[(.157,.185,.056),(.190,.218,.068),(.303,.281,.111),(.303,.281,.111)])
  seeds=3 if far else 7
  for i in range(seeds):
   x=(i/(seeds+.2));p=bell.lerp(top,x);a0=a+i*2.45;u=Vector((math.cos(a0),math.sin(a0),0));v=Vector((-u.y,u.x,0));ll=.14*(1-x*.69)
   end=p+u*ll+up*.115;s1=p+u*ll*.60+up*.064;w=.026*(1-.5*x)
   c0=(.263,.181,.085);c1=(.533,.397,.192) if j==1 else (.478,.419,.264);c2=(.717,.633,.432) if j==1 else (.634,.603,.491)
   push([p,s1-v*w,end,s1+v*w,s1+up*.021],[(0,1,4),(1,2,4),(2,3,4),(3,0,4)] if not far else [(0,1,2),(0,2,3)],[c0,c1,c2,c1,c2])
 return make(f'Reed_{j}',[tuple(Vector(q)*.001) for q in vv],ff,cc,None,veg,False,False,True)
# Two deliberately non-opaque native tree silhouettes, photo-scale representative.
def willow(j,far=False):
 rand=random.Random(9911+j*739);vs=[];fs=[];cs=[]
 def add(v,f,c):
  r=len(vs);vs.extend(tuple(p) for p in v);fs.extend(tuple(r+k for k in q) for q in f);cs.extend(c)
 def segment(ps,rr,n=7):
  vv=[];ff=[];col=[]
  for i,(p,r) in enumerate(zip(ps,rr)):
   a=(ps[min(len(ps)-1,i+1)]-ps[max(0,i-1)]).normalized();b=a.cross(Vector((.412,.74,.22))).normalized();c=a.cross(b).normalized()
   for q in range(n):
    t=math.tau*q/n;vv.append(p+(b*math.cos(t)+c*math.sin(t))*r*(1+.09*math.cos(t*3)));k=.86+.22*math.sin(3*t);col.append((.146*k,.115*k,.061*k))
  for i in range(len(ps)-1):
   for q in range(n):
    k=(q+1)%n;ff.append((i*n+q,i*n+k,(i+1)*n+k,(i+1)*n+q))
  add(vv,ff,col)
 up=Vector((0,0,1));origin=Vector((0,0,0));mid=Vector((.18,-.13,2.2));mast=Vector((.45,.18,4.2));segment([origin,mid,mast],[.185,.119,.035],8 if far else 10)
 for i in range(11):
  a=i*2.4+j*.7+rand.uniform(-.22,.21);d=Vector((math.cos(a),math.sin(a),0));s=d.cross(up);p=mid.lerp(mast,.20+.68*i/11);w=rand.uniform(1.15,2.14);edge=p+d*w+up*rand.uniform(.93,1.72);bend=p.lerp(edge,.56)+up*.57
  segment([p,bend,edge],[.065,.040,.008],5)
  for q in range(4):
   f=bend.lerp(edge,(q+.45)/4);dip=rand.uniform(.52,1.36);skew=s*rand.uniform(-.56,.56)
   g=f+d*.45+skew-up*dip*.63;end=g+d*.35-up*dip*.52
   if not far:segment([f,g,end],[.019,.012,.004],4)
   foliage=random.Random(9175+j*91831+i*1131+q*701)
   for n in range(4 if far else 13):
    t=(n+.25)/(4 if far else 13);centre=f.lerp(g,t*1.4) if t<.7 else g.lerp(end,(t-.7)/.3)
    sign=-1 if n%2 else 1;blade=s*sign*.2+d*.18-up*.34
    L=foliage.uniform(.76,1.25)
    if far:L*=1.82
    q0=centre+blade*L*.47;tip=centre+blade*L;wx=d*(.08 if far else .052);cols=[(.094,.194,.054),(.162,.254,.081),(.202,.305,.103),(.125,.244,.088),(.173,.281,.095)]
    add([centre,q0-wx,tip,q0+wx,q0+up*.028],[(0,1,4),(1,2,4),(2,3,4),(3,0,4)],cols)
 return make(f'Willow_{j}',[tuple(Vector(p)*.001) for p in vs],fs,cs,None,veg,False,False,True)

variants={(k,j):(reed(j) if k=='reed' else willow(j)) for k in ('reed','willow') for j in range(2)}
for kind,j in variants:
 m=reed(j,True) if kind=='reed' else willow(j,True)
 o=bpy.data.objects.new(f'GardenFarPrototype_{kind}_{j}',m);C[2].objects.link(o);o.parent=root;o.hide_render=True;ex.append(o)
rng=random.Random(79283); groups={};points=[];count=Counter()
def plant(k,j,x,y,s0,wid):
 bs=26 if k=='reed' else 18
 key=(k,j,math.floor(x/bs),math.floor(y/bs))
 if key not in groups:
  o=bpy.data.objects.new('초화묶음_0_%s_%d_%d_%d'%key,None);C[2].objects.link(o);o.parent=root;o.location=local((key[2]+.5)*bs,(key[3]+.5)*bs,Z);ex.append(o);groups[key]=o
 p=groups[key]; o=bpy.data.objects.new(f'Pine_{j}_{len(points)}',variants[(k,j)]);C[2].objects.link(o);o.parent=p
 o.location=Vector(local(x,y,terrain(x,y)+(.040 if k=='reed' else -.08)))-p.location
 o.rotation_euler=(rng.uniform(-.038,.038),rng.uniform(-.052,.052),rng.uniform(0,math.tau));o.scale=(s0*wid,s0*wid,s0)
 ex.append(o);points.append([x,y,k,j,s0,wid]);count[k]+=1
for i,S in enumerate(PLOTS):
 a,b,c,d=S.bounds;p=prep(S.buffer(-.16));h=(1.95 if i==0 else 1.30 if i==1 else 1.54 if i==2 else 1.78)
 for ii in range(math.floor(a/h),math.ceil(c/h)):
  for jj in range(math.floor(b/h),math.ceil(d/h)):
   x=(ii+rng.uniform(.08,.94))*h;y=(jj+rng.uniform(.10,.91))*h
   if not p.covers(Point(x,y)) or rng.random()>.62+.18*math.sin(x*.18+y*.26)+.08*math.cos(x*.45-y*.36):continue
   plant('reed',rng.randrange(2),x,y,rng.uniform(.56,1.25),rng.uniform(.72,1.17))
for t in D['trees']:
 x,y=t['point'];h=t['heightApproxM'];j=t['id']%2;s0=h/5.85
 plant('willow',j,x,y,s0, t['spreadApproxM']/(s0*2.6))
OUT.mkdir(exist_ok=True,parents=True);bpy.ops.object.select_all(action='DESELECT')
for o in ex:o.select_set(True)
bpy.context.view_layer.objects.active=root
bpy.ops.export_scene.gltf(filepath=str(OUT/'seocheon-left-bank.raw.glb'),export_format='GLB',use_selection=True,export_gpu_instances=True,export_extras=True,export_vertex_color='MATERIAL',export_yup=True)
(OUT/'seocheon-left-bank-metrics.json').write_text(json.dumps(dict(localPosition=[X,Y,Z],sceneWaterAlignerM=W,plantCount=dict(count),batches=len(groups),bounds=D['rectM'],meshStats=stats),ensure_ascii=False,indent=2)+'\n')
# Quiet water surface light only. No season/date/weather assertion.
S=bpy.context.scene; S.render.engine='CYCLES';S.cycles.samples=27;S.cycles.use_denoising=False;S.render.resolution_x=1160;S.render.resolution_y=690
S.render.image_settings.file_format='JPEG';S.render.image_settings.quality=93;S.view_settings.view_transform='AgX'
S.world=bpy.data.worlds.new('둔치 배경 하늘');S.world.use_nodes=True;n=S.world.node_tree.nodes;p=n.get('Background')
p.inputs[0].default_value=(.447,.649,.961,1);p.inputs[1].default_value=.39
sun=bpy.data.lights.new('오후 가벼운 해','SUN');sun.energy=3.03;sun.angle=.13;ob=bpy.data.objects.new('오후 가벼운 해',sun);C[3].objects.link(ob);ob.rotation_euler=Vector((.47,-.37,-.80)).to_track_quat('-Z','Y').to_euler()
# Native-only fine sheen on existing small-slope geometry; exported GLB vertex geometry already carries the same silhouette.
p=wetmat.node_tree.nodes.get('Principled BSDF');coords=wetmat.node_tree.nodes.new('ShaderNodeTexCoord');n0=wetmat.node_tree.nodes.new('ShaderNodeTexNoise');n0.inputs['Scale'].default_value=125;n0.inputs['Detail'].default_value=2.2
bump=wetmat.node_tree.nodes.new('ShaderNodeBump');bump.inputs['Distance'].default_value=.00012;bump.inputs['Strength'].default_value=.28
wetmat.node_tree.links.new(coords.outputs['Generated'],n0.inputs['Vector']);wetmat.node_tree.links.new(n0.outputs['Fac'],bump.inputs['Height']);wetmat.node_tree.links.new(bump.outputs['Normal'],p.inputs['Normal'])
def cam(n,eye,target,lens):
 d=bpy.data.cameras.new(n);d.clip_start=.00015;d.clip_end=4;d.lens=lens;o=bpy.data.objects.new(n,d);C[3].objects.link(o)
 o.location=Vector(eye)*.001;o.rotation_euler=(Vector(target)*.001-o.location).to_track_quat('-Z','Y').to_euler();return o
cams=[
 ('transect',cam('둔치와 하천 가시 면',(-1245,1523,W+100),(-1105,1418,W+2.9),38)),
 ('reeds',cam('억새 잎과 은빛 이삭',(-1213,1491,terrain(-1213,1491)+1.85),(-1179,1496,W+1.15),50)),
 ('willows',cam('양쪽 수면과 이어지는 연결선',(-1224,1475,W+26),(-1122,1358,W+.9),41))]
S.camera=cams[0][1]
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'seocheon-left-bank.blend'),compress=True)
if '--render' in sys.argv:
 for n,c in cams:
  S.camera=c;S.render.filepath=str(OUT/f'seocheon-{n}.jpg');bpy.ops.render.render(write_still=True)
