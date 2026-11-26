from pathlib import Path
from mathutils import Vector
from math import *
from random import Random
import bpy,sys,json,os
args=sys.argv[sys.argv.index('--')+1:];src,out=map(Path,args[:2]);out.mkdir(parents=True,exist_ok=True)
D=json.loads(src.read_text());A=D['A'];Z=D['Z'];a=D['yaw'];c,s=cos(a),sin(a);R=Random(8234)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
def coll(n):
 g=bpy.data.collections.new(n);scene.collection.children.link(g);return g
unit=coll('01 · 감포공설시장 외부 외피');front=coll('02 · 사진 근거 공개 현판과 외부 차양');ground=coll('03 · 감포 길가 외부 포장');ctx=coll('04 · 기존 감포 지형과 길 보기 전용');rig=coll('05 · Cycles 조명과 카메라')
def mat(n,rgb,rough=.84,metal=0,bump=None):
 m=bpy.data.materials.new(n);m.use_nodes=True;m.diffuse_color=(*rgb,1); node=m.node_tree.nodes.get('Principled BSDF');node.inputs['Base Color'].default_value=(*rgb,1);node.inputs['Roughness'].default_value=rough;node.inputs['Metallic'].default_value=metal
 if bump:
  nt=m.node_tree;p=nt.nodes.new('ShaderNodeNewGeometry');n=nt.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=bump[0];n.inputs['Roughness'].default_value=.77;n.inputs['Detail'].default_value=4.0;nt.links.new(p.outputs['Position'],n.inputs[0]);b=nt.nodes.new('ShaderNodeBump');b.inputs['Strength'].default_value=bump[1];b.inputs['Distance'].default_value=bump[2];nt.links.new(n.outputs[0],b.inputs['Height']);nt.links.new(b.outputs[0],node.inputs['Normal'])
 return m
stone=mat('Warm aged plaster · market elevations',(.42,.40,.32),.93,bump=(7,.28,.048))
cement=mat('Coastal cream concrete',(.53,.51,.44),.91,bump=(13,.22,.048))
steel=mat('Salted blue-gray aluminum',(.31,.36,.36),.52,.32)
line=mat('Window frame light oyster',(.57,.55,.47),.55,.26)
roof=mat('Muted zinc charcoal · exterior vaulted metal',(.16,.215,.194),.53,.28)
roof2=mat('Patinated green-gray sheet exterior',(.19,.247,.222),.51,.21)
ridge=mat('Zinc panel seams',(.28,.319,.278),.59,.38)
awning=mat('Opaque blue-green awning skin',(.035,.16,.162),.37,.19)
black=mat('Non-navigable shaded frontage backer',(.040,.047,.046),.98)
g1=mat('Blue-gray opaque window approximation',(.081,.158,.184),.33,.26)
g2=mat('Darker opaque window approximation',(.043,.086,.105),.33,.24)
maroon=mat('Muted burgundy apex',(.285,.119,.146),.69)
sign=mat('Blue sea painted sign',(.026,.15,.36),.58,bump=(11,.11,.014))
trim=mat('Blue curved sign rolled trim',(.064,.263,.391),.66)
white=mat('Ivory dimensional public name',(.83,.82,.69),.71)
gold=mat('Wheat public welcome lettering',(.78,.53,.16),.77)
sea1=mat('Graphic cool harbor blue',(.073,.203,.341),.86)
sea2=mat('Graphic mist wave',(.234,.372,.458),.86)
sea3=mat('Graphic pale wave crest',(.64,.67,.58),.84)
pav=mat('Neutral lightly stained outdoor cement',(.341,.314,.256),.93,bump=(26,.27,.021))
jointmat=mat('Dry gray cement relief joints',(.253,.245,.219),.97)
matset=[stone,cement,steel,line,roof,roof2,ridge,awning,black,g1,g2,maroon,sign,trim,white,gold,sea1,sea2,sea3,pav,jointmat]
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
dsm=D['samples'];h0=-17;w0=-30
def sample(x,y,j=2):
 ix=max(0,min(59,floor(x)-w0));iy=max(0,min(84,floor(y)-h0));u=x-dsm[iy][ix][0];v=y-dsm[iy][ix][1]
 A,B,C,E=dsm[iy][ix][j],dsm[iy][ix+1][j],dsm[iy+1][ix][j],dsm[iy+1][ix+1][j]
 if None in (A,B,C,E):return None
 return (1-v)*((1-u)*A+u*B)+v*((1-u)*C+u*E)-Z
