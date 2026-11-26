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
unit=coll('01 · 양남면주민회관 공개 외부');front=coll('02 · 조적 · 목색 리브 · 현판');ground=coll('03 · 지역 DSM 기존 접지');ctx=coll('04 · 기존 경주 지면 · 렌더 대조만');rig=coll('05 · 실제 Cycles 사진 각도')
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
base=mat('Charcoal shell masonry',(.116,.121,.120),.87,0,(38,.23,.015))
gray=[mat('Glazed neutral ash brick '+str(i),v,.78,.03,(41,.20,.012)) for i,v in enumerate([(.191,.190,.179),(.237,.235,.221),(.222,.214,.195),(.273,.272,.251)])]
mortar=mat('Recessed mortar',(.276,.274,.251),.84)
roof=mat('Charcoal and limestone neutral roof',(.44,.444,.403),.86,0,(15,.10,.018))
woodbase=mat('Oak toned pressed sheet shadow',(.283,.135,.056),.81,.04)
wood=[mat('Warm cedar alum. rib '+str(i),v,.57,.05,(49,.09,.008)) for i,v in enumerate([(.505,.255,.111),(.538,.288,.127),(.554,.312,.151),(.584,.321,.147),(.447,.210,.091)])]
glass=[mat('Opaque blue grey glazed pane '+str(i),v,.28,.24) for i,v in enumerate([(.105,.172,.198),(.064,.121,.146),(.088,.148,.148),(.129,.194,.220),(.138,.201,.226)])]
glassRail=mat('Frosted pale blue terrace outer guard',(.420,.570,.607),.39,.23)
black=mat('Coal glazed trim',(.030,.039,.040),.63,.26)
silver=mat('Public exterior satin rail stainless',(.542,.561,.568),.48,.49)
steel=mat('Gill seal shallow shadow',(.087,.104,.110),.69,.15)
stone=mat('Granite public step',(.448,.456,.431),.9,.04,(22,.16,.020))
stoneSide=mat('Granite footing shadow',(.228,.235,.229),.91,.04,(27,.15,.013))
plaque=mat('Pale fixed public plaque',(.81,.807,.758),.69,.08)
letter=mat('Muted slate plaque lettering',(.145,.204,.202),.66,.09)
skyTerrain=mat('Regional context only',(.24,.255,.18),.94,0,(3,.24,.08))
skyRoad=mat('Existing road context only',(.12,.123,.120),.89)
B={};foot=[]
def b(n,m,g=unit):
 if n not in B:B[n]=(Batch(),m,g)
 return B[n][0]
outline=D['outlineLocal']
def ring(points,q=.43):
 out=[]
 for a,c in zip(points,points[1:]+points[:1]):
  N=ceil(dist(a,c)/q)
  out += [(a[0]+(c[0]-a[0])*j/N,a[1]+(c[1]-a[1])*j/N) for j in range(N)]
 return out
def support(name, P, top):
 H=ring(P)
 L=[(x,y,grade(x,y)-.16) for x,y in H];foot.extend(L)
 T=[(x,y,top(x,y) if callable(top) else top) for x,y in H];N=len(H)
 b(name+'FoundationFollowsDSM',stoneSide,ground).add(L+T,[(i,(i+1)%N,(i+1)%N+N,i+N) for i in range(N)])
def face_between(name,P,bot,top,m):
 Q=[(x,y,bot) for x,y in P] + [(x,y,top) for x,y in P];N=len(P)
 b(name,m).add(Q,[(i,i+1,N+i+1,N+i) for i in range(N-1)])
def top(name,P,z,m):
 V=[Vector((x,y,z)) for x,y in P]
 self=b(name,m)
 for tri in tessellate_polygon([V]):
  q=[V[k] if isinstance(k,int) else k for k in tri]
  if (q[1]-q[0]).cross(q[2]-q[0]).z<0:q=q[::-1]
  self.add(q,[(0,1,2)])
