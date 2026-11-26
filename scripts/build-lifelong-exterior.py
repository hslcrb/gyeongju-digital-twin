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
unit=coll('01 · 북성로 평생학습가족관 외관');front=coll('02 · 목재와 창호');ground=coll('03 · 실제 도심 지면에 붙는 앞뜰');ctx=coll('04 · 기존 경주 지면 · 렌더 대조만');rig=coll('05 · 실제 Cycles 사진 각도')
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
plaster=material('Warm alabaster columns and beams',(.66,.615,.526),.78,(17,.21,.015))
brick=material('Muted rose clay facade',(.401,.267,.222),.88,(24,.22,.012))
mortar=material('Lighter narrow masonry joints',(.456,.381,.331),.88)
clay=material('Soft brownish red window surrounds',(.277,.159,.121),.82)
lake=material('Blue grey optical exterior panes',(.069,.119,.146),.37)
gold=material('Pale bronze exterior main window trim',(.483,.338,.153),.68)
gran=material('Fine warm grey exterior granite',(.47,.442,.405),.86,(18,.14,.012))
roofbase.diffuse_color=(.072,.077,.086,1);til1.diffuse_color=(.076,.089,.111,1)
# Rounded pale structural exterior portico columns. Solid windows and stone behind the covered exterior edge.
def cyl(B,x,y,z0,z1,r0,r1,n=14):
 v=[(x+r*cos(t*tau/n),y+r*sin(t*tau/n),z) for z,r in ((z0,r0),(z1,r1)) for t in range(n)]
 B.add(v,[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]+[tuple(reversed(range(n))),tuple(range(n,2*n))])
def col(x,y):
 bb=b('PaleTaperedPorticoColumns',plaster,front);t=GRADE(x,y)
 cyl(bb,x,y,t-.08,.45,.526,.526,12);cyl(bb,x,y,.43,3.22,.397,.338,14);cyl(bb,x,y,3.13,3.34,.425,.454,14)
 cyl(bb,x,y,3.81,7.08,.355,.293,14);cyl(bb,x,y,6.96,7.19,.373,.415,14)
 foot.append([x,y,t-.08])
def rails(x0,y0,x1,y1):
 D=hypot(x1-x0,y1-y0); N=ceil(D/.45)
 def p(j,z):return (x0+j*(x1-x0)/N,y0+j*(y1-y0)/N,z)
 B0=b('LayeredIvoryTerraceRail',plaster,front)
 for z,t in [(3.95,.12),(4.78,.145)]:B0.beam(p(0,z),p(N,z),.228,t)
 for j in range(1,N):
  x,y,_=p(j,0);B0.box(x-.060,x+.060,y-.063,y+.063,3.98,4.737)
 for j in range(0,N+1,max(1,round(N/5))):
  x,y,_=p(j,0);B0.box(x-.111,x+.111,y-.111,y+.111,3.80,4.88)
def faced(X0,X1,Y0,Y1,faces,skip):
 for key,n in faces.items():
  L=X1-X0 if key in 'NS' else Y1-Y0
  def xy(u,q):
   if key=='S':return (X0+u,Y0-q)
   if key=='N':return (X0+u,Y1+q)
   if key=='W':return (X0-q,Y0+u)
   return (X1+q,Y0+u)
  def rect(a,c,q,w,z0,z1):
   e,f=xy(a,q),xy(c,w)
   return (*sorted((e[0],f[0])),*sorted((e[1],f[1])),z0,z1)
  for lvl in (0,1):
   z0,z1=(.51,3.29) if lvl==0 else (4.01,7.07)
   for i in range(n):
    a=i*L/n;c=(i+1)*L/n; l=.33 if lvl==0 else .46; top=.43; hh=z1-top
    for j in range(12):
     y=z0+(z1-z0)*j/12;Y=z0+(z1-z0)*(j+1)/12
     if y>=z0+l and Y<=hh and not skip(key,i,lvl):
      segs=[(a+.009,a+.38),(c-.38,c-.009)]
     else:segs=[(a+.009,c-.009)]
     for a1,c1 in segs:b('ExteriorBrickCoursesVisible',brick).box(*rect(a1,c1,0,.037,y+.008,Y-.007))
    if skip(key,i,lvl):continue
    lo,hi=z0+l,hh
    b('RecessedDarkRoseWindowCasing',clay,front).box(*rect(a+.37,c-.37,.041,.072,lo-.042,hi+.05))
    b('OpaqueWindowExteriorOnly',lake,front).box(*rect(a+.46,c-.46,.073,.085,lo+.105,hi-.105))
    for v in (a+.47,(a+c)/2,c-.47):
     b('ExteriorBronzeWoodMullions',clay,front).box(*rect(v-.038,v+.038,.084,.136,lo+.06,hi-.055))
    for h in (lo+.07,hi-.07,(lo+hi)/2):
     b('ExteriorBronzeWoodMullions',clay,front).box(*rect(a+.42,c-.42,.084,.138,h-.033,h+.033))
  for h in (.48,3.46,3.73,7.1):
   b('WarmStoneBeltCourses',trim,front).box(*rect(0,L,.039,.164,h-.11,h+.104))