poly=[(-14.5,.35),(14.2,.35),(17.7,6),(18.6,44.5),(17.8,51.5),(11.5,59.6),(5.4,62),(-11,61.2),(-17.6,55.8),(-19.9,49),(-19.25,12.8)]
def pathline(p,maxstep=1.3):
 V=[]
 for i,x in enumerate(p):
  q=p[(i+1)%len(p)];n=max(1,ceil(dist(x,q)/maxstep))
  V+= [(x[0]+(q[0]-x[0])*j/n,x[1]+(q[1]-x[1])*j/n) for j in range(n)]
 return V
ring=pathline(poly);N=len(ring);floorpts=[(x,y,sample(x,y)-.23) for x,y in ring]
body=mesh('Market_OpaqueExteriorImplantedShell',floorpts+[(x,y,4.35) for x,y in ring],[(i,(i+1)%N,(i+1)%N+N,i+N) for i in range(N)]+[tuple(range(N,2*N))],stone)
# Exterior shell remains intentionally opaque; a separate shallow frontage face blocks all exterior sightlines.
shadow=Batch();shadow.box(-4.72,4.72,.15,.34,-.12,3.83);shadow.mesh('Market_ExtOnlyShadeBacking',black,front)
floorpad=Batch();floorpad.box(-4.72,4.72,-1.15,.36,-.1,.02);floorpad.mesh('Market_VisibleShallowThreshold',cement,front)
# Covers and corrugation of broad mixed-use public roof as seen overhead.
RB,RR,BS=Batch(),Batch(),Batch()
def vaulted(x0,x1,y0,y1,z,arch,n=20,trans=False):
 B=BS if trans else RB; v=[]
 for y in (y0,y1):
  for i in range(n+1):
   u=i/n;x=x0+(x1-x0)*u; zz=z+arch*sqrt(max(0,1-(2*u-1)**2))
   v.append((x,y,zz))
 B.add(v,[(j,j+1,j+n+2,j+n+1) for j in range(n)])
 for j in range(n+1):RR.beam(v[j],v[n+1+j],.037,.05)
 for y in (y0,y1):
  for k in range(n):
   u=k/n;v=(k+1)/n
   RR.beam((x0+(x1-x0)*u,y,z+arch*sqrt(1-(2*u-1)**2)),(x0+(x1-x0)*v,y,z+arch*sqrt(1-(2*v-1)**2)),.092,.13)