# Geometry envelope follows aerial roof corners, shared triangle pixels are not themselves a surveyed boundary.
# Thin closed strips 30 cm behind public openings avoid representing a room or a route.
h=8.59
support('ExistingGradeExterior',outline,.78)
face_between('QuietSideAndRearOuterShell',outline[1:]+outline[:1],.725,h,base)
top('SealedLowRoofSilhouette',outline,h,roof)
top('BackingRoofShadow',outline,.805,stoneSide)
edge=[(x+(6.5-x)*.013,y+(12-y)*.013) for x,y in outline]
face_between('RoofCreamParapet',outline+[outline[0]],h-.10,h+.18,roof)
top('PlainRoofTopFace',edge,h+.183,roof)
b('OpaqueWallBehindAllPublicGlazing',base).box(.025,13.00,.46,.63,.78,h-.03)
def block(a,c,ye,z0,z1): b('MasonryBed',mortar,front).box(a,c,ye+.024,ye+.20,z0,z1)
def bricks(a,c,ye,z0,z1,f=.17,w=.70):
 block(a,c,ye,z0,z1)
 z=z0; row=0
 while z<z1-.025:
  za=z+.012;zb=min(z+f-.009,z1-.009);x=a-(.5*w if row%2 else 0)
  while x<c-.015 and za<zb:
   l,r=max(a+.008,x+.008),min(c-.008,x+w-.009)
   if r-l>.04:
    i=R.choices(range(4),[2,8,5,2])[0]
    b('BrickReflectance'+str(i),gray[i],front).box(l,r,ye-.008,ye+.035,za,zb)
   x+=w
  z+=f;row+=1
