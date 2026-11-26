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
unit=coll('01 · 외동공설시장 공개 막지붕');front=coll('02 · 보이는 전면 트러스와 기둥');ground=coll('03 · 지역 DSM 기존 접지');ctx=coll('04 · 기존 경주 지면 · 렌더 대조만');rig=coll('05 · 실제 Cycles 사진 각도')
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
cream=mat('Membrane ivory exterior',(.76,.762,.734),.62,.03,(41,.09,.006))
shade=mat('Ivory shadow soffit',(.59,.592,.538),.67,.05)
frame=mat('Powder coated steel frame',(.625,.636,.604),.57,.25)
mull=mat('Dull silver standing seam',(.558,.585,.572),.71,.16)
socket=mat('Concrete pilaster foot',(.47,.465,.424),.87)
ring=mat('Raised central dome shadow gap',(.366,.380,.351),.79,.15)
skyTerrain=mat('Regional context only',(.24,.255,.18),.94,0,(3,.24,.08))
skyRoad=mat('Existing road context only',(.12,.123,.120),.89)
B={}
def b(n,m,g=unit):
 if n not in B:B[n]=(Batch(),m,g)
 return B[n][0]
def cyl(n,x,y,z0,z1,r0,r1,m,sides=24):
 V=[(x+r*cos(2*pi*i/sides),y+r*sin(2*pi*i/sides),z) for z,r in [(z0,r0),(z1,r1)] for i in range(sides)]
 b(n,m,front).add(V,[tuple(reversed(range(sides))),tuple(range(sides,2*sides))]+[(i,(i+1)%sides,(i+1)%sides+sides,i+sides) for i in range(sides)])
def frontY(x):
 pts=[(0,0),(14.19,-1.52),(17.45,-1.18),(22.68,7.16),(32.54,8.57),(42.07,9.09)]
 for a,c in zip(pts,pts[1:]):
  if x<=c[0]:return a[1]+(c[1]-a[1])*(x-a[0])/(c[0]-a[0])
 return pts[-1][1]
def backY(s):return 28.72+2.43*s
def point(s,t):
 xf=42.07*s; yf=frontY(xf)
 xb=5.51+33.05*s
 return xf*(1-t)+xb*t,yf*(1-t)+backY(s)*t
def skin(s,t):
 x,y=point(s,t)
 return (x,y,7.1+1.8*sin(pi*t)**.9+1.15*sin(pi*s)**1.22+.90*s+.53*t)
# The low bevel lip and shadow gap are real surfaces, not a white block.
ss=sorted(set([i/48 for i in range(49)]+[p/42.07 for p in [14.19,17.45,22.68,32.54]]));tt=[i/36 for i in range(37)]
nv=len(ss);nt=len(tt); vo=[skin(s,t) for t in tt for s in ss]; vb=[(x,y,z-.18) for x,y,z in vo]
fq=[(i+j*nv,i+1+j*nv,i+1+(j+1)*nv,i+(j+1)*nv) for j in range(nt-1) for i in range(nv-1)]
mesh('OedongMarket_WhiteNotchedOuterMembrane',vo,fq,cream,smooth=True)
mesh('OedongMarket_OpaqueShadowSoffit',vb,[tuple(reversed(q)) for q in fq],shade,smooth=True)
Bnd=list(range(nv))+[j*nv+nv-1 for j in range(1,nt)]+[(nt-1)*nv+i for i in reversed(range(nv-1))]+[j*nv for j in reversed(range(1,nt-1))]
for j,k in zip(Bnd,Bnd[1:]+Bnd[:1]):
 b('SolidThinLipOfWeatherHood',frame,front).add([vo[j],vo[k],vb[k],vb[j]],[(0,1,2,3)])
def lower(s,t,v=.2):x,y,z=skin(s,t);return x,y,z-v
truss=b('VisibleStreetFrontSteelSpaceTruss',frame,front)
for j in range(28):
 sa,sb=j/28,(j+1)/28; L0=lower(sa,.053,1.52); L1=lower(sb,.053,1.52); T0=lower(sa,.037,.39);T1=lower(sb,.037,.39)
 truss.beam(L0,L1,.146,.162);truss.beam(T0,T1,.122,.127)
 truss.beam((L0 if j%2==0 else T0),(T1 if j%2==0 else L1),.096,.096)
 if j%2==0:truss.beam(L0,T0,.08,.08)
