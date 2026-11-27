from pathlib import Path
from mathutils import Vector
from math import *
from random import Random
import bpy,sys,json,os
args=sys.argv[sys.argv.index('--')+1:];src,out=map(Path,args[:2]);out.mkdir(parents=True,exist_ok=True)
D=json.loads(src.read_text());ANCHOR=D['anchor'];Z=D['Z'];YAW=D['yaw'];C0,S0=cos(YAW),sin(YAW);R=Random(8234)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
def coll(n):
 g=bpy.data.collections.new(n);scene.collection.children.link(g);return g
unit=coll('01 · 버드파크 공개 정면과 지붕');front=coll('02 · 정면 조형 깃펜과 표지');ground=coll('03 · 실제 지역 지형과 접지');ctx=coll('04 · 기존 경주 지면 · 렌더 대조만');rig=coll('05 · 실제 Cycles 사진 각도')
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
from mathutils import Matrix
matRail=mat('Pale anodized seam ribs',(.63,.69,.65),.25,.43)
matSoft=mat('Cool opaque panel curtains',(.113,.27,.24),.29,.32)
glassy=[mat('Opaque glass-like green teal shade '+str(i),rgb,.29,.27) for i,rgb in enumerate([(.027,.077,.082),(.116,.258,.229),(.143,.307,.243),(.131,.334,.315),(.094,.291,.272),(.24,.48,.408)])]
glassyDoor=[mat('Closed blue-black entrance glass facing',(.039,.091,.092),.25,.28),mat('Opaque slate door glass with blue tint',(.054,.124,.138),.32,.24)]
roofmat=[mat('Frosted pale opaque roof sheet '+str(i),rgb,.60,.12,(17,.14,.012)) for i,rgb in enumerate([(.44,.479,.409),(.50,.535,.47),(.545,.575,.493)])]
roofA=mat('Soft teal opaque shoulder belt',(.131,.39,.353),.29,.21)
roofB=mat('Soft teal blue opaque shoulder belt',(.207,.44,.396),.28,.20)
white=mat('Sculptural fine warm chalk enamel',(.88,.908,.85),.38,.17)
copper=mat('Vermilion lacquer visible entrance beam',(.67,.067,.024),.37,.27)
copper2=mat('Recessed seam on red enamel beam',(.56,.080,.034),.48,.23)
dark=mat('Deep grey doorway and underside',(.063,.077,.077),.90)
stone=mat('Pale grey rounded granite base',(.422,.423,.393),.83,0,(18,.22,.025))
trim=mat('Neutral silver pewter canopy',(.45,.486,.473),.59,.27)
label=mat('Pale blue exterior lettering',(.394,.539,.657),.46,.15)
letterBack=mat('Deep slate public lettering shadow',(.104,.168,.224),.49,.14)
labelWarm=mat('Warm silver door direction lettering',(.64,.623,.548),.55,.16)
mullionDark=mat('Dark charcoal closure seams',(.075,.090,.088),.64,.19)
terra=[mat('Photo red stone paver '+str(i),rgb,.94,0,(24,.29,.025)) for i,rgb in enumerate([(.305,.142,.111),(.359,.172,.13),(.42,.225,.165),(.257,.118,.086)])]
renderEarth=mat('Regional existing grass drawn only in render',(.169,.239,.128),.94,0,(1.4,.38,.16))
renderRoad=mat('Regional existing road drawn only in render',(.112,.115,.114),.87)
d0=next(x for x in D['stage'] if x['kind']=='ground');G=BVHTree.FromPolygons([Vector(v) for v in d0['v']],d0['f'],all_triangles=True)
def grade(x,y):
 v=G.ray_cast(Vector((x,y,200)),Vector((0,0,-1)))[0]
 if v is None:raise ValueError((x,y))
 return v.z
B={}
def batch(n,m,g=unit):
 if n not in B:B[n]=(Batch(),m,g)
 return B[n][0]
