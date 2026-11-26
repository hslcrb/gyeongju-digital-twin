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
unit=coll('01 · 송화도서관 공개 두 입면');front=coll('02 · 유리와 황색 외장');ground=coll('03 · 지역 DSM 기존 접지');ctx=coll('04 · 기존 경주 지면 · 렌더 대조만');rig=coll('05 · 실제 Cycles 사진 각도')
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
from mathutils.geometry import tessellate_polygon
reg=next(q for q in D['stage'] if q['kind']=='ground')
G=BVHTree.FromPolygons([Vector(v) for v in reg['v']],reg['f'],all_triangles=True)
def grade(x,y):
 p=G.ray_cast(Vector((x,y,200)),Vector((0,0,-1)))[0]
 if p is None:raise ValueError((x,y))
 return p.z
white=mat('Warm neutral rainscreen module',(.673,.658,.601),.76,.10,(25,.16,.019))
pale=mat('Matte limestone landing structure',(.507,.492,.447),.94,.05,(13,.25,.018))
gold=[mat('Warm ochre rainscreen '+str(i),rgb,.70,.14,(31,.14,.012)) for i,rgb in enumerate([(.506,.282,.056),(.591,.351,.078),(.624,.397,.102),(.677,.457,.151)])]
glass=[mat('Opaque green cyan exterior facade pane '+str(i),rgb,.29,.27) for i,rgb in enumerate([(.040,.141,.128),(.055,.195,.168),(.064,.244,.204),(.092,.285,.247),(.073,.239,.194)])]
dark=mat('Blue black opaque doorway',(.036,.083,.077),.71,.23)
frame=mat('Slate silver facade frames',(.199,.233,.210),.63,.32)
canopy=mat('Pale grey exterior slab and soffit',(.65,.655,.615),.72,.08)
deck=[mat('Paving foreground check shade '+str(i),rgb,.9,0,(30,.13,.019)) for i,rgb in enumerate([(.387,.362,.315),(.444,.428,.389),(.318,.320,.280)])]
roof=mat('Pale grey roof surface',(.405,.441,.419),.89,.05)
sign=mat('Warm smooth bronze public text',(.677,.555,.289),.51,.43)
skyTerrain=mat('Regional context only',(.20,.256,.159),.94,0,(3,.24,.08))
skyRoad=mat('Existing road context only',(.12,.123,.120),.89)
B={}
def b(n,m,g=unit):
 if n not in B:B[n]=(Batch(),m,g)
 return B[n][0]
foot=[]
def support(n,P,h):
 n0=len(P)
 # Grounded slopes are fit to the exact surrounding regional mesh instead of flattening woodland.
 ring=[]
 for a,c in zip(P,P[1:]+P[:1]):
  J=ceil(dist(a,c)/.49)
  ring.extend((a[0]+(c[0]-a[0])*j/J,a[1]+(c[1]-a[1])*j/J) for j in range(J))
 N=len(ring)
 F=[(x,y,grade(x,y)-.16) for x,y in ring];foot.extend(F)
 T=[(x,y,min(h-.4,grade(x,y)+.47)) for x,y in ring]
 b(n+'GroundedExteriorSkirt',pale,ground).add(F+T,[(i,(i+1)%N,(i+1)%N+N,i+N) for i in range(N)])
 mx=sum(a[0] for a in P)/n0;my=sum(a[1] for a in P)/n0
 U=[(mx+(x-mx)*.999,my+(y-my)*.999,z-.03) for x,y,z in T]
 b(n+'OpaqueExteriorMass',white).add(U+[(x,y,h) for x,y,z in U],[(i,(i+1)%N,(i+1)%N+N,i+N) for i in range(N)])
 V=[Vector((x,y,h+.017)) for x,y in P]
 for tri in tessellate_polygon([V]):
  z=[V[q] if isinstance(q,int) else q for q in tri]
  if (z[1]-z[0]).cross(z[2]-z[0]).z<0:z=z[::-1]
  b(n+'PaleSurfaceRoof',roof).add(z,[(0,1,2)])
def V(t):
 a=Vector((.07,-.07));c=Vector((2.98,-9.76));d=Vector((6.50,-14.97));return (1-t)**2*a+2*t*(1-t)*c+t*t*d
def Q(t,z,e=0):
 p=V(t);d0=(V(min(1,t+.002))-V(max(0,t-.002))).normalized();n=Vector((d0.y,-d0.x))
 return (p.x+n.x*e,p.y+n.y*e,z)
