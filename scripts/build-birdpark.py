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
matRail=mat('Pale anodized seam ribs',(.56,.64,.622),.25,.43)
matSoft=mat('Cool opaque panel curtains',(.113,.27,.24),.29,.32)
glassy=[mat('Opaque glass-like green teal shade '+str(i),rgb,.29,.27) for i,rgb in enumerate([(.055,.19,.152),(.083,.263,.215),(.112,.32,.271),(.06,.205,.180),(.083,.286,.248),(.135,.337,.307)])]
glassyDoor=[mat('Closed blue-black entrance glass facing',(.039,.091,.092),.25,.28),mat('Opaque slate door glass with blue tint',(.054,.124,.138),.32,.24)]
roofmat=[mat('Frosted pale opaque roof sheet '+str(i),rgb,.60,.12,(17,.14,.012)) for i,rgb in enumerate([(.44,.479,.409),(.50,.535,.47),(.545,.575,.493)])]
roofA=mat('Soft teal opaque shoulder belt',(.131,.39,.353),.29,.21)
roofB=mat('Soft teal blue opaque shoulder belt',(.207,.44,.396),.28,.20)
white=mat('Sculptural fine warm chalk enamel',(.88,.908,.85),.38,.17)
copper=mat('Vermilion lacquer visible entrance beam',(.51,.102,.030),.36,.32)
copper2=mat('Wide enamel beam seam amber',(.755,.205,.075),.40,.23)
dark=mat('Deep grey doorway and underside',(.063,.077,.077),.90)
stone=mat('Pale grey rounded granite base',(.422,.423,.393),.83,0,(18,.22,.025))
trim=mat('Neutral pewter canopy',(.367,.417,.414),.65,.16)
label=mat('Neutral ice blue raised public name',(.43,.683,.69),.49,.14)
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
  k=(i*3+j)%len(glassy)
  batch('PublicOpaqueExteriorCurtainwall_'+str(k),glassy[k]).add(Q,[(3,2,1,0)])
 for j,z in enumerate(zBands):
  if -2.22<m<14.4 and j<3:continue
  p,q=wallPoint(a,z,.002),wallPoint(c,z,.002)
  if j in (0,6,7):r=.066
  else:r=.044
  batch('SilverCurvedHorizontalSpandrelRibs',matRail).beam(p,q,r,r)
 z=6.0 if -2.38<a.x<14.4 else 0
 tube(batch('FinePaleExteriorVerticalMullions',matRail),[wallPoint(a,z+(walltop-z)*j/8,.0022) for j in range(9)],.067,7)
# A shallow neutral angled canopy blocks visual passage. Neither transparent optics nor layout.
for i in range(8):
 x=-2.41+2.12*i
 y=-4.50
 k=.42 if i in (0,7) else .31
 batch('RecessVisibleOpaqueEntryPanelling',trim,front).box(x,x+2.10,-4.34,-2.73,frontBase+3.29,frontBase+4.93)
 if i in (0,7):
  batch('ClosedEntrySidePewterPanel',trim,front).box(x,x+2.10,-4.46,-2.09,frontBase,frontBase+3.34)
 else:
  batch('ClosedPublicEntryOpaqueGlass_'+str(i%2),glassyDoor[i%2],front).box(x+.06,x+2.06,-4.49,-4.37,frontBase+.16,frontBase+3.32)
  for v in (x+.06,x+1.06,x+2.08):
   batch('PewterEntryExteriorMullions',matRail,front).box(v-.039,v+.038,-4.54,-4.33,frontBase+.13,frontBase+3.30)
  batch('PewterEntryExteriorMullions',matRail,front).box(x+.056,x+2.07,-4.558,-4.32,frontBase+2.58,frontBase+2.68)
batch('MainPhotographedGreyEntryCanopy',trim,front).box(-2.82,14.62,-5.01,-2.47,frontBase+4.15,frontBase+5.08)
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
 for i in range(116):
  t=.278+.708*(i/116);u=(t-.275)/.712;E=cubic(t);tangent=(cubic(t+.003)-cubic(t-.003)).normalized();ortho=Vector((tangent.z,0,-tangent.x))*side
  # This is the exterior decorative perforated artwork; no interior systems or animals are modeled.
  spread=(sin(pi*u)**.78)*(4.38 if side==1 else 3.75)*(1-.37*u)
  length=spread*(.87+.105*cos(i*.26))
  T=cubic(min(.998,t+.081*(sin(pi*u)**.6)))+ortho*length
  M=(E+T)*.5+Vector((0,-.12*cos(t*2.6),.075))
  F=[E.lerp(M,j/3).lerp(M.lerp(T,j/3),j/3) for j in range(4)]
  tube(batch('WhiteFeatherExteriorCurvedVanes_'+str(side),white,front),F,lambda u:.042*(1-u)+.014,4)
# Only the official public name as neutral raised text; no logo, animal sculptures or interior signage.
def glyph(n,letters,x,y,z,w,h,font):
 d=bpy.data.curves.new(n,'FONT');d.font=bpy.data.fonts.load(font,check_existing=True)
 d.body=letters;d.align_x='CENTER';d.align_y='CENTER';d.size=1;d.extrude=.011;d.resolution_u=5
 o=bpy.data.objects.new(n,d);front.objects.link(o);o.data.materials.append(label);bpy.context.view_layer.objects.active=o;o.select_set(True);bpy.ops.object.convert(target='MESH');o.select_set(False)
 mx,my,_=o.dimensions
 for v in o.data.vertices:
  U,V,dz=v.co;v.co=(x+U*w/mx,y-dz,z+V*h/my)
glyph('BirdPark_PublicKoreanName','경주 버드파크',7.32,-4.99,frontBase+5.69,10.93,.80,os.getenv('BIRD_KO_FONT','/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'))
glyph('BirdPark_PublicEnglishName','Gyeongju Bird Park',8.04,-5.019,frontBase+4.62,5.8,.38,os.getenv('BIRD_EN_FONT','/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'))
for f in list(bpy.data.fonts):
 if f.filepath.endswith(('.ttc','.ttf','.otf')):bpy.data.fonts.remove(f,do_unlink=True)
# Compact brick veneer immediately outside the photographed facade; no access paths or other gardens.
PVR=[];PFR=[];pave=[]
for j in range(19):
 y=-13.2+12.7*j/18
 for i in range(48):
  x=-15.2+34.1*i/47;z=grade(x,y);delta=.045 if min(i,47-i,j,18-j)>0 else -.022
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
json.dump(dict(name='경주 버드파크 · 공개 정면 및 지붕',osmWay=D['targetOsm'],differentConservatoryOsm=D['existingPlantOsm'],anchorWgs84=D['facadeAnchorWgs84'],anchorWorld=W(0,0,0),anchorMeters=[*ANCHOR,Z],yaw=YAW,shots=[dict(id=n,camera=W(*p),target=W(*q)) for n,p,q,l in shots],foundationSamples=photoFoot,forecourtSamples=pave,existingHits=D['otherHits'],frontBase=frontBase,roofLocalRim=[tuple(v) for v in rim],groundCuts=[],routeAdded=False,animalModeled=False,interiorAdded=False),open(out/'gyeongju-birdpark-placement.json','w'),ensure_ascii=False,separators=(',',':'))
