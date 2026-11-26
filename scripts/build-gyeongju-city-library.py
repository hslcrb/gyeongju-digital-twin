"""Public exterior of the existing Gyeongju City Library main building."""
import argparse,json,math,random,sys
from pathlib import Path
import bpy
from mathutils import Vector
from mathutils.geometry import tessellate_polygon
p=argparse.ArgumentParser();p.add_argument('output',type=Path);p.add_argument('--render',action='store_true')
p.add_argument('--font',type=Path,default=Path('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'))
args=p.parse_args(sys.argv[sys.argv.index('--')+1:]);out=args.output.resolve();out.mkdir(parents=True,exist_ok=True)
R=Path(__file__).resolve().parents[1]
ref=json.loads((R/'data/gyeongju-city-library-exterior.json').read_text());context=json.loads((R/'data/gyeongju-city-library-ground.json').read_text())
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene;scene.unit_settings.system='METRIC'
rng=random.Random(535902973)
X,Y=ref['projectedCenter'];theta=math.radians(ref['rotationDegrees']);U,V=math.cos(theta),math.sin(theta)
def world(x,y):return (X+U*x-V*y,Y+V*x+U*y)
def h0(x,y):
 x,y=world(x,y)
 for A,B,C in context['ground']:
  dx,dy=B[0]-A[0],B[1]-A[1];ex,ey=C[0]-A[0],C[1]-A[1];D=dx*ey-dy*ex
  if abs(D)<1.e-8:continue
  a=((x-A[0])*ey-(y-A[1])*ex)/D;b=(dx*(y-A[1])-dy*(x-A[0]))/D
  if min(a,b,1-a-b)>=-1.e-6:return A[2]+a*(B[2]-A[2])+b*(C[2]-A[2])
 raise ValueError(f'Barycentric height outside sampled DSM: {x},{y}')
datum=h0(0,0)
def height(x,y):return h0(x,y)-datum
def local(v):
 x,y,z=v;x-=X;y-=Y
 return Vector((U*x+V*y,-V*x+U*y,z-datum))

palette={
'granite':(.40,.405,.387,.92),'granite-hi':(.52,.514,.478,.90),'granite-joint':(.25,.255,.245,.93),
'cream':(.78,.725,.602,.86),'cream-hl':(.90,.845,.712,.78),'cream-shadow':(.49,.420,.302,.90),
'wall':(.36,.303,.234,.91),'wall-lite':(.45,.394,.313,.91),'slab-edge':(.63,.584,.471,.86),
'glass':(.074,.127,.104,.32),'glass-hi':(.126,.182,.137,.24),'glass-shadow':(.053,.089,.084,.30),
'joinery':(.145,.112,.081,.84),'eave-wood':(.38,.302,.190,.78),'rafter':(.64,.536,.346,.79),
'tile-base':(.044,.059,.061,.92),'tile-mid':(.067,.081,.081,.83),'tile-hl':(.085,.099,.099,.81),'tile-low':(.051,.065,.070,.88),
'apron':(.372,.212,.147,.93),'apron-lite':(.426,.257,.180,.94),'apron-deep':(.311,.185,.130,.95),
'name-bg':(.07,.046,.029,.89),'name':(.89,.73,.468,.69),'soil':(.13,.17,.091,.95)}
mats={}
for n,(*c,r) in palette.items():
 m=bpy.data.materials.new(n);m.use_nodes=True;m.diffuse_color=(*c,1);bs=m.node_tree.nodes.get('Principled BSDF')
 bs.inputs['Base Color'].default_value=(*c,1);bs.inputs['Roughness'].default_value=r
 if n.startswith('glass'):
  bs.inputs['Metallic'].default_value=.28;bs.inputs['Coat Weight'].default_value=.35
 if n in ('granite','granite-hi','wall','wall-lite','apron','apron-lite','apron-deep','tile-base','tile-mid'):
  nt=m.node_tree;tc=nt.nodes.new('ShaderNodeTexCoord');N=nt.nodes.new('ShaderNodeTexNoise');N.inputs['Scale'].default_value=9.4;N.inputs['Detail'].default_value=3.
  B=nt.nodes.new('ShaderNodeBump');B.inputs['Strength'].default_value=.31;B.inputs['Distance'].default_value=.024
  nt.links.new(tc.outputs['Object'],N.inputs['Vector']);nt.links.new(N.outputs['Fac'],B.inputs['Height']);nt.links.new(B.outputs[0],bs.inputs['Normal'])
 mats[n]=m
