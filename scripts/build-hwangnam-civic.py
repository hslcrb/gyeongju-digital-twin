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
unit=coll('01 · 2024년 황남동 행정복지센터 외관');front=coll('02 · 목재와 창호');ground=coll('03 · 실제 도심 지면에 붙는 앞뜰');ctx=coll('04 · 기존 경주 지면 · 렌더 대조만');rig=coll('05 · 실제 Cycles 사진 각도')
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
def material(n,rgb,rough=.76,bump=None):return mat(n,rgb,rough,0,bump)
stone=material('Cool ivory lilac granite rainscreen',(.53,.516,.505),.84,(20,.2,.012))
stone2=material('Fine lavender granite panels',(.41,.389,.40),.84,(24,.22,.016))
joint=material('Recessed grey granite panel lines',(.262,.246,.255))
trim=material('Warm off-white trim',(.65,.63,.58),.78)
wood=material('Photo observed exposed honey wood uprights',(.392,.233,.107),.73,(20,.22,.010))
wood2=material('Deep shaded wood roof fascia',(.193,.121,.073),.83)
pane=material('Opaque exterior faint blue window facing',(.051,.105,.129),.32)
pane2=material('Opaque exterior deep shaded grey window facing',(.036,.067,.079),.33)
mull=material('Powder coated stone-grey window frame',(.248,.278,.276),.63)
roofbase=material('Slate grey continuous clay supporting sheet',(.059,.064,.074),.79,(17,.21,.012))
til1=material('Curved graphite grey clay tiles',(.086,.096,.116),.74,(21,.19,.009))
til2=material('Soft variations of slate clay tiles',(.108,.118,.133),.74,(21,.19,.008))
ridge=material('Charcoal raised ridge caps',(.049,.054,.061),.88)
terra=[material('Muted terrace brick '+str(i),c,.92,(23,.18,.025)) for i,c in enumerate([(.38,.221,.163),(.41,.232,.174),(.45,.263,.195),(.423,.249,.183)])]
road=material('Existing rendered civic road context only',(.113,.118,.12),.93)
earth=material('Existing rendered city terrain only',(.217,.24,.17),.94,(3,.24,.034))
edge=material('Pale granite terrace edging',(.54,.529,.482),.93,(20,.18,.016))
G0=next(a for a in D['stage'] if a['kind']=='ground');G=BVHTree.FromPolygons([Vector(v) for v in G0['v']],G0['f'],all_triangles=True)
def GRADE(x,y):
 hit=G.ray_cast(Vector((x,y,50)),Vector((0,0,-1)))[0]
 if hit is None:raise RuntimeError((x,y))
 return hit.z
B={}
def b(n,m,g=unit):
 if n not in B:B[n]=(Batch(),m,g)
 return B[n][0]
def shape(label,xa,xb,ya,yb,top):
 q=[(x,y) for x,y in ((xa,ya),(xb,ya),(xb,yb),(xa,yb))]
 P=[]
 for i in range(4):
  a,c=q[i],q[(i+1)%4];N=ceil(dist(a,c)/.55)
  P.extend((a[0]+(c[0]-a[0])*k/N,a[1]+(c[1]-a[1])*k/N) for k in range(N))
 F=[(x,y,GRADE(x,y)-.16) for x,y in P];foot.extend(F);N=len(P)
 base=F+[(x,y,.38) for x,y in P]
 b(label+'_GroundedFineStoneFoundation',stone2,ground).add(base,[(i,(i+1)%N,(i+1)%N+N,i+N) for i in range(N)]+[tuple(range(N,2*N))])
 b(label+'_OpaqueCoreNoInterior',stone2).box(xa,xb,ya,yb,.35,top)