leftP=[(-19.42,.05),(.54,.06),(.93,10.97),(-19.24,11.36)]
rightP=[(V(i/13).x+.135,V(i/13).y+.014) for i in range(14)]+[(9.84,-15.84),(12.52,-12.26),(9.1,-4.76),(13.04,-2.80),(8.82,5.06),(8.29,11.06),(.52,11.04)]
if sum(x*b1[1]-y*b1[0] for (x,y),b1 in zip(rightP,rightP[1:]+rightP[:1]))<0:rightP=rightP[::-1]
support('LeftWing',leftP,13.64);support('RightWing',rightP,14.51)
# Left outer plate joints and canopy cornice visible in the photograph; no room layouts.
for k in range(10):
 x=-19.36+2.02*k
 for j in range(22):
  z=grade(x,0)+.29+j*.626
  if z>=13.48:continue
  if x>-14.88 and z>2.42 and z<11.76:continue
  b('LeftWhitePorcelainRectangles',white,front).box(x+.013,min(.45,x+2.005),-.065,.029,z,min(13.52,z+.605))
b('LeftWhiteFloatingCornice',canopy,front).box(-19.99,.74,-.79,2.04,14.49,14.78)
for i in range(11):
 x=-18.98+1.83*i;b('PhotoVisibleFloatingCornicePosts',white,front).box(x-.20,x+.204,-.275,.213,13.68,14.55)
def flat_window(x0,x1,y,z0,z1,index):
 b('OpaqueGlazing'+str(index%5),glass[index%5],front).box(x0+.012,x1-.011,y-.052,y+.014,z0+.014,z1-.016)
 s=b('FineExteriorAluminiumMullions',frame,front);s.box(x0-.025,x0+.03,y-.077,y-.036,z0,z1)
 s.box(x0,x1,y-.075,y-.035,z0-.021,z0+.027)
for i in range(15):
 x=-15.22+(i*1.03)
 for j in range(6):
  z=1.94+j*1.70;flat_window(x,x+1.03,-.095,z,z+1.70,i*7+j)
for i in range(20):
 z=3.2+i*.403;b('LeftSidePhotoHorizontalLouvers',frame,front).box(-15.28,-12.93,-.253,-.089,z,z+.061)
# The photographed ochre low block projects from left façade and contains only opaque external seams.
lowP=[(-18.9,-2.88),(-6.0,-2.91),(-5.7,.56),(-18.9,.59)]
support('LowOchreMass',lowP,4.68)
for i in range(38):
 x=-18.91+i*.341;t=min(-5.95,x+.332);k=i%4
 if t<=x:continue
 z=grade(x,-2.90)
 b('GoldenVerticalRainscreen'+str(k),gold[k],front).box(x,t,-2.965,-2.89,z+.165,4.68)
for i in [2,4,8,11,13,18,21,24,28,31]:
 x=-18.65+i*.405
 if x> -6.14:continue
 lo=max(grade(x,-2.95)+.27,.18)
 b('OchreMassSlitOpaquePanels',dark,front).box(x,x+.134,-3.012,-2.973,lo,3.61)
 b('OchreSlitSilveryDivider',frame,front).box(x-.031,x+.167,-3.023,-2.985,lo+.31,lo+.348)
b('OchreBlockShadowTopLip',frame,front).box(-19,-5.77,-3.03,.43,4.66,4.79)
# The visible right curtainwall bends through the actual courtyard corner.
for i in range(21):
 a=i/21;c=(i+1)/21
 for j in range(8):
  lo=-1.1+j*1.683
  za=max(lo,grade(*V(a))+.33);zc=max(lo,grade(*V(c))+.33)
  if max(za,zc)>lo+1.61:continue
  # No panels in the very low central entry recess.
  if i<5 and lo<3.72:continue
  k=(i*7+j*3)%len(glass)
  P=[Q(a+.001,za+.012,.10),Q(c-.001,zc+.012,.10),Q(c-.001,lo+1.654,.10),Q(a+.001,lo+1.654,.10)]
  b('RightCurvedOpaqueGlassPanel'+str(k),glass[k],front).add(P,[(3,2,1,0)])
  b('RightDarkCurvedHorizontalMullions',frame,front).beam(Q(a,lo+1.67,.13),Q(c,lo+1.67,.13),.047,.055)
  b('RightDarkCurvedVerticalMullions',frame,front).beam(Q(a,za,.13),Q(a,lo+1.68,.13),.051,.062)
 # Rising curved pelmet extends across the roof edge but not beyond the existing outline.
 za=12.21+1.51*a;zc=12.21+1.51*c
 Vp=[Q(a,za,.106),Q(c,zc,.106),Q(c,14.49,.109),Q(a,14.49,.109)]
 b('GrayVerticalCurveFascia',frame,front).add(Vp,[(3,2,1,0)])
