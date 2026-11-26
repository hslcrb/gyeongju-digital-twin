from pathlib import Path
from mathutils import Vector
from math import *
from random import Random
import bpy,sys,json,os
args=sys.argv[sys.argv.index('--')+1:];src,out=map(Path,args[:2]);out.mkdir(parents=True,exist_ok=True)
D=json.loads(src.read_text());A=D['anchor'];BASE_Z=D['Z'];YAW=D['yaw'];C0,S0=cos(YAW),sin(YAW);R=Random(8234)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
def coll(n):
 g=bpy.data.collections.new(n);scene.collection.children.link(g);return g
unit=coll('01 · 신라역사과학관 공개 석조 입면');front=coll('02 · 현판·외부 석상');ground=coll('03 · 확인된 앞 포장');ctx=coll('04 · 지역 지면 렌더 대조만');rig=coll('05 · Cycles 카메라와 조명')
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
from mathutils.bvhtree import BVHTree
G0=next(d for d in D['stage'] if d['kind']=='ground')
G=BVHTree.FromPolygons([Vector(v) for v in G0['v']],G0['f'],all_triangles=True)
def grade(x,y):
 hit=G.ray_cast(Vector((x,y,42)),Vector((0,0,-1)))[0];return hit.z if hit is not None else 0
def box(n,m,x0,x1,y0,y1,z0,z1,g=unit):
 b=Batch();b.box(x0,x1,y0,y1,z0,z1);return b.mesh(n,m,g)
bodyM=mat('Quiet bluish limestone base',(.276,.289,.278),.95,bump=(9,.22,.038))
stonem=[mat('Weathered limestone variation '+str(i),(.31+q,.304+q*.92,.270+q*.77),.94,bump=(12,.22,.045)) for i,q in enumerate([-.060,-.029,0,.033,.081])]
warm=mat('Pale carved stone exterior moldings',(.53,.50,.422),.91,bump=(22,.16,.021))
upper=mat('Dry ashlar cornice',(.426,.418,.360),.92,bump=(12,.17,.024))
ash=mat('Bluish-grey backed panels',(.236,.254,.252),.93,bump=(9,.20,.04))
cap=mat('Medieval-inspired stone grille',(.417,.420,.376),.93,bump=(17,.16,.026))
wood=mat('Muted old stone inscription plate',(.122,.130,.114),.85)
letter=mat('Warm ivory inscription',(.62,.54,.303),.76)
glass=mat('Opaque dark doors and fixed reflected tint',(.036,.071,.077),.42,.13)
black=mat('Shallow reveal end · no interior surface beyond',(.016,.021,.022),.98)
steel=mat('Old public exterior mullion',(.244,.247,.214),.7,.18)
pave=mat('Blended warm grey cobbled yard',(.302,.292,.249),.95,bump=(19,.25,.032))
paves=[mat('Visible cobble tone '+str(i),(.315+q,.304+q,.27+q*.9),.93,bump=(21,.18,.021)) for i,q in enumerate([-.038,-.012,.008,.034])]
grassy=mat('Context muted terrain',(.198,.262,.127),.96,bump=(6,.18,.055))
W=10.87
ARCH_TOP=4.12;R0=1.32;SPR=ARCH_TOP-R0
C=[(-W,0),(-5.80,0),(0,0),(5.80,0),(W,0),(-W,1.12),(-5.8,1.12),(0,1.12),(5.8,1.12),(W,1.12)]
# Wall casting, left/right opaque mass and true semicircular opening in the center.
foot=[(x,y,grade(x,y)-.18) for x,y in C]
def surrounding_row(n,x0,x1,zTop,d=1.20):
 vals=[(x,y,grade(x,y)-.18) for y in (0,d) for x in (x0,x1)]+[(x,y,zTop) for y in (0,d) for x in (x0,x1)]
 return mesh(n,vals,[(2,3,1,0),(4,5,7,6),(0,1,5,4),(1,3,7,5),(3,2,6,7),(2,0,4,6)],bodyM)
