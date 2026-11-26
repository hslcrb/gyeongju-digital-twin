"""Bomun stage public exterior Blender authoring. Reference plan only; no source photo texture."""
import math,sys,json,os,random
from pathlib import Path
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0,os.environ['BLENDER_VENDOR'])
from shapely import constrained_delaunay_triangles
from shapely.geometry import Polygon,LineString,Point,box
from shapely.ops import unary_union
SRC,BASE,OUT=map(Path,sys.argv[sys.argv.index('--')+1:sys.argv.index('--')+4])
Q=json.loads(SRC.read_text());K=json.loads(BASE.read_text());bpy.ops.wm.read_factory_settings(use_empty=True)
W=Q['publishedProjectWaterPlaneM']; X,Y=Q['points']['stageTarget']; R=Q['rings']
G=next(v for k,v in K.items() if 'DSM' in k)
L=next(v for k,v in K.items() if '수역' in k)
B=BVHTree.FromPolygons(G['v'],G['f'],all_triangles=True)
def ground(x,y):
 p=B.ray_cast((x,y,1000),(0,0,-1),2000)[0]
 assert p is not None,(x,y)
 return p.z
TOP=W+1.68; RIM=W+7.35; DeckRoof=W+11.25
def cc(name):
 c=bpy.data.collections.new(name);bpy.context.scene.collection.children.link(c);return c
C=[cc(n) for n in ('01 호숫가 플랫폼과 무대','02 공개 계단식 객석','03 노출 캐노피와 첨탑','04 인접 공개 원형광장','05 검수 카메라·호수·지형 (내보내지 않음)')]
root=bpy.data.objects.new('bomun-stage-focus',None);C[0].objects.link(root);root.location=(X/1000,Y/1000,W/1000);root['osm_poi']='4166641691';root['survey']=False
materials={}
def mat(n,c,rough=.76,metal=0,alpha=1):
 m=bpy.data.materials.new(n);m.diffuse_color=(*c,alpha);m.use_nodes=True
 s=m.node_tree.nodes.get('Principled BSDF');s.inputs['Base Color'].default_value=m.diffuse_color;s.inputs['Roughness'].default_value=rough;s.inputs['Metallic'].default_value=metal
 materials[n]=m;return n
concrete=mat('밝은 회색 물가 콘크리트',(.48,.48,.44))
wall=mat('측면 토색 석재',(.34,.18,.11))
under=mat('구조기둥 · 다크 그레이',(.13,.155,.18),.45,.3)
steel=mat('난간과 인장재 · 은회색',(.49,.55,.56),.42,.44)
white=mat('백색 캐노피와 첨탑 면',(.84,.866,.83),.49,.08)
whiteShade=mat('정면 천막 그늘',(.63,.69,.69),.62)
flat=mat('무대 · 옅은 샌드 콘크리트',(.49,.438,.351))
dark=mat('비반사 무대 외곽선',(.153,.168,.164))
step=mat('연회색 객석 티어',(.53,.525,.488))
treads=mat('낮은 계단 끝 · 명암 표지',(.34,.355,.32))
plaza=mat('원형광장 · 흙색 포장',(.52,.32,.209))
plaza2=mat('원형광장 · 밝은 띠 포장',(.659,.467,.317))
plaza3=mat('원형광장 · 회색 원형 포장',(.304,.35,.301))
pathm=mat('호반길 · 옅은 보도 포장',(.46,.408,.327))
seatm=[mat('관람석 쉘 · '+n,c,.52) for n,c in [('적색',(.46,.054,.031)),('녹색',(.25,.45,.061)),('청록',(.039,.285,.333)),('담황',(.67,.439,.069))]]
support=mat('좌석 지주 강재',(.116,.137,.133),.54,.40)
gmat=mat('검수 바깥 지형',(.155,.244,.10))
water=mat('검수 배경 보문호 기존 수역',(.037,.145,.183),.2,.25)
wmat=mat('물가 노출 단면',(.32,.348,.319))
mgrid=mat('검수 외곽 숲 기울기 색',(.102,.194,.092))
allExport=[root]; stats={}
class Mesh:
 def __init__(self,title,idx,mats):
  self.v=[];self.f=[];self.mi=[];self.t=title;self.idx=idx;self.mats=mats
 def add(self,vs,ff,m=0):
  i=len(self.v);self.v+=list(vs);self.f.extend(tuple(i+j for j in f) for f in ff);self.mi.extend([m]*len(ff))
 def finish(self,smooth=False):
  if not self.f:return
  geom=bpy.data.meshes.new(self.t);geom.from_pydata([((x-X)/1000,(y-Y)/1000,(z-W)/1000) for x,y,z in self.v],[],self.f);geom.update()
  ob=bpy.data.objects.new(self.t,geom);C[self.idx].objects.link(ob);ob.parent=root
  for m in self.mats:geom.materials.append(materials[m])
  for i,p in enumerate(geom.polygons):p.material_index=self.mi[i];p.use_smooth=smooth
  if self.idx<4:allExport.append(ob);stats[self.t]={'vertices':len(self.v),'faces':len(self.f)}
  return ob
