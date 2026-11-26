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
unit=coll('01 · 경주국민체육센터 공개 입면');front=coll('02 · 금속 루버와 유리 프레임');ground=coll('03 · 지역 DSM에 접지된 외부 기단');ctx=coll('04 · 기존 경주 지면 · 렌더 대조만');rig=coll('05 · 실제 Cycles 사진 각도')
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
reg=next(q for q in D['stage'] if q['kind']=='ground')
G=BVHTree.FromPolygons([Vector(v) for v in reg['v']],reg['f'],all_triangles=True)
def grade(x,y):
 v,_,_,_=G.ray_cast(Vector((x,y,200)),Vector((0,0,-1)))
 if v is None:raise ValueError((x,y))
 return v.z
matF=mat('Linen grey horizontal profiled aluminium',(.421,.424,.393),.70,.21,(43,.14,.011))
matRid=mat('Silver taupe corrugated edging',(.52,.516,.471),.52,.25)
matShadow=mat('Lower folds of horizontal steel cladding',(.283,.294,.275),.70,.22)
chalk=mat('Porcelain white rainscreen',(.626,.621,.574),.72,.08,(19,.16,.012))
ivory=mat('Stone beige entrance panels and columns',(.53,.49,.407),.83,.04,(15,.24,.024))
stone=mat('Grey granite contact stairs',(.407,.403,.368),.94,.03,(18,.19,.019))
s0=mat('Granite natural pale nosings',(.493,.476,.425),.90,.08,(24,.15,.013))
blue=[mat('Blue optical exterior facade pane '+str(i),c,.25,.27) for i,c in enumerate([(.036,.118,.179),(.045,.172,.207),(.068,.224,.296),(.038,.124,.174),(.086,.245,.282)])]
shade=mat('Tinted opaque recessed exterior door',(.027,.069,.067),.34,.21)
dark=mat('Dark anodized frame',(.086,.105,.112),.62,.22)
al=mat('Milled silver powdercoated trim',(.302,.324,.316),.63,.25)
amber=mat('Mustard yellow photographed exterior beam',(.549,.289,.035),.66,.18)
roof=mat('Muted cool blue photo-visible hall roof',(.099,.205,.278),.67,.24,(32,.13,.015))
roofR=mat('Pale lines on sloped roof exterior',(.195,.278,.329),.61,.22)
roofT=mat('Green tinted flat exterior roof surface',(.116,.225,.166),.83,.13)
blueName=mat('Blue neutral lettering for documented public name',(.049,.151,.223),.45,.24)
brick=[mat('Foreground warm brick '+str(i),c,.94,0,(22,.17,.021)) for i,c in enumerate([(.263,.135,.092),(.290,.156,.104),(.336,.181,.126)])]
contextGround=mat('Existing region color shaded for illustration',(.186,.242,.152),.95,0,(2,.23,.12))
contextRoad=mat('Original regional road display',(.101,.101,.097),.86)
B={}
def add(n,m,g=unit):
 if n not in B:B[n]=(Batch(),m,g)
 return B[n][0]