vaulted(-4.3,4.4,2.1,59.2,4.93,1.43,24,True)
vaulted(-15,-4.25,3.8,52.9,4.5,.74,24)
vaulted(4.35,15.4,6.5,53.3,4.5,.86,25)
vaulted(-9.2,10,49,58.6,4.54,.79,23)
RB.mesh('Market_ObservedRoofEnvelope_OuterSheets',roof2);BS.mesh('Market_ObservedRaisedArchedCanopy_Exterior',awning);RR.mesh('Market_MetalRibsAndFascia',ridge)
bay=Batch();mull=Batch();glasses=[Batch(),Batch()]; corn=Batch();waves=[Batch(),Batch(),Batch()]
for x0,x1 in [(-14.5,-4.72),(4.72,14.20)]:
 bay.box(x0,x1,-.16,.31,3.72,4.42)
 bay.box(x0,x1,-.38,.25,.15,1.05)
 corn.box(x0,x1,-.66,.06,3.55,3.78)
 mull.box(x0,x1,-.32,-.16,1.13,1.23);mull.box(x0,x1,-.32,-.16,2.59,2.70)
 count=6
 for i in range(count):
  p=x0+(x1-x0)*i/count;q=x0+(x1-x0)*(i+1)/count
  glasses[i%2].box(p+.06,q-.056,-.274,-.20,1.23,2.59);mull.box(p-.027,p+.03,-.332,-.22,1.03,2.68)
  if i%2==1:mull.box((p+q)/2-.028,(p+q)/2+.028,-.289,-.24,1.23,2.60)
 # decorative sea waves are new vector-inspired geometry, individual vendors absent
 for k in range(3):
  v=[]
  for i in range(41):
   x=x0+(x1-x0)*i/40;z=3.24-.24*k+.115*sin(x*.9+k*.55)+.078*sin(x*1.55+k)
   v.extend([(x,-.314-k*.003,2.74),(x,-.314-k*.003,z)])
  waves[k].add(v,[(2*i,2*i+2,2*i+3,2*i+1) for i in range(40)])
for k,m in enumerate([sea3,sea2,sea1]):waves[k].mesh('Market_OriginalSeaBand_'+str(k+1),m,front)
bay.mesh('Market_MasonryBaseAndParapet',cement,front);corn.mesh('Market_FrontRoofExtension',awning,front)
for k in range(2):glasses[k].mesh('Market_PublicExteriorGlassOpaque'+str(k+1),[g1,g2][k],front)
mull.mesh('Market_ExteriorWindowCrossbars',steel,front)
# Butterfly roof behind and just above the sign, as in the public street photo.
# Keep the central folds clear of letter silhouettes across public exterior views.
butter=Batch()
for side in [-1,1]:
 butter.beam((side*.09,.56,7.31),(side*7.83,.56,8.30),.52,1.55)
 butter.beam((side*.09,-.20,7.33),(side*7.83,-.20,8.34),.20,.20)
butter.mesh('Market_TwoRaisedButterflyWings',line,front)
def band(n,x0,x1,y,t,z0,top,m,g=front,N=56):
 V=[];F=[]
 for yy in [y,y+t]:
  for i in range(N+1):
   x=x0+(x1-x0)*i/N;V.extend([(x,yy,z0),(x,yy,top(x))])
 for i in range(N):
  b=2*i;d=2*(N+1)
  F.extend([(b,b+2,b+3,b+1),(b+d+1,b+d+3,b+d+2,b+d),(b+1,b+3,b+d+3,b+d+1),(b,b+d,b+d+2,b+2)])
 F.extend([(0,1,2*(N+1)+1,2*(N+1)),(2*N,4*N+2,4*N+3,2*N+1)])
 return mesh(n,V,F,m,g)
band('Market_BurgundyCrown',-2.85,2.85,-.10,.36,6.30,lambda x:6.50+1.34*sqrt(max(0,1-(x/2.98)**2)),maroon)
arc=lambda x:5.82+1.21*(1-(x/4.93)**2)
band('Market_ArchedBlueNamePanel',-4.93,4.93,-.47,.27,4.02,arc,sign)
BT=Batch()
for i in range(40):
 x=-4.93+i*9.86/40;q=x+9.86/40;BT.beam((x,-.499,arc(x)),(q,-.499,arc(q)),.052,.041)