def lit(p,z):return (*p,z)
def boxuv(m,center,u,v,w,d,z1,z2,mi=0):
 x,y=center; points=[]
 for z in (z1,z2):
  for a,b in ((-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5)):
   points.append((x+u[0]*w*a+v[0]*d*b,y+u[1]*w*a+v[1]*d*b,z))
 m.add(points,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],mi)
def circ(cx,cy,rr,n=56):return [(cx+math.cos(i*math.tau/n)*rr,cy+math.sin(i*math.tau/n)*rr) for i in range(n)]
def geom(poly):return [p for p in getattr(poly,'geoms',[poly]) if p.geom_type=='Polygon' and p.area>.0001]
def tops(m,shape,z,mi=0):
 fun=z if callable(z) else lambda x,y:z
 for s in geom(shape):
  for t in constrained_delaunay_triangles(s).geoms:
   ps=list(t.exterior.coords)[:-1]
   if not t.exterior.is_ccw:ps.reverse()
   m.add([(x,y,fun(x,y)) for x,y in ps],[(0,1,2)],mi)
def sides(m,shape,z,bot,mi=0):
 fun=z if callable(z) else lambda x,y:z
 below=bot if callable(bot) else lambda x,y:bot
 for sh in geom(shape):
  rr=list(sh.exterior.coords)
  if not sh.exterior.is_ccw:rr.reverse()
  for a,b in zip(rr,rr[1:]):
   m.add([lit(a,below(*a)),lit(b,below(*b)),lit(b,fun(*b)),lit(a,fun(*a))],[(0,1,2,3)],mi)
def slab(m,shape,z,bot,mi=0,face=0):
 tops(m,shape,z,mi);sides(m,shape,z,bot,face)
def tube(m,a,b,r,mi=0,n=8,r2=None):
 a=Vector(a);b=Vector(b);l=(b-a).normalized()
 if (b-a).length<.0001:return
 u=l.cross(Vector((.173,.487,.12))).normalized();v=l.cross(u).normalized()
 ps=[tuple(o+(u*math.cos(i*math.tau/n)+v*math.sin(i*math.tau/n))*rr) for o,rr in [(a,r),(b,r if r2 is None else r2)] for i in range(n)]
 m.add(ps,[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]+[tuple(reversed(range(n))),tuple(range(n,2*n))],mi)
