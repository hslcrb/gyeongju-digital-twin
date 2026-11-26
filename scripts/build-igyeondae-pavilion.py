from pathlib import Path
from mathutils import Vector
from math import *
from random import Random
import bpy,sys,json,os
args=sys.argv[sys.argv.index('--')+1:];src,out=map(Path,args[:2]);out.mkdir(parents=True,exist_ok=True)
D=json.loads(src.read_text());A=D['anchor'];Z=D['Z'];a=D['yaw'];c,s=cos(a),sin(a);R=Random(8234)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
def coll(n):
 g=bpy.data.collections.new(n);scene.collection.children.link(g);return g
unit=coll('01 · 이견정 외관');front=coll('02 · 단청과 현판');ground=coll('03 · 기존 지면에 붙는 기단');ctx=coll('04 · 기존 경주 지면과 대왕암 렌더 대조만');rig=coll('05 · 실제 Cycles 사진 각도')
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
rise=.53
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
P=form_ring(5.08,3.50,.38);N=len(P)
foot=[(x,y,grade(x,y)-.20) for x,y in P];stoneTop=.83+rise
mesh('Igyeondae_ExistingGradeFoundationUnderside',foot+[(x,y,stoneTop) for x,y in P],[(i,(i+1)%N,(i+1)%N+N,i+N) for i in range(N)]+[tuple(range(N,2*N))],gran,ground)
# Individual photographed masonry interfaces along the exposed platform. Buried blocks are skipped.
ash=[Batch(),Batch()]
for i in range(4):
 S=[(-5.08,-3.5),(5.08,-3.5),(5.08,3.5),(-5.08,3.5)];A1,B1=S[i],S[(i+1)%4]
 L=dist(A1,B1);K=ceil(L/1.24)
 direction=((B1[0]-A1[0])/L,(B1[1]-A1[1])/L);nx,ny=(direction[1],-direction[0])
 for j in range(K):
  p=j*L/K+.024;q=(j+1)*L/K-.024
  if q<=p:continue
  x0,y0=(A1[0]+p*direction[0],A1[1]+p*direction[1]);x1,y1=(A1[0]+q*direction[0],A1[1]+q*direction[1])
  for k in range(7):
   z0=.705-.29*k-.268;z1=.705-.29*k
   if z1+rise<max(grade(x0,y0),grade(x1,y1))+.008:continue
   ash[(i+j+k)%2].add([(x+nx*d,y+ny*d,z+R.uniform(-.010,.010)) for z in (z0,z1) for (x,y),d in [((x0,y0),.022),((x1,y1),.022),((x1,y1),-.022),((x0,y0),-.022)]],[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)])
ash[0].mesh('Igyeondae_ExposedAshlarFacesA',gran,ground);ash[1].mesh('Igyeondae_ExposedAshlarFacesB',grans,ground)
box('Igyeondae_PlatformCapstone',grans,-5.20,5.20,-3.61,3.61,.80,.925,ground)
F=[Batch(),Batch()]
for i in range(20):
 for j in range(3):
  L=-4.58+9.16*i/20;x=L+9.16/20-.012;y=-2.89+j*5.78/3;q=y+5.78/3-.012
  F[(i+j)%2].box(L,x,y,q,.922,porchTop)
F[0].mesh('Igyeondae_PublicVisibleWoodFloorA',wood)
F[1].mesh('Igyeondae_PublicVisibleWoodFloorB',wo2)
PB,CB,GB,MB,AB,HB,JB=Batch(),Batch(),Batch(),Batch(),Batch(),Batch(),Batch()
coords=[(x,y) for x in [-4.14,-1.38,1.38,4.14] for y in [-2.54,2.54]]+[(-4.14,0),(4.14,0)]
def cylinder(B,x,y,z0,z1,r0,r1,n=16):
 v=[(x+r*cos(t*tau/n),y+r*sin(t*tau/n),z) for z,r in ((z0,r0),(z1,r1)) for t in range(n)]
 B.add(v,[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]+[tuple(reversed(range(n))),tuple(range(n,2*n))])