def facade(label,x0,x1,y0,y1,faces,down,up,pattern):
 # Segmented rainscreen with recessed opaque standing panels; no internal meshes.
 for face,N in faces.items():
  w=x1-x0 if face in 'SN' else y1-y0
  def xy(a,v):
   if face=='S':return (x0+a,y0-v)
   if face=='N':return (x0+a,y1+v)
   if face=='W':return (x0-v,y0+a)
   return (x1+v,y0+a)
  def pos(a,c,v,d,z0,z1):
   A=(xy(a,v),xy(c,d))
   return (*sorted((A[0][0],A[1][0])),*sorted((A[0][1],A[1][1])),z0,z1)
  span=w/N
  for i in range(N):
   a,c=i*span,(i+1)*span
   k=pattern(face,i)
   if k=='solid':
    for j in range(4):
     l=down+(up-down)*j/4;u=down+(up-down)*(j+1)/4
     for seg in range(max(1,round(span/1.15))):
      q=a+seg*span/max(1,round(span/1.15));r=a+(seg+1)*span/max(1,round(span/1.15))
      b('RoseGreyStonePanelCourse',stone).box(*pos(q+.004,r-.004,.008,.044,l+.006,u-.006))
    continue
   post=.20 if k=='wood' else .25
   low=down+(.48 if k=='wood' else .53);high=up-.33
   if k=='door':low=down+.03
   b('StoneAtGlazedBay',stone).box(*pos(a+.02,c-.02,0,.034,down,low))
   b('StoneWindowLintel',stone).box(*pos(a+.015,c-.015,0,.037,high,up))
   b('OpaqueBlueGrayExteriorOnly',pane if i%3 else pane2,front).box(*pos(a+post,c-post,.016,.037,low,high))
   for j in range(3):
    q=a+post+j*(span-2*post)/2;b('SlateThinWindowMullions',mull,front).box(*pos(q-.025,q+.026,.034,.069,low,high))
   for z in (low,high,low+(high-low)*.72):
    b('SlateThinWindowMullions',mull,front).box(*pos(a+post-.025,c-post+.026,.034,.069,z-.019,z+.019))
   postmat=wood if k=='wood' else trim
   for q in (a+.06,c-.06):
    b('ExposedGingerTimberUprights' if k=='wood' else 'PaleMasonryWindowPiers',postmat,front).box(*pos(q-.061,q+.061,.028,.16,down,up))
  for z in (down+.05,up-.02):
   b('CutStoneFloorBelt',trim,front).box(*pos(-.04,w+.04,.035,.14,z-.051,z+.042))
foot=[]
# Main ㄱ-shaped volume: the western body and a cross-facing north return. Lower east hall stays visually distinct.
shape('WestMain',-12.62,-3.65,-6.82,12.1,6.32)
shape('NorthReturn',-3.65,6.35,4.37,12.10,6.32)
shape('EastLowHall',2.05,14.95,-3.75,4.18,3.22)
facade('WestMain',-12.62,-3.65,-6.82,12.10,{'S':3,'E':7,'W':7,'N':3},.38,3.04,lambda f,i: 'solid' if f in 'WN' or (f=='E' and i==0) else 'door' if f=='E' and i==2 else 'win')
facade('NorthReturn',-3.65,6.35,4.37,12.10,{'S':4,'E':3,'N':4},.38,3.04,lambda f,i:'win' if f=='S' else 'solid')
facade('WestMain',-12.62,-3.65,-6.82,12.10,{'S':3,'E':8,'W':7,'N':3},3.62,6.13,lambda f,i:'wood' if f in 'ES' or (f=='W' and i<3) else 'solid')
facade('NorthReturn',-3.65,6.35,4.37,12.10,{'S':4,'E':4,'N':4},3.62,6.13,lambda f,i:'wood' if f in 'SE' else 'solid')
facade('EastHall',2.05,14.95,-3.75,4.18,{'S':5,'E':3,'N':5,'W':3},.36,3.17,lambda f,i:'door' if f=='S' and i==2 else 'win' if f in 'SE' else 'solid')
# Cantilever edge and the white balustrade seen from the south street; parapet is architectural geometry.
for xa,xb,ya,yb in [(-13.13,-3.22,-7.37,-6.70),(-4.24,-2.98,-6.8,4.49),(-3.69,6.91,3.79,4.5),(6.34,6.96,4.37,12.16)]:
 B0=b('CantileverWarmIvorySlab',trim,front);B0.box(xa,xb,ya,yb,3.04,3.37)
 B0.box(xa,xb,ya,yb,3.38,3.46);B0.box(xa,xb,ya,yb,3.92,4.025)
 if xb-xa>yb-ya:
  for i in range(ceil((xb-xa)/.6)+1):
   x=xa+(xb-xa)*i/ceil((xb-xa)/.6); y=(ya+yb)/2
   b('WhiteExteriorSquareBalusters',trim,front).box(x-.071,x+.071,y-.125,y+.125,3.44,3.925)
 else:
  for i in range(ceil((yb-ya)/.6)+1):
   x=(xa+xb)/2;y=ya+(yb-ya)*i/ceil((yb-ya)/.6)
   b('WhiteExteriorSquareBalusters',trim,front).box(x-.125,x+.125,y-.071,y+.071,3.44,3.925)