RP=R['roofRear'];FP=R['roofFront']
blend=lambda p,q,t:(p[0]+(q[0]-p[0])*t,p[1]+(q[1]-p[1])*t)
rear=[tuple(p) for p in RP]; front=[tuple(p) for p in FP]
# Define the audience envelope on the lakeward front of the canopy.
A=[blend(a,b,.37) for a,b in zip(rear,front)]
F=[blend(a,b,2.22) for a,b in zip(rear,front)]
# 2D orthophoto outer platform controls the full deck coverage, never the lake mesh.
platform=Polygon(R['fullPlatform']); stageP=Polygon(R['stageDeck']).intersection(platform)
plazaP=Polygon(R['plaza']).difference(platform.buffer(.04))
roundP=Polygon(circ(*Q['points']['SouthRoundEnd'],5.15)).intersection(platform)
mesh=Mesh('보문_무대_플랫폼_호수접점',0,[concrete,wmat,flat,dark])
slab(mesh,platform,TOP,W-1.16,0,1)
# Stage remains a fixed uncovered surface, under no fictional show equipment.
tops(mesh,stageP,TOP+.105,2)
sides(mesh,stageP,TOP+.105,TOP,1)
divider=LineString([F[0],*F[1:-1],F[-1]]).intersection(platform).buffer(.075).intersection(platform)
tops(mesh,divider,TOP+.133,3)
slab(mesh,roundP,TOP+.28,TOP,0,1)
mesh.finish()
axis=Vector((rear[-1][0]-rear[0][0],rear[-1][1]-rear[0][1])).normalized(); u=tuple(axis);v=(-u[1],u[0])
# Terraces use closed section volumes with straight treads and true risers.
stairs=Mesh('보문_호반_계단식_관람_테라스',1,[step,treads,concrete])
sidewall=Mesh('관람석_측면_날개벽_계단',1,[wall,concrete,dark])
aisle=Mesh('공개_객석_통로_계단과_손잡이',1,[treads,steel])
seats=Mesh('색상_객석_등받이와_좌판_실체',1,[*seatm,support])
N=17
step_z=lambda k:TOP+.14+(k+1)*.319+(.24 if k>7 else 0)
def terrace_point(i,t):return blend(F[i],A[i],t)
for k in range(N):
 t=k/N;tt=(k+1)/N;z=step_z(k)
 for i in range(len(A)-1):
  a,b,c,d=terrace_point(i,t),terrace_point(i+1,t),terrace_point(i+1,tt),terrace_point(i,tt)
  # Clip any surplus stair triangle to the matching plan footprint; deck remains as base.
  p=Polygon([a,b,c,d]).intersection(platform)
  slab(stairs,p,z,step_z(k-1)-.03 if k else TOP-.02,0,1)
  edge=LineString([a,b]).buffer(.050,cap_style='flat').intersection(platform)
  tops(stairs,edge,z+.013,1)
  # Seats face the water. Multi-zone colour blocks and aisles are representative, not seat counts.
  if i in (0,4,7) or k==8: continue
  length=math.dist(c,d); count=max(2,int((length-.5)/.585))
  uu=((b[0]-a[0])/math.dist(a,b),(b[1]-a[1])/math.dist(a,b))
  vv=(-uu[1],uu[0])
  color=(i+int(k/5))%len(seatm)
  for n in range(count):
   x0,y0=blend(blend(a,d,.58),blend(b,c,.58),(n+.5)/count)
   if not platform.buffer(-.30).covers(Point(x0,y0)):continue
   ob=(x0,y0)
   boxuv(seats,ob,uu,vv,.37,.335,z+.325,z+.39,color)
   boxuv(seats,(x0+vv[0]*.131,y0+vv[1]*.131),uu,vv,.38,.078,z+.374,z+.695,color)
   for p in (-1,1):boxuv(seats,(x0+uu[0]*p*.115,y0+uu[1]*p*.115),uu,vv,.04,.07,z+.016,z+.355,4)
  if k%3==0 and i in (3,5):
   t0=blend(a,d,.37);t1=blend(b,c,.30)
   p=t1 if i==3 else t0
   tube(aisle,lit(p,z),lit(p,z+.92),.031,1,6)
   p2=blend(F[i+1 if i==3 else i],A[i+1 if i==3 else i],min(1,(k+3.35)/N))
   if k<N-2:tube(aisle,lit(p,z+.92),lit(p2,step_z(min(N-1,k+3))+.92),.025,1,6)