for x,y in coords:
 PB.box(x-.35,x+.35,y-.35,y+.35,.93,1.055)
 cylinder(CB,x,y,1.04,3.43,.211,.173)
 cylinder(GB,x,y,3.12,3.46,.184,.177)
 cylinder(MB,x,y,3.13,3.157,.192,.19)
 for k in range(4):
  a=.24+k*.06;b=.15+k*.037;z=3.39+k*.139
  GB.box(x-a,x+a,y-b,y+b,z,z+.10);MB.box(x-a-.002,x+a+.002,y-b-.003,y+b+.003,z+.096,z+.111)
  for side in (-1,1):
   AB.box(x+side*(a-.04)-.019,x+side*(a-.04)+.019,y-b-.007,y+b+.007,z+.029,z+.061)
 for d in (-1,1):
  HB.beam((x,y+d*.07,3.59),(x,y+d*.66,4.045),.19,.18)
  JB.beam((x+d*.08,y,3.56),(x+d*.65,y,3.99),.18,.18)
PB.mesh('Igyeondae_CutStonePillarPads',pale);CB.mesh('Igyeondae_TenTaperedPaintedColumns',red)
GB.mesh('Igyeondae_SteppedPaintedBracketsA',jade,front);MB.mesh('Igyeondae_BracketGreenEdging',mint,front);AB.mesh('Igyeondae_BracketDancheongLines',amber,front)
HB.mesh('Igyeondae_BracketEavesArms',green,front);JB.mesh('Igyeondae_BracketCantedArms',red2,front)
BL=Batch();CL=Batch();DL=Batch()
for sy in (-1,1):
 y=sy*2.54
 BL.box(-4.91,4.91,y-.157,y+.157,3.46,3.64)
 BL.box(-5.30,5.30,y-.168,y+.168,3.88,4.05)
 CL.box(-5.30,5.30,y-.177,y+.177,3.891,3.921)
for sx in (-1,1):
 x=sx*4.14
 BL.box(x-.155,x+.155,-3.08,3.08,3.46,3.64)
 BL.box(x-.174,x+.174,-3.40,3.40,3.88,4.05)
 CL.box(x-.179,x+.179,-3.40,3.40,3.891,3.921)
BL.mesh('Igyeondae_OuterPaintedCrossbeams',green,front);CL.mesh('Igyeondae_PalePaintLining',mint,front)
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
for y in (-2.54,2.54):
 for i,x in enumerate([-4.08,-1.32,1.44]):railing(x,y,x+2.64,y,keepGap=(y>0 and i==1))
for x in (-4.14,4.14):
 railing(x,-2.48,x,-.07);railing(x,.07,x,2.48)
rail.mesh('Igyeondae_ExternalOpenRailFrames',red2);detail.mesh('Igyeondae_OpenKeyPatternRailGeometry',red)
# Four real curved tile surfaces and separate upper short-side timber gable.
w=6.875;d=4.695
def width(t):return 2.40+(w-2.40)*t**1.05
def zroof(t,k):return 6.59-2.50*(1-(1-t)**1.53)+.59*abs(k)**6*t**1.12+.21*abs(k)**8*(1-t)
def face(t,k,side):return (width(t)*k,d*t*side,zroof(t,k))
def hip(t,k,side):return (side*width(t),d*t*k,zroof(t,1)-.28*(1-abs(k)**1.8)*(t-.43))
def grid(B,fn,t0,t1,M,N,rev=False):
 v=[fn(t0+(t1-t0)*j/M,-1+2*i/N) for j in range(M+1) for i in range(N+1)]
 f=[(j*(N+1)+i,j*(N+1)+i+1,(j+1)*(N+1)+i+1,(j+1)*(N+1)+i) for j in range(M) for i in range(N)]
 B.add(v,[x[::-1] for x in f] if rev else f)
