from pathlib import Path
from mathutils import Vector
from math import *
from random import Random
import bpy,sys,json,os
args=sys.argv[sys.argv.index('--')+1:];src,out=map(Path,args[:2]);out.mkdir(parents=True,exist_ok=True)
D=json.loads(src.read_text());A=D['anchor'];Z=D['Z'];YAW=D['yaw'];C0,S0=cos(YAW),sin(YAW);R=Random(8234)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
def coll(n):
 g=bpy.data.collections.new(n);scene.collection.children.link(g);return g
unit=coll('01 · 2012년 복원 금장대 외관');front=coll('02 · 단청과 현판');ground=coll('03 · 기존 지면에 붙는 기단');ctx=coll('04 · 기존 경주 지면 · 렌더 대조만');rig=coll('05 · 실제 Cycles 사진 각도')
def mat(n,rgb,rough=.84,metal=0,bump=None):
 m=bpy.data.materials.new(n);m.use_nodes=True;m.diffuse_color=(*rgb,1); node=m.node_tree.nodes.get('Principled BSDF');node.inputs['Base Color'].default_value=(*rgb,1);node.inputs['Roughness'].default_value=rough;node.inputs['Metallic'].default_value=metal
 if bump:
  nt=m.node_tree;p=nt.nodes.new('ShaderNodeNewGeometry');n=nt.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=bump[0];n.inputs['Roughness'].default_value=.77;n.inputs['Detail'].default_value=4.0;nt.links.new(p.outputs['Position'],n.inputs[0]);b=nt.nodes.new('ShaderNodeBump');b.inputs['Strength'].default_value=bump[1];b.inputs['Distance'].default_value=bump[2];nt.links.new(n.outputs[0],b.inputs['Height']);nt.links.new(b.outputs[0],node.inputs['Normal'])
 return m
def mesh(n,V,F,m,g=unit,smooth=False):
 me=bpy.data.meshes.new(n);me.from_pydata(V,[],F);me.update();o=bpy.data.objects.new(n,me);g.objects.link(o);me.materials.append(m)
 if smooth:
  for p in me.polygons:p.use_smooth=True
 return o
