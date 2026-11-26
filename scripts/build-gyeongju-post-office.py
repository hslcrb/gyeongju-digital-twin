"""Exterior only of the 2026-11 standing Gyeongju Post Office in Hwango-dong."""
import argparse,json,math,random,sys
from pathlib import Path
import bpy
from mathutils import Vector
from mathutils.geometry import tessellate_polygon
p=argparse.ArgumentParser();p.add_argument('output',type=Path);p.add_argument('--render',action='store_true')
p.add_argument('--font',type=Path,default=Path('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'))
args=p.parse_args(sys.argv[sys.argv.index('--')+1:]);out=args.output.resolve();out.mkdir(parents=True,exist_ok=True)
R=Path(__file__).resolve().parents[1]
ref=json.loads((R/'data/gyeongju-post-office-exterior.json').read_text());context=json.loads((R/'data/gyeongju-post-office-context.json').read_text())
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene;scene.unit_settings.system='METRIC'
rng=random.Random(1780100950)
center_x,center_y=ref['projectedCenter'];theta=math.radians(ref['rotationDegrees']);U,V=math.cos(theta),math.sin(theta)
def world(x,y):return (center_x+U*x-V*y,center_y+V*x+U*y)
def regional_height(x,y):
 x,y=world(x,y)
 for A,B,C in context['regionalGround']:
  dx,dy=B[0]-A[0],B[1]-A[1];ex,ey=C[0]-A[0],C[1]-A[1];D=dx*ey-dy*ex
  if abs(D)<1.e-8:continue
  a=((x-A[0])*ey-(y-A[1])*ex)/D;b=(dx*(y-A[1])-dy*(x-A[0]))/D
  if min(a,b,1-a-b)>=-1.e-6:return A[2]+a*(B[2]-A[2])+b*(C[2]-A[2])
 raise ValueError(f'Barycentric height outside sampled DSM: {x},{y}')
datum=regional_height(0,0)
def height(x,y):return regional_height(x,y)-datum
def local(v):
 x,y,z=v;x-=center_x;y-=center_y
 return Vector((U*x+V*y,-V*x+U*y,z-datum))

palette={
'brick-base':(.234,.091,.061,.92),'brick-amber':(.289,.110,.071,.92),'brick-red':(.260,.085,.062,.91),
'brick-shade':(.194,.064,.043,.91),'brick-rose':(.297,.105,.082,.90),'mortar':(.181,.113,.091,.95),
'granite':(.308,.307,.285,.88),'granite-light':(.429,.420,.388,.88),'granite-dk':(.234,.239,.231,.89),
'metal':(.11,.121,.119,.69),'metal-light':(.44,.470,.455,.58),'glass':(.071,.115,.135,.33),
'glass-dark':(.040,.060,.071,.31),'glass-muted':(.101,.151,.164,.34),'glass-green':(.070,.171,.158,.27),
'roof-core':(.43,.441,.412,.96),'roof-lower':(.354,.258,.208,.95),'roof-edge':(.243,.233,.202,.87),
'plaque':(.538,.530,.454,.82),'threshold':(.305,.312,.285,.89),'paperless-red':(.314,.071,.049,.85),
'sidewalk':(.329,.341,.327,.90),'sidewalk-hi':(.377,.383,.357,.90),'sidewalk-low':(.288,.307,.295,.95),
'site-ground':(.224,.255,.164,.95),
}
mats={}
for n,(*c,r) in palette.items():
 m=bpy.data.materials.new(n);m.use_nodes=True;m.diffuse_color=(*c,1);bs=m.node_tree.nodes.get('Principled BSDF')
 bs.inputs['Base Color'].default_value=(*c,1);bs.inputs['Roughness'].default_value=r
 if n.startswith('glass'):
  bs.inputs['Metallic'].default_value=.19;bs.inputs['Coat Weight'].default_value=.33
 if n.startswith(('brick','granite','sidewalk')):
  nt=m.node_tree;tc=nt.nodes.new('ShaderNodeTexCoord');N=nt.nodes.new('ShaderNodeTexNoise');N.inputs['Scale'].default_value=17.;N.inputs['Detail'].default_value=3.
  B=nt.nodes.new('ShaderNodeBump');B.inputs['Strength'].default_value=.31;B.inputs['Distance'].default_value=.027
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
P=ccw(ring(ref['ring']));U0=ccw(ring(ref['upperRing']))
context_tri=[ccw([local(v) for v in tr]) for tr in context['regionalGround']]
z0=.64
def rect(x1,y1,x2,y2):return [Vector((x,y,0)) for x,y in [(x1,y1),(x2,y1),(x2,y2),(x1,y2)]]
def box(g,m,x1,y1,z1,x2,y2,z2):
 q=rect(x1,y1,x2,y2)
 for a,b in zip(q,q[1:]+q[:1]):quad(g,m,a,b,z1,z2)
 face(g,m,[p+Z*z2 for p in q]);face(g,m,[p+Z*z1 for p in q[::-1]])