stairs.finish();seats.finish();aisle.finish()
for i in (0,len(A)-1):
 p0=A[i];p1=F[i]; l=LineString([p0,p1]).buffer(.44,cap_style='flat').intersection(platform)
 fun=lambda x,y:TOP+.54+(RIM-TOP-.6)*(1-min(1,math.dist((x,y),p0)/math.dist(p0,p1)))
 slab(sidewall,l,fun,TOP-.1,0,0)
 tops(sidewall,l,lambda x,y:fun(x,y)+.066,1)
sidewall.finish()
# Waterfront public edges are light stainless rails in the photos, including the curved end.
rail=Mesh('전망_수변_스테인리스_안전난간',0,[steel,support])
waterEdges=[R['fullPlatform'][i] for i in (0,16,15,14,13,12,11,10)]
def railchain(m,pp,z,r=.89):
 for a,b in zip(pp,pp[1:]):
  n=max(1,int(math.dist(a,b)/1.65))
  for m1 in range(n):
   xy=blend(a,b,m1/n);tube(m,lit(xy,z),lit(xy,z+r+.025),.028,0,7)
  for h in (.28,.54,r):tube(m,lit(a,z+h),lit(b,z+h),.020 if h<r else .033,0,7)
 railend=pp[-1];tube(m,lit(railend,z),lit(railend,z+r),.031,0,7)
railchain(rail,waterEdges,TOP)
arc=circ(*Q['points']['SouthRoundEnd'],5.05,56)
arc=[p for p in arc if roundP.buffer(.06).covers(Point(p))]
if len(arc)>6:railchain(rail,arc+[arc[0]],TOP+.28)
rail.finish()
# Roof outline follows the two traced lines, with distinct lightweight membrane bays and masts.
roof=Mesh('흰_캐노피_분절_막과_끝마감',2,[white,whiteShade,steel])
structure=Mesh('캐노피_기둥_리브_사재_인장선',2,[under,steel,white])
def membrane(i,a,b):
 p=blend(rear[i],rear[i+1],a);q=blend(front[i],front[i+1],a);x,y=blend(p,q,b)
 z=DeckRoof+.82*math.sin(math.pi*b)+.41*math.sin(math.pi*a)*(1-.65*b)+.34*math.cos((i+a-4)*.29)-.61*b
 return x,y,z
for i in range(len(rear)-1):
 a=.009;b=.991;grid=[]
 for j in range(7):
  for k in range(8):grid.append(membrane(i,a+(b-a)*j/6,k/7))
 fs=[(j*8+k,(j+1)*8+k,(j+1)*8+k+1,j*8+k+1) for j in range(6) for k in range(7)]
 if Polygon([q[:2] for q in [grid[0],grid[-8],grid[-1],grid[7]]]).exterior.is_ccw==False:fs=[tuple(reversed(w)) for w in fs]
 roof.add(grid,fs,0)
 roof.add([(x,y,z-.072) for x,y,z in grid],[tuple(reversed(w)) for w in fs],1)
 for e in ([*range(0,8)],[*range(48,56)],[*range(0,56,8)],[*range(7,56,8)]):
  for aa,bb in zip(e,e[1:]):tube(roof,grid[aa],grid[bb],.038,2,6)
for i,(a,b) in enumerate(zip(rear,front)):
 ii=min(i,len(rear)-2); f=0 if i<len(rear)-1 else 1
 p0=membrane(ii,f,0);p1=membrane(ii,f,1)
 for j in range(7):
  tube(structure,membrane(ii,f,j/7),membrane(ii,f,(j+1)/7),.088,1)
 # Slanted photo-visible masts rise from the rear cornice. No invented PA/fixtures.
 m=(p0[0]+v[0]*.55,p0[1]+v[1]*.55,p0[2]+1.8)
 tube(structure,(p0[0]+v[0]*.4,p0[1]+v[1]*.4,RIM-.32),m,.119,0,8)
 tube(structure,m,membrane(ii,f,.84),.024,1,6)
 if i%2==0:
  p=(p0[0]+v[0]*.39,p0[1]+v[1]*.39)
  tube(structure,lit(p,RIM-1.0),lit(p,DeckRoof+.40),.40,0,4)
  ties=membrane(ii,f,.66);tube(structure,lit(p,DeckRoof-1.37),(ties[0],ties[1],ties[2]-.15),.105,0,7)