class Batch:
 def __init__(self):self.v=[];self.f=[]
 def add(self,v,f):
  n=len(self.v);self.v.extend(tuple(q) for q in v);self.f.extend(tuple(n+k for k in p) for p in f)
 def box(self,x0,x1,y0,y1,z0,z1):
  self.add([(x,y,z) for z in (z0,z1) for x,y in [(x0,y0),(x1,y0),(x1,y1),(x0,y1)]],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
 def beam(self,P,Q,w,d):
  a,b=Vector(P),Vector(Q);uv=(b-a).normalized();r=uv.cross(Vector((0,1,0))).normalized()
  if r.length<.2:r=uv.cross(Vector((0,0,1))).normalized()
  u=uv.cross(r).normalized()
  self.add([q+w/2*i*r+d/2*j*u for q in (a,b) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
 def mesh(self,n,m,g=unit):return mesh(n,self.v,self.f,m,g) if self.f else None
gran=mat('Banded warm grey stone',(.43,.422,.378),.96,bump=(12,.25,.052))
grans=mat('Capstone salt worn grey',(.56,.555,.501),.92,bump=(21,.22,.042))
pale=mat('Pale grey pillar pads',(.48,.457,.39),.93,bump=(13,.18,.036))
grout=mat('Foundation narrow joints',(.27,.258,.218),.96)
wood=mat('Warm old timber, externally visible',(.205,.132,.067),.89,bump=(22,.18,.018))
wo2=mat('Light aged planks',(.222,.153,.078),.91,bump=(21,.12,.014))
red=mat('Red painted columns',(.304,.071,.042),.82,bump=(13,.17,.018))
red2=mat('Red ochre on old rails',(.374,.111,.057),.85)
red3=mat('Earthen gable red',(.43,.133,.069),.87,bump=(16,.16,.012))
green=mat('Dark verdigris framework',(.036,.138,.088),.71)
jade=mat('Dancheong seaside jade shade',(.066,.276,.173),.69)
mint=mat('Restrained pale green pigment',(.195,.366,.214),.78)
amber=mat('Weathered gold inner line',(.48,.31,.126),.76)
tileDark=mat('Ceramic tiles: matte blue grey',(.055,.071,.076),.85,bump=(23,.13,.016))
tileMid=mat('Ceramic caps: light charcoal grey',(.108,.126,.129),.77)
tileEdge=mat('Aged black ceramic ridge',(.075,.090,.092),.82)
stonegrass=mat('Reference turf near base',(.17,.247,.100),.94,bump=(12,.24,.044))
rise=1.59
porchTop=.94
def box(n,m,x0,x1,y0,y1,z0,z1,g=unit):
 b=Batch();b.box(x0,x1,y0,y1,z0,z1);return b.mesh(n,m,g)
from mathutils.bvhtree import BVHTree
srcground=next(a for a in D['stage'] if a['kind']=='ground')
G=BVHTree.FromPolygons([Vector(v) for v in srcground['v']],srcground['f'],all_triangles=True)
def grade(x,y):
 t=G.ray_cast(Vector((x,y,35)),Vector((0,0,-1)))[0];return t.z if t is not None else 0
def form_ring(boundX,boundY,step):
 v=[];p=[(-boundX,-boundY),(boundX,-boundY),(boundX,boundY),(-boundX,boundY)]
 for k in range(4):
  a,b=p[k],p[(k+1)%4];N=int(ceil(dist(a,b)/step))
  for j in range(N):v.append((a[0]+(b[0]-a[0])*j/N,a[1]+(b[1]-a[1])*j/N))
 return v
P=form_ring(8.97,4.96,.43);N=len(P)
foot=[(x,y,grade(x,y)-.20) for x,y in P];stoneTop=.52+rise
mesh('Geumjangdae_ExistingGradeFoundationUnderside',foot+[(x,y,stoneTop) for x,y in P],[(i,(i+1)%N,(i+1)%N+N,i+N) for i in range(N)]+[tuple(range(N,2*N))],gran,ground)
# Individual photographed masonry interfaces along the exposed platform. Buried blocks are skipped.
ash=[Batch(),Batch()]
for i in range(4):
 S=[(-8.97,-4.96),(8.97,-4.96),(8.97,4.96),(-8.97,4.96)];A1,B1=S[i],S[(i+1)%4]
 L=dist(A1,B1);K=ceil(L/1.24)
 direction=((B1[0]-A1[0])/L,(B1[1]-A1[1])/L);nx,ny=(direction[1],-direction[0])
 for j in range(K):
  p=j*L/K+.024;q=(j+1)*L/K-.024
  if q<=p:continue
  x0,y0=(A1[0]+p*direction[0],A1[1]+p*direction[1]);x1,y1=(A1[0]+q*direction[0],A1[1]+q*direction[1])
  for k in range(11):
   z0=.510-.39*k-.361;z1=.510-.39*k
   if z1+rise<max(grade(x0,y0),grade(x1,y1))+.008:continue
   ash[(i+j+k)%2].add([(x+nx*d,y+ny*d,z+R.uniform(-.023,.023)) for z in (z0,z1) for (x,y),d in [((x0,y0),.022),((x1,y1),.022),((x1,y1),-.022),((x0,y0),-.022)]],[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)])
ash[0].mesh('Geumjangdae_ExposedAshlarFacesA',gran,ground);ash[1].mesh('Geumjangdae_ExposedAshlarFacesB',grans,ground)
box('Geumjangdae_PlatformCapstone',grans,-9.05,9.05,-5.00,5.00,.50,.63,ground)
skirt=Batch()
skirt.box(-7.98,7.98,-4.13,-3.98,.752,.925);skirt.box(-7.98,7.98,3.98,4.13,.752,.925)
skirt.box(-7.98,-7.83,-4.09,4.09,.749,.925);skirt.box(7.83,7.98,-4.09,4.09,.749,.925)
skirt.mesh('Geumjangdae_RaisedOpenDeckEdge',red2)
F=[Batch(),Batch()]
for i in range(35):
 for j in range(4):
  L=-7.98+15.96*i/35;x=L+15.96/35-.012;y=-4.11+j*8.22/4;q=y+8.22/4-.012
  F[(i+j)%2].box(L,x,y,q,.922,porchTop)
F[0].mesh('Geumjangdae_PublicVisibleWoodFloorA',wood)
F[1].mesh('Geumjangdae_PublicVisibleWoodFloorB',wo2)
PB,CB,GB,MB,AB,HB,JB=Batch(),Batch(),Batch(),Batch(),Batch(),Batch(),Batch()
coords=[(x,y) for x in [-7.5,-4.5,-1.5,1.5,4.5,7.5] for y in [-3.58,3.58]]+[(x,y) for x in [-7.5,7.5] for y in [-1.22,1.22]]
def cylinder(B,x,y,z0,z1,r0,r1,n=16):
 v=[(x+r*cos(t*tau/n),y+r*sin(t*tau/n),z) for z,r in ((z0,r0),(z1,r1)) for t in range(n)]
 B.add(v,[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]+[tuple(reversed(range(n))),tuple(range(n,2*n))])
for x,y in coords:
 PB.box(x-.39,x+.39,y-.39,y+.39,.61,.755)
 cylinder(CB,x,y,.71,3.51,.258,.211)
 cylinder(GB,x,y,2.98,3.52,.225,.218)
 cylinder(MB,x,y,3.012,3.041,.229,.227)
 for k in range(4):
  a=.24+k*.06;b=.15+k*.037;z=3.39+k*.139
  GB.box(x-a,x+a,y-b,y+b,z,z+.10);MB.box(x-a-.002,x+a+.002,y-b-.003,y+b+.003,z+.096,z+.111)
  for side in (-1,1):
   AB.box(x+side*(a-.04)-.019,x+side*(a-.04)+.019,y-b-.007,y+b+.007,z+.029,z+.061)
 for d in (-1,1):
  HB.beam((x,y+d*.07,3.59),(x,y+d*.66,4.045),.19,.18)
  JB.beam((x+d*.08,y,3.56),(x+d*.65,y,3.99),.18,.18)
PB.mesh('Geumjangdae_CutStonePillarPads',pale);CB.mesh('Geumjangdae_SixteenTaperedPaintedColumns',red)
GB.mesh('Geumjangdae_SteppedPaintedBracketsA',jade,front);MB.mesh('Geumjangdae_BracketGreenEdging',mint,front);AB.mesh('Geumjangdae_BracketDancheongLines',amber,front)
HB.mesh('Geumjangdae_BracketEavesArms',green,front);JB.mesh('Geumjangdae_BracketCantedArms',red2,front)
BL=Batch();CL=Batch();DL=Batch()
for sy in (-1,1):
 y=sy*3.58
 BL.box(-8.30,8.30,y-.157,y+.157,3.46,3.64)
 BL.box(-8.78,8.78,y-.168,y+.168,3.88,4.05)
 CL.box(-8.78,8.78,y-.177,y+.177,3.891,3.921)
for sx in (-1,1):
 x=sx*7.5
 BL.box(x-.155,x+.155,-4.13,4.13,3.46,3.64)
 BL.box(x-.174,x+.174,-4.65,4.65,3.88,4.05)
 CL.box(x-.179,x+.179,-4.65,4.65,3.891,3.921)
BL.mesh('Geumjangdae_OuterPaintedCrossbeams',green,front);CL.mesh('Geumjangdae_PalePaintLining',mint,front)
rail=Batch();detail=Batch()
def railing(ax,ay,bx,by,keepGap=False):
 if keepGap:return
 L=hypot(bx-ax,by-ay);X=(bx-ax)/L;Y=(by-ay)/L
 def pt(f,z):return (ax+f*X,ay+f*Y,z)
 for z,w,h in [(1.107,.103,.091),(1.205,.069,.051),(1.684,.125,.118)]:
  rail.beam(pt(0,z),pt(L,z),w,h)
 for i in range(1,round(L/.407)+1):
  p=i*L/(round(L/.407)+1);dir=(-1 if i%2 else 1)
  detail.beam(pt(p,1.19),pt(p,1.54),.054,.064)
  detail.beam(pt(p,1.43),pt(max(0,min(L,p+dir*.20)),1.43),.052,.064)
  detail.beam(pt(max(0,min(L,p+dir*.20)),1.43),pt(max(0,min(L,p+dir*.20)),1.30),.052,.064)
for y in (-3.92,3.92):
 for i,x in enumerate([-7.51,-4.50,-1.50,1.50,4.50]):railing(x,y,x+2.98,y,keepGap=(y>0 and i==2))
for x in (-7.90,7.90):
 for y in [-3.90,-1.30,1.30]:railing(x,y,x,y+2.60)
rail.mesh('Geumjangdae_ExternalOpenRailFrames',red2);detail.mesh('Geumjangdae_OpenKeyPatternRailGeometry',mint)
# Four real curved tile surfaces and separate upper short-side timber gable.
w=10.625;d=7.4
def width(t):return 4.0+(w-4.0)*t**1.05
def zroof(t,k):return 7.14-2.65*(1-(1-t)**1.53)+.77*abs(k)**6*t**1.12+.24*abs(k)**8*(1-t)
def face(t,k,side):return (width(t)*k,d*t*side,zroof(t,k))
def hip(t,k,side):return (side*width(t),d*t*k,zroof(t,1)-.28*(1-abs(k)**1.8)*(t-.43))
def grid(B,fn,t0,t1,M,N,rev=False):
 v=[fn(t0+(t1-t0)*j/M,-1+2*i/N) for j in range(M+1) for i in range(N+1)]
 f=[(j*(N+1)+i,j*(N+1)+i+1,(j+1)*(N+1)+i+1,(j+1)*(N+1)+i) for j in range(M) for i in range(N)]
 B.add(v,[x[::-1] for x in f] if rev else f)
TS=Batch();RIB=[Batch(),Batch()];HE=Batch();RIM=Batch();PE=Batch()
for side in (-1,1):
 grid(TS,lambda t,k:face(t,k,side),.008,1.0,32,72,side<0)
 for i in range(73):
  k=-1+2*i/72
  for j in range(17):
   t=.022+.978*j/17;m=.022+.978*(j+1)/17;p,q=face(t,k,side),face(m,k,side)
   z=.038;RIB[(i+j)%2].beam((p[0],p[1],p[2]+z),(q[0],q[1],q[2]+z),.063+.041*t,.047+.026*t)
  p=face(1,k,side)
  cylinder(PE,p[0],p[1],p[2]-.096,p[2]+.006,.072,.072,9)
 for i in range(72):
  p,q=face(1,-1+2*i/72,side),face(1,-1+2*(i+1)/72,side)
  HE.beam((p[0],p[1],p[2]-.075),(q[0],q[1],q[2]-.075),.14,.16)
for side in (-1,1):
 grid(TS,lambda t,k:hip(t,k,side),.43,1,19,35,side>0)
 for i in range(35):
  k=-1+2*i/34
  for j in range(10):
   t=.43+.57*j/10;m=.43+.57*(j+1)/10;p,q=hip(t,k,side),hip(m,k,side)
   RIB[(i+j)%2].beam((p[0],p[1],p[2]+.045),(q[0],q[1],q[2]+.045),.071+.012*t,.050+.024*t)
 for j in range(35):
  p,q=hip(1,-1+2*j/35,side),hip(1,-1+2*(j+1)/35,side)
  HE.beam((p[0],p[1],p[2]-.077),(q[0],q[1],q[2]-.077),.15,.16)
 for k in (-1,1):
  for i in range(21):
   t=i/21;m=(i+1)/21;p,q=face(t,side,k),face(m,side,k)
   RIM.beam((p[0],p[1],p[2]+.08),(q[0],q[1],q[2]+.08),.15+.047*t,.17+.036*t)
GS=Batch()
for side in (-1,1):
 for i in range(17):
  y=-d*.43+2*d*.43*i/17;q=y+2*d*.43/17-.006
  t=abs(y)/d;T=abs(q)/d
  z0=zroof(.43,1)-.055
  x=width(.43)*side
  GS.add([(x,y,z0),(x,q,z0),(width(T)*side,q,zroof(T,1)-.125),(width(t)*side,y,zroof(t,1)-.125)],[(0,1,2,3)])
GS.mesh('Geumjangdae_VisibleDarkPaintedGablePanels',green,front)
TS.mesh('Geumjangdae_GenuineCurvedHippedGableTileSurfaces',tileDark)
RIB[0].mesh('Geumjangdae_IndividualTileRibsA',tileMid);RIB[1].mesh('Geumjangdae_IndividualTileRibsB',tileEdge)
HE.mesh('Geumjangdae_ShapedTurquoiseEaveEdge',jade,front);PE.mesh('Geumjangdae_PatternedEaveEndTiles',tileEdge)
for i in range(23):
 x=-4.04+i*(8.08/23);q=x+8.08/23
 p=lambda x:7.25+.18*(abs(x)/4.04)**4
 RIM.beam((x,0,p(x)),(q,0,p(q)),.23,.28)
for k in (-1,1):
 path=[(k*3.98,0,7.33),(k*4.13,0,7.52),(k*4.18,0,7.69),(k*4.18,0,7.85),(k*4.30,0,7.78)]
 for i in range(len(path)-1):RIM.beam(path[i],path[i+1],.205,.21)
RIM.mesh('Geumjangdae_CurvedRidgeAndEndRolls',tileEdge)
box('Geumjangdae_PublicNameBoard',green,-1.45,1.45,4.05,4.17,3.39,4.02,front)
B=Batch()
for z in (3.405,4.005):B.beam((-1.45,4.182,z),(1.45,4.182,z),.04,.045)
for x in (-1.419,1.419):B.beam((x,4.182,3.405),(x,4.182,4.005),.043,.037)
B.mesh('Geumjangdae_NameBoardPaintedBorder',amber,front)
def label(text):
 from mathutils import Matrix
 d=bpy.data.curves.new('Geumjangdae_PublicNameGlyphs','FONT')
 d.font=bpy.data.fonts.load(os.getenv('IG_FONT','/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc'),check_existing=True)
 d.body=text;d.align_x='CENTER';d.align_y='CENTER';d.extrude=.009;d.resolution_u=5
 o=bpy.data.objects.new('Geumjangdae_PublicNameGlyphs',d);front.objects.link(o);d.materials.append(amber)
 bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o;bpy.ops.object.convert(target='MESH');o=bpy.context.object
 X=[v.co.x for v in o.data.vertices];Y=[v.co.y for v in o.data.vertices]
 for t in o.data.vertices:
  t.co.x=(t.co.x-(min(X)+max(X))/2)*2.14/(max(X)-min(X));t.co.y=(t.co.y-(min(Y)+max(Y))/2)*.43/(max(Y)-min(Y))
 o.location=(0,4.182,3.70);o.rotation_euler=(Matrix.Rotation(pi,3,'Z')@Matrix.Rotation(pi/2,3,'X')).to_euler()
label('臺藏金')
for font in list(bpy.data.fonts):
 if font.filepath.endswith(('.ttc','.ttf','.otf')):bpy.data.fonts.remove(font,do_unlink=True)
T=Batch()
for i in range(3):
 a=4.19+i*.245;b=a+.245
 T.box(-1.18,1.18,a,b,.63,.926-i*.099)
T.mesh('Geumjangdae_PhotoVisibleStoneFrontSteps',grans,unit)
for ob in [*unit.objects,*front.objects,*ground.objects]:
 if ob.name!='Geumjangdae_ExistingGradeFoundationUnderside':ob.location.z+=rise
for t in D['stage']:
 cl=t['kind'];name=t['name']; 
 if cl=='existing distant seocheon' and 'Grass' in name:continue
 m=stonegrass if cl=='ground' else mat('Proof context '+name,(.043,.143,.185) if 'seocheon' in cl else (.115,.116,.105),.32 if 'seocheon' in cl else .9)
 mesh(name,t['v'],t['f'],m,ctx,cl=='ground')
def camera(n,p,t,lens):
 camera=bpy.data.cameras.new(n);ob=bpy.data.objects.new(n,camera);rig.objects.link(ob);ob.location=p;ob.rotation_euler=(Vector(t)-ob.location).to_track_quat('-Z','Y').to_euler();camera.lens=lens;camera.clip_end=1900;return ob
cuts=[('exterior',(-15.00,21.10,8.20),(0,.0,4.80),37),('vista',(.32,1.15,4.35),(67.51,-135.15,-19.2),43)]
cams=[(n,camera(n,p,t,f)) for n,p,t,f in cuts]
l=bpy.data.lights.new('East coast afternoon','SUN');o=bpy.data.objects.new(l.name,l);rig.objects.link(o);l.energy=3.5;l.angle=.14;o.rotation_euler=(.49,-.47,2.86)
scene.world=bpy.data.worlds.new('East sea soft sky');scene.world.use_nodes=True;b=scene.world.node_tree.nodes['Background'];b.inputs[0].default_value=(.65,.79,.94,1);b.inputs[1].default_value=.72
scene.render.engine='CYCLES';scene.cycles.samples=32;scene.cycles.use_denoising=False;scene.render.resolution_x=1450;scene.render.resolution_y=960;scene.render.resolution_percentage=100;scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=94
scene.camera=cams[0][1]
bpy.ops.wm.save_as_mainfile(filepath=str((out/'geumjangdae-pavilion-exterior.blend').resolve()),compress=True)
for name,cam in ([] if '--mesh-only' in args else cams):
 scene.camera=cam;scene.render.filepath=str((out/f'geumjangdae-pavilion-{name}.jpg').resolve());bpy.ops.render.render(write_still=True)
for o in [*ctx.objects,*rig.objects]:bpy.data.objects.remove(o,do_unlink=True)
from mathutils import Matrix
P=Matrix.Translation(Vector((A[0]/1000,A[1]/1000,Z/1000))) @ Matrix.Rotation(YAW,4,'Z') @ Matrix.Scale(.001,4)
for o in scene.objects:
 if o.type=='MESH':
  o.matrix_world=P@o.matrix_world
  bpy.context.view_layer.update()
  o.data.transform(o.matrix_world);o.matrix_world=Matrix.Identity(4)
bpy.ops.wm.save_as_mainfile(filepath=str((out/'geumjangdae-pavilion-exterior-city.blend').resolve()),compress=True)
bpy.ops.export_scene.gltf(filepath=str((out/'geumjangdae-pavilion-exterior-raw.glb').resolve()),export_format='GLB',export_cameras=False,export_lights=False)
def W(x,y,z):return [(A[0]+C0*x-S0*y)/1000,(Z+z)/1000,-(A[1]+S0*x+C0*y)/1000]
json.dump(dict(name='금장대 · 2012년 복원 누각 외관',osmArchaeologyArea=1196816764,osmArchaeologyMarker=11104980876,anchorWorld=W(0,0,0),anchorMeters=[*A,Z],yaw=YAW,roofEnvelopeM=D['sizeApprox'],roofAnchorWgs84=D['roofAnchor'],cityTourMarkerWgs84=D['cityMarker'],foot=foot,floorOffsetM=porchTop+rise,otherHeritageOverlap=D['otherHits'],viewpoints=[dict(id=n,camera=W(*p),target=W(*t)) for n,p,t,f in cuts],groundCuts=[],replaceShore=False,routeAdded=False),open(out/'geumjangdae-pavilion-placement.json','w'),ensure_ascii=False,separators=(',',':'))