north=14.217
# Flat roof footprints from the aerial trace: lower side/rear shell has no
# inferred apertures, operational geometry or rooftop equipment.
for i,(A,B) in enumerate(zip(P,P[1:]+P[:1])):
 face('01_AerialBaseRetainsTrace','granite-dk',[A+Z*(height(A.x,A.y)-.22),B+Z*(height(B.x,B.y)-.22),B+Z*z0,A+Z*z0])
 quad('02_QuietBaseClosedShell','brick-base' if (A.y+B.y)/2>5 else 'granite',A,B,z0,7.48)
 quad('03_TrimAndShadowBelt','roof-edge',A,B,7.32,7.58,.028)
 # Paired lower north-facing wings continue the same masonry bond under
 # the photograph's upper red band instead of ending in a flat color panel.
 if (A.y+B.y)/2>4.3:
  n=nrm(A,B);L=(B-A).length;pitch=.452;dh=.176
  for j in range(39):
   z=z0+.047+j*dh
   if z+dh>7.42:break
   for k in range(math.ceil(L/pitch)+2):
    u=max(0,(k-1+(j%2)*.5)*pitch+.008);v=min(L,(k+(j%2)*.5)*pitch-.009)
    if u>=v-.006:continue
    C=A.lerp(B,u/L)+n*.021;D=A.lerp(B,v/L)+n*.021
    m=['brick-base','brick-amber','brick-red','brick-rose','brick-red'][(j*31+i*7+k*13)%13%5]
    face('23_LowerWingBrickBond',m,[C+Z*z,D+Z*z,D+Z*(z+dh-.021),C+Z*(z+dh-.021)])
for T in tess(P):face('04_LowerRoofSilhouette','roof-lower',[p+Z*7.48 for p in T])
for A,B in zip(U0,U0[1:]+U0[:1]):
 if min(A.y,B.y)>13.4:
  h0=12.62 if abs(A.x)<11 else 12.90
  h1=12.62 if abs(B.x)<11 else 12.90
 else:h0=h1=12.43
 n=nrm(A,B)
 face('05_RedBrickUpperClosedShell','mortar',[(A.x,A.y,7.43),(B.x,B.y,7.43),(B.x,B.y,h1),(A.x,A.y,h0)])
 face('06_UpperCoping','brick-shade',[A+n*.041+Z*(h0-.075),B+n*.041+Z*(h1-.075),B+n*.041+Z*(h1+.067),A+n*.041+Z*(h0+.067)])
 face('06_UpperCoping','brick-shade',[A+Z*(h0+.067),B+Z*(h1+.067),B+n*.041+Z*(h1+.067),A+n*.041+Z*(h0+.067)])
 # Extruded brick faces on the image-backed front with fine mortar gaps;
 # back side is batched into fewer planes with the same brick colour.
 row=.176 if (A.y+B.y)/2>10.5 else .50
 step=.447 if row<.2 else 1.
 L=(B-A).length
 for j in range(math.ceil((max(h0,h1)-7.41)/row)):
  lo=7.41+row*j+.011
  if lo>=max(h0,h1):break
  for k in range(math.ceil(L/step)+2):
   x=max(0,(k-1+(j%2)*.5)*step+.012);y=min(L,(k+(j%2)*.5)*step-.012)
   if x>=y-.003:continue
   t,u=x/L,y/L
   H=min(lo+row-.027,h0+t*(h1-h0)-.09);I=min(lo+row-.027,h0+u*(h1-h0)-.09)
   if min(H,I)<=lo:continue
   C=A.lerp(B,t)+n*.030;D=A.lerp(B,u)+n*.030
   M=['brick-base','brick-amber','brick-red','brick-shade','brick-rose'][(j*31+i*7+k*13)%14%5]
   face('07_BatchedPublicBrickCourses',M,[C+Z*lo,D+Z*lo,D+Z*I,C+Z*H])