# Approximate envelope follows the geometry of the U-shaped OSM plan.
shape('MainWest',-26.38,-8.75,-10.76,25.68,7.16)
shape('NorthBack',-8.75,12.75,4.20,25.68,7.16)
shape('MainEast',12.75,31.38,-12.36,25.68,7.16)
faced(-26.38,-8.75,-10.76,25.68,{'S':6,'E':10,'W':10,'N':6},lambda f,i,j: f in 'WN')
faced(-8.75,12.75,4.20,25.68,{'S':7,'N':7},lambda f,i,j:f=='N')
faced(12.75,31.38,-12.36,25.68,{'S':6,'W':10,'E':10,'N':6},lambda f,i,j:f in 'EN')
# Exterior arcades matching the white horizontal terraces of the public photograph.
def eave(xmin,xmax,ymin,ymax):
 Q=b('DeepHorizontalIvoryTerraceBelt',plaster,front)
 Q.box(xmin,xmax,ymin,ymax,3.27,3.52);Q.box(xmin,xmax,ymin,ymax,3.50,3.82)
def arc(x0,x1,y0,y1,inside,side):
 eave(x0-.17,x1+.17,y0-.34,y0+1.77)
 for i in range(7):col(x0+(x1-x0)*i/6,y0)
 rails(x0,y0,x1,y0)
 eave(inside-.60,inside+.66,y0,y1)
 for k in range(1,5):col(inside,y0+(y1-y0)*k/4)
 rails(inside,y0,inside,y1)
arc(-26.65,-7.55,-12.70,4.16,-7.24,1)
arc(11.48,31.6,-14.32,4.18,11.48,-1)
for x in (-7.35,10.67): col(x,2.32)
b('CenterRecessedCanopyWarmBelt',plaster,front).box(-7.60,10.94,2.15,3.98,3.50,3.89)
for z in (3.91,4.77): b('CenterFrontTerraceLips',plaster,front).box(-7.6,10.94,2.11,2.48,z-.08,z+.08)
rails(-7.56,2.32,10.91,2.32)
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
roof('WestMainCurvedClay',-17.48,5.81,20.0,10.46,7.18,2.57,.92,pi/2,.385)
roof('EastMainCurvedClay',22.09,5.05,20.84,10.96,7.18,2.69,.94,pi/2,.385)
roof('RecessedCenterLongClay',1.94,14.15,12.68,11.05,7.29,2.18,.84,0,.385)
# Both advancing picture gables show a short lower clay eave spanning the columns.
def front_lower_eave(n,x,y,half):
 def f(k,t):
  return (x+k*half,y-1.54*t-.21*abs(k)**7*t,7.48-.51*(1-(1-t)**1.72)+.46*abs(k)**8*t**1.35)
 for h in range(10):
  k=-1+2*h/10;q=-1+2*(h+1)/10
  V=[f(k,0),f(k,1),f(q,1),f(q,0)]
  b(n+'ContinuousBarrelFoundation',roofbase).add(V,[(0,1,2,3)])
 for i in range(ceil(2*half/.26)+1):
  k=-1+2*i/ceil(2*half/.26)
  pts=[f(k,j/7) for j in range(8)]
  tube(b(n+'CurvedTileRowsGraphite',til2 if i%4==0 else til1),pts,.071,5)
 tube(b(n+'PhotoWideEaveTrim',ridge),[f(-1+2*j/30,1) for j in range(31)],.109,9)
 tube(b(n+'PhotoPaleCourseBelowEave',trim),[(a,c,d-.165) for a,c,d in [f(-1+2*j/28,1) for j in range(29)]],.075,8)