# Ground pale block, flanking masonry and sill head only where public photo confirms them.
bricks(.0,3.49,.04,.73,4.23,w=.54)
bricks(3.42,9.07,.29,.73,4.20,w=.58)
bricks(9.05,10.79,.04,.72,4.54,w=.55)
bricks(10.70,13.025,.04,.73,4.57,w=.62)
bricks(.0,3.62,.045,5.77,8.56,w=.58)
bricks(3.64,9.10,.37,5.74,8.38,w=.66)
bricks(9.09,13.02,.04,5.78,8.56,w=.65)
def panel(a,c,ye,z0,z1,offset=.10,step=.089):
 b('WoodWarmCladdingShadowBed',woodbase,front).box(a,c,ye+.028,ye+.105,z0,z1)
 for j in range(ceil((c-a)/step)):
  x=a+(j+.15)*step;X=min(x+.033,c-.005)
  if X-x<.011:continue
  q=.023 if j%8==0 else .022
  i=R.choices(range(5),[8,7,4,2,2])[0]
  V=[(x,ye+.031),(x+q*.20,ye+.005),(X-q*.20,ye+.005),(X,ye+.031)]
  b('CedarToneExtrudedPublicRibs'+str(i),wood[i],front).add([(u,v,z) for z in [z0,z1] for u,v in V],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
 # Exposed timber width, genuine cross-section and end cap, no patterned texture.
panel(.02,12.98,-.165,4.23,5.82)
panel(3.48,3.86,-.147,.77,8.58)
panel(8.99,9.34,-.111,4.14,8.58)
panel(9.35,10.08,-.09,5.74,8.58)
panel(12.69,12.99,-.09,.73,8.58)
b('ContinuousUndersideShadowCourse',woodbase,front).box(.025,12.98,-.148,.135,4.15,4.245)
def window(tag,a,c,ye,z0,z1,n,hori=(),tone=0):
 trim=b(tag+'MetalFrames',black,front);trim.box(a-.073,c+.073,ye-.035,ye+.065,z0-.06,z1+.06)
 for j in range(n):
  x=a+(c-a)*j/n;X=a+(c-a)*(j+1)/n
  E=[z0]+list(hori)+[z1]
  for k in range(len(E)-1):
   d0=E[k]+.036;d1=E[k+1]-.036
   i=(j+tone+(k%2))%5
   b(tag+'Panes'+str(i),glass[i],front).box(x+.04,X-.04,ye-.069,ye+.005,d0,d1)
window('LowLeftStreetGlazing',.61,3.35,-.047,1.07,3.84,4,(),1)
window('GroundOpaqueFrontDoorAndSidePanes',4.10,8.87,.18,.801,4.054,5,(3.43,),1)
window('TallRightStreetGlazing',10.83,12.65,-.070,.872,4.215,2,(2.89,),2)
window('UpperLeftStreetGlazing',.72,3.52,-.046,5.82,8.24,4,(7.70,),1)
window('UpperFrostedBalconyBackOnly',3.94,8.89,.12,5.81,8.19,5,(7.71,),2)
window('UpperRightStreetGlazing',10.14,12.60,-.059,5.77,8.43,3,(7.57,),2)
# Fixed guard reads as frosted rather than exposing the backing or suggesting a traversable upper area.
gRail=b('FrostedOuterBalustradeSealed',glassRail,front);F=b('SatinRailPins',silver,front)
for i in range(7):
 a=3.91+i*.726;b0=a+.692
 gRail.box(a,b0,-.151,-.119,5.827,6.873)
 F.box(a-.022,a+.015,-.195,-.107,5.79,6.98)
 for z in [6.02,6.65]:F.box(a-.032,a+.04,-.198,-.149,z,z+.045)
F.box(3.874,9.012,-.194,-.087,6.91,6.979)
# Plaque in the existing public photo, no secondary logo, names, banners or commercial labels.
x,y,z=6.376,-.200,5.22
b('PhotographedFacadeHanjaPlaque',plaque,front).box(4.02,8.73,y,y+.052,4.925,5.473)
font=bpy.data.fonts.load(os.getenv('YANGNAM_FONT','/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc'),check_existing=True)
d=bpy.data.curves.new('Public name plaque','FONT');d.font=font;d.body='陽南敬老福祉會館';d.align_x='CENTER';d.align_y='CENTER';d.resolution_u=5;d.extrude=.008
o=bpy.data.objects.new('YangnamResidentsHall_ObservedFacadePlaqueGlyphs',d);front.objects.link(o);o.data.materials.append(letter);bpy.context.view_layer.objects.active=o;o.select_set(True);bpy.ops.object.convert(target='MESH');o.select_set(False)
mx,my,_=o.dimensions
for q in o.data.vertices:
 u,v,w=q.co;q.co=(x+u*4.52/mx,y-.014-w,z+v*.43/my)
bpy.data.fonts.remove(font,do_unlink=True)
# The short externally photographed stair is geometric only. No rails/routes or public waypoints.
stepSamples=[]
for i,(xx0,xx1,y0,y1,z1) in enumerate([(3.24,9.99,-1.77,-1.36,.13),(3.25,9.99,-1.36,-1.01,.29),(3.25,9.99,-1.01,-.66,.44),(3.27,10.0,-.66,-.31,.60),(3.28,10.02,-.31,.22,.775)]):
 box=[(xx0,y0),(xx1,y0),(xx1,y1),(xx0,y1)]
 w=[1,.77,.54,.25,0][i]
 def topZ(x,y):return z1+.012+w*(grade(x,-1.77)+.101-.142)
 support('FixedPhotoStep'+str(i),box,lambda x,y:topZ(x,y)-.012)
 Nx=16
 V2=[(xx0+(xx1-xx0)*j/Nx,y,topZ(xx0+(xx1-xx0)*j/Nx,y)) for y in [y0,y1] for j in range(Nx+1)]
 b('FirstFacadeActualStairTreads',stone,ground).add(V2,[(j,j+1,Nx+2+j,Nx+1+j) for j in range(Nx)])
 for j in range(7):
  x0=xx0+(xx1-xx0)*(j+.5)/7;y0c=(y0+y1)*.5
  stepSamples.append([x0,y0c,topZ(x0,y0c)])
closure=[(x,z) for x,z in [(.95,2.2),(2.5,2.7),(4.3,1.8),(5.6,2.0),(7.1,1.9),(8.2,2.1),(10.4,2.1),(11.3,2.7),(2.8,6.3),(7.2,7.5),(11.5,7.7)]]
for n,(k,m,g) in B.items():k.mesh('YangnamResidentsHall_'+n,m,g)
for q in D['stage']:
 if q['kind']!='ground':continue
 ob=mesh('ExistingContext_'+q['name'],q['v'],q['f'],skyTerrain if q['kind']=='ground' else skyRoad,ctx,True)
 if q['kind']=='ground':
  me=ob.data;att=me.color_attributes.new(name='Existing linear imagery tint',type='FLOAT_COLOR',domain='POINT')
  for i,rgb in enumerate(q['cols']):att.data[i].color=(*rgb,1)
  me.normals_split_custom_set_from_vertices(q['normals'])
  nt=skyTerrain.node_tree; node=nt.nodes.new('ShaderNodeVertexColor');node.layer_name=att.name
  nt.links.new(node.outputs['Color'],nt.nodes.get('Principled BSDF').inputs['Base Color'])
def camera(n,p,t,l):
 d=bpy.data.cameras.new(n);o=bpy.data.objects.new(n,d);rig.objects.link(o);o.location=p;o.rotation_euler=(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler();d.lens=l;d.clip_end=1200;return o
shots=[('facade',(6.8,-19.5,3.9),(6.8,.7,4.4),38),('ribs',(15.6,-12.5,5.4),(6.65,1.72,4.7),37)]
cams=[(n,camera(n,p,t,l)) for n,p,t,l in shots]
sun=bpy.data.lights.new('Clear afternoon sun','SUN');o=bpy.data.objects.new(sun.name,sun);rig.objects.link(o);sun.energy=3.4;sun.angle=.15;o.rotation_euler=(.40,-.63,-.41)
scene.world=bpy.data.worlds.new('Exterior cool sky');scene.world.use_nodes=True;a=scene.world.node_tree.nodes['Background'];a.inputs[0].default_value=(.688,.796,.99,1);a.inputs[1].default_value=.76
scene.render.engine='CYCLES';scene.cycles.samples=48;scene.cycles.use_denoising=False
scene.render.resolution_x=1450;scene.render.resolution_y=960;scene.render.resolution_percentage=100;scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=94;scene.camera=cams[0][1]
bpy.ops.wm.save_as_mainfile(filepath=str((out/'yangnam-residents-hall-exterior.blend').resolve()),compress=True)
for n,k in ([] if '--mesh-only' in args else cams):
 scene.camera=k;scene.render.filepath=str((out/f'yangnam-residents-hall-{n}.jpg').resolve());bpy.ops.render.render(write_still=True)
for o in [*ctx.objects,*rig.objects]:bpy.data.objects.remove(o,do_unlink=True)
ANCHOR=D['anchor'];origin=bpy.data.objects.new('YangnamResidentsHall_WorldOriginMetersToKilometers',None);unit.objects.link(origin)
origin.matrix_world=Matrix.Translation(Vector((ANCHOR[0]/1000,ANCHOR[1]/1000,Z/1000))) @ Matrix.Rotation(YAW,4,'Z') @ Matrix.Scale(.001,4)
for ob in [*scene.objects]:
 if ob.type=='MESH':
  m=ob.matrix_basis.copy();ob.parent=origin;ob.matrix_parent_inverse=Matrix.Identity(4);ob.matrix_basis=m
bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=str((out/'yangnam-residents-hall-exterior-city.blend').resolve()),compress=True)
bpy.ops.export_scene.gltf(filepath=str((out/'yangnam-residents-hall-exterior-raw.glb').resolve()),export_format='GLB',export_cameras=False,export_lights=False)
def W(x,y,z):return [(ANCHOR[0]+C0*x-S0*y)/1000,(Z+z)/1000,-(ANCHOR[1]+S0*x+C0*y)/1000]
json.dump(dict(name='양남면주민회관 · 하서리 공개 정면',anchorWgs84=D['facadeAnchorWgs84'],addressListingPin=D['addressListingPin'],osmWay=D['osmWay'],anchorWorld=W(0,0,0),anchorMeters=[*ANCHOR,Z],yaw=YAW,shots=[dict(id=n,camera=W(*p),target=W(*t)) for n,p,t,l in shots],foundationSamples=foot,stepSamples=stepSamples,wallSections=closure,outlineLocal=outline,osmRoads=D["osmRoads"],apronSamples=[],existingHits=D['otherHits'],groundCuts=[],routeAdded=False,interiorAdded=False),open(out/'yangnam-residents-hall-placement.json','w'),ensure_ascii=False,separators=(',',':'))