def tube(B,F,rad,ns=7):
 v=[]
 for i,P in enumerate(F):
  t=(Vector(F[min(len(F)-1,i+1)])-Vector(F[max(0,i-1)])).normalized()
  u=t.cross(Vector((0,1,0))).normalized()
  if u.length<.2:u=t.cross(Vector((1,0,0))).normalized()
  w=t.cross(u);r=rad(i/(len(F)-1)) if callable(rad) else rad
  v.extend(Vector(P)+r*cos(j*tau/ns)*u+r*sin(j*tau/ns)*w for j in range(ns))
 B.add(v,[(i*ns+j,i*ns+(j+1)%ns,(i+1)*ns+(j+1)%ns,(i+1)*ns+j) for j in range(ns) for i in range(len(F)-1)]+[tuple(reversed(range(ns))),tuple((len(F)-1)*ns+j for j in range(ns))])
P=[Vector(q) for q in D['outlineLocal'][:-1]]
def cat(i,t):
 a,b,c,d=(P[(i-1+j)%len(P)] for j in range(4));return .5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t*t*t)
def edgeCut(interval):
 return [cat(i,j/N) for i in interval for N in [ceil((P[i]-P[(i+1)%len(P)]).length/1.57)] for j in range(N)]
rim=edgeCut(range(len(P)))
farc=edgeCut(range(11,len(P)))+[P[0]]
def inset(p,f=1):
 c=Vector((2.55,46.8));return c+(p-c)*f
def base(p):
 # Visual foundation top near the publicly photographed threshold only.
 return grade(*p)+.65
photoFoot=[]
G0=batch('RoundedPublicOnlyGroundedPlinth',stone,ground)
for i,(a,c) in enumerate(zip(farc,farc[1:])):
 d,e=inset(a,.991),inset(c,.991);bottom=[(p.x,p.y,grade(*p)-.16) for p in (a,c,e,d)];photoFoot.extend(bottom)
 top=[(p.x,p.y,base(p)) for p in (a,c,e,d)]
 G0.add(bottom+top,[(7,6,5,4),(0,1,2,3),(1,0,4,5),(2,1,5,6),(3,2,6,7),(0,3,7,4)])
frontBase=grade(5.8,-4.5)+.13
zBands=[.0,2.08,4.03,5.94,7.80,9.64,11.64,13.09]
walltop=13.19
def wallPoint(p,row,shift=0):
 scale=.999-.034*(row/walltop)**4+shift
 q=inset(p,scale)
 return (q.x,q.y,base(p)+(walltop-base(p))*row/walltop)
# Curved pane bays stop at the physical entrance's shallow exterior hood. Backing is always opaque.
for i,(a,c) in enumerate(zip(farc,farc[1:])):
 m=(a.x+c.x)/2
 for j,(z,t) in enumerate(zip(zBands,zBands[1:])):
  if -2.25<m<14.3 and j<3:continue
  p=a.lerp(c,.030);q=a.lerp(c,.970)
  Q=[wallPoint(p,z+.034),wallPoint(q,z+.034),wallPoint(q,t-.035),wallPoint(p,t-.035)]
  # Use bands and daylight variation rather than unphysical checkerboard flicker.
  # Roof/sky colors do not disclose or imply modeled interior structure.
  k=0 if j==0 else 1 if j==1 else 2+(1 if 0.2<sin((i+2*j)*.39) else 0) if j<5 else 4+(1 if j==6 or sin(.36*i)>.5 else 0)
  batch('PublicOpaqueExteriorCurtainwall_'+str(k),glassy[k]).add(Q,[(3,2,1,0)])
 for j,z in enumerate(zBands):
  if -2.22<m<14.4 and j<3:continue
  p,q=wallPoint(a,z,.002),wallPoint(c,z,.002)
  if j in (0,6,7):r=.075
  else:r=.052
  batch('SilverCurvedHorizontalSpandrelRibs',matRail).beam(p,q,r,r)
 z=6.0 if -2.38<a.x<14.4 else 0
 tube(batch('FinePaleExteriorVerticalMullions',matRail),[wallPoint(a,z+(walltop-z)*j/8,.0022) for j in range(9)],.078,7)