# Three yellow horizontal accent belts and the round pale forward column.
def cyl(B,x,y,z0,z1,r0,r1,n=15):
 v=[(x+r*cos(t*tau/n),y+r*sin(t*tau/n),z) for z,r in ((z0,r0),(z1,r1)) for t in range(n)]
 B.add(v,[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]+[tuple(reversed(range(n))),tuple(range(n,2*n))])
E0=Q(.88,0,.44)
x,y,_=E0;BASE=grade(x,y)-.16;foot.append([x,y,BASE])
cyl(b('RightRoundPaleExteriorColumn',white,front),x,y,BASE,13.8,.28,.25,19)
for i,h in enumerate((2.82,7.93,12.29)):
 for j in range(9):
  a=.58+.041*j;c=a+.040
  b('ThreeOchreHorizontalRightCanopies',gold[(j+i)%4],front).add([Q(a,h,.155),Q(c,h,.155),Q(c,h,.64),Q(a,h,.64),Q(a,h+.46,.155),Q(c,h+.46,.155),Q(c,h+.46,.64),Q(a,h+.46,.64)],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
# Closed entry in the shallower junction and leading canopy, without a path or interior.
b('CentralDoorSurroundPale',pale,front).box(-5.42,.64,-.289,.117,.18,4.01)
for i in range(5):
 x=-5.08+i*1.16
 b('ClosedPublicEntryOpaqueGlass',dark,front).box(x,x+1.13,-.373,-.29,.28,3.62)
 for q in (x,x+.565,x+1.13):b('ClosedEntrySilverBar',frame,front).box(q-.031,q+.029,-.391,-.354,.29,3.63)
 for z in (.29,2.66,3.63):b('ClosedEntrySilverBar',frame,front).box(x,x+1.13,-.390,-.357,z-.036,z+.041)
b('PhotographedPaleEntryCanopy',canopy,front).box(-5.73,1.93,-2.99,.006,3.72,4.03)
for x,y in [(-5.24,-2.34),(1.36,-2.18)]:
 t=grade(x,y)-.16;foot.append([x,y,t]);cyl(b('PhotoVisibleEntryRoundColumns',canopy,front),x,y,t,3.78,.193,.185,17)
# Small entrance surround follows the existing true ground. No routes or other site features.
pv=[];pf=[];ap=[]
for j in range(15):
 y=-6.15+5.99*j/14
 for i in range(29):
  x=-10.72+13.42*i/28;z=grade(x,y);d0=.042 if min(i,28-i,j,14-j)>0 else -.022
  pv.append((x,y,z+d0));ap.append([x,y,z,d0])
for j in range(14):
 for i in range(28):
  a=j*29+i;pf.append((a,a+1,a+30,a+29))
mesh('SonghwaLibrary_RealDSMEdgePublicPaving',pv,pf,deck[0],ground)
for i in range(22):
 x=-10.50+i*.594
 for j in range(9):
  y=-5.90+j*.63;Q0=[(x,y),(x+.581,y),(x+.581,y+.618),(x,y+.618)]
  b('CheckPatternPavingVariation'+str((i+j)%3),deck[(i+j)%3],ground).add([(x1,y1,grade(x1,y1)+.048) for x1,y1 in Q0],[(0,1,2,3)])
# Public stone name panel with letters only (no emblem, temporary signs, or sculptures).
z=grade(8.4,-16.22)
for i in range(6):
 t=7.01+i*.64;h=grade(t,-16.18)
 b('VisibleLowStonePublicNamePanel',pale,front).box(t,t+.627,-16.50,-16.03,h-.16,z+2.23)
 foot.append([t,-16.20,grade(t,-16.20)-.16])
def glyph(n,text,x,y,z,w,h):
 d=bpy.data.curves.new(n,'FONT');d.font=bpy.data.fonts.load(os.getenv('SONGHWA_FONT','/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'),check_existing=True)
 d.body=text;d.align_x='CENTER';d.align_y='CENTER';d.size=1;d.extrude=.02;d.resolution_u=6
 o=bpy.data.objects.new(n,d);front.objects.link(o);o.data.materials.append(sign);bpy.context.view_layer.objects.active=o;o.select_set(True);bpy.ops.object.convert(target='MESH');o.select_set(False)
 mx,my,_=o.dimensions
 for v in o.data.vertices:
  U,V,dz=v.co;v.co=(x+U*w/mx,y-dz,z+V*h/my)
glyph('SonghwaLibrary_PublicNameLetters','송화도서관',8.92,-16.527,z+1.53,2.99,.48)
for f in list(bpy.data.fonts):
 if f.filepath.endswith(('.ttc','.ttf','.otf')):bpy.data.fonts.remove(f,do_unlink=True)
for n,(k,m,g) in B.items():k.mesh('SonghwaLibrary_'+n,m,g)
for q in D['stage']:mesh('ExistingContext_'+q['name'],q['v'],q['f'],skyTerrain if q['kind']=='ground' else skyRoad,ctx,True)
def camera(n,p,t,l):
 d=bpy.data.cameras.new(n);o=bpy.data.objects.new(n,d);rig.objects.link(o);o.location=p;o.rotation_euler=(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler();d.lens=l;d.clip_end=1200;return o
shots=[('facade',(-10,-36,7.0),(-4.25,-2.55,6.0),31),('curve',(-12,-24,6.88),(1.1,-7.6,6.37),30)]
cams=[(n,camera(n,p,t,l)) for n,p,t,l in shots]
sun=bpy.data.lights.new('Clear afternoon sun','SUN');o=bpy.data.objects.new(sun.name,sun);rig.objects.link(o);sun.energy=3.4;sun.angle=.15;o.rotation_euler=(.40,-.63,-.41)
scene.world=bpy.data.worlds.new('Exterior cool sky');scene.world.use_nodes=True;a=scene.world.node_tree.nodes['Background'];a.inputs[0].default_value=(.688,.796,.99,1);a.inputs[1].default_value=.76
scene.render.engine='CYCLES';scene.cycles.samples=32;scene.cycles.use_denoising=False
scene.render.resolution_x=1450;scene.render.resolution_y=960;scene.render.resolution_percentage=100;scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=94;scene.camera=cams[0][1]
bpy.ops.wm.save_as_mainfile(filepath=str((out/'songhwa-library-exterior.blend').resolve()),compress=True)
for n,k in ([] if '--mesh-only' in args else cams):
 scene.camera=k;scene.render.filepath=str((out/f'songhwa-library-{n}.jpg').resolve());bpy.ops.render.render(write_still=True)
for o in [*ctx.objects,*rig.objects]:bpy.data.objects.remove(o,do_unlink=True)
ANCHOR=D['anchor'];origin=bpy.data.objects.new('SonghwaLibrary_WorldOriginMetersToKilometers',None);unit.objects.link(origin)
origin.matrix_world=Matrix.Translation(Vector((ANCHOR[0]/1000,ANCHOR[1]/1000,Z/1000))) @ Matrix.Rotation(YAW,4,'Z') @ Matrix.Scale(.001,4)
for ob in [*scene.objects]:
 if ob.type=='MESH':
  m=ob.matrix_basis.copy();ob.parent=origin;ob.matrix_parent_inverse=Matrix.Identity(4);ob.matrix_basis=m
bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=str((out/'songhwa-library-exterior-city.blend').resolve()),compress=True)
bpy.ops.export_scene.gltf(filepath=str((out/'songhwa-library-exterior-raw.glb').resolve()),export_format='GLB',export_cameras=False,export_lights=False)
def W(x,y,z):return [(ANCHOR[0]+C0*x-S0*y)/1000,(Z+z)/1000,-(ANCHOR[1]+S0*x+C0*y)/1000]
json.dump(dict(name='송화도서관 · 충효동 공개 정면',anchorWgs84=D['facadeAnchorWgs84'],officialBranchPin=D['officialCampusMarker'],osmWay=D['osmWay'],anchorWorld=W(0,0,0),anchorMeters=[*ANCHOR,Z],yaw=YAW,shots=[dict(id=n,camera=W(*p),target=W(*t)) for n,p,t,l in shots],foundationSamples=foot,apronSamples=ap,existingHits=D['otherHits'],groundCuts=[],routeAdded=False,interiorAdded=False),open(out/'songhwa-library-placement.json','w'),ensure_ascii=False,separators=(',',':'))