# Hipped-gable roofs: continuously curved sheet, real raised tile rows and hip/ridge cylinders.
roofSamples=[]
def tube(mesh,pts,r,ns=7):
 V=[]
 for i,P in enumerate(pts):
  a,b=Vector(pts[max(0,i-1)]),Vector(pts[min(len(pts)-1,i+1)]);dr=(b-a).normalized();s=dr.cross(Vector((0,0,1))).normalized()
  if s.length<.1:s=dr.cross(Vector((1,0,0))).normalized()
  q=dr.cross(s).normalized()
  V.extend(Vector(P)+s*r*cos(j*tau/ns)+q*r*sin(j*tau/ns) for j in range(ns))
 mesh.add(V,[(i*ns+j,i*ns+(j+1)%ns,(i+1)*ns+(j+1)%ns,(i+1)*ns+j) for i in range(len(pts)-1) for j in range(ns)]+[tuple(reversed(range(ns))),tuple((len(pts)-1)*ns+j for j in range(ns))])
def roof(label,cx,cy,half,dep,ze,rise,hip=.81,rot=0,density=.225):
 C,S=cos(rot),sin(rot)
 def W(x,y,z):return (cx+C*x-S*y,cy+S*x+C*y,z)
 def p(s,t,k):
  rr=half-hip*(1-t);et=abs(k)**8
  return W(k*rr,s*t*dep,ze+rise*(1-t)**1.53+.37*et*t**2+.19*et*(1-t))
 rb=b(label+'_HippedGableCurvedCeramic',roofbase);fa=b(label+'_OpenEaveDarkFascia',wood2);R0=b(label+'_RaisedRidgeAndHip',ridge)
 for s in (-1,1):
  N=22;M=34
  V=[p(s,j/N,-1+2*i/M) for j in range(N+1) for i in range(M+1)]
  f=[(j*(M+1)+i,j*(M+1)+i+1,(j+1)*(M+1)+i+1,(j+1)*(M+1)+i) for j in range(N) for i in range(M)]
  rb.add(V,f if s==1 else [tuple(reversed(q)) for q in f])
  for i in range(ceil(2*half/density)+1):
   K=-1+2*i/ceil(2*half/density)
   T=[p(s,j/10,K) for j in range(11)]
   tube(b(label+('_OverlappingTilesCoolA' if (i%5 in [0,4]) else '_OverlappingTilesCoolB'),til2 if i%5 in [0,4] else til1),[(x,y,z+.012) for x,y,z in T],density*.27,5)
  for t in [.19,.38,.56,.74,.93]:
   tube(fa,[p(s,t,-1+2*j/38) for j in range(39)],.025,5)
  for k in (-1,1):
   tube(R0,[p(s,j/20,k) for j in range(21)],.088,9)
  tube(fa,[p(s,1,-1+2*j/30) for j in range(31)],.074,8)
 for k in (-1,1):
  # Closed painted plaster gable; terminal ends never expose an interior.
  E=[p(-1,j/16,k) for j in range(16,0,-1)]+[p(1,j/16,k) for j in range(17)]
  Z=[W(k*half,-dep,ze-.27),W(k*half,dep,ze-.27)]
  for i in range(len(E)-1):
   V=[E[i],E[i+1],(E[i+1][0],E[i+1][1],ze-.26),(E[i][0],E[i][1],ze-.26)]
   b(label+'_ClosedIvoryGableInfill',trim).add(V,[(0,1,2,3)] if k<0 else [(3,2,1,0)])
 tube(R0,[p(1,0,-1+2*j/32) for j in range(33)],.113,10)
 roofSamples.append([label,cx,cy,ze+rise])