# Complete the opaque shell along the mapped long flanks and rear cap, which
# previously had only the roof. The aerial teal belt supports a homogeneous
# exterior wrap; close the volume without inventing rear doors or windows.
nonPublicArc=edgeCut(range(0,11))+[P[11]]
secondary=[0,2.08,5.94,9.64,13.19]
backFoot=[]
for j,(p,q) in enumerate(zip(nonPublicArc,nonPublicArc[1:])):
 for z,k in zip(secondary,secondary[1:]):
  Q=[wallPoint(p,z),wallPoint(q,z),wallPoint(q,k),wallPoint(p,k)]
  m=glassy[0 if z==0 else (2 if z<5 else 4)]
  batch('OpaqueSecondaryExteriorClosure_'+str(z),m).add(Q,[(3,2,1,0)])
 for z in secondary[1:-1]:
  batch('SecondaryExteriorThinSeams',matRail).add([wallPoint(p,z-.032,.001),wallPoint(q,z-.032,.001),wallPoint(q,z+.032,.001),wallPoint(p,z+.032,.001)],[(3,2,1,0)])
 if j%2==0:
  for a,b in zip(secondary,secondary[1:]):
   axis=(q-p).normalized()*.041;
   batch('SecondaryExteriorSpacedPaleRibs',matRail).add([wallPoint(p-axis,a,.001),wallPoint(p+axis,a,.001),wallPoint(p+axis,b,.001),wallPoint(p-axis,b,.001)],[(3,2,1,0)])
 z0=grade(*p)-.144; z1=grade(*q)-.144
 batch('SecondaryExternalGroundFittedPlinth',stone,ground).add([(p.x,p.y,z0),(q.x,q.y,z1),(q.x,q.y,base(q)),(p.x,p.y,base(p))],[(3,2,1,0)])
 if j%4==0:backFoot.append((p.x,p.y,z0))
# Two publicly visible door banks. The photo labels describe the exterior sign
# itself; no opening, collision bypass, or interior navigation is added.
frontGlassY=-4.49
batch('RecessVisibleOpaqueEntryPanelling',trim,front).box(-2.48,14.51,-4.34,-2.73,frontBase+3.38,frontBase+4.93)
for xa,xb in [(-2.48,-.98),(5.26,6.28),(12.45,14.49)]:
 batch('ClosedEntrySidePewterPanel',trim,front).box(xa,xb,-4.48,-2.09,frontBase,frontBase+3.40)
 for v in (.35,1.24,2.18,3.10):
  batch('ClosedEntryShadowJoint',mullionDark,front).box(xa+.04,xb-.04,-4.487,-4.478,frontBase+v,frontBase+v+.012)
for zone,xa,xb,matWindow in [('Left',-.96,5.23,glassyDoor[0]),('Right',6.30,12.43,glassyDoor[1])]:
 batch('ClosedPublicEntryOpaqueGlass_'+zone,matWindow,front).box(xa,xb,frontGlassY,-4.36,frontBase+.115,frontBase+2.68)
 for j in range(5):
  pos=xa+(xb-xa)*j/4
  batch('PewterEntryExteriorMullions',matRail,front).box(pos-.048,pos+.048,frontGlassY-.069,-4.34,frontBase+.10,frontBase+2.73)
 for h in (.13,2.52,2.67):
  batch('PewterEntryExteriorMullions',matRail,front).box(xa-.04,xb+.04,frontGlassY-.075,-4.32,frontBase+h,frontBase+h+.072)
 for f in (.452,.548):
  x=xa+(xb-xa)*f
  batch('VisibleExteriorDoorHandles',matRail,front).box(x-.018,x+.018,frontGlassY-.098,frontGlassY-.060,frontBase+1.02,frontBase+1.43)
 # Flush exterior label fascia above the glass. No proprietary logo or posters.
 batch('PublicDirectionPanelPaleAluminium',trim,front).box(xa-.02,xb+.02,-4.55,-4.32,frontBase+2.71,frontBase+3.36)
batch('MainPhotographedGreyEntryCanopy',trim,front).box(-2.82,14.62,-5.01,-2.47,frontBase+4.15,frontBase+5.08)
# Join the exterior canopy to the next curtain band. The flat gray green strip
# seen through the unfinished opening in the old render is no longer exposed.
batch('OpaqueDarkClosedEntryUpperSpandrel',glassy[2],front).box(-2.75,14.62,-3.20,-2.6,frontBase+4.98,6.45)
for w0 in range(9):
 x=-2.58+w0*2.06
 batch('ClosedUpperSpandrelExtensionJoints',matRail,front).box(x-.025,x+.025,-3.224,-3.189,frontBase+5.03,6.43)