surrounding_row('SillaScience_LeftFullFacadeBody',-W,-(R0+.01),5.23)
surrounding_row('SillaScience_RightFullFacadeBody',R0+.01,W,5.23)
V=[];F=[]
for y in (0,1.20):
 for i in range(39):
  x=-R0+2*R0*i/38;tr=SPR+sqrt(max(0,R0*R0-x*x));V.extend([(x,y,tr),(x,y,5.23)])
offset=78
for i in range(38):
 p=2*i;q=2*i+2
 F.extend([(p,q,q+1,p+1),(p+offset+1,q+offset+1,q+offset,p+offset),(p+offset,p,q,q+offset),(p+1,p+1+offset,q+1+offset,q+1)])
mesh('SillaScience_TrueArchedOpeningStoneHeadMass',V,F,bodyM)
# Carved voussoir and radial border blocks: two visible concentric courses.
jamb=Batch();arr=[Batch(),Batch()];mould=Batch()
for index in range(2):
 inner=R0+(.012 if index==0 else .208);outer=R0+(.190 if index==0 else .327)
 lo=-.17-(1-index)*.02;hi=.08
 for i in range(18):
  a=i*pi/18+.013;q=(i+1)*pi/18-.013
  vs=[(r*cos(t),y,SPR+r*sin(t)) for y in (lo,hi) for r,t in ((inner,a),(outer,a),(outer,q),(inner,q))]
  arr[index].add(vs,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
 for side in (-1,1):
  x0,x1=sorted([side*inner,side*outer])
  for i in range(5):
   z0=.72+(SPR-.72)*i/5;z1=.72+(SPR-.72)*(i+1)/5-.017
   jamb.box(x0,x1,lo-.004,hi,z0,z1)
for i in range(28):
 a=i*pi/28;b=(i+1)*pi/28;r=R0+.095
 mould.beam((r*cos(a),-.222,SPR+r*sin(a)),(r*cos(b),-.222,SPR+r*sin(b)),.049,.055)
jamb.mesh('SillaScience_AgedSegmentedStoneJambs',warm);arr[0].mesh('SillaScience_ArchInnerVoussoirs',warm)
arr[1].mesh('SillaScience_ArchOuterStoneJointRing',upper);mould.mesh('SillaScience_ArchCarvedLip',warm)
# Photo facade face stones. No circulation or chambers inferred behind the lit face.
courses=[Batch() for _ in stonem]
def make_stones(x0,x1,z0,z1,faceY,rows,avg):
 for j in range(rows):
  h=(z1-z0)/rows;zz=z0+j*h;pos=x0
  while pos<x1-.08:
   e=min(x1,pos+R.uniform(.57,1.47)*avg)
   a=pos+.019;b=e-.017
   if b-a>.040:
    zBot=zz+.018;zTop=zz+h-.018
    li=min(5,len(stonem));kk=R.randrange(li)
    yy=faceY-R.uniform(-.014,.025)
    B=courses[kk]
    coords=[(a+R.uniform(-.011,.014),yy,zBot+R.uniform(-.014,.009)),(b+R.uniform(-.009,.012),yy,zBot+R.uniform(-.01,.01)),(b+R.uniform(-.011,.012),yy,zTop+R.uniform(-.01,.012)),(a+R.uniform(-.011,.01),yy,zTop+R.uniform(-.012,.01))]
    B.add(coords+[(x,yy+.098,z) for x,_,z in coords],[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)])
   pos=e
for a,b in [(-W,-5.76),(-5.76,-2.75),(2.75,5.76),(5.76,W)]:
 make_stones(a,b,.21,4.96,-.040,14,1.02)
make_stones(-2.77,2.77,4.33,5.17,-.035,3,.72)
for sy in (-1,1):
 a,b=sorted([1.66*sy,2.77*sy]);make_stones(a,b,.36,4.37,-.056,12,.66)
# Continue exposed stone courses down to the active coarse grade rather than leaving a blank band.
for a,b in [(-W,-2.77),(2.77,W)]:
 for j in range(3):
  z1=.212-j*.49;z0=z1-.491
  x=a
  while x<b-.09:
   q=min(b,x+R.uniform(.63,1.08))
   if grade((x+q)*.5,0)<z1-.03:
    courses[R.randrange(len(stonem))].box(x+.014,q-.015,-.055,.025,max(z0+.006,grade((x+q)*.5,0)-.032),z1-.011)
   x=q