roof('WestMainClayRoof',-8.19,2.67,10.23,5.07,6.23,2.11,.86,pi/2)
roof('NorthReturnClayRoof',.95,8.16,5.92,4.45,6.26,1.86,.63)
roof('EastAnnexClayRoof',8.52,.19,7.13,4.52,3.20,2.04,.77)
roof('SmallFrontPorchClayRoof',-2.98,-.67,2.52,1.63,2.84,.71,.31,pi/2,.167)
# Narrow public-visible porch canopy and east annex white projecting signboard; no invented text.
b('VisiblePorchExteriorPiers',trim,front).box(-2.17,-1.98,-2.45,-2.18,.40,2.98)
b('VisiblePorchExteriorPiers',trim,front).box(-2.17,-1.98,1.0,1.25,.40,2.98)
b('EastHallWhiteProjectingHeader',trim,front).box(6.63,10.38,-4.16,-3.73,2.48,3.00)
# Close grounded brick forecourt in the real gap, not a routing surface.
V=[];F=[];apron=[];pitches=40;rows=31
for j in range(rows+1):
 y=-15.5+(j/rows)*19.08
 for i in range(pitches+1):
  x=-10.85+(i/pitches)*25.69;w=min(i,j,pitches-i,rows-j);dz=.041 if w else -.026
  V.append((x,y,GRADE(x,y)+dz));apron.append([x,y,GRADE(x,y),dz])
for j in range(rows):
 for i in range(pitches):
  a=j*(pitches+1)+i;F.append((a,a+1,a+pitches+2,a+pitches+1))
mesh('PhotoGroundedBrickForecourtSheet',V,F,terra[1],ground)
# Monochrome sub-metre rows form visible brick coursing, with larger seams around the forecourt.
for j in range(73):
 y=-15.0+j*.24
 for i in range(64):
  x=-10.43+i*.385+(j%2)*.1925
  if x>14.4:continue
  if (x<-3.65 and y>-6.7) or (x>2.05 and y>-3.7):continue
  q=[(x,y),(x+.373,y),(x+.373,y+.229),(x,y+.229)]
  k=R.choices([0,1,2,3],[12,50,12,26])[0]
  V=[(x,y,GRADE(x,y)+.045+R.random()*.004) for x,y in q]
  b('TerracottaPaverCourse_'+str(k),terra[k],ground).add(V,[(0,1,2,3)])
for x0,y0,x1,y1 in [(-10.90,-15.31,14.85,-15.31),(14.81,-15.31,14.81,-4.38)]:
 for j in range(ceil(hypot(x1-x0,y1-y0)/.79)):
  L=ceil(hypot(x1-x0,y1-y0)/.79);a=j/L;c=(j+1)/L
  P=(x0+(x1-x0)*a,y0+(y1-y0)*a);Q=(x0+(x1-x0)*c,y0+(y1-y0)*c)
  b('ForecourtPhotoVisiblePaleEdging',edge,ground).beam((*P,GRADE(*P)+.095),(*Q,GRADE(*Q)+.095),.17,.128)