buf={}
def face(g,m,pts):
    v,f=buf.setdefault((g,m),([],[]))
    f.append(tuple(range(len(v),len(v)+len(pts))));v.extend([tuple(p) for p in pts])
def prism(g,m,a,b,width,depth=None):
    a,b=Vector(a),Vector(b)
    if (a-b).length<.01:return
    along=(b-a).normalized();u=along.cross(Vector((0,0,1)))
    if u.length<.001:u=along.cross(Vector((1,0,0)))
    u.normalize();v=along.cross(u)
    pts=[p+w*width*u/2+d*(depth or width)*v/2 for p in (a,b) for w,d in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    for f in ((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)):
        face(g,m,[pts[i] for i in f])
def taper(g,m,a,b,r1,r2,n=12):
    a,b=Vector(a),Vector(b);along=(b-a).normalized()
    u=along.cross(Vector((0,1,0)))
    if u.length<.001:u=along.cross(Vector((1,0,0)))
    u.normalize();v=along.cross(u)
    rings=[[p+r*(math.cos(i*math.tau/n)*u+math.sin(i*math.tau/n)*v) for i in range(n)] for p,r in ((a,r1),(b,r2))]
    face(g,m,rings[0][::-1]);face(g,m,rings[1])
    for i in range(n):
        j=(i+1)%n
        face(g,m,[rings[0][i],rings[0][j],rings[1][j],rings[1][i]])

Z=Vector((0,0,1))
def ring(d):return [Vector((x,y,0)) for x,y in d]
def cross(a,b,c):return (b.x-a.x)*(c.y-a.y)-(b.y-a.y)*(c.x-a.x)
def ccw(p):
 return p if sum(a.x*b.y-b.x*a.y for a,b in zip(p,p[1:]+p[:1]))>=0 else p[::-1]
def nrm(a,b):return (b-a).normalized().cross(Z)
def cut(p,A,B):
 q=[]
 for a,b in zip(p,p[1:]+p[:1]):
  u,v=cross(A,B,a),cross(A,B,b)
  if u>=-1.e-9:q.append(a)
  if (u>=0)!=(v>=0) and abs(u-v)>1.e-11:q.append(a.lerp(b,u/(u-v)))
 return q
def tess(p):
 for q in tessellate_polygon([p]):
  r=[p[i] for i in q] if all(isinstance(i,int) for i in q) else list(q)
  yield ccw(r)
def quad(g,m,a,b,lo,hi,offset=0):
 N=nrm(a,b)*offset
 face(g,m,[a+N+Z*lo,b+N+Z*lo,b+N+Z*hi,a+N+Z*hi])
P=ccw(ring(ref['ring']))
context_tri=[ccw([local(v) for v in t]) for t in context['ground']]
def rect(x1,y1,x2,y2):return [Vector((x,y,0)) for x,y in [(x1,y1),(x2,y1),(x2,y2),(x1,y2)]]
def skin(g,m,a,b,z0,z1):face(g,m,[a+Z*z0,b+Z*z0,b+Z*z1,a+Z*z1])
def box(g,m,x1,y1,z1,x2,y2,z2):
 q=rect(x1,y1,x2,y2)
 for a,b in zip(q,q[1:]+q[:1]):skin(g,m,a,b,z1,z2)
 face(g,m,[p+Z*z2 for p in q]);face(g,m,[p+Z*z1 for p in q[::-1]])
z0=max(height(p.x,p.y) for p in P)+.68
front=-15.682
# Closed envelope. Recess curtain walls behind the visible lower cream external columns.
for i,(a,b) in enumerate(zip(P,P[1:]+P[:1])):
 n=nrm(a,b)
 face('01_MappedStonePlinth','granite',[a+Z*(height(a.x,a.y)-.23),b+Z*(height(b.x,b.y)-.23),b+Z*z0,a+Z*z0])
 quad('01_MappedStonePlinth','granite-hi',a,b,z0-.14,z0+.075,.04)
 # Individual light granite courses and scarce recessed visual grilles give scale
 # to the coarse deployment grade, without claiming individual measured panels.
 Q=max(4,round((a-b).length/1.53))
 for k in range(Q):
  A=a.lerp(b,k/Q+.0012);B=a.lerp(b,(k+1)/Q-.0012)
  for course in range(1,7):
   top=z0-.155-(course-1)*.57;lo=top-.553
   q1,q2=max(lo,height(A.x,A.y)+.014),max(lo,height(B.x,B.y)+.014)
   if min(q1,q2)>=top-.02:continue
   m='granite' if (course*3+k*7)%6 else 'granite-hi'
   face('26_GranitePlinthCourses',m,[A+n*.018+Z*min(top-.012,q1),B+n*.018+Z*min(top-.012,q2),B+n*.018+Z*top,A+n*.018+Z*top])
  if n.y<.21 and k%3==1 and min(z0-height(A.x,A.y),z0-height(B.x,B.y))>1.04:
   quad('27_PublicPlinthGrilleHint','granite-joint',A.lerp(B,.17),A.lerp(B,.84),z0-.71,z0-.46,.028)

 quad('02_LowerClosedWalls','wall',a,b,z0+.028,z0+4.10,-1.39 if n.y<.21 else -.055)
 quad('03_UpperClosedWalls','cream-shadow',a,b,z0+4.00,z0+8.55,-.94)
 quad('04_LowerFrieze','cream',a,b,z0+3.99,z0+4.52,-.12)
 quad('05_UpperFascia','cream',a,b,z0+8.03,z0+8.75,-.26)
 if n.y<.40:
  S=max(3,round((b-a).length/4.2))
  for j in range(S):
   A=a.lerp(b,j/S);B=a.lerp(b,(j+1)/S);M=(A+B)/2
   for level in (0,1):
    bt=z0+(.96 if level==0 else 5.40);tp=bt+(1.94 if level==0 else 1.57);offset=-1.32 if level==0 else -.86
    u=(B-A).normalized();J=A+.30*u;K=B-.30*u
    quad('06_BlackBronzeWindowCasings','joinery',J,K,bt-.07,tp+.095,offset)
    quad('07_OpaqueExteriorGlass',['glass','glass-hi','glass-shadow'][(j*7+i+level*3)%3],J+.086*u,K-.086*u,bt+.08,tp-.035,offset+.032)
    for t in (.34,.66):
     Q=J.lerp(K,t)+n*(offset+.064)
     prism('06_BlackBronzeWindowCasings','joinery',Q+Z*bt,Q+Z*tp,.036)
    quad('06_BlackBronzeWindowCasings','joinery',J,K,bt+.40,bt+.445,offset+.067)
    if level==0:
     quad('08_TerraceVentExterior','cream-shadow',J,K,z0+3.25,z0+3.64,-1.318)
     for f in range(6):quad('08_TerraceVentExterior','cream',J,K,z0+3.257+f*.061,z0+3.269+f*.061,-1.301)
   # Façade pilasters comprise base drums, tapered shaft, tied corbels and stepped profiles.
   for level in (0,1):
    x=M+n*(-.44 if level==0 else -.18)
    lo=z0+(0 if level==0 else 4.68);hi=z0+(3.86 if level==0 else 7.77)
    taper('09_PaleColumnShafts','cream',x+Z*lo,x+Z*hi,.258 if level==0 else .235,.201,12)
    taper('10_ColumnBasesCaps','granite-hi' if level==0 else 'cream-hl',x+Z*(lo-.06),x+Z*(lo+.15),.35,.31,12)
    taper('10_ColumnBasesCaps','cream-hl',x+Z*(hi-.10),x+Z*(hi+.22),.25,.39,12)
    if level:
     u=(B-A).normalized()
     for c in range(3):
      q=x+n*(-.04+c*.22)
      prism('11_SteppedGongpoClusters','cream-hl',q+Z*(hi+.11+c*.146)-u*(.34+c*.082),q+Z*(hi+.11+c*.146)+u*(.34+c*.082),.164,.237)
      prism('11_SteppedGongpoClusters','rafter',q+Z*(hi+.19+c*.146)-n*.31,q+Z*(hi+.19+c*.146)+n*.36,.16,.171)
   # Readable pale upper railing panels. Not a route or collision primitive.
   q=(B-A).normalized()
   quad('12_UpperBalconyStoneRibbon','slab-edge',A,B,z0+4.31,z0+4.67,.19)
   quad('12_UpperBalconyStoneRibbon','cream',A,B,z0+4.65,z0+4.97,.21)
   quad('12_UpperBalconyStoneRibbon','cream-hl',A+.06*q,B-.06*q,z0+5.19,z0+5.275,.207)
   for t in (0,.51):
    C=A.lerp(B,t)+n*.23;prism('12_UpperBalconyStoneRibbon','cream-hl',C+Z*(z0+4.85),C+Z*(z0+5.33),.119)

# The stone podium has an actual full exterior top, not visible terrain between
# the colonnade and the closed façade. Both side and top export into the GLB.
for T in tess(P):
 face('28_GraniteColonnadeFloor','granite-hi',[p+Z*(z0+.008) for p in T])

# Central closed entry glazing and the measured-by-image facade projection only.
box('13_MainEntranceClosed','joinery',-6.9,front-1.0,z0+.10,6.9,front-.94,z0+3.74)
for j in range(7):
 a=-6.65+j*1.90
 box('13_MainEntranceClosed','glass-shadow',a,front-1.036,z0+.22,a+1.749,front-.987,z0+3.51)
 box('13_MainEntranceClosed','cream-shadow',a,front-1.055,z0+2.64,a+1.75,front-1.034,z0+2.70)
box('14_CentralPlaque','name-bg',-4.2,front-.59,z0+7.10,4.2,front-.49,z0+8.14)
# A frontal shallow visual stair only; no inferred turn/ramp or route information.
bottom_y=front-4.28
foot_h=max(height(-7.7,bottom_y),height(0,bottom_y),height(7.7,bottom_y))
step_n=max(6,round((z0-foot_h)/.205))
for j in range(step_n):
 y=bottom_y+j*4.26/step_n
 x=7.81-j*.022
 base=min(height(-x,y),height(0,y),height(x,y),height(-x,front+.05),height(x,front+.05))-.21
 z=foot_h+.09+(z0-foot_h-.09)*(j+1)/step_n
 box('15_PublicStoneApronSteps','granite-hi',-x,y,base,x-.005,front+.055,z)
# Four thin pale uprights break the dark central façade glazing as seen in the photo.
for q in (-7.2,-2.46,2.46,7.2):
 taper('09_PaleColumnShafts','cream',(q,front-.76,z0),(q,front-.76,z0+3.94),.23,.188,12)


# Three photographed transverse tile roof volumes, hip-and-gable curves, continuous valley
# cladding. Native modelling stays in metres. N-S ridges and additional gable infill are
# schematic readings of the roof crests/aerial rather than measured elevations.
def roof(g,cx,yc,a,b,edge,peak,half_ridge,phase):
 def q(u,v):
  x,y=(u*a,v*b);h=peak*(1-abs(u)**.74)
  t=max(0.,(abs(y)-half_ridge)/(b-half_ridge))
  return Vector((cx+x,yc+y,edge+h*(1-t**1.17)+(.41+.29*abs(u))*t**3+.47*(abs(u)*abs(v))**4))
 nu,nv=48,56
 for i in range(nu):
  for j in range(nv):
   u,y=-1+i*2/nu,-1+j*2/nv
   face(g,'tile-base',[q(u,y),q(u+2/nu,y),q(u+2/nu,y+2/nv),q(u,y+2/nv)])
 # Shape readable at medium and far distance by grouping narrow convex tile rows
 # every 0.33–0.41m, with stepped bands, no individual duplicated primitive objects.
 nt=max(32,round(b*2/.37))
 for j in range(nt+1):
  v=-1+2*j/nt
  material=['tile-mid','tile-low','tile-mid','tile-hl'][(j*13+phase)%4]
  for i in range(28):
   u=-1+2*i/28;u1=u+2/28
   width=.25/nt
   for l,r in zip((-1,-.6,.6),(-.6,.6,1)):
    h0=.055 if abs(l)<.9 else .025;h1=.055 if abs(r)<.9 else .025
    face(g,material,[q(u,v+l*width)+Z*h0,q(u1,v+l*width)+Z*h0,q(u1,v+r*width)+Z*h1,q(u,v+r*width)+Z*h1])
 # Deep layered edges, exposed white/brown rafter hints, round terminal caps.
 for side in (-1,1):
  for dir in (0,1):
   fn=lambda t:q(t,side) if dir==0 else q(side,t)
   for j in range(36):
    A0=fn(-1+2*j/36);B0=fn(-1+2*(j+1)/36)
    prism('19_DeepRoofEaveBands','tile-mid',A0-Z*.024,B0-Z*.024,.215,.217)
    prism('19_DeepRoofEaveBands','eave-wood',A0-Z*.185,B0-Z*.185,.242,.135)
    prism('19_DeepRoofEaveBands','rafter',A0-Z*.312,B0-Z*.312,.216,.149)
   for j in range(66):
    t=-1+(j+.5)*2/66;A0=fn(t)-Z*.32
    A1=(q(t,side*.89) if dir==0 else q(side*.89,t))-Z*.39
    taper('20_IndividualRafterEnds','cream-hl',A0,A1,.061,.091,6)
  corner=q(side,-1);taper('21_CornerRidgeTips','tile-low',corner-Z*.11,corner+Z*.39,.133,.077,8)
 # Main ridge: individually segmented cover, raised terminals. A modest closed
 # off-white gable face stands behind its lower hipped roof, visible only outside.
 for j in range(29):
  y0=-half_ridge-.22+(2*half_ridge+.44)*j/29;y1=-half_ridge-.22+(2*half_ridge+.44)*(j+1)/29
  a0=Vector((cx,yc+y0,edge+peak+.128+.42*(abs(y0)/half_ridge)**9))
  b0=Vector((cx,yc+y1,edge+peak+.128+.42*(abs(y1)/half_ridge)**9))
  taper('22_ContinuousRaisedRidgeCaps','tile-mid',a0,b0,.17,.17,7)
 for side in (-1,1):
  m=yc+side*(half_ridge-.18)
  face('23_ClosedGableCreamInfill','cream-hl',[(cx-2.85,m,edge+peak-.91),(cx+2.85,m,edge+peak-.91),(cx,m,edge+peak+.68)])
  for dx in (-1,1):
   prism('22_ContinuousRaisedRidgeCaps','tile-low',(cx,m,edge+peak+.735),(cx+dx*2.86,m,edge+peak-.82),.20,.23)
  taper('21_CornerRidgeTips','tile-mid',(cx,m,edge+peak+.28),(cx,m+side*.41,edge+peak+.83),.20,.102,8)
roof('16_WestRoofTiles',-24.8,.59,12.62,15.17,z0+8.29,4.23,7.60,0)
roof('17_CentralHigherRoofTiles',0,-.39,12.93,16.22,z0+8.57,5.06,8.56,1)
roof('18_EastRoofTiles',24.91,.41,12.60,15.12,z0+8.30,4.22,7.80,2)

# Draped apron: conservative photo-visible near frontage, clipped to each actual
# triangle so seams and datum match the rendered city rather than a flat slab.
apron=ccw(ring(ref['publicApronApproximateRing']))
for T in tess(apron):
 for terrain in context_tri:
  p=list(T)
  for a,b in zip(terrain,terrain[1:]+terrain[:1]):p=cut(p,a,b)
  if len(p)<3:continue
  for i in range(-28,28):
   for j in range(-17,-8):
    q=p
    x=i*1.38+(j%2)*.69;y=j*1.48
    C=rect(x+.027,y+.027,x+1.352,y+1.453)
    for a,b in zip(C,C[1:]+C[:1]):q=cut(q,a,b)
    if len(q)>2:face('24_ClosePhotoVerifiedApron',['apron','apron-lite','apron-deep'][(i*133+j*11)%3],[(v.x,v.y,height(v.x,v.y)+.060) for v in q])
def collection(n):
 c=bpy.data.collections.new(n);scene.collection.children.link(c);return c
shell=collection('시립도서관 본관 | 공개 외벽');roofing=collection('기와 · 공포 · 처마');paving=collection('정면에서 확인되는 포장');studio=collection('렌더 스튜디오 | 온라인 제외')
assets=[];G={}
for (g,m),part in buf.items():G.setdefault(g,[]).append((m,part))
for g,parts in G.items():
 vs=[];fs=[];mi=[]
 for i,(m,(v,f)) in enumerate(parts):
  k=len(vs);vs.extend(v);fs.extend(tuple(k+j for j in a) for a in f);mi.extend([i]*len(f))
 mesh=bpy.data.meshes.new(g);mesh.from_pydata(vs,[],fs);mesh.update()
 if mesh.validate():print('Mesh corrected minor degenerate edge:',g)
 for m,_ in parts:mesh.materials.append(mats[m])
 for f,i in zip(mesh.polygons,mi):f.material_index=i
 o=bpy.data.objects.new(g,mesh)
 (roofing if 16<=int(g[:2])<=23 else paving if g.startswith('24_') else shell).objects.link(o)
 assets.append(o)
if args.font.exists():
 from mathutils import Euler
 font=bpy.data.fonts.load(str(args.font),check_existing=True)
 tx=bpy.data.curves.new('경주시립도서관','FONT');tx.body='경주시립도서관';tx.align_x='CENTER';tx.align_y='CENTER';tx.font=font;tx.extrude=.006;tx.resolution_u=5
 o=bpy.data.objects.new('25_Original_PublicBuildingLabel',tx);shell.objects.link(o);tx.materials.append(mats['name'])
 bpy.context.view_layer.objects.active=o;o.select_set(True);bpy.ops.object.convert(target='MESH')
 o=bpy.context.view_layer.objects.active;o.select_set(False)
 W=max(p.co.x for p in o.data.vertices)-min(p.co.x for p in o.data.vertices)
 H=max(p.co.y for p in o.data.vertices)-min(p.co.y for p in o.data.vertices)
 rot=Euler((math.pi/2,0,0),'XYZ').to_matrix()
 for v in o.data.vertices:v.co=rot@Vector((v.co.x*7.29/W,v.co.y*.72/H,v.co.z))+Vector((0,front-.632,z0+7.63))
 assets.append(o)
# Native preview terrain is exact within a limited patch. Excluded from web export.
vs=[];fs=[]
for t in context_tri:
 j=len(vs);vs.extend([(p.x,p.y,p.z-.021) for p in t]);fs.append((j,j+1,j+2))
mesh=bpy.data.meshes.new('Regional DSM triangles reference');mesh.from_pydata(vs,[],fs);mesh.materials.append(mats['soil'])
o=bpy.data.objects.new('Preview regional DSM',mesh);studio.objects.link(o)
cam=bpy.data.objects.new('Public-front architecture framing',bpy.data.cameras.new('Lens'));studio.objects.link(cam);scene.camera=cam
def view(eye,at,lens):
 cam.location=eye;cam.rotation_euler=(Vector(at)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=lens;cam.data.clip_end=1800
def light(name,tp,loc,power,color,at):
 l=bpy.data.lights.new(name,tp);o=bpy.data.objects.new(name,l);studio.objects.link(o);o.location=loc;o.rotation_euler=(Vector(at)-o.location).to_track_quat('-Z','Y').to_euler();l.energy=power;l.color=color;return l
l=light('Day front architecture sun','SUN',(-42,-89,103),2.8,(1.,.898,.753),(0,0,0));l.angle=.125
w=bpy.data.worlds.new('Native soft regional sky');w.use_nodes=True;scene.world=w
nt=w.node_tree;b=nt.nodes.get('Background');s=nt.nodes.new('ShaderNodeTexSky');s.sky_type='HOSEK_WILKIE';s.turbidity=2.7;s.sun_direction=Vector((-.3,-.54,.77));b.inputs[1].default_value=.48;nt.links.new(s.outputs[0],b.inputs[0])
scene.render.engine='CYCLES';scene.cycles.samples=25;scene.cycles.use_denoising=bool(getattr(bpy.app.build_options,'openimagedenoise',False))
scene.render.resolution_x=1540;scene.render.resolution_y=920;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=94
scene.view_settings.view_transform='AgX';scene.view_settings.look='AgX - Medium High Contrast';scene.view_settings.exposure=.69
views=[('overview',(62,-107,57),(0,-2,z0+6),48),('facade',(42,-88,18),(1,-7,z0+5.9),37)]
view(*views[0][1:])
scene['coordinate_origin_world_metres']=[X,Y,datum];scene['world_rotation_degrees']=ref['rotationDegrees'];scene['min_rise_above_reference_DSM_m']=z0
scene['scope']='Closed public exterior and nearby photographed pavement of original Gyeongju City Library main building only'
bpy.ops.wm.save_as_mainfile(filepath=str(out/'gyeongju-city-library-exterior.blend'),compress=True)
for o in assets:o.location=(X*.001,Y*.001,datum*.001);o.rotation_euler.z=theta;o.scale=(.001,.001,.001);o.select_set(True)
bpy.ops.export_scene.gltf(filepath=str(out/'gyeongju-city-library-exterior.glb'),export_format='GLB',use_selection=True,export_yup=True,export_apply=False)
for o in assets:o.location=(0,0,0);o.rotation_euler.z=0;o.scale=(1,1,1);o.select_set(False)
print('GROUND',datum,'base',z0,'meshes',len(assets))
if args.render:
 for name,eye,at,lens in views:
  view(eye,at,lens);scene.render.filepath=str(out/('gyeongju-city-library-exterior-'+name+'.jpg'));bpy.ops.render.render(write_still=True)