for q,B in enumerate(courses):B.mesh('SillaScience_WeatheredQuarriedFaceStones_'+str(q+1),stonem[q])
# Far outboard panel overlays and architectural pilasters identified on the photograph.
P=Batch();Pframe=Batch();pane=Batch()
for side in (-1,1):
 for xx in (2.62,5.69,9.77):
  x=xx*side;z=grade(x,0)-.16
  P.box(x-.165,x+.165,-.21,.08,z,5.18)
  P.box(x-.25,x+.25,-.27,.09,4.68,4.89)
  P.box(x-.26,x+.26,-.28,.11,z+.36,z+.56)
 for aa,bb in [(3.04,5.26),(6.11,9.29)]:
  x0,x1=sorted([aa*side,bb*side])
  pane.box(x0,x1,-.124,-.06,1.66,4.58)
  for x in (x0,x1):Pframe.box(x-.081,x+.081,-.171,-.079,1.60,4.67)
  for z in (1.68,2.04,2.40,2.76,3.13,3.49,3.85,4.21,4.58):
   Pframe.box(x0,x1,-.162,-.114,z-.013,z+.013)
P.mesh('SillaScience_PublicStonePilastersWithCaps',warm)
Pframe.mesh('SillaScience_SunkReliefPanelSeamsAndBorders',upper);pane.mesh('SillaScience_RecessedGrayPlaqueLikeFields',ash)
corn=Batch()
for lo,hi,z0,z1 in [(-.155,.04,4.87,4.97),(-.25,.05,5.08,5.19),(-.32,.09,5.22,5.37)]:
 corn.box(-W-.08,W+.08,lo,hi,z0,z1)
corn.mesh('SillaScience_SuccessiveExteriorCorniceLayers',upper)
# Meander in the low stone top rail, modeled with real apertures as seen in exterior photos.
par=Batch();pat=Batch()
for Z in (5.35,6.14):par.box(-W-.1,W+.1,-.263,.115,Z,Z+.099)
for i in range(13):
 x=-W+.12+i*(2*W-.24)/12;par.box(x-.068,x+.068,-.258,.084,5.39,6.29)
 if i>=12:continue
 p=x+.12;q=x+(2*W-.24)/12-.12;y=-.073
 for a,b in [((p,y,5.85),(q,y,5.85)),((p,y,5.55),(p+.55,y,5.55)),((p+.55,y,5.55),(p+.55,y,5.84)),((q-.54,y,5.86),(q-.54,y,6.09)),((q-.54,y,6.09),(q,y,6.09))]:
  pat.beam(a,b,.122,.14)
par.mesh('SillaScience_RoofRailUprightsAndBands',cap,front);pat.mesh('SillaScience_PhotoObservedHistoricMeanderVoids',cap,front)
# Raised central triangular silhouette, not an unverified roof or chamber.
z0,z1=6.20,7.19
poly=[(-2.34,z0),(2.34,z0),(2.34,6.63),(0,z1),(-2.34,6.64)]
V=[(x,y,z) for y in (.62,1.60) for x,z in poly]
mesh('SillaScience_VisibleCentralRaisedStoneCrown',V,[(0,1,2,3,4),(9,8,7,6,5)]+[(i,(i+1)%5,(i+1)%5+5,i+5) for i in range(5)],upper)
crown=Batch()
for sgn in (-1,1):
 crown.beam((0,.52,7.19),(sgn*2.35,.52,6.648),.123,.165)
crown.beam((0,.42,6.27),(0,.42,6.97),.15,.17)
crown.mesh('SillaScience_CrownVisibleCarvedLinearEdges',warm)
# Permanent public name only. Temporary banners and admission/operations are absent.
box('SillaScience_PublicNamePlate',wood,-1.17,1.17,-.203,-.121,4.43,4.91,front)
def glyph(n,letters,y,z,w,h):
 from mathutils import Matrix
 d=bpy.data.curves.new(n,'FONT');d.font=bpy.data.fonts.load(os.getenv('SILLA_FONT','/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc'),check_existing=True)
 d.body=letters;d.align_x='CENTER';d.align_y='CENTER';d.extrude=.006;d.resolution_u=5
 o=bpy.data.objects.new(n,d);front.objects.link(o);d.materials.append(letter);bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o;bpy.ops.object.convert(target='MESH')
 o=bpy.context.object;p=[v.co.x for v in o.data.vertices];q=[v.co.y for v in o.data.vertices]
 for v in o.data.vertices:v.co.x=(v.co.x-(min(p)+max(p))*.5)*w/(max(p)-min(p));v.co.y=(v.co.y-(min(q)+max(q))*.5)*h/(max(q)-min(q))
 o.location=(0,y,z);o.rotation_euler=(pi/2,0,0);return o