for i,(n,(BA,M,G1)) in enumerate(B.items()): BA.mesh('HwangnamCivic_'+n,M,G1)
# Existing ground, road and neighboring building meshes are render-only; never exported again.
for q in D['stage']:
 M={'ground':earth,'road':road,'proxy':stone2}[q['kind']]
 mesh('ExistingContext_'+q['name'],q['v'],q['f'],M,ctx,q['kind']=='ground')
def camera(n,p,t,lens):
 d=bpy.data.cameras.new(n);o=bpy.data.objects.new(n,d);rig.objects.link(o);o.location=p;o.rotation_euler=(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler();d.lens=lens;d.clip_end=350
 return o
shots=[('street',(24,-36,6.55),(0,.0,3.4),38),('roof',(22,-33,17.2),(.7,.3,2.9),36)]
cams=[(n,camera(n,p,t,l)) for n,p,t,l in shots]
l=bpy.data.lights.new('Afternoon sun','SUN');o=bpy.data.objects.new(l.name,l);rig.objects.link(o);l.energy=3.0;l.angle=.123;o.rotation_euler=(.49,-.55,-.25)
scene.world=bpy.data.worlds.new('Soft cool sky');scene.world.use_nodes=True;q=scene.world.node_tree.nodes['Background'];q.inputs[0].default_value=(.60,.74,.94,1);q.inputs[1].default_value=.73
scene.render.engine='CYCLES';scene.cycles.samples=36;scene.cycles.use_denoising=False
scene.render.resolution_x=1450;scene.render.resolution_y=960;scene.render.resolution_percentage=100;scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=94
scene.camera=cams[0][1]
bpy.ops.wm.save_as_mainfile(filepath=str((out/'hwangnam-civic-exterior.blend').resolve()),compress=True)
for n,k in ([] if '--mesh-only' in args else cams):
 scene.camera=k;scene.render.filepath=str((out/f'hwangnam-civic-{n}.jpg').resolve());bpy.ops.render.render(write_still=True)
for o in [*ctx.objects,*rig.objects]:bpy.data.objects.remove(o,do_unlink=True)
origin=bpy.data.objects.new('HwangnamCivic_WorldOriginMetersToKilometers',None);unit.objects.link(origin)
origin.matrix_world=Matrix.Translation(Vector((A[0]/1000,A[1]/1000,Z/1000))) @ Matrix.Rotation(YAW,4,'Z') @ Matrix.Scale(.001,4)
for ob in [*scene.objects]:
 if ob.type=='MESH':
  m=ob.matrix_basis.copy();ob.parent=origin;ob.matrix_parent_inverse=Matrix.Identity(4);ob.matrix_basis=m
bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=str((out/'hwangnam-civic-exterior-city.blend').resolve()),compress=True)
bpy.ops.export_scene.gltf(filepath=str((out/'hwangnam-civic-exterior-raw.glb').resolve()),export_format='GLB',export_cameras=False,export_lights=False)
def W0(x,y,z):return [(A[0]+C0*x-S0*y)/1000,(Z+z)/1000,-(A[1]+S0*x+C0*y)/1000]
json.dump(dict(name='황남동행정복지센터 · 2024년 신축 공개 정면',anchorWgs84=D['facadeAnchorWgs84'],officialMarkerWgs84=[35.8332749,129.205427],anchorWorld=W0(0,0,0),anchorMeters=[*A,Z],yaw=YAW,shots=[dict(id=n,camera=W0(*p),target=W0(*t)) for n,p,t,l in shots],foundationSamples=foot,forecourtSamples=apron,roofSamples=roofSamples,existingIntersection=D['otherHits'],replaceProxies=False,groundCuts=[],routeAdded=False,interiorAdded=False),open(out/'hwangnam-civic-placement.json','w'),ensure_ascii=False,separators=(',',':'))