TS=Batch();RIB=[Batch(),Batch()];HE=Batch();RIM=Batch();PE=Batch()
for side in (-1,1):
 grid(TS,lambda t,k:face(t,k,side),.008,1.0,28,56,side<0)
 for i in range(57):
  k=-1+2*i/56
  for j in range(17):
   t=.022+.978*j/17;m=.022+.978*(j+1)/17;p,q=face(t,k,side),face(m,k,side)
   z=.038;RIB[(i+j)%2].beam((p[0],p[1],p[2]+z),(q[0],q[1],q[2]+z),.063+.041*t,.047+.026*t)
  p=face(1,k,side)
  cylinder(PE,p[0],p[1],p[2]-.096,p[2]+.006,.072,.072,9)
 for i in range(56):
  p,q=face(1,-1+2*i/56,side),face(1,-1+2*(i+1)/56,side)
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
GS.mesh('Igyeondae_VisibleRedGablePanels',red3,front)
TS.mesh('Igyeondae_GenuineCurvedHippedGableTileSurfaces',tileDark)
RIB[0].mesh('Igyeondae_IndividualTileRibsA',tileMid);RIB[1].mesh('Igyeondae_IndividualTileRibsB',tileEdge)
HE.mesh('Igyeondae_ShapedTurquoiseEaveEdge',jade,front);PE.mesh('Igyeondae_PatternedEaveEndTiles',tileEdge)
for i in range(23):
 x=-2.44+i*(4.88/23);q=x+4.88/23
 p=lambda x:6.67+.15*(abs(x)/2.44)**4
 RIM.beam((x,0,p(x)),(q,0,p(q)),.23,.28)
for k in (-1,1):
 path=[(k*2.33,0,6.72),(k*2.52,0,6.92),(k*2.57,0,7.07),(k*2.57,0,7.23),(k*2.66,0,7.17)]
 for i in range(len(path)-1):RIM.beam(path[i],path[i+1],.205,.21)
RIM.mesh('Igyeondae_CurvedRidgeAndEndRolls',tileEdge)
box('Igyeondae_PublicNameBoard',green,-1.33,1.33,2.789,2.896,3.31,3.85,front)
B=Batch()
for z in (3.325,3.835):B.beam((-1.33,2.90,z),(1.33,2.90,z),.04,.045)
for x in (-1.309,1.309):B.beam((x,2.90,3.325),(x,2.90,3.835),.043,.037)
B.mesh('Igyeondae_NameBoardPaintedBorder',amber,front)
def label(text):
 from mathutils import Matrix
 d=bpy.data.curves.new('Igyeondae_PublicNameGlyphs','FONT')
 d.font=bpy.data.fonts.load(os.getenv('IG_FONT','/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc'),check_existing=True)
 d.body=text;d.align_x='CENTER';d.align_y='CENTER';d.extrude=.009;d.resolution_u=5
 o=bpy.data.objects.new('Igyeondae_PublicNameGlyphs',d);front.objects.link(o);d.materials.append(amber)
 bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o;bpy.ops.object.convert(target='MESH');o=bpy.context.object
 X=[v.co.x for v in o.data.vertices];Y=[v.co.y for v in o.data.vertices]
 for t in o.data.vertices:
  t.co.x=(t.co.x-(min(X)+max(X))/2)*1.82/(max(X)-min(X));t.co.y=(t.co.y-(min(Y)+max(Y))/2)*.36/(max(Y)-min(Y))
 o.location=(0,2.906,3.58);o.rotation_euler=(Matrix.Rotation(pi,3,'Z')@Matrix.Rotation(pi/2,3,'X')).to_euler()
label('亭見利')
for font in list(bpy.data.fonts):
 if font.filepath.endswith(('.ttc','.ttf','.otf')):bpy.data.fonts.remove(font,do_unlink=True)