roof.finish();structure.finish()
# Landmark light-grey vertical blade, photograph scale; position inferred from west platform silhouette.
T=Mesh('공연장_서편_백색_첨탑_외형',2,[white,whiteShade,under])
px,py=Q['points']['pylon']; C0=(px,py);z0=TOP-.12;H=24.7
# one outer irregular blade shape extruded along the viewing-depth axis
outline=[(-1.27,0),(1.27,0),(1.18,19.25),(-1.27,H)]
bpts=[(px+u[0]*q+v[0]*t,py+u[1]*q+v[1]*t,z0+z) for t in (-.38,.38) for q,z in outline]
T.add(bpts,[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],0)
for zz in (1.2,3.6,6,8.4,10.8,13.2,15.6,18):
 a,b=(-1.25,1.19)
 for t in (-.390,.390):
  p=(px+u[0]*a+v[0]*t,py+u[1]*a+v[1]*t,z0+zz)
  q=(px+u[0]*b+v[0]*t,py+u[1]*b+v[1]*t,z0+zz)
  tube(T,p,q,.010,1,4)
boxuv(T,C0,u,v,3.16,1.22,TOP-.1,TOP+.31,1)
T.finish()
# Visitor-facing opaque rear gallery face and left/right wing volumes only, no rooms or access arrangements.
faces=Mesh('캐노피_아래_후면벽_외부_표현',2,[under,concrete,wall,dark])
for i in range(len(rear)-1):
 a,b=rear[i],rear[i+1]; axis1=((b[0]-a[0])/math.dist(a,b),(b[1]-a[1])/math.dist(a,b));axis2=(-axis1[1],axis1[0]);cc1=blend(a,b,.5)
 if i in (0,1,6,7):
  boxuv(faces,cc1,axis1,axis2,math.dist(a,b)*.96,.78,RIM-.56,RIM+2.55,0)
  boxuv(faces,cc1,axis1,axis2,math.dist(a,b)*.99,1.1,RIM+2.45,RIM+2.64,1)
 elif i in (2,3,4,5):
  for a1 in (.18,.50,.82):
   p=blend(a,b,a1);boxuv(faces,p,axis1,axis2,.61,.67,RIM-.35,RIM+2.11,2)
  boxuv(faces,cc1,axis1,axis2,math.dist(a,b),.9,RIM+2.05,RIM+2.53,0)
faces.finish()
# Public round paving, known from the orthophoto, descends into the rendered walk.
P=Mesh('공연장_바로_뒤_원형_공개_포장광장',3,[plaza,plaza2,plaza3,pathm,concrete])
rx,ry=Q['points']['PlazaRings']
# Plaza approaches the terrace at the landward edge, but blends down to existing ground.
near=LineString(rear)
def plazaZ(x,y):
 d=near.distance(Point(x,y));t=max(0,min(1,d/16.5))
 return (RIM-.65)*(1-t)+max(ground(x,y)+.31,W+.42)*t
# Refined 3m patches prevent slopes turning into large-interpolation triangles.
def gridtops(m,p,z,mi,step=3):
 for s in geom(p):
  x0,y0,x1,y1=s.bounds
  for x in range(math.floor(x0),math.ceil(x1),step):
   for y in range(math.floor(y0),math.ceil(y1),step):
    q=s.intersection(box(x,y,x+step,y+step))
    if q.area>.0001:tops(m,q,z,mi)
distances=[3.05,5.2,7.77,10.52,13.2,15.72,18.15]
bottom=None
for i,d in enumerate(distances):
 q=Polygon(circ(rx,ry,d,112))
 current=q if bottom is None else q.difference(bottom)
 gridtops(P,current.intersection(plazaP),plazaZ,2 if i==0 else (1 if i%2 else 0));bottom=q