BT.beam((-4.94,-.50,4.025),(4.94,-.50,4.025),.068,.08)
BT.mesh('Market_DimensionalArchRolledBorder',trim,front)
def label(n,text,x,y,z,width,height,m,angle=0):
 from mathutils import Matrix
 d=bpy.data.curves.new(n,'FONT');d.font=bpy.data.fonts.load(os.getenv('GAMPO_FONT','/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'),check_existing=True)
 d.body=text;d.align_x='CENTER';d.align_y='CENTER';d.extrude=.012;d.resolution_u=4
 o=bpy.data.objects.new(n,d);front.objects.link(o);d.materials.append(m)
 bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o;bpy.ops.object.convert(target='MESH')
 o=bpy.context.object
 X=[q.co.x for q in o.data.vertices];Y=[q.co.y for q in o.data.vertices]
 mx=(min(X)+max(X))*.5;my=(min(Y)+max(Y))*.5
 sx=width/(max(X)-min(X));sy=height/(max(Y)-min(Y))
 for q in o.data.vertices:
  q.co.x=(q.co.x-mx)*sx;q.co.y=(q.co.y-my)*sy
 o.data.update();o.location=(x,y,z);o.rotation_euler=(Matrix.Rotation(-angle,3,'Y')@Matrix.Rotation(pi/2,3,'X')).to_euler()
 return o
for i,ch in enumerate('감포공설시장'):
 x=(i-2.5)*1.45;label('Market_NameLetter_'+str(i+1),ch,x,-.511,arc(x)-.79,1.06,.95,white,atan(-2*1.21*x/4.93**2)*.58)
label('Market_PublicWelcome','방문을 환영합니다',0,-.516,4.53,5.85,.47,gold)
label('Market_PublicEnglishName','Gampo public market',-2.26,-.523,5.30,2.42,.22,white)
label('Market_PublicHanjaName','甘浦公設市場',2.27,-.523,5.30,1.8,.25,white)
# Teal opening shade, metal edging and the external legs, no enclosed or internal space.
F,FS=Batch(),Batch()
xs=[-4.83+i*(9.66/12) for i in range(13)]
for i in range(12):
 x=xs[i];q=xs[i+1]
 F.add([(x,-.36,3.85),(q,-.36,3.85),(q,-1.09,3.76),(x,-1.09,3.76),(x,-1.62,3.46),(q,-1.62,3.46)],[(0,3,2,1),(3,4,5,2)])
 FS.beam((x,-.36,3.855),(x,-1.09,3.766),.055,.063);FS.beam((x,-1.09,3.766),(x,-1.62,3.47),.055,.063)
FS.beam((-4.87,-1.62,3.46),(4.87,-1.62,3.46),.10,.11)
for x in (-4.64,4.64):
 FS.beam((x,-1.51,sample(x,-1.51)-.06),(x,-1.51,3.51),.17,.18)
F.mesh('Market_ShallowCurvedStreetCanopy',awning,front);FS.mesh('Market_ExteriorCanopyFrameAndPosts',line,front)
# Front apron follows the actual packed local Gampo triangles and tucks into them until road contact.
ap=[];pc=[];faces=[];C,R0=25,15
for j in range(R0):
 v=j/(R0-1);y=-5.87+6.16*v
 for i in range(C):
  u=i/(C-1);x=(u-.5)*(19.8+4*v)
  z=sample(x,y)
  fade=min(1,i/3,(C-1-i)/3,j/3,(R0-1-j)/2)
  lift=-.028+.079*fade
  r=sample(x,y,3)
  if r is not None:lift=min(lift,r-z-.02)
  ap.append((x,y,z+lift));pc.append([x,y,z,lift])
for j in range(R0-1):
 for i in range(C-1):
  n=j*C+i;faces.extend([(n,n+1,n+C+1),(n,n+C+1,n+C)])
mesh('Market_PublicApron_DSMAnchored',ap,faces,pav,ground,True)
J=Batch()
for y in (-3.81,-1.7):
 for i in range(19):
  x=-9+i;q=x+1
  J.beam((x,y,sample(x,y)+.054),(q,y,sample(q,y)+.054),.013,.021)
for x in [-7,-3.5,0,3.5,7]:
 for i in range(5):
  y=-4+i*.7;J.beam((x,y,sample(x,y)+.054),(x,y+.7,sample(x,y+.7)+.054),.013,.018)