front_lower_eave('WestSouthLowerClay',-17.25,-12.48,10.60)
front_lower_eave('EastSouthLowerClay',21.69,-14.05,10.72)
# Entry canopy and four clearly visible golden-glazed doors; a solid wall directly behind them.
roof('PhotoPublicEntryCanopy',1.95,-.17,6.14,2.79,3.41,1.26,.54,0,.29)
b('CentralEntryOpaqueBacking',brick).box(-3.75,7.62,.55,4.22,.45,3.40)
b('CanopyCarvedRafterBeam',plaster,front).box(-3.88,7.74,-1.26,-.40,2.99,3.32)
Raf=b('EntryEaveRafterCaps',plaster,front)
for i in range(27):
 x=1.95+(i-13)*.408
 Raf.beam((x,-2.35,3.48),(x,-1.08,3.73),.106,.128)
bb=b('EntranceGoldenGriddedWindowOpaque',gold,front);dg=b('ClosedPhotoEntranceGlass',lake,front)
for i in range(9):
 x=-3.36+i*1.18;bb.box(x-.065,x+.065,.24,.54,.50,2.86)
 if i!=8:dg.box(x+.069,x+1.10,.27,.41,.535,2.78)
for z in (.50,1.34,2.06,2.83):bb.box(-3.45,6.2,.235,.49,z-.065,z+.065)
for x in (-3.98,7.38):
 bb0=b('WhiteEntryPorticoOuterColumns',plaster,front);cyl(bb0,x,-1.32,.39,3.35,.34,.28,14)
sign=material('Official visible stone black nameplate',(.026,.025,.024),.88)
letter=material('Muted ivory sign lettering',(.81,.754,.619),.78)
b('PermanentEntranceBlackNameboard',sign,front).box(-.20,4.34,-1.355,-1.135,2.86,3.34)
def glyph(n,letters,x,y,z,w,h):
 d=bpy.data.curves.new(n,'FONT')
 d.font=bpy.data.fonts.load(os.getenv('LIFELONG_FONT','/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc'),check_existing=True);d.body=letters;d.align_x='CENTER';d.align_y='CENTER';d.size=1;d.extrude=.012;d.resolution_u=7
 o=bpy.data.objects.new(n,d);front.objects.link(o);o.data.materials.append(letter);bpy.context.view_layer.objects.active=o;o.select_set(True);bpy.ops.object.convert(target='MESH');o.select_set(False)
 mx,my,_=o.dimensions
 for v in o.data.vertices:
  U,V,dz=v.co;v.co=(x+U*w/mx,y-dz,z+V*h/my)
glyph('LifelongFamily_PublicSignLetters','평생학습가족관',2.07,-1.365,3.10,3.96,.265)
for f in list(bpy.data.fonts):
 if f.filepath.endswith(('.ttc','.ttf','.otf')):bpy.data.fonts.remove(f,do_unlink=True)
# Round eave medallions both sides; physical ring, always backed and opaque.
for x,y,z in [(-17.50,-13.63,8.46),(22.08,-15.17,8.49)]:
 ring=b('RoundGableMedallionPaleStone',plaster,front);rd=b('RoundGableOpaqueSlateBack',pane2,front)
 points=[(x+.515*cos(t*tau/24),y,z+.515*sin(t*tau/24)) for t in range(24)]
 tube(ring,points+points[:1],.092,7)
 for k in range(24):
  a=tau*k/24;c=tau*(k+1)/24
  rd.add([(x,y+.034,z),(x+.484*cos(a),y+.034,z+.484*sin(a)),(x+.484*cos(c),y+.034,z+.484*sin(c))],[(0,1,2)])
# Forecourt attached to existing terrain. Limit to photographed area in front of the wings.
V=[];F=[];apron=[];NX,NY=60,24
for j in range(NY+1):
 y=-29.35+24.55*j/NY
 for i in range(NX+1):
  x=-26.80+58.75*i/NX;z=GRADE(x,y);dz=.043 if min(i,NX-i,j,NY-j)>0 else -.022
  V.append((x,y,z+dz));apron.append([x,y,z,dz])
for j in range(NY):
 for i in range(NX):
  a=j*(NX+1)+i;F.append((a,a+1,a+NX+2,a+NX+1))
mesh('LifelongFamily_PhotoGroundedBrickForecourt',V,F,terra[1],ground)
for j in range(38):
 y=-28.9+j*.53
 for i in range(101):
  x=-26.45+i*.567+(j%2)*.2835
  if x>31.08 or (x<-8.30 and y> -13.45) or (x>11.1 and y> -15.02):continue
  q=[(x,y),(x+.556,y),(x+.556,y+.52),(x,y+.52)]
  k=R.choices([0,1,2,3],[12,43,9,36])[0]
  b('VisibleClayCourtyardPaverCourses'+str(k),terra[k],ground).add([(x,y,GRADE(x,y)+.046+R.uniform(.001,.003)) for x,y in q],[(0,1,2,3)])