threshold=batch('EntryGroundClippedStoneThresholdClosure',stone,ground)
for j in range(38):
 x=-2.75+j*17.26/38; x1=x+17.26/38
 pts=[(x,-4.58),(x1,-4.58),(x1,-3.20),(x,-3.20)]
 low=[(x,y,grade(x,y)-.15) for x,y in pts]
 up=[(x,y,max(grade(x,y)+.025,frontBase+.118)) for x,y in pts]
 threshold.add(low+up,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
batch('CanopyFoldedSilverDripEdge',matRail,front).box(-2.84,14.635,-5.036,-4.968,frontBase+4.18,frontBase+4.252)
for x in [-1.1,1.21,3.49,5.74,8.04,10.31,12.63]:
 batch('CanopyRecessedExteriorSoffitLights',labelWarm,front).box(x-.105,x+.105,-4.67,-4.48,frontBase+4.13,frontBase+4.158)
batch('OpaqueEntranceBackingNoInterior',dark,front).box(-2.40,14.51,-4.09,-3.15,frontBase+.025,frontBase+4.17)
for x in (-2.72,14.4):
 batch('VisibleEntranceGroundedGreyPiers',trim,front).box(x-.28,x+.29,-4.8,-3.18,grade(x,-4.4)-.16,frontBase+4.24)
 photoFoot.append((x,-4.4,grade(x,-4.4)-.16))
# Rounded full exterior roof envelope. No model beneath the roof outside the public facade arc.
def rv(p,f,z):
 q=inset(p,f);return (q.x,q.y,z)
N=len(rim)
for j,(f,g,z,t) in enumerate([(1,.969,walltop-.17,walltop+.08),(.969,.924,walltop+.08,14.0),(.924,.862,14.0,14.52),(.862,.786,14.52,14.76)]):
 for i,(p,q) in enumerate(zip(rim,rim[1:]+rim[:1])):
  bb=batch('OpaqueCurvedRoofShoulder_'+str((i+j)%2),roofA if (i+j)%2 else roofB)
  bb.add([rv(p,f,z),rv(q,f,z),rv(q,g,t),rv(p,g,t)],[(3,2,1,0)])
  if i%2==0:
   a,c=rv(p,f,z+.025),rv(p,g,t+.025);batch('RaisedMetalRoofRingSeams',matRail).beam(a,c,.044,.048)
  if j in (1,3):
   batch('RaisedMetalRoofRingSeams',matRail).beam(rv(p,g,t+.023),rv(q,g,t+.023),.055,.053)
from mathutils.geometry import tessellate_polygon
Q=[Vector(rv(p,.786,14.76)) for p in rim]
for tri in tessellate_polygon([Q]):
 pts=[Q[i] if isinstance(i,int) else i for i in tri]
 if ((pts[1]-pts[0]).cross(pts[2]-pts[0])).z<0:pts=pts[::-1]
 batch('ClosedSurfacePaleRoofCore',roofmat[1]).add(pts,[(0,1,2)])
# Subtle aerial panel rows on the flat cap, clipped analytically to the visible roof silhouette.
def x_range(y,scale):
 ls=[];qq=[inset(p,scale) for p in rim]
 for p,q in zip(qq,qq[1:]+qq[:1]):
  if (p.y>y)!=(q.y>y):
   ls.append(p.x+(q.x-p.x)*(y-p.y)/(q.y-p.y))
 return [min(ls),max(ls)] if ls else None
for j in range(36):
 y=9.0+2.12*j
 l=x_range(y,.781);r=x_range(y+1.99,.781)
 if not l or not r: continue
 for k in range(9):
  A=l[0]+(l[1]-l[0])*(k/9);B0=l[0]+(l[1]-l[0])*((k+1)/9)
  C=r[0]+(r[1]-r[0])*(k/9);D0=r[0]+(r[1]-r[0])*((k+1)/9)
  n=(k+j*2)%3
  batch('PublicRoofPaleGlazedPanel_'+str(n),roofmat[n]).add([(A+.053,y,14.784),(B0-.053,y,14.784),(D0-.053,y+1.99,14.784),(C+.053,y+1.99,14.784)],[(0,1,2,3)])
 if l:
  batch('FinePublicRoofPanelRidges',matRail).beam((l[0],y,14.785),(l[1],y,14.785),.041,.055)
# Tall publicly photographed white quill sculpture and vermilion exterior diagonal.
B0=batch('VermilionExternalSculptureSupport',copper,front)
P0=Vector((15.3,-6.12,grade(15.3,-6.12)-.134));P1=Vector((3.75,-6.08,15.94))
B0.beam(P0,P1,1.46,1.28)
photoFoot.append(tuple(P0))
for j in range(1,14):
 t=j/15;v=P0.lerp(P1,t)
 q=(P1-P0).normalized();batch('VisibleVermilionBeamPanelJoins',copper2,front).beam(v-.022*q-Vector((0,.018,0)),v+.023*q-Vector((0,.018,0)),1.465,1.286)
B0.box(-2.74,-1.72,-6.29,-5.24,grade(-2.2,-5.8)-.14,frontBase+5.79)
photoFoot.append([-2.2,-5.8,grade(-2.2,-5.8)-.14])
PO=[Vector((-13.75,-8.05,grade(-13.75,-8.05)-.125)),Vector((-1.6,-7.63,2.88)),Vector((3.8,-6.64,22.32)),Vector((21.55,-5.66,23.60))]
photoFoot.append(tuple(PO[0]))
def cubic(t):return (1-t)**3*PO[0]+3*t*(1-t)**2*PO[1]+3*t*t*(1-t)*PO[2]+t**3*PO[3]
tube(batch('WhiteSculptureTaperedFeatherCentralShaft',white,front),[cubic(i/80) for i in range(81)],lambda t:.085+.141*(1-t)**.8,10)
for side in (-1,1):
 for i in range(151):
  t=.272+.708*(i/151);u=(t-.270)/.714;E=cubic(t);tangent=(cubic(t+.003)-cubic(t-.003)).normalized();ortho=Vector((tangent.z,0,-tangent.x))*side
  # This is the exterior decorative perforated artwork; no interior systems or animals are modeled.
  spread=(sin(pi*u)**.78)*(4.42 if side==1 else 3.86)*(1-.32*u)
  length=spread*(.936+.039*cos(i*.26))
  T=cubic(min(.998,t+.081*(sin(pi*u)**.6)))+ortho*length
  M=(E+T)*.5+Vector((0,-.13*cos(t*2.6),.14))
  F=[E.lerp(M,j/3).lerp(M.lerp(T,j/3),j/3) for j in range(4)]
  tube(batch('WhiteFeatherExteriorCurvedVanes_'+str(side),white,front),F,lambda u:.050*(1-u)+.021,4)
# Only the official public name as neutral raised text; no logo, animal sculptures or interior signage.
def glyph(n,letters,x,y,z,w,h,font,material=label):
 d=bpy.data.curves.new(n,'FONT');d.font=bpy.data.fonts.load(font,check_existing=True)
 d.body=letters;d.align_x='CENTER';d.align_y='CENTER';d.size=1;d.extrude=.021;d.resolution_u=5
 o=bpy.data.objects.new(n,d);front.objects.link(o);o.data.materials.append(material);bpy.context.view_layer.objects.active=o;o.select_set(True);bpy.ops.object.convert(target='MESH');o.select_set(False)
 mx,my,_=o.dimensions
 for v in o.data.vertices:
  U,V,dz=v.co;v.co=(x+U*w/mx,y-dz,z+V*h/my)
ko=os.getenv('BIRD_KO_FONT','/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc')
en=os.getenv('BIRD_EN_FONT','/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf')
glyph('BirdPark_PublicKoreanNameShadow','경주 버드파크',5.31,-5.022,frontBase+5.68,9.58,.867,ko,letterBack)
glyph('BirdPark_PublicKoreanName','경주 버드파크',5.31,-5.081,frontBase+5.69,9.50,.82,ko)
glyph('BirdPark_PublicEnglishName','Gyeongju Bird Park',7.36,-5.057,frontBase+4.62,5.84,.39,en,letterBack)
glyph('BirdPark_PublicLeftExit','출 구',1.91,-4.583,frontBase+3.1,1.01,.28,ko,letterBack)
glyph('BirdPark_PublicRightEntry','입 구',9.3,-4.583,frontBase+3.1,1.01,.28,ko,letterBack)
glyph('BirdPark_PublicLeftExitEnglish','WAY OUT',3.19,-4.580,frontBase+3.089,1.13,.142,en,letterBack)
glyph('BirdPark_PublicRightEntryEnglish','ENTRY',10.45,-4.580,frontBase+3.089,1.06,.142,en,letterBack)
for f in list(bpy.data.fonts):
 if f.filepath.endswith(('.ttc','.ttf','.otf')):bpy.data.fonts.remove(f,do_unlink=True)
# Compact brick veneer immediately outside the photographed facade; no access paths or other gardens.
PVR=[];PFR=[];pave=[]
for j in range(19):
 y=-13.2+12.7*j/18
 for i in range(48):
  x=-15.2+34.1*i/47;z=grade(x,y);delta=(.040 if j==0 else .045) if 0<i<47 and j<18 else -.022
  PVR.append((x,y,z+delta));pave.append([x,y,z,delta])
for j in range(18):
 for i in range(47):
  a=j*48+i;PFR.append((a,a+1,a+49,a+48))
mesh('BirdPark_RealTerrainLocalBrickApron',PVR,PFR,terra[1],ground)
for j in range(33):
 y=-12.67+.342*j
 for i in range(63):
  x=-14.91+.532*i+.265*(j%2)
  if x>18.4:continue
  k=R.choices([0,1,2,3],[20,49,19,12])[0];q=[(x,y),(x+.516,y),(x+.516,y+.325),(x,y+.325)]
  batch('PhotographedRedBrickSurfaceVariation_'+str(k),terra[k],ground).add([(x,y,grade(x,y)+.05+R.uniform(.001,.003)) for x,y in q],[(0,1,2,3)])
# Keep the forecourt on the east/entrance side of the existing public path.
# The live NE road tile uses Surface_Public_Pavers for this frontage.
# OSM 1009209898 and the released mesh agree on a separate west-side path.
# Actual offending NE triangles 1746 and 1747 reach at most x=7.699m.
# This mesh stays outside its corridor and does not replace road geometry.
ribbon_sections=[(-28.0,8.40,19.1),(-24.0,8.40,19.7),(-19.0,8.40,20.05),(-15.1,8.40,19.1),(-13.2,8.40,18.9)]
def span_at(y, sections=ribbon_sections):
 for (a,lo,hi),(b,lo2,hi2) in zip(sections,sections[1:]):
  if a<=y<=b:
   t=(y-a)/(b-a);return lo+(lo2-lo)*t,hi+(hi2-hi)*t
 return None
annex=Batch();approach_samples=[]
rows,columns=40,20
xys=[]
begin,end=ribbon_sections[0][0],ribbon_sections[-1][0]
for j in range(rows+1):
 y=begin+(end-begin)*j/rows
 lo,hi=span_at(y)
 for i in range(columns+1):
  x=lo+(hi-lo)*i/columns; z=grade(x,y)
  h=.040 if 0<i<columns and 0<j else (-.022 if j==rows else -.024)
  xys.append((x,y,z+h))
  if i%3==0 and j%3==0:approach_samples.append([x,y,z,h])
faces=[]
for j in range(rows):
 for i in range(columns):
  o=j*(columns+1)+i;faces.append((o,o+1,o+columns+2,o+columns+1))
annex.add(xys,faces)
annex.mesh('BirdPark_OfficialPhotoPublicApproachGroundFitted',terra[1],ground)
# Use the original patterns and RNG sequence, but emit only the bricks wholly
# inside the shortened surface. Planters, façade and feathers retain their seed.
original_sections=[(-28.0,3.40,19.1),(-24.0,1.10,19.7),(-19.0,-2.6,20.05),(-15.1,-10.8,19.1),(-13.2,-15.2,18.9)]
for j in range(44):
 y=-27.84+j*.329
 lo,hi=span_at(y,original_sections);lo2,hi2=span_at(y+.315,original_sections);mn=max(lo,lo2)+.08;mx=min(hi,hi2)-.075
 trimmed,trimmed2=span_at(y),span_at(y+.315)
 for i in range(70):
  x=-14.91+.532*i+.265*(j%2)
  if not(mn<x and x+.516<mx):continue
  k=R.choices([0,1,2,3],[20,49,19,12])[0];q=[(x,y),(x+.516,y),(x+.516,y+.315),(x,y+.315)]
  wobble=[R.uniform(.001,.003) for _ in q]
  if not(trimmed and trimmed2 and max(trimmed[0],trimmed2[0])+.08<x and x+.516<min(trimmed[1],trimmed2[1])-.075):continue
  batch('PublicApproachRedPaverTop_'+str(k),terra[k],ground).add([(x,y,grade(x,y)+.044+dz) for (x,y),dz in zip(q,wobble)],[(0,1,2,3)])
# Public KTO image shows a curved black-edged floral island to the left of
# the pedestrian line and smaller containers next to the door. Colors are
# seasonal illustrative approximations; always keep the direct aisle clear.
soil=mat('Exterior bed mulch',(.076,.049,.027),.96)
edge=mat('Dark scalloped outdoor planter edge',(.085,.084,.072),.83)
wood=mat('Warm exterior photo container',(.385,.216,.079),.86)
fol=[mat('Exterior sculpted foliage '+str(k),q,.91) for k,q in enumerate([(.065,.171,.039),(.112,.25,.072),(.179,.324,.085)])]
flowers=[mat('Seasonal flower petals '+str(i),q,.79) for i,q in enumerate([(.85,.82,.68),(.81,.364,.068),(.67,.098,.255),(.89,.514,.115)])]
def flowerball(B,P,w,s):
 x,y,z=P;N=8
 pts=[(x,y,z+w*.39)]
 for f in range(N):
  a=f*tau/N;w2=w*(.91+s*.095*cos(a*3))
  pts.append((x+w2*cos(a),y+w2*sin(a),z-.20*w+.08*w*cos(a*2)))
 pts.append((x,y,z-w*.46))
 B.add(pts,[(0,1+f,1+(f+1)%N) for f in range(N)]+[(N+1,1+(f+1)%N,1+f) for f in range(N)])
plant_points=[]
def planter(x,y,ax,ay,h,family,n,raised=False):
 # Ground fitted curb sections: no single tilted flat base.
 C=28 if ax>1.1 else 12
 RING=[]
 for j in range(C):
  t=j*tau/C;a=x+ax*cos(t);b=y+ay*sin(t);zg=grade(a,b)
  RING.append((a,b,zg))
    # Audit each bottom against the host DSM, not against a custom terrace.
  plant_points.append([a,b,zg-.044])
 boundary=batch('PublicDoorSidePlanterWood' if raised else 'PublicExteriorDarkPlanterEdging',wood if raised else edge,ground)
 fill=batch('PublicPhotoPlanterSoilOnly',soil,ground)
 c0=(x,y,grade(x,y)+h-.018)
 for j,(a,b,g) in enumerate(RING):
  u,v,G0=RING[(j+1)%C]
  boundary.beam((a,b,g+h*.45),(u,v,G0+h*.45),.090,h+.10)
  fill.add([c0,(a,b,g+h-.018),(u,v,G0+h-.018)],[(0,1,2)])
 for j in range(n):
  t=R.random()*tau;f=sqrt(R.uniform(.09,.89));u=x+ax*.93*f*cos(t);v=y+ay*.89*f*sin(t);z=grade(u,v)+h
  # Grouped low-poly mesh leaves and thick little petal silhouettes preserve
  # depth at a street camera, without billboard stacks or copied photos.
  w=R.uniform(.12,.20) if not raised else R.uniform(.13,.19)
  lf=batch('PublicPhotoLeafMass_'+str(j%3),fol[j%3],ground)
  for k in range(2):
   psi=t+k*2.21
   q=Vector((cos(psi),sin(psi),0));nrm=Vector((-q.y,q.x,0));b=Vector((u,v,z))
   lf.add([b,b+.15*q+.14*nrm+Vector((0,0,.08)),b+.30*q+Vector((0,0,.19+.035*k)),b+.15*q-.10*nrm+Vector((0,0,.09))],[(0,1,2,3)])
  hue=family[(j+int(5*f))%len(family)]
  flowerball(batch('PublicSeasonalFlowerPetalMass_'+str(hue),flowers[hue],ground),(u+.075*cos(t),v+.075*sin(t),z+R.uniform(.19,.33)),w,.83)
# Narrow off-axis photo island. It stops far short of the road and leaves the
# split entrance/exit front center free. Orchard, cages and annex not modeled.
planters=[(-.45,-13.85,1.76,.94,.13,[0,0,0,1,2],54,False),(.30,-15.55,1.67,.77,.13,[0,0,1,2],40,False),(1.64,-17.16,1.41,.72,.13,[0,1,2,3],33,False)]
for P in planters:planter(*P)
for x,y,k in [(-3.65,-6.6,0),(-2.98,-6.41,3),(13.14,-6.22,2),(14.07,-6.22,1),(15.28,-6.64,0)]:
 planter(x,y,.40,.33,.43,[k,k,0],12,True)
for n,(BA,m,g) in B.items():BA.mesh('BirdPark_'+n,m,g)
for s in D['stage']:
 mesh('ExistingContext_'+s['name'],s['v'],s['f'],renderEarth if s['kind']=='ground' else renderRoad,ctx,True)
def camera(n,p,t,lens):
 d=bpy.data.cameras.new(n);o=bpy.data.objects.new(n,d);rig.objects.link(o);o.location=p;o.rotation_euler=(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler();d.lens=lens;d.clip_end=1200
 return o
shots=[('facade',(4.5,-49.5,6.5),(5.3,4.1,10.8),33),('quill',(-13,-29,7.9),(5.2,-2.5,12.5),34)]
cams=[(n,camera(n,p,t,l)) for n,p,t,l in shots]
Sun=bpy.data.lights.new('Clear western sun','SUN');o=bpy.data.objects.new(Sun.name,Sun);rig.objects.link(o);Sun.energy=3.1;Sun.angle=.10;o.rotation_euler=(.42,-.56,-.39)
scene.world=bpy.data.worlds.new('Calm blue sky');scene.world.use_nodes=True;bg=scene.world.node_tree.nodes['Background'];bg.inputs[0].default_value=(.71,.817,.99,1);bg.inputs[1].default_value=.83
scene.render.engine='CYCLES';scene.cycles.samples=32;scene.cycles.use_denoising=False
scene.render.resolution_x=1450;scene.render.resolution_y=960;scene.render.resolution_percentage=100;scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=94
scene.camera=cams[0][1]
bpy.ops.wm.save_as_mainfile(filepath=str((out/'gyeongju-birdpark-exterior.blend').resolve()),compress=True)
for n,k in ([] if '--mesh-only' in args else cams):
 scene.camera=k;scene.render.filepath=str((out/f'gyeongju-birdpark-{n}.jpg').resolve());bpy.ops.render.render(write_still=True)
for o in [*ctx.objects,*rig.objects]:bpy.data.objects.remove(o,do_unlink=True)
origin=bpy.data.objects.new('BirdPark_WorldOriginMetersToKilometers',None);unit.objects.link(origin)
origin.matrix_world=Matrix.Translation(Vector((ANCHOR[0]/1000,ANCHOR[1]/1000,Z/1000))) @ Matrix.Rotation(YAW,4,'Z') @ Matrix.Scale(.001,4)
for ob in [*scene.objects]:
 if ob.type=='MESH':
  m=ob.matrix_basis.copy();ob.parent=origin;ob.matrix_parent_inverse=Matrix.Identity(4);ob.matrix_basis=m
bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=str((out/'gyeongju-birdpark-exterior-city.blend').resolve()),compress=True)
bpy.ops.export_scene.gltf(filepath=str((out/'gyeongju-birdpark-exterior-raw.glb').resolve()),export_format='GLB',export_cameras=False,export_lights=False)
def W(x,y,z):return [(ANCHOR[0]+C0*x-S0*y)/1000,(Z+z)/1000,-(ANCHOR[1]+S0*x+C0*y)/1000]
json.dump(dict(name='경주 버드파크 · 공개 정면 및 지붕',osmWay=D['targetOsm'],differentConservatoryOsm=D['existingPlantOsm'],anchorWgs84=D['facadeAnchorWgs84'],anchorWorld=W(0,0,0),anchorMeters=[*ANCHOR,Z],yaw=YAW,shots=[dict(id=n,camera=W(*p),target=W(*q)) for n,p,q,l in shots],foundationSamples=photoFoot,forecourtSamples=pave,secondaryPlinthSamples=backFoot,publicApproachSamples=approach_samples,planterRootSamples=plant_points,publicApproachSections=ribbon_sections,existingHits=D['otherHits'],frontBase=frontBase,roofLocalRim=[tuple(v) for v in rim],groundCuts=[],routeAdded=False,animalModeled=False,interiorAdded=False),open(out/'gyeongju-birdpark-placement.json','w'),ensure_ascii=False,separators=(',',':'))