J.mesh('Market_ExteriorConcreteFineJointLines',jointmat,ground)
for p in D['stage']:
 n=p['name'];road='도로' in n;m=mat('Baseline '+n,(.086,.089,.084) if road else (.294,.304,.211),.94,bump=(10,.14,.034));mesh(n,p['v'],p['f'],m,ctx,not road)
def camera(n,p,t,lens):
 d=bpy.data.cameras.new(n);ob=bpy.data.objects.new(n,d);rig.objects.link(ob);ob.location=p;ob.rotation_euler=(Vector(t)-ob.location).to_track_quat('-Z','Y').to_euler();d.lens=lens;d.clip_end=450;return ob
cams=[('facade',camera('A · 해안 방향 광장에서 바라본 전면',(-4.5,-25.5,3.80),(0,1.1,3.88),39)),('roof',camera('B · 감포 동북측 외피와 지붕',(29,-35,26),(1,14,3.9),47))]
obj=bpy.data.lights.new('Coastal sun','SUN');o=bpy.data.objects.new('Coastal sun',obj);rig.objects.link(o);obj.energy=2.65;obj.angle=.10;o.rotation_euler=(.58,-.33,-.11)
scene.world=bpy.data.worlds.new('Coastal soft sky');scene.world.use_nodes=True;b=scene.world.node_tree.nodes['Background'];b.inputs[0].default_value=(.58,.73,.90,1);b.inputs[1].default_value=.70
scene.render.engine='CYCLES';scene.cycles.samples=32;scene.cycles.use_denoising=False
scene.render.resolution_x=1400;scene.render.resolution_y=900;scene.render.resolution_percentage=100;scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=94
for font in list(bpy.data.fonts):
 if font.filepath.endswith(('.ttc','.ttf','.otf')): bpy.data.fonts.remove(font,do_unlink=True)
scene.camera=cams[0][1];bpy.ops.wm.save_as_mainfile(filepath=str((out/'gampo-public-market-exterior.blend').resolve()),compress=True)
for n,k in ([] if '--mesh-only' in args else cams):
 scene.camera=k;scene.render.filepath=str((out/f'gampo-public-market-{n}.jpg').resolve());bpy.ops.render.render(write_still=True)
for o in [*ctx.objects,*rig.objects]:bpy.data.objects.remove(o,do_unlink=True)
from bpy_extras.io_utils import axis_conversion
from mathutils import Matrix
P=Matrix.Translation(Vector((A[0]/1000,A[1]/1000,Z/1000))) @ Matrix.Rotation(a,4,'Z') @ Matrix.Scale(.001,4)
for o in scene.objects:
 if o.type=='MESH':
  o.matrix_world=P@o.matrix_world
  bpy.context.view_layer.update()
  o.data.transform(o.matrix_world);o.matrix_world=Matrix.Identity(4)
bpy.ops.wm.save_as_mainfile(filepath=str((out/'gampo-public-market-exterior-city.blend').resolve()),compress=True)
bpy.ops.export_scene.gltf(filepath=str((out/'gampo-public-market-exterior-raw.glb').resolve()),export_format='GLB',export_cameras=False,export_lights=False)
def W(x,y,z):return [(A[0]+c*x-s*y)/1000,(Z+z)/1000,-(A[1]+s*x+c*y)/1000]
json.dump(dict(name='감포공설시장 · 외관',anchorWorld=W(0,0,0),osmSite=1500640493,anchorWgs84=[D['lat'],D['lon']],yaw=a,anchorMeters=[*A,Z],frontView=W(-4.5,-25.5,3.80),frontFocus=W(0,1.1,3.88),roofView=W(29,-35,26),roofFocus=W(1,14,3.9),baseline='gampo.glb',footChecks=floorpts,apronChecks=pc,cutWorldXZ=[],hasInterior=False),open(out/'gampo-public-market-placement.json','w'),ensure_ascii=False,separators=(',',':'))