for side,X0,X1,y in [('west',-26.8,-7.51,-13.97),('east',11.39,31.81,-15.63),('entrance',-4.1,7.58,-4.15)]:
 N=ceil((X1-X0)/.64)
 for i in range(N):
  a=X0+(X1-X0)*i/N;c=X0+(X1-X0)*(i+1)/N;d=GRADE((a+c)/2,y)
  for k in range(3):
   b('VisibleIvoryTerraceLowSteps',gran,ground).box(a+.008,c-.008,y+.27*k,y+.26*k+.29,d-.08,.12+.115*k)
for i,(n,(BA,M,G1)) in enumerate(B.items()):BA.mesh('LifelongFamily_'+n,M,G1)
# Existing ground, road and neighboring building meshes are render-only; never exported again.
for q in D['stage']:
 M={'ground':earth,'road':road,'proxy':stone2}[q['kind']]
 mesh('ExistingContext_'+q['name'],q['v'],q['f'],M,ctx,q['kind']=='ground')
def camera(n,p,t,lens):
 d=bpy.data.cameras.new(n);o=bpy.data.objects.new(n,d);rig.objects.link(o);o.location=p;o.rotation_euler=(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler();d.lens=lens;d.clip_end=350
 return o
shots=[('facade',(0,-76,8.0),(2,-1,4.07),33),('portico',(11,-30,4.5),(1.8,.9,3.65),38)]
cams=[(n,camera(n,p,t,l)) for n,p,t,l in shots]
l=bpy.data.lights.new('Afternoon sun','SUN');o=bpy.data.objects.new(l.name,l);rig.objects.link(o);l.energy=3.0;l.angle=.123;o.rotation_euler=(.49,-.55,-.25)
scene.world=bpy.data.worlds.new('Soft cool sky');scene.world.use_nodes=True;q=scene.world.node_tree.nodes['Background'];q.inputs[0].default_value=(.60,.74,.94,1);q.inputs[1].default_value=.73
scene.render.engine='CYCLES';scene.cycles.samples=36;scene.cycles.use_denoising=False
scene.render.resolution_x=1450;scene.render.resolution_y=960;scene.render.resolution_percentage=100;scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=94
scene.camera=cams[0][1]
bpy.ops.wm.save_as_mainfile(filepath=str((out/'gyeongju-lifelong-family-exterior.blend').resolve()),compress=True)
for n,k in ([] if '--mesh-only' in args else cams):
 scene.camera=k;scene.render.filepath=str((out/f'gyeongju-lifelong-family-{n}.jpg').resolve());bpy.ops.render.render(write_still=True)
for o in [*ctx.objects,*rig.objects]:bpy.data.objects.remove(o,do_unlink=True)
origin=bpy.data.objects.new('LifelongFamily_WorldOriginMetersToKilometers',None);unit.objects.link(origin)
origin.matrix_world=Matrix.Translation(Vector((A[0]/1000,A[1]/1000,Z/1000))) @ Matrix.Rotation(YAW,4,'Z') @ Matrix.Scale(.001,4)
for ob in [*scene.objects]:
 if ob.type=='MESH':
  m=ob.matrix_basis.copy();ob.parent=origin;ob.matrix_parent_inverse=Matrix.Identity(4);ob.matrix_basis=m
bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=str((out/'gyeongju-lifelong-family-exterior-city.blend').resolve()),compress=True)
bpy.ops.export_scene.gltf(filepath=str((out/'gyeongju-lifelong-family-exterior-raw.glb').resolve()),export_format='GLB',export_cameras=False,export_lights=False)
def W0(x,y,z):return [(A[0]+C0*x-S0*y)/1000,(Z+z)/1000,-(A[1]+S0*x+C0*y)/1000]
json.dump(dict(name='경주시평생학습가족관 · 북성로 본관 공개 정면',anchorWgs84=D['facadeAnchorWgs84'],sourceOsmWay=1167508592,anchorWorld=W0(0,0,0),anchorMeters=[*A,Z],yaw=YAW,shots=[dict(id=n,camera=W0(*p),target=W0(*t)) for n,p,t,l in shots],foundationSamples=foot,forecourtSamples=apron,roofSamples=roofSamples,oldProxyRayCount=len(D['otherHits']),replaceProxies=True,onlyOwner=[1167508592],activeTerrain="city-detail.glb",groundCuts=[],routeAdded=False,interiorAdded=False),open(out/'gyeongju-lifelong-family-placement.json','w'),ensure_ascii=False,separators=(',',':'))