for T in tess(U0):face('08_FlatUpperRoofNoEquipment','roof-core',[p+Z*12.38 for p in T])
# A quiet gray sill under the two main façade window bays.
for a,b in [(-10.1,-3.55),(3.54,10.12)]:
 box('24_LowGraniteFacing','granite-dk',a,north+.08,z0,b,north+.10,2.78)
 for row in range(4):
  z=z0+.04+row*.50
  for k in range(9):
   x=a+k*(b-a)/9
   box('24_LowGraniteFacing','granite' if (row+k)%6 else 'granite-light',x+.018,north+.099,z,x+(b-a)/9-.018,north+.121,z+.48)
# A central slightly projecting red lintel and bookended curved masonry wings.
box('09_RedUpperSignBand','brick-red',-10.25,north-.046,10.29,10.57,north+.172,12.67)
for j in range(14):
 y=10.30+j*.169
 for k in range(43):
  x=-10.22+(k+(j%2)*.5)*.482
  if x>10.38:continue
  X=min(x+.466,10.55)
  face('10_SignBandBrickGrains',['brick-base','brick-amber','brick-red','brick-rose'][(k*3+j*7)%11%4],[(x,north+.183,y),(x,north+.183,y+.15),(X,north+.183,y+.15),(X,north+.183,y)])
# Weathered grey stone at two stories, closed picture-facing metal glazing.
for s in (-1,1):
 for j in range(8):
  a=(j*.0+1.53)+j*1.04;b=a+1.02;x1,x2=(a,b) if s>0 else (-b,-a)
  for k in range(14):
   z=2.88+k*.515
   box('11_GraniteInfillPanels','granite-light' if (j*3+k*7+s)%11 in (0,1,5) else 'granite',x1,north+.06,z,x2,north+.115,z+.497)
 ww=[(1.54,4.10),(4.23,6.44),(6.56,9.73)]
 for row,z in enumerate((4.02,7.61)):
  for j,(a,b) in enumerate(ww):
   x1,x2=(a,b) if s>0 else (-b,-a)
   box('12_DarkClosedWindowCasings','metal',x1-.065,north+.092,z-.061,x2+.065,north+.177,z+1.414)
   box('13_MutedExteriorGlass','glass-dark' if j==1 and row else 'glass-muted' if j==2 else 'glass',x1,north+.174,z+.03,x2,north+.198,z+1.34)
   for k in range(4):
    X=x1+k*(x2-x1)/3;box('14_WindowAluminumMullions','metal-light',X-.021,north+.196,z+.046,X+.021,north+.224,z+1.32)
   for K in (.393,1.297):box('14_WindowAluminumMullions','metal-light',x1,north+.196,z+K,x2,north+.223,z+K+.033)
 for j in range(13):
  z=.69+j*.189
  for k in range(8):
   a=10.52+(k+(j%2)*.5)*.385;b=a+.367
   if b>13.33:continue
   x1,x2=(a,b) if s>0 else (-b,-a)
   box('15_WingsCloseReddishMasonry','brick-base' if (k+j)%3 else 'brick-red',x1,north-.56,z,x2,north-.427,z+.172)
 box('16_RedOuterPilaster','brick-shade',s*13.55-.094,north-.86,2.4,s*13.55+.094,north-.07,11.26)