glyph('SillaScience_PublicName_HanjaSolidLetters','新羅歷史科學館',-.212,4.71,1.90,.239)
for f in list(bpy.data.fonts):
 if f.filepath.endswith(('.ttc','.ttf','.otf')):bpy.data.fonts.remove(f,do_unlink=True)
# Small 0.62m real geometric arch reveal and opaque door returns.
V=[];F=[]
for y in (.025,.62):
 for i in range(39):
  x=-R0+2*R0*i/38;z=SPR+sqrt(max(0,R0*R0-x*x));V.append((x,y,z))
for i in range(38):F.append((i,i+1,i+40,i+39))
F.extend([(0,39,len(V),len(V)+1),(38,77,len(V)+2,len(V)+3)])
V.extend([(-R0,.62,.72),(-R0,.025,.72),(R0,.62,.72),(R0,.025,.72)])
mesh('SillaScience_PerimeterShallowRecessOnly',V,F,ash,front)
B=Batch();D0=Batch()
B.box(-R0,R0,.61,.71,.67,SPR)
poly=[(-R0,SPR)]+[(R0*cos(i*pi/32),SPR+R0*sin(i*pi/32)) for i in range(32,-1,-1)]
# The actual clipped opaque backing is continuous; no internal plane is left open.
poly=[(R0*cos(pi-i*pi/32),SPR+R0*sin(pi-i*pi/32)) for i in range(33)]
V=[(x,y,z) for y in (.615,.727) for x,z in poly]
n=len(poly);F=[tuple(range(n-1,-1,-1)),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
B.add(V,F)
B.mesh('SillaScience_OpaqueArchedDoorBackNoInterior',black,front)
for aa,bb in [(-1.20,-.028),(.028,1.20)]:
 D0.box(aa,bb,.284,.345,.77,2.45);D0.box(aa+.04,bb-.04,.29,.34,2.48,2.63)
D0.mesh('SillaScience_OpaquePublicGlassDoorFaces',glass,front)
frame=Batch()
for x in (-1.235,-.013,1.235):frame.box(x-.023,x+.023,.258,.304,.72,2.81)
for z in (.754,2.43,2.645):frame.box(-1.25,1.25,.251,.305,z-.015,z+.015)
frame.mesh('SillaScience_VisibleDoorMullionsOnly',steel,front)
# Exterior thresholds and photos' shallow visible stair faces. No route/path extension.
step=Batch();stepOffsets=[];stEdge=Batch();sides=Batch()
for i in range(5):
 yy=-(i+1)*.365
 for k in range(6):
  x=-1.69+k*.565;z=.72-i*.157;lo=grade(x+.27,yy)-.17
  if z>lo:step.box(x+.010,x+.558,yy+.007,yy+.385,lo,z)
  stepOffsets.append((x+.27,yy,lo))
  if k==0:stEdge.box(-1.64,1.64,yy+.003,yy+.018,z-.075,z-.030)
  if k==0:
   for x1 in (-1.72,1.72):
    bl=grade(x1,yy)-.11
    sides.box(x1-.105,x1+.105,yy+.004,yy+.36,bl,z+.15)
step.mesh('SillaScience_PhotographedStoneStepTreads',warm,ground)
stEdge.mesh('SillaScience_VisibleStepRiserGrooves',upper,ground)
sides.mesh('SillaScience_PhotoVisibleLowStepStoneCheeks',warm,ground)
# Public small stone guardians on the photographed raised posts. Original sculpted simplification.
def cyl(B,x,y,z0,z1,r0,r1,n=13):
 v=[(x+r*cos(i*tau/n),y+r*sin(i*tau/n),z) for z,r in ((z0,r0),(z1,r1)) for i in range(n)]
 B.add(v,[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]+[tuple(reversed(range(n))),tuple(range(n,2*n))])
def ell(B,x,y,z,rx,ry,rz,N=14,M=8):
 v=[]
 for j in range(M+1):
  t=-pi/2+pi*j/M
  for i in range(N):
   a=i*tau/N;v.append((x+rx*cos(t)*cos(a),y+ry*cos(t)*sin(a),z+rz*sin(t)))
 B.add(v,[(j*N+i,j*N+(i+1)%N,(j+1)*N+(i+1)%N,(j+1)*N+i) for j in range(M) for i in range(N)])
post=Batch();animal=[Batch(),Batch()];lamp=Batch();tops=Batch();stoneset=[]
for i,x in enumerate((-3.43,3.43)):
 y=-1.73;z=grade(x,y);post.box(x-.37,x+.37,y-.34,y+.34,z-.16,z+.10);cyl(post,x,y,z+.08,z+1.91,.205,.18,13)
 post.box(x-.27,x+.27,y-.26,y+.23,z+1.89,z+2.10)
 B=animal[i]
 ell(B,x,y,z+2.25,.221,.224,.18);ell(B,x,y+.075,z+2.36,.219,.184,.221);ell(B,x,y-.109,z+2.62,.180,.158,.193)
 for side in (-1,1):
  ell(B,x+side*.134,y-.178,z+2.24,.079,.081,.137);ell(B,x+side*.112,y-.119,z+2.772,.061,.057,.070)
  ell(B,x+side*.145,y-.166,z+2.598,.037,.055,.051)
 ell(B,x,y-.237,z+2.582,.114,.067,.071)
 tail=[(x+.144,y+.092,z+2.16),(x+.239,y+.11,z+2.29),(x+.240,y+.071,z+2.44),(x+.163,y+.045,z+2.53)]
 for a,b in zip(tail,tail[1:]):B.beam(a,b,.075,.072)
 stoneset.append([x,y,z-.16])
for i,x in enumerate((-5.15,5.14)):
 y=-2.79;z=grade(x,y);lamp.box(x-.29,x+.29,y-.276,y+.276,z-.15,z+.08)
 cyl(lamp,x,y,z+.075,z+1.08,.103,.093,12)
 lamp.box(x-.205,x+.205,y-.19,y+.19,z+1.055,z+1.15)
 for x1 in (-.124,.124):
  for y1 in (-.124,.124):lamp.box(x+x1-.033,x+x1+.033,y+y1-.033,y+y1+.033,z+1.15,z+1.40)
 cyl(tops,x,y,z+1.390,z+1.47,.255,.178,8);cyl(tops,x,y,z+1.47,z+1.65,.180,.064,8)
 ell(tops,x,y,z+1.70,.067,.067,.070,10,6)
 stoneset.append([x,y,z-.15])
post.mesh('SillaScience_VisibleGuardianPillars',warm,front)
animal[0].mesh('SillaScience_PhotoGuardianLeftSculpt',upper,front);animal[1].mesh('SillaScience_PhotoGuardianRightSculpt',upper,front)
lamp.mesh('SillaScience_ExteriorTwoStoneLanternCages',warm,front);tops.mesh('SillaScience_StoneLanternPetalCaps',upper,front)
# Low arc of visible plaza cobble rows, anchored to the active region, not a new mapped route.
T=[Batch() for _ in paves];V=[];F=[];checks=[]
co=lambda r,t:(r*.94*cos(t),-11.3+r*1.05*sin(t))
N=62;L=16
for j in range(L+1):
 u=j/L;rad=.05+(8.68-.05)*u
 for i in range(N):
  t=i*tau/N;x,y=co(rad,t);z=grade(x,y);q=.043 if j<L else -.022
  V.append((x,y,z+q));checks.append([x,y,z,q])
for j in range(L):
 for i in range(N):
  n=j*N+i;k=j*N+(i+1)%N
  F.append((n,n+N,k+N,k))
mesh('SillaScience_ExistingGradeOvalPublicStoneForecourt',V,F,pave,ground,True)
for j in range(1,18):
 r0=.26+j*.47;r1=r0+.443;Q=max(8,int(tau*r0/.405))
 for k in range(Q):
  a=tau*(k+(.5 if j%2 else 0))/Q+.005;q=a+tau/Q-.009
  v=[co(r,t) for r,t in [(r0,a),(r1,a),(r1,q),(r0,q)]]
  pts=[(x,y,grade(x,y)+R.uniform(.049,.067)) for x,y in v]
  T[R.randrange(len(T))].add(pts,[(0,1,2,3)])
for i,B in enumerate(T):B.mesh('SillaScience_VisibleSmallCobbleCourses_'+str(i+1),paves[i],ground)
for s0 in D['stage']:
 m=grassy if s0['kind']=='ground' else ash
 mesh(s0['name'],s0['v'],s0['f'],m,ctx,True)
def camera(n,p,t,lens):
 d=bpy.data.cameras.new(n);o=bpy.data.objects.new(n,d);rig.objects.link(o);o.location=p;o.rotation_euler=(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler();d.lens=lens;d.clip_end=600
 return o
cols=[('facade',(0,-27,4.55),(0,0,3.43),36),('stone',(-8.1,-16.4,3.80),(.18,-.35,3.62),41)]
cams=[(n,camera(n,p,t,l)) for n,p,t,l in cols]
l=bpy.data.lights.new('Warm late afternoon','SUN');o=bpy.data.objects.new(l.name,l);rig.objects.link(o);l.energy=3.1;l.angle=.13;o.rotation_euler=(.46,-.62,-.28)
scene.world=bpy.data.worlds.new('Soft blue sky');scene.world.use_nodes=True;b=scene.world.node_tree.nodes['Background'];b.inputs[0].default_value=(.60,.74,.94,1);b.inputs[1].default_value=.74
scene.render.engine='CYCLES';scene.cycles.samples=32;scene.cycles.use_denoising=False
scene.render.resolution_x=1450;scene.render.resolution_y=960;scene.render.resolution_percentage=100;scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=94
scene.camera=cams[0][1]
bpy.ops.wm.save_as_mainfile(filepath=str((out/'silla-science-museum-exterior.blend').resolve()),compress=True)
for n,k in ([] if '--mesh-only' in args else cams):
 scene.camera=k;scene.render.filepath=str((out/f'silla-science-museum-{n}.jpg').resolve());bpy.ops.render.render(write_still=True)
for o in [*ctx.objects,*rig.objects]:bpy.data.objects.remove(o,do_unlink=True)
from mathutils import Matrix
P=Matrix.Translation(Vector((A[0]/1000,A[1]/1000,BASE_Z/1000))) @ Matrix.Rotation(YAW,4,'Z') @ Matrix.Scale(.001,4)
origin=bpy.data.objects.new('SillaScience_WorldOriginMetersToKilometers',None);unit.objects.link(origin)
origin.matrix_world=P
for ob in [*scene.objects]:
 if ob.type=='MESH':
  m=ob.matrix_basis.copy();ob.parent=origin;ob.matrix_parent_inverse=Matrix.Identity(4);ob.matrix_basis=m
bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=str((out/'silla-science-museum-exterior-city.blend').resolve()),compress=True)
bpy.ops.export_scene.gltf(filepath=str((out/'silla-science-museum-exterior-raw.glb').resolve()),export_format='GLB',export_cameras=False,export_lights=False)
def W0(x,y,z):return [(A[0]+C0*x-S0*y)/1000,(BASE_Z+z)/1000,-(A[1]+S0*x+C0*y)/1000]
json.dump(dict(name='신라역사과학관 · 사진 근거 공개 정면',osmMuseumTags=D['osmMuseumTags'],anchorWgs84=D['facadeAnchorWgs84'],anchorWorld=W0(0,0,0),anchorMeters=[*A,BASE_Z],yaw=YAW,shots=[dict(id=n,camera=W0(*p),target=W0(*t)) for n,p,t,l in cols],foundationSamples=foot+stoneset+stepOffsets,forecourtSamples=checks,otherHeritageOverlap=D['otherHits'],groundCuts=[],routeAdded=False,interiorAdded=False),open(out/'silla-science-museum-placement.json','w'),ensure_ascii=False,separators=(',',':'))