for ob in [*unit.objects,*front.objects,*ground.objects]:
 if ob.name!='Igyeondae_ExistingGradeFoundationUnderside':ob.location.z+=rise
for t in D['stage']:
 cl=t['kind'];name=t['name']; 
 if cl=='offshore rocks' and 'wash' in name:continue
 m=stonegrass if cl=='ground' else mat('Proof context '+name,(.049,.146,.23) if cl=='water' else (.142,.127,.105),.32 if cl=='water' else .9)
 mesh(name,t['v'],t['f'],m,ctx,cl=='ground')
def camera(n,p,t,lens):
 camera=bpy.data.cameras.new(n);ob=bpy.data.objects.new(n,camera);rig.objects.link(ob);ob.location=p;ob.rotation_euler=(Vector(t)-ob.location).to_track_quat('-Z','Y').to_euler();camera.lens=lens;camera.clip_end=1900;return ob
cuts=[('exterior',(-14.0,18.65,6.42),(0,.0,3.91),41),('vista',(.39,4.81,2.84),(-35,-737,-17.71),34)]
cams=[(n,camera(n,p,t,f)) for n,p,t,f in cuts]
l=bpy.data.lights.new('East coast afternoon','SUN');o=bpy.data.objects.new(l.name,l);rig.objects.link(o);l.energy=3.5;l.angle=.14;o.rotation_euler=(.49,-.47,2.86)
scene.world=bpy.data.worlds.new('East sea soft sky');scene.world.use_nodes=True;b=scene.world.node_tree.nodes['Background'];b.inputs[0].default_value=(.61,.77,.93,1);b.inputs[1].default_value=.72
scene.render.engine='CYCLES';scene.cycles.samples=32;scene.cycles.use_denoising=False;scene.render.resolution_x=1450;scene.render.resolution_y=960;scene.render.resolution_percentage=100;scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=94
scene.camera=cams[0][1]
bpy.ops.wm.save_as_mainfile(filepath=str((out/'igyeondae-pavilion-exterior.blend').resolve()),compress=True)
for name,cam in ([] if '--mesh-only' in args else cams):
 scene.camera=cam;scene.render.filepath=str((out/f'igyeondae-pavilion-{name}.jpg').resolve());bpy.ops.render.render(write_still=True)
for o in [*ctx.objects,*rig.objects]:bpy.data.objects.remove(o,do_unlink=True)
from mathutils import Matrix
P=Matrix.Translation(Vector((A[0]/1000,A[1]/1000,Z/1000))) @ Matrix.Rotation(a,4,'Z') @ Matrix.Scale(.001,4)
for o in scene.objects:
 if o.type=='MESH':
  o.matrix_world=P@o.matrix_world
  bpy.context.view_layer.update()
  o.data.transform(o.matrix_world);o.matrix_world=Matrix.Identity(4)
bpy.ops.wm.save_as_mainfile(filepath=str((out/'igyeondae-pavilion-exterior-city.blend').resolve()),compress=True)
bpy.ops.export_scene.gltf(filepath=str((out/'igyeondae-pavilion-exterior-raw.glb').resolve()),export_format='GLB',export_cameras=False,export_lights=False)
def W(x,y,z):return [(A[0]+c*x-s*y)/1000,(Z+z)/1000,-(A[1]+s*x+c*y)/1000]
json.dump(dict(name='경주 이견대 · 1970년대 복원 이견정 외관',osmBuilding=1509828599,osmViewpoint=1503595844,anchorWorld=W(0,0,0),anchorMeters=[*A,Z],yaw=a,osmRoofEnvelopeM=D['sizeApprox'],foot=foot,floorOffsetM=porchTop+rise,otherHeritageOverlap=D['otherHits'],viewpoints=[dict(id=n,camera=W(*p),target=W(*t)) for n,p,t,f in cuts],groundCuts=[],replaceShore=False,routeAdded=False),open(out/'igyeondae-pavilion-placement.json','w'),ensure_ascii=False,separators=(',',':'))