for s in [.064,.247,.412,.58,.745,.911]:
 for j in range(12):
  ta,tb=.06+j*.072,.06+(j+1)*.072
  truss.beam(lower(s,ta,.59),lower(s,tb,.59),.111,.116)
  if j<=5:truss.beam(lower(s,ta,.59),lower(s,tb,1.17),.073,.078)
  if j%2 and j<=5:truss.beam(lower(s,ta,1.17),lower(s,tb,1.17),.106,.106)
for j in [3,9,15,20]:
 for k in range(18):
  a=skin(j/24,k/18);c=skin(j/24,(k+1)/18)
  b('StandingSeamOnMembrane',mull,front).beam((a[0],a[1],a[2]+.025),(c[0],c[1],c[2]+.025),.039,.037)
foot=[]; contacts=[]
# The visible frontage posts sit on terrain. Rear supports are neutral structural massing, not an interior reconstruction.
for i,(s,t) in enumerate([(.064,.075),(.247,.075),(.412,.075),(.745,.075),(.945,.075),(.097,.91),(.475,.91),(.884,.91)]):
 x,y,z=skin(s,t);r=.206 if i<5 else .19
 lo=[];contacts.append([x,y,z])
 for j in range(24):
  c,s=cos(2*pi*j/24),sin(2*pi*j/24);u,v=x+.32*c,y+.32*s
  lo.append((u,v,grade(u,v)-.16))
 foot.extend(lo)
 hi=[(u,v,grade(x,y)+.37) for u,v,h in lo]
 F=[(j,(j+1)%24,(j+1)%24+24,j+24) for j in range(24)]+[tuple(range(24,48))]
 b('GroundedExteriorVisiblePostPads',socket,ground).add(lo+hi,F)
 cyl('VisibleColumnCores',x,y,grade(x,y)+.23,z-.40,r*.93,r,frame)
 cyl('VisibleColumnCaps',x,y,z-.61,z-.128,r+.059,r+.042,frame)
# The photo shows the raised circular clerestory above the outer membrane, not a painted dot.
cx,cy,base=skin(.478,.578); rx,ry=6.0,5.15; N=72
def oval(a,r,z):return cx+rx*r*cos(a),cy+ry*r*sin(a),z
v=[];f=[]
for j in range(11):
 r=(j+1)/11.;h=base+.50+1.60*(1-r*r)**1.30
 v.extend(oval(2*pi*i/N,r,h) for i in range(N))
for j in range(10):
 for i in range(N):
  k=(i+1)%N; f.append((i+j*N,i+(j+1)*N,k+(j+1)*N,k+j*N))
v.append((cx,cy,base+2.105))
f += [(len(v)-1,i,(i+1)%N) for i in range(N)]
mesh('OedongMarket_RaisedCircularClerestoryCap',v,f,cream,unit,True)
V=[oval(2*pi*i/N,1.0,z) for z in [base-.94,base+.50] for i in range(N)]
mesh('OedongMarket_ClerestoryDeepShadowRing',V,[(i,(i+1)%N,(i+1)%N+N,i+N) for i in range(N)],ring,front,True)
for i in range(36):
 a=2*pi*i/36
 b('RepeatedClerestoryExteriorRibs',frame,front).beam(oval(a,1.001,base-.52),oval(a,1.001,base+.49),.043,.043)
roofSamples=[list(skin(s,t)) for s,t in [(.03,.08),(.31,.14),(.61,.26),(.91,.38),(.28,.63),(.86,.92),(.15,.92)]]
lanternSamples=[[cx,cy,base+2.105],[cx-2,cy,base+1.99],[cx+3,cy,base+1.8],[cx,cy+3.2,base+1.76]]
ap=[]
for n,(k,m,g) in B.items():k.mesh('OedongMarket_'+n,m,g)
for q in D['stage']:
 ob=mesh('ExistingContext_'+q['name'],q['v'],q['f'],skyTerrain if q['kind']=='ground' else skyRoad,ctx,True)
 if q['kind']=='ground':
  me=ob.data;att=me.color_attributes.new(name='Existing linear imagery tint',type='FLOAT_COLOR',domain='POINT')
  for i,rgb in enumerate(q['cols']):att.data[i].color=(*rgb,1)
  me.normals_split_custom_set_from_vertices(q['normals'])
  nt=skyTerrain.node_tree; node=nt.nodes.new('ShaderNodeVertexColor');node.layer_name=att.name
  nt.links.new(node.outputs['Color'],nt.nodes.get('Principled BSDF').inputs['Base Color'])