foot=[]
def core(n,x0,x1,y0,y1,ceiling,stoneTop):
 p=[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
 R=[]
 for i in range(4):
  a,c=p[i],p[(i+1)%4];K=ceil(dist(a,c)/.51)
  R.extend((a[0]+(c[0]-a[0])*j/K,a[1]+(c[1]-a[1])*j/K) for j in range(K))
 K=len(R);f=[(i,(i+1)%K,(i+1)%K+K,i+K) for i in range(K)]+[tuple(range(K,2*K))]
 V=[(x,y,grade(x,y)-.156) for x,y in R];foot.extend(V)
 add(n+'GroundedStoneFoundation',stone,ground).add(V+[(x,y,stoneTop) for x,y in R],f)
 # Microscopic recess prevents coincident wall surfaces at the stone seam.
 add(n+'OpaqueCoreNoInterior',chalk).box(x0+.027,x1-.027,y0+.026,y1-.026,stoneTop-.02,ceiling)
F0=grade(7.1,-3.4);FB=max(grade(x,y) for x in (-34,-1,1,15,22) for y in (0,8,25))
# Place floor relative to the most visible grade; a shallow matched footing follows existing DSM.
ZP=max(F0+.86,FB-.44)
core('LowBlueGlazedHall',-34.71,-.44,7.67,30.36,ZP+8.22,ZP+.31)
core('RibbedMainGateway',.03,15.34,.21,13.05,ZP+11.32,ZP+.31)
core('WhiteExteriorRightReturn',15.31,21.85,2.59,14.9,ZP+8.54,ZP+.34)
# Box-shaped corner: only photographed side window group, roof face, and slotted cladding.
add('WarmLowerPorchWallPanels',ivory).box(.12,15.29,.04,.20,ZP+.31,ZP+3.55)
add('MainUpperHorizontalCladdingBase',matF).box(-.071,15.45,-.144,.253,ZP+3.59,ZP+11.56)
add('MainUpperSideCladdingBase',matF).box(15.36,15.65,.244,13.10,ZP+3.59,ZP+11.56)
# Precisely machined continuous ribbed facade. Tiny in-plane seams reproduce the visible metal shading.
for j in range(82):
 z=ZP+3.66+j*.095
 rows=[(-.061,15.444)] if not ZP+4.75<z<ZP+7.08 else [(-.061,7.68),(12.70,15.444)]
 for a,c in rows:
  add('StreetHorizontalRibSilver',matRid,front).box(a,c,-.186,-.143,z-.019,z+.014)
  add('StreetHorizontalRibMidtone',matShadow,front).box(a,c,-.154,-.137,z-.033,z-.019)
 side=[(.204,13.0)] if not(ZP+4.79<z<ZP+7.19 or ZP+8.37<z<ZP+8.88) else ([(.209,4.53),(8.8,13)] if z<ZP+8 else [(.209,2.35),(8.61,13)])
 for a,c in side:add('VisibleCornerReturnHorizontalRibs',matRid,front).box(15.62,15.665,a,c,z-.016,z+.013)
# Closed windows over the front and corner return with pressure bars.
def pane(n,x0,x1,y,z0,z1):
 for i in range(3):
  a=x0+(x1-x0)*i/3;c=x0+(x1-x0)*(i+1)/3
  for j in range(2):
   b0=z0+(z1-z0)*j/2;b1=z0+(z1-z0)*(j+1)/2
   add(n+'OpaqueGlass'+str((i+2*j)%5),blue[(i+2*j)%5],front).box(a+.025,c-.024,y-.061,y+.018,b0+.034,b1-.031)
  add('ExteriorFineWindowMullions',al,front).box(a-.031,a+.042,y-.080,y-.018,z0,z1)
 for z in (z0,z0+(z1-z0)*.71,z1):
  add('ExteriorFineWindowMullions',al,front).box(x0-.01,x1+.01,y-.086,y-.020,z-.043,z+.042)
 add('ExteriorFineWindowMullions',al,front).box(x1-.042,x1+.030,y-.081,y-.018,z0,z1)
add('FrontWindowDarkPeripheralReveal',dark,front).box(7.51,12.85,-.214,-.152,ZP+4.74,ZP+7.16)
pane('UpperFrontWide',7.65,12.73,-.225,ZP+4.85,ZP+7.02)
for k,(lo,hi,z0,z1) in enumerate([(4.45,8.8,ZP+4.86,ZP+7.14),(2.2,4.1,ZP+8.33,ZP+8.91),(4.36,6.31,ZP+8.33,ZP+8.91),(6.56,8.61,ZP+8.33,ZP+8.91)]):
 A=add('VisibleReturnOpaqueInsetWindows',blue[(k+1)%5],front);A.box(15.657,15.693,lo,hi,z0,z1)
 for q in (lo,(lo+hi)/2,hi):add('ReturnWindowEdgeMetalSlats',al,front).box(15.657,15.735,q-.034,q+.034,z0,z1)
 for z in (z0,z1):add('ReturnWindowEdgeMetalSlats',al,front).box(15.658,15.736,lo,hi,z-.041,z+.036)
# Left wing: shallow photo-visible white pane surround and individual tall blue bays, topped by a mustard fascia.
y0=7.54
for j in range(12):
 ax=-34.72+j*2.86;cx=min(-.44,ax+2.82)
 if cx<=ax:continue
 add('PaleExteriorTopRainscreenPlates',chalk,front).box(ax,cx,y0-.118,y0+.10,ZP+7.01,ZP+8.29)
for x in [-34.68,-2.16]:
 for j in range(13):
  a=ZP+.36+j*.52
  add('PaleExteriorCornerRainscreenPlates',chalk,front).box(x+.004,x+1.655,y0-.117,y0+.13,a+.012,a+.497)
for i in range(7):
 a=-32.18+i*4.27;c=a+3.73
 pane('LowWingTallSegment',a,c,y0-.131,ZP+.84,ZP+6.66)
 add('PaleVerticalHallConcreteButtresses',ivory,front).beam((a-.18,y0-.33,ZP+.40),(a-.11,y0-.14,ZP+6.96),.285,.348)
add('OchreExteriorHorizontalHallBand',amber,front).box(-34.46,-.71,y0-.36,y0-.05,ZP+6.69,ZP+7.23)
add('OchreLeftEdgeVisibleReturn',amber,front).beam((-35.11,y0-.105,ZP+.47),(-34.51,y0-.115,ZP+7.22),.40,.32)
# Surface-only wing roof follows aerial outline; there are no interiors or service equipment.
for i in range(44):
 a=-35.04+i*.801;c=a+.802
 for j in (0,1):
  yA,yB=[(7.30,19.23),(19.23,30.82)][j];hA,hB=[(ZP+8.32,ZP+9.23),(ZP+9.23,ZP+8.32)][j]
  add('PhotographicVisibleBlueExteriorRoofSkin',roof).add([(a,yA,hA),(c,yA,hA),(c,yB,hB),(a,yB,hB)],[(0,1,2,3)])
  add('SeamedHallRoofPaintedFold',roofR).beam((a,yA,hA+.021),(a,yB,hB+.021),.029,.035)
add('RibbedGatewaySolidFlatRoof',roofT).box(-.16,15.65,-.316,13.19,ZP+11.34,ZP+11.58)
add('RightWingPaleOpaqueSolidRoof',chalk).box(15.38,22.02,2.43,15.06,ZP+8.52,ZP+8.71)
for i in range(4):
 x=15.38+i*1.57
 for j in range(12):
  z=ZP+.35+j*.68
  add('WhiteModularExteriorSideRainscreen',chalk,front).box(x+.012,x+1.542,2.51,2.58,z,z+.642)
# External porch opening is represented as closed glass and wall, not a passage.
for i in range(4):
 x=3.08+i*2.5
 add('OpaqueStreetDoorAndSidelight',shade,front).box(x,x+2.40,-.067,.043,ZP+.56,ZP+3.21)
 for v in (x,x+1.2,x+2.4): add('ClosedEntryAluminiumSills',al,front).box(v-.044,v+.044,-.119,-.018,ZP+.52,ZP+3.25)
 for z in (ZP+.54,ZP+1.72,ZP+3.23):add('ClosedEntryAluminiumSills',al,front).box(x,x+2.40,-.127,-.028,z-.043,z+.041)
def cyl(B,x,y,z0,z1,r0,r1,n=22):
 v=[(x+r*cos(t*tau/n),y+r*sin(t*tau/n),z) for z,r in ((z0,r0),(z1,r1)) for t in range(n)]
 B.add(v,[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]+[tuple(reversed(range(n))),tuple(range(n,2*n))])
for x in (1.32,13.87):
 y=-1.14;z=grade(x,y)-.151;foot.append([x,y,z])
 A=add('StoneCylinderEntrancePosts',ivory,front);cyl(A,x,y,z,ZP+3.58,.336,.327)
 for j in range(1,6):
  q=ZP+.48+.52*j
  cyl(add('StonePostBandJoints',s0,front),x,y,q-.012,q+.007,.338,.338,22)
add('PublicPorchDarkRecessedRoof',ivory,front).box(-.18,15.58,-1.67,.39,ZP+3.36,ZP+3.59)
# At the photographed recessed façade only: shallow external stone step, no functional routing strip.
stairs=[];u0=-3.43
for j in range(5):
 y=u0+.51*j
 for i in range(32):
  x=1.03+i*.433
  z=grade(x+.212,y);top=ZP+.445-.215*(4-j)
  if top<z+.032:top=z+.032
  add('PhotoVisibleStoneThresholdStep',stone,ground).box(x+.007,x+.425,y,y+.539,z-.104,top)
  add('PhotoVisiblePaleTreadNosing',s0,ground).box(x+.004,x+.430,y-.029,y+.028,top-.054,top-.006)
  stairs.append([x+.22,y,z-.104])
# Detached logo, poster and pandemic signs are omitted. The permanent public name is baked to editable geometry.
def glyph(n,text,x,y,z,w,h):
 d=bpy.data.curves.new(n,'FONT');d.font=bpy.data.fonts.load(os.getenv('SPORTS_FONT','/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'),check_existing=True)
 d.body=text;d.align_x='CENTER';d.align_y='CENTER';d.size=1;d.extrude=.035;d.resolution_u=7
 o=bpy.data.objects.new(n,d);front.objects.link(o);o.data.materials.append(blueName);bpy.context.view_layer.objects.active=o;o.select_set(True);bpy.ops.object.convert(target='MESH');o.select_set(False)
 mx,my,_=o.dimensions
 for v in o.data.vertices:
  U,V,dz=v.co;v.co=(x+U*w/mx,y-dz,z+V*h/my)
glyph('SportsCivic_PublicNameSolidType','경주국민체육센터',7.75,-.213,ZP+10.04,12.17,1.17)
for f in list(bpy.data.fonts):
 if f.filepath.endswith(('.ttc','.ttf','.otf')):bpy.data.fonts.remove(f,do_unlink=True)
# Brick veneer only between the two front pillars; does not extend across any existing driveway or forest.
P=[];Q=[];apron=[];nx,ny=30,9
for j in range(ny+1):
 y=-4.03+3.87*j/ny
 for i in range(nx+1):
  x=.36+15.43*i/nx;z=grade(x,y);dz=.039 if min(i,nx-i,j,ny-j)>0 else -.022
  P.append((x,y,z+dz));apron.append([x,y,z,dz])
for j in range(ny):
 for i in range(nx):
  a=j*(nx+1)+i;Q.append((a,a+1,a+nx+2,a+nx+1))
mesh('SportsCivic_ExistingGradeSmallBrickForeground',P,Q,brick[1],ground)
for j in range(11):
 y=-3.88+j*.292
 for i in range(45):
  x=.48+i*.336+(j%2)*.168
  if .99<x<14.91 and y>-3.42:continue
  if x>15.50:continue
  v=[(x,y),(x+.327,y),(x+.327,y+.28),(x,y+.28)]
  k=(i*13+j*17)%3;add('NaturalBrickCourseAccent_'+str(k),brick[k],ground).add([(x,y,grade(x,y)+.043+.003*R.random()) for x,y in v],[(0,1,2,3)])
for n,(BA,m,g) in B.items():BA.mesh('SportsCivic_'+n,m,g)
for q in D['stage']:
 mesh('ExistingContext_'+q['name'],q['v'],q['f'],contextGround if q['kind']=='ground' else contextRoad,ctx,True)
def camera(n,p,t,lens):
 d=bpy.data.cameras.new(n);o=bpy.data.objects.new(n,d);rig.objects.link(o);o.location=p;o.rotation_euler=(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler();d.lens=lens;d.clip_end=1200;return o
shots=[('facade',(22,-49,6.8),(-5.3,4,5.7),33),('cladding',(16,-19,4.5),(2.5,.1,5.9),36)]
cams=[(n,camera(n,p,t,l)) for n,p,t,l in shots]
sun=bpy.data.lights.new('Clear neutral exterior daylight','SUN');o=bpy.data.objects.new(sun.name,sun);rig.objects.link(o);sun.energy=3.45;sun.angle=.15;o.rotation_euler=(.41,-.56,-.43)
scene.world=bpy.data.worlds.new('Studio climate');scene.world.use_nodes=True;a=scene.world.node_tree.nodes['Background'];a.inputs[0].default_value=(.69,.80,.99,1);a.inputs[1].default_value=.74
scene.render.engine='CYCLES';scene.cycles.samples=32;scene.cycles.use_denoising=False
scene.render.resolution_x=1450;scene.render.resolution_y=960;scene.render.resolution_percentage=100;scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=94;scene.camera=cams[0][1]
bpy.ops.wm.save_as_mainfile(filepath=str((out/'gyeongju-sports-center-exterior.blend').resolve()),compress=True)
for n,k in ([] if '--mesh-only' in args else cams):
 scene.camera=k;scene.render.filepath=str((out/f'gyeongju-sports-center-{n}.jpg').resolve());bpy.ops.render.render(write_still=True)
for o in [*ctx.objects,*rig.objects]:bpy.data.objects.remove(o,do_unlink=True)
origin=bpy.data.objects.new('SportsCivic_WorldOriginMetersToKilometers',None);unit.objects.link(origin)
ANCHOR=D['anchor'];origin.matrix_world=Matrix.Translation(Vector((ANCHOR[0]/1000,ANCHOR[1]/1000,Z/1000))) @ Matrix.Rotation(YAW,4,'Z') @ Matrix.Scale(.001,4)
for ob in [*scene.objects]:
 if ob.type=='MESH':
  m=ob.matrix_basis.copy();ob.parent=origin;ob.matrix_parent_inverse=Matrix.Identity(4);ob.matrix_basis=m
bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=str((out/'gyeongju-sports-center-exterior-city.blend').resolve()),compress=True)
bpy.ops.export_scene.gltf(filepath=str((out/'gyeongju-sports-center-exterior-raw.glb').resolve()),export_format='GLB',export_cameras=False,export_lights=False)
def W(x,y,z):return [(ANCHOR[0]+C0*x-S0*y)/1000,(Z+z)/1000,-(ANCHOR[1]+S0*x+C0*y)/1000]
json.dump(dict(name='경주국민체육센터 · 황성동 공개 정면',anchorWgs84=D['facadeAnchorWgs84'],publicRegistryPin=D['publicRegistryPin'],osmContextNodes=D['osmContextNodes'],anchorWorld=W(0,0,0),anchorMeters=[*ANCHOR,Z],yaw=YAW,visualBase=ZP,shots=[dict(id=n,camera=W(*p),target=W(*q)) for n,p,q,l in shots],foundationSamples=foot,stairsSamples=stairs,apronSamples=apron,existingHits=D['otherHits'],groundCuts=[],routeAdded=False,interiorAdded=False),open(out/'gyeongju-sports-center-placement.json','w'),ensure_ascii=False,separators=(',',':'))