# Photos support the small public-facing dark porch shape, not interior/routes.
box('17_ClosedPorchBack','glass-green',-3.23,north+.17,z0,3.18,north+.192,3.46)
for j in range(7):
 x=-3.2+j*1.07
 box('17_ClosedPorchBack','metal',x-.026,north+.192,z0,x+.022,north+.232,3.47)
box('17_ClosedPorchBack','metal',-3.24,north+.192,2.66,3.23,north+.226,2.73)
box('18_PhotoDarkCanopyAndFascia','metal',-3.46,north+.09,3.24,3.42,north+1.48,3.46)
face('18_PhotoDarkCanopyAndFascia','glass-dark',[(-3.45,north+1.48,3.46),(0,north+1.48,4.07),(3.39,north+1.48,3.46)])
face('18_PhotoDarkCanopyAndFascia','metal',[(-3.45,north+1.48,3.46),(-3.45,north+.11,3.56),(0,north+.11,4.15),(0,north+1.48,4.07)])
face('18_PhotoDarkCanopyAndFascia','metal',[(0,north+1.48,4.07),(0,north+.11,4.15),(3.39,north+.11,3.56),(3.39,north+1.48,3.46)])
for x in (-3.33,3.3):prism('19_CanopyPaleSupport','metal-light',(x,north+1.34,z0),(x,north+1.34,3.27),.109,.115)
for j in range(4):
 y=north+1.14-j*.214;x=3.51+j*.031
 south=north;bottom=min(height(-x,y),height(x,y),height(0,y))-.095
 box('20_ThresholdAndVisibleSteps','threshold',-x,south,bottom,x,y,z0-j*.134)
# Do not recreate official logos, flags, temporary notices, street equipment,
# recorded people or vehicles. Just a plain custom wordmark in existing bay.
apron=ccw(ring(ref['publicApronApproximateRing']))
for T in tess(apron):
 for terrain in context_tri:
  p0=list(T)
  for a,b in zip(terrain,terrain[1:]+terrain[:1]):p0=cut(p0,a,b)
  if len(p0)<3:continue
  for i in range(-22,22):
   for j in range(11,17):
    x=i*.85+(j%2)*.425;y=j*1.13
    Q=p0;C=rect(x+.013,y+.013,x+.835,y+1.115)
    for a,b in zip(C,C[1:]+C[:1]):Q=cut(Q,a,b)
    if len(Q)>2:face('21_PhotographedInsetPaving',['sidewalk','sidewalk-hi','sidewalk-low'][((i*47+j*61)%13)%3],[(v.x,v.y,height(v.x,v.y)+.054) for v in Q])
def coll(n):
 c=bpy.data.collections.new(n);scene.collection.children.link(c);return c
arch=coll('황오동 경주우체국의 공개 외피');front=coll('사진에 보이는 화랑로 정면');studio=coll('Cycles용 국소 지면과 카메라 | 웹 제외')
assets=[];G={}
for (g,m),part in buf.items():G.setdefault(g,[]).append((m,part))
for g,parts in G.items():
 vs=[];fs=[];mi=[]
 for i,(m,(v,f)) in enumerate(parts):
  k=len(vs);vs.extend(v);fs.extend(tuple(k+j for j in a) for a in f);mi.extend([i]*len(f))
 mesh=bpy.data.meshes.new(g);mesh.from_pydata(vs,[],fs);mesh.update()
 if mesh.validate():print('Mesh repaired redundant edges:',g)
 for m,_ in parts:mesh.materials.append(mats[m])
 for f,i in zip(mesh.polygons,mi):f.material_index=i
 o=bpy.data.objects.new(g,mesh);(front if int(g[:2])>=9 else arch).objects.link(o);assets.append(o)