def camera(n,p,t,l):
 d=bpy.data.cameras.new(n);o=bpy.data.objects.new(n,d);rig.objects.link(o);o.location=p;o.rotation_euler=(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler();d.lens=l;d.clip_end=1200;return o
shots=[('canopy', (19,-34,7.0),(20,11,5.6),30), ('lantern',(50,-17,18.8),(21,14,7.75),30)]
cams=[(n,camera(n,p,t,l)) for n,p,t,l in shots]
sun=bpy.data.lights.new('Clear afternoon sun','SUN');o=bpy.data.objects.new(sun.name,sun);rig.objects.link(o);sun.energy=3.4;sun.angle=.15;o.rotation_euler=(.40,-.63,-.41)
scene.world=bpy.data.worlds.new('Exterior cool sky');scene.world.use_nodes=True;a=scene.world.node_tree.nodes['Background'];a.inputs[0].default_value=(.688,.796,.99,1);a.inputs[1].default_value=.76
scene.render.engine='CYCLES';scene.cycles.samples=48;scene.cycles.use_denoising=False
scene.render.resolution_x=1450;scene.render.resolution_y=960;scene.render.resolution_percentage=100;scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=94;scene.camera=cams[0][1]
bpy.ops.wm.save_as_mainfile(filepath=str((out/'oedong-market-exterior.blend').resolve()),compress=True)
for n,k in ([] if '--mesh-only' in args else cams):
 scene.camera=k;scene.render.filepath=str((out/f'oedong-market-{n}.jpg').resolve());bpy.ops.render.render(write_still=True)
for o in [*ctx.objects,*rig.objects]:bpy.data.objects.remove(o,do_unlink=True)
ANCHOR=D['anchor'];origin=bpy.data.objects.new('OedongMarket_WorldOriginMetersToKilometers',None);unit.objects.link(origin)
origin.matrix_world=Matrix.Translation(Vector((ANCHOR[0]/1000,ANCHOR[1]/1000,Z/1000))) @ Matrix.Rotation(YAW,4,'Z') @ Matrix.Scale(.001,4)
for ob in [*scene.objects]:
 if ob.type=='MESH':
  m=ob.matrix_basis.copy();ob.parent=origin;ob.matrix_parent_inverse=Matrix.Identity(4);ob.matrix_basis=m
bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=str((out/'oedong-market-exterior-city.blend').resolve()),compress=True)
bpy.ops.export_scene.gltf(filepath=str((out/'oedong-market-exterior-raw.glb').resolve()),export_format='GLB',export_cameras=False,export_lights=False)
def W(x,y,z):return [(ANCHOR[0]+C0*x-S0*y)/1000,(Z+z)/1000,-(ANCHOR[1]+S0*x+C0*y)/1000]
json.dump(dict(name='외동공설시장 · 입실리 공개 장옥',anchorWgs84=D['facadeAnchorWgs84'],officialBranchPin=D['officialCampusMarker'],osmWay=D['osmWay'],anchorWorld=W(0,0,0),anchorMeters=[*ANCHOR,Z],yaw=YAW,shots=[dict(id=n,camera=W(*p),target=W(*t)) for n,p,t,l in shots],foundationSamples=foot,postRoofContacts=contacts,apronSamples=ap,osmRoads=D["osmRoads"],surfaceSamples=roofSamples,lanternSamples=lanternSamples,existingHits=D['otherHits'],groundCuts=[],routeAdded=False,interiorAdded=False),open(out/'oedong-market-placement.json','w'),ensure_ascii=False,separators=(',',':'))