gridtops(P,plazaP.difference(bottom),plazaZ,0)
sides(P,plazaP,plazaZ,lambda x,y:ground(x,y)-.18,4)
P.finish()
paths=Mesh('호반길_공개_접속보도',3,[pathm,concrete])
q=unary_union([LineString(s).buffer(1.53,cap_style='flat',quad_segs=6) for vs in Q['routes'].values() for s in vs]+[Polygon(R['promenade'])]).difference(plazaP).difference(platform)
def pathZ(x,y):return max(ground(x,y)+.29,W+.40)
gridtops(paths,q,pathZ,0,2);sides(paths,q,pathZ,lambda x,y:min(W-.44,ground(x,y)-.35),1);paths.finish()
# Existing water and terrain are bundled only as hidden/non-export render context geometry.
for dataset,name,m in [(G,'검수용_지역_DSM_실표면',gmat),(L,'검수용_실제_보문호_수면',water)]:
 m0=Mesh(name,4,[m]);m0.add(dataset['v'],dataset['f']);m0.finish(name.find('DSM')!=-1)
OUT.mkdir(parents=True,exist_ok=True);bpy.ops.object.select_all(action='DESELECT')
for o in allExport:o.select_set(True)
bpy.context.view_layer.objects.active=root
bpy.ops.export_scene.gltf(filepath=str(OUT/'bomun-stage-exterior.raw.glb'),export_format='GLB',use_selection=True,export_extras=True,export_yup=True)
meta={'targetM':[X,Y],'waterDisplayM':W,'stageDeckTopRenderM':TOP+.105,'terraceMaxRenderM':step_z(16),'canopyRoofRenderM':DeckRoof,'pylonVisualHeightM':H,'metricsByMesh':stats,'noTerrainOrWaterClip':True}
(OUT/'bomun-stage-exterior-metrics.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n')
# Documentary exterior lighting (no events, spectators, or projected wall content).
sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.samples=32;sc.cycles.use_denoising=False
sc.render.resolution_x=1160;sc.render.resolution_y=700;sc.render.resolution_percentage=100
sc.render.image_settings.file_format='JPEG';sc.render.image_settings.quality=93;sc.view_settings.view_transform='AgX'
world=bpy.data.worlds.new('보문호수 자연광');world.use_nodes=True;sc.world=world
n=world.node_tree.nodes; bg=n.get('Background'); bg.inputs[1].default_value=.35
sky=n.new('ShaderNodeTexSky');sky.sky_type='NISHITA';sky.sun_elevation=math.radians(28);sky.sun_rotation=math.radians(226);sky.sun_disc=False;world.node_tree.links.new(sky.outputs['Color'],bg.inputs[0])
sun=bpy.data.lights.new('오전 해', 'SUN');sun.energy=2.3;sun.angle=.16
o=bpy.data.objects.new('오전 해',sun); C[4].objects.link(o);o.rotation_euler=Vector((.61,.52,-.52)).to_track_quat('-Z','Y').to_euler()
def cam(n,origin,target,lens):
 d=bpy.data.cameras.new(n);d.lens=lens;d.clip_start=.001;d.clip_end=3
 o=bpy.data.objects.new(n,d);C[4].objects.link(o);o.location=Vector(origin)/1000;o.rotation_euler=(Vector(target)/1000-o.location).to_track_quat('-Z','Y').to_euler();return o
cams=[
 ('lake',cam('호수 위 사선의 검수 카메라',(X-90,Y-102,W+39),(X-7,Y+8,W+6),40)),
 ('overlook',cam('후면 공개 광장과 캐노피 평면',(X+80,Y+71,W+90),(X+11,Y+4,W+7),38)),
 ('seats',cam('호반 데크에서 관람석과 캐노피',(X+48,Y-64,W+18),(X+3,Y+5,W+6),52))]
sc.camera=cams[0][1]
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'bomun-stage-exterior.blend'),compress=True)
if '--render' in sys.argv:
 for name,c in cams:
  sc.camera=c;sc.render.filepath=str(OUT/f'bomun-stage-{name}.jpg');bpy.ops.render.render(write_still=True)