if args.font.exists():
 from mathutils import Euler
 tx=bpy.data.curves.new('경주우체국','FONT');tx.body='경주우체국';tx.align_x='CENTER';tx.align_y='CENTER';tx.font=bpy.data.fonts.load(str(args.font),check_existing=True);tx.extrude=.017;tx.resolution_u=6
 o=bpy.data.objects.new('22_Original_Plain_Korean_Plaque',tx);front.objects.link(o);tx.materials.append(mats['plaque'])
 bpy.context.view_layer.objects.active=o;o.select_set(True);bpy.ops.object.convert(target='MESH')
 o=bpy.context.view_layer.objects.active;o.select_set(False)
 W=max(p.co.x for p in o.data.vertices)-min(p.co.x for p in o.data.vertices)
 H=max(p.co.y for p in o.data.vertices)-min(p.co.y for p in o.data.vertices)
 rot=Euler((math.pi/2,0,math.pi),'XYZ').to_matrix()
 for v in o.data.vertices:v.co=rot@Vector((v.co.x*7.29/W,v.co.y*.84/H,v.co.z))+Vector((.40,north+.206,11.48))
 assets.append(o)
vs=[];fs=[]
for t in context_tri:
 j=len(vs);vs.extend([(p.x,p.y,p.z-.021) for p in t]);fs.append((j,j+1,j+2))
mesh=bpy.data.meshes.new('Native preview regional ground');mesh.from_pydata(vs,[],fs);mesh.materials.append(mats['site-ground'])
o=bpy.data.objects.new('Preview only localized terrain',mesh);studio.objects.link(o)
cam=bpy.data.objects.new('Public street elevation camera',bpy.data.cameras.new('Arch. Lens'));studio.objects.link(cam);scene.camera=cam
def view(eye,at,lens):
 cam.location=eye;cam.rotation_euler=(Vector(at)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=lens;cam.data.clip_end=1800
def light(name,tp,loc,power,color,at):
 l=bpy.data.lights.new(name,tp);o=bpy.data.objects.new(name,l);studio.objects.link(o);o.location=loc;o.rotation_euler=(Vector(at)-o.location).to_track_quat('-Z','Y').to_euler();l.energy=power;l.color=color;return l
l=light('Preview western seasonal sun','SUN',(-27,51,76),2.8,(1.,.887,.757),(0,0,0));l.angle=.075
w=bpy.data.worlds.new('Native regional soft sky');w.use_nodes=True;scene.world=w
nt=w.node_tree;b=nt.nodes.get('Background');s=nt.nodes.new('ShaderNodeTexSky');s.sky_type='HOSEK_WILKIE';s.turbidity=2.7;s.sun_direction=Vector((-.3,.54,.77));b.inputs[1].default_value=.47;nt.links.new(s.outputs[0],b.inputs[0])
scene.render.engine='CYCLES';scene.cycles.samples=24;scene.cycles.use_denoising=bool(getattr(bpy.app.build_options,'openimagedenoise',False))
scene.render.resolution_x=1480;scene.render.resolution_y=900;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=94
scene.view_settings.view_transform='AgX';scene.view_settings.look='AgX - Medium High Contrast';scene.view_settings.exposure=.54
views=[('overview',(-40,67,33),(0,1,5),47),('facade',(15,61,13),(0,10,6.5),46)]
view(*views[0][1:])
scene['coordinate_origin_world_metres']=[center_x,center_y,datum];scene['world_rotation_degrees']=ref['rotationDegrees']
scene['scope']='Existing 2026 Hwango-dong office street-side public closed envelope; no interior, operations or street network changes'
bpy.ops.wm.save_as_mainfile(filepath=str(out/'gyeongju-post-office-exterior.blend'),compress=True)
for o in assets:o.location=(center_x*.001,center_y*.001,datum*.001);o.rotation_euler.z=theta;o.scale=(.001,.001,.001);o.select_set(True)
bpy.ops.export_scene.gltf(filepath=str(out/'gyeongju-post-office-exterior.glb'),export_format='GLB',use_selection=True,export_yup=True,export_apply=False)
for o in assets:o.location=(0,0,0);o.rotation_euler.z=0;o.scale=(1,1,1);o.select_set(False)
print('GROUND',datum,'meshes',len(assets))
if args.render:
 for name,eye,at,lens in views:
  view(eye,at,lens);scene.render.filepath=str(out/('gyeongju-post-office-exterior-'+name+'.jpg'));bpy.ops.render.render(write_still=True)
