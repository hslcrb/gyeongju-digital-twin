"""Sungdeokjeon main hall: closed historical exterior nearest Oreung, based on public photos."""
import argparse,json,math,random,sys
from pathlib import Path
import bpy
from mathutils import Vector
from mathutils.geometry import tessellate_polygon
p=argparse.ArgumentParser();p.add_argument('output',type=Path);p.add_argument('--render',action='store_true')
p.add_argument('--font',type=Path,default=Path('/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc'))
args=p.parse_args(sys.argv[sys.argv.index('--')+1:]);out=args.output.resolve();out.mkdir(parents=True,exist_ok=True)
R=Path(__file__).resolve().parents[1]
ref=json.loads((R/'data/gyeongju-sungdeokjeon-exterior.json').read_text());context=json.loads((R/'data/gyeongju-sungdeokjeon-context.json').read_text())
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene;scene.unit_settings.system='METRIC'
rng=random.Random(1430297522)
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
'granite':(.462,.463,.433,.90),'granite-light':(.588,.578,.529,.88),'granite-grey':(.374,.397,.394,.91),
'brick-floor':(.298,.280,.220,.96),'stone-joint':(.313,.323,.302,.94),'red-old':(.308,.080,.054,.89),
'red-light':(.421,.111,.071,.89),'red-dark':(.206,.047,.036,.91),'red-end':(.431,.145,.073,.88),
'green-door':(.093,.242,.163,.87),'green-joint':(.067,.159,.103,.88),'green-light':(.156,.341,.237,.87),
'green-eave':(.103,.261,.163,.91),'jade-line':(.176,.382,.249,.91),'teal-line':(.137,.293,.276,.90),
'ochre':(.551,.342,.121,.92),'cream':(.65,.576,.394,.91),'black-name':(.052,.052,.038,.84),
'iron':(.060,.062,.052,.72),'charcoal':(.061,.076,.082,.85),'tile-base':(.102,.119,.127,.85),'tile-shadow':(.077,.087,.095,.89),
'tile-highlight':(.151,.174,.180,.85),'tile-tip':(.261,.276,.265,.87),'side-gable':(.304,.252,.180,.91),
'ground':(.243,.262,.169,.95),
}
mats={}
for n,(*c,r) in palette.items():
 m=bpy.data.materials.new(n);m.use_nodes=True;m.diffuse_color=(*c,1);bs=m.node_tree.nodes.get('Principled BSDF')
 bs.inputs['Base Color'].default_value=(*c,1);bs.inputs['Roughness'].default_value=r
 if n.startswith(('granite','red-','green-door','tile-base')):
  nt=m.node_tree;tc=nt.nodes.new('ShaderNodeTexCoord');N=nt.nodes.new('ShaderNodeTexNoise');N.inputs['Scale'].default_value=17.;N.inputs['Detail'].default_value=3.
  B=nt.nodes.new('ShaderNodeBump');B.inputs['Strength'].default_value=.26;B.inputs['Distance'].default_value=.012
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
terrain=[ccw([local(v) for v in t]) for t in context['previewGround']]
def rect(a,b,c,d):return ring([(a,b),(c,b),(c,d),(a,d)])
def box(g,m,x1,y1,z1,x2,y2,z2):
 q=rect(x1,y1,x2,y2)
 for a,b in zip(q,q[1:]+q[:1]):quad(g,m,a,b,z1,z2)
 face(g,m,[p+Z*z2 for p in q]);face(g,m,[p+Z*z1 for p in q[::-1]])
def panel(g,m,x1,x2,y,z1,z2):
 face(g,m,[(x1,y,z1),(x2,y,z1),(x2,y,z2),(x1,y,z2)])
floor=max(height(v.x,v.y) for v in P)+.48
for A,B in zip(P,P[1:]+P[:1]):
 N=nrm(A,B)
 face('01_Mapped_Georeferenced_Footing','granite-grey',[A+Z*(height(A.x,A.y)-.19),B+Z*(height(B.x,B.y)-.19),B+Z*(floor-.096),A+Z*(floor-.096)])
 quad('01_Mapped_Georeferenced_Footing','granite-light',A,B,floor-.11,floor+.02,.011)
 for j in range(12):
  if j%3==1:
   a=A.lerp(B,(j+.04)/12);b=A.lerp(B,(j+.95)/12);quad('02_Hewn_Granite_Cladding','granite',a,b,floor-.204,floor-.126,.017)
for T in tess(P):
 face('02_Hewn_Granite_Cladding','granite-light',[v+Z*floor for v in T])
# A shallow granite protrusion is part of the photographed immediate front
# platform, not a navigable layout or a reconstructed court.
fo=-3.807
act=max(height(x,fo-.64) for x in (-1.21,0,1.21))
for j in range(3):
 y=fo-.62+j*.204;x=1.214-j*.037
 base=min(height(-x,y),height(0,y),height(x,y))-.13
 box('03_Visible_Granite_Front_Treads','granite-light',-x,y,base,x,fo+.018,act+.081+(floor-act-.08)*(j+1)/3)
ef=fo+.63
H=floor+3.145; ridge=floor+5.35
x0=4.95;yb=2.70;yf=-2.88
# Closed shell: actual front 3 main door bays with 4 visible red columns.
falsewall=rect(-4.91,-2.63,4.91,2.63)
for A,B in zip(falsewall,falsewall[1:]+falsewall[:1]):
 quad('04_Closed_External_Wood_Shell','red-dark',A,B,floor+.035,H+.23)
for i,x in enumerate((-4.80,-1.66,1.66,4.80)):
 for y in (yf,yb):
  taper('05_Red_Round_Columns_and_Bases','granite-light',(x,y,floor),(x,y,floor+.176),.315,.266,12)
  taper('05_Red_Round_Columns_and_Bases','red-old' if i%2 else 'red-light',(x,y,floor+.176),(x,y,H-.143),.216 if i else .224,.185,14)
  taper('05_Red_Round_Columns_and_Bases','green-eave',(x,y,H-.267),(x,y,H-.019),.188,.240,12)
 if i in (0,3):
  taper('05_Red_Round_Columns_and_Bases','red-old',(x,-.07,floor+.149),(x,-.07,H-.143),.212,.179,12)
y=-2.85
for j,(a,b) in enumerate(zip((-4.55,-1.44,1.88),(-1.90,1.40,4.55))):
 x=(a+b)/2;W=(b-a)*.71;A=x-W/2;B=x+W/2
 box('06_Three_Green_Closed_Door_Bays','green-joint',A-.071,y+.009,floor+.128,B+.071,y+.058,H-.649)
 for s in range(2):
  q=A+.024+s*W/2;r=A+(s+1)*W/2-.023
  box('06_Three_Green_Closed_Door_Bays','green-door',q,y-.024,floor+.17,r,y+.03,H-.696)
  for k in range(9):
   X0=q+(k+.5)*(r-q)/9
   panel('07_Shallow_Door_Grain_And_Fittings','green-light' if k%3 else 'green-joint',X0-.007,X0+.007,y-.026,floor+.215,H-.719)
  for k in range(3):
   z=floor+.40+k*.754
   box('07_Shallow_Door_Grain_And_Fittings','green-joint',q,y-.035,z,r,y-.024,z+.032)
 for t in (-1,1):
  X0=x+t*.095;z=floor+.985
  taper('07_Shallow_Door_Grain_And_Fittings','iron',(X0,y-.026,z),(X0,y-.052,z),.042,.047,10)
  # Narrow ochre vertical at sides of each red surround, seen in the photograph.
  b0=A-.285 if t<0 else B+.108
  for zz in (floor+.269,floor+1.507):
   for n in range(2):
    box('08_Front_Ochre_Field_Lines','ochre',b0+n*.069,y+.006,zz,b0+.025+n*.069,y+.033,zz+.831)

# Raised multicolour dancheong painted on actual shallow relief. The pattern is
# newly composed geometry at photograph scale, not a tracing of historic artwork.
for side in (-1,1):
 y=side*2.91
 for z,d,m in [(H-.371,.196,'green-eave'),(H-.189,.185,'red-old'),(H+.012,.129,'green-eave'),(H+.145,.134,'teal-line')]:
  prism('09_Painted_Opaque_Exterior_Ties',m,(-5.24,y,z),(5.24,y,z),d,d+.036)
 for j in range(22):
  x=-5.03+j*.478
  for zz,d,m in [(H-.408,.013,'ochre'),(H-.300,.017,'jade-line'),(H-.134,.014,'cream'),(H+.064,.018,'red-end')]:
   yp=y+side*.132
   panel('10_Approximate_Dancheong_Paint',m,x-.211,x+.210,yp,zz,zz+d)
  for dx in (-.146,.149):
   z=H-.184;A=(x+dx,y+side*.145,z)
   taper('10_Approximate_Dancheong_Paint','ochre',A,(x+dx,y+side*.151,z),.045,.045,8)
  xz=H-.34;yy=y+side*.15
  for dx in (-.071,.071):
   p=(x+dx,yy,xz)
   taper('10_Approximate_Dancheong_Paint','red-light',p,(x+dx,yy+side*.011,xz),.043,.042,8)
 for j in range(11):
  x=-4.82+j*.964
  for k in range(3):
   z=H-.23+k*.133;yp=y+side*k*.147
   prism('11_Visible_Timber_Bracket_Arms',['red-old','green-eave','red-dark'][k],(x-.197-k*.052,yp,z),(x+.197+k*.052,yp,z),.102,.135)
   prism('11_Visible_Timber_Bracket_Arms','green-light',(x,y-side*.087,z+.043),(x,y+side*(.235+k*.146),z+.043),.095,.091)
# Symmetric matbae lighting silhouette: paired slopes and subtly upturned east-
# west ends. Heights and small cover tiles are estimated from public pictures.
R=6.44;D=4.10
eave=H+.251
def roof(sign,x,t):
 f=abs(x)/R
 return Vector((x,sign*D*(1-t),eave+(ridge-eave)*t**1.28+.277*f**5*(1-t)+.20*f**5*t))
for sign in (-1,1):
 for j in range(39):
  x=-R+2*R*j/39;X0=x+2*R/39
  for k in range(12):
   a=k/12;b=(k+1)/12
   pp=[roof(sign,x,a),roof(sign,X0,a),roof(sign,X0,b),roof(sign,x,b)]
   face('12_Two_Curved_Matbae_Roof_Surfaces','tile-base',pp[::-1] if sign>0 else pp)
 # Individual concave/convex visual tile rows mesh with dark creases. Kerb
 # joining seams use shallow rivulet accents; no exterior image textures.
 for j in range(66):
  x=-R+(j+.57)*2*R/66
  radius=.060 if j%3 else .059
  for k in range(16):
   a=k/16;b=(k+1)/16
   L=roof(sign,x-radius,a);A=roof(sign,x,a)+Z*.065;B=roof(sign,x,b)+Z*.065;R0=roof(sign,x+radius,a)
   ll=roof(sign,x-radius,b);rr=roof(sign,x+radius,b)
   face('13_Individual_Roof_Tile_Ribs',['tile-highlight','charcoal','tile-shadow'][j%3],[ll,B,A,L] if sign>0 else [L,A,B,ll])
   face('13_Individual_Roof_Tile_Ribs','tile-shadow',[B,rr,R0,A] if sign>0 else [A,R0,rr,B])
  p=roof(sign,x,0);q=p+Vector((0,sign*.12,-.012))
  taper('14_Round_Eave_Nose_Caps','tile-tip',p-Z*.017,q-Z*.014,.065,.068,7)
  # Painted exposed rafter tips beneath the final tiled ends.
  if j%2==0:
   f=(p-Z*.121);e=Vector((x*.898,sign*2.95,H+.12))
   taper('15_Coloured_Rafter_Underside','red-light',f,e,.061,.080,7)
   taper('15_Coloured_Rafter_Underside','green-eave',f,f+Vector((0,sign*.043,-.009)),.060,.063,7)
 for j in range(31):
  x=-R+j*2*R/31;X=x+2*R/31
  A=roof(sign,x,0);B=roof(sign,X,0)
  prism('16_Roof_Outer_Edge_Fascia','charcoal',A-Z*.030,B-Z*.030,.15,.106)
  prism('16_Roof_Outer_Edge_Fascia','red-dark',A-Z*.173,B-Z*.173,.138,.088)
 for x in (-R,R):
  for j in range(14):
   A=roof(sign,x,j/14);B=roof(sign,x,(j+1)/14)
   prism('16_Roof_Outer_Edge_Fascia','tile-shadow',A+Z*.05,B+Z*.05,.206,.205)
for j in range(46):
 x=-R+j*2*R/46;X=x+2*R/46
 for k in range(3):
  A=roof(1,x,1)+Z*(.045+.081*k);B=roof(1,X,1)+Z*(.045+.081*k)
  prism('17_Raised_Tile_Ridge','tile-shadow' if k<2 else 'tile-highlight',A,B,.192-(k*.026),.103)
for s in (-1,1):
 x=s*5.23
 for j in range(17):
  t=j/17;u=(j+1)/17;y=2.66*(1-t);Y=2.66*(1-u)
  for sign in (-1,1):
   a,b=roof(sign,x,1-y/D), roof(sign,x,1-Y/D)
   face('18_Quiet_Solid_Gable_Cladding','side-gable',[(x,sign*y,H-.156),(x,sign*Y,H-.156),b-Z*.062,a-Z*.062])
# Only the historically evident text is drawn in a newly generated typeface.
box('19_Black_Plaque_Board','black-name',-.72,-3.202,H-.244,.72,-3.036,H+.085)
for dx in (-1,1):
 box('19_Black_Plaque_Board','ochre',dx*.731-.012,-3.216,H-.255,dx*.731+.012,-3.201,H+.096)
def coll(n):
 c=bpy.data.collections.new(n);scene.collection.children.link(c);return c
foot=coll('지리 참조 석조 기단');front=coll('숭덕전 본전 | 공개 외피');tiles=coll('기와와 맞배 지붕 | 외장');studio=coll('외관 렌더 스튜디오 | 온라인 제외')
assets=[];G={}
for (g,m),part in buf.items():G.setdefault(g,[]).append((m,part))
for g,parts in G.items():
 vs=[];fs=[];mi=[]
 for i,(n,(v,f)) in enumerate(parts):
  k=len(vs);vs.extend(v);fs.extend(tuple(k+j for j in a) for a in f);mi.extend([i]*len(f))
 mesh=bpy.data.meshes.new(g);mesh.from_pydata(vs,[],fs);mesh.update()
 if mesh.validate():print('Repair clipped degenerate',g)
 for n,_ in parts:mesh.materials.append(mats[n])
 for f,i in zip(mesh.polygons,mi):f.material_index=i
 o=bpy.data.objects.new(g,mesh);K=int(g[:2]);(foot if K<4 else tiles if 12<=K<=18 else front).objects.link(o);assets.append(o)
if args.font.exists():
 from mathutils import Euler
 tx=bpy.data.curves.new('崇德殿','FONT');tx.body='殿德崇';tx.align_x='CENTER';tx.align_y='CENTER';tx.font=bpy.data.fonts.load(str(args.font),check_existing=True);tx.extrude=.002;tx.resolution_u=5
 o=bpy.data.objects.new('20_Original_Outline_Heritage_Name',tx);front.objects.link(o);tx.materials.append(mats['cream'])
 bpy.context.view_layer.objects.active=o;o.select_set(True);bpy.ops.object.convert(target='MESH')
 o=bpy.context.view_layer.objects.active;o.select_set(False)
 W=max(p.co.x for p in o.data.vertices)-min(p.co.x for p in o.data.vertices)
 F=max(p.co.y for p in o.data.vertices)-min(p.co.y for p in o.data.vertices)
 rot=Euler((math.pi/2,0,0),'XYZ').to_matrix()
 for v in o.data.vertices:v.co=rot@Vector((v.co.x*1.16/W,v.co.y*.207/F,v.co.z))+Vector((0,-3.211,H-.083))
 assets.append(o)
# Smoothed normals for preview only, actual sampled heights unchanged.
vs=[];fs=[];uniq={}
for t in terrain:
 I=[]
 for p in t:
  V0=(p.x,p.y,p.z-.009);k=tuple(round(k,5) for k in V0)
  if k not in uniq:uniq[k]=len(vs);vs.append(V0)
  I.append(uniq[k])
 fs.append(tuple(I))
mesh=bpy.data.meshes.new('Local display terrain');mesh.from_pydata(vs,[],fs)
mesh.materials.append(mats['ground'])
for q in mesh.polygons:q.use_smooth=True
o=bpy.data.objects.new('Preview only scene terrain',mesh);studio.objects.link(o)
cam=bpy.data.objects.new('Documented public facade views',bpy.data.cameras.new('Arch. Lens'));studio.objects.link(cam);scene.camera=cam
def view(eye,at,lens):
 cam.location=eye;cam.rotation_euler=(Vector(at)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=lens;cam.data.clip_end=1200
def light(name,tp,loc,power,color,at):
 l=bpy.data.lights.new(name,tp);o=bpy.data.objects.new(name,l);studio.objects.link(o);o.location=loc;o.rotation_euler=(Vector(at)-o.location).to_track_quat('-Z','Y').to_euler();l.energy=power;l.color=color;return l
l=light('Warm lateral day','SUN',(-12,-16,19),2.55,(1.,.891,.792),(0,0,2));l.angle=.13
fill=light('Soft reflected front light','SUN',(19,-25,14),.51,(.69,.79,1.),(0,0,2));fill.angle=.30
w=bpy.data.worlds.new('Open native sky');w.use_nodes=True;scene.world=w
nt=w.node_tree;b=nt.nodes.get('Background');s=nt.nodes.new('ShaderNodeTexSky');s.sky_type='HOSEK_WILKIE';s.turbidity=2.7;s.sun_direction=Vector((-.32,-.52,.78));b.inputs[1].default_value=.51;nt.links.new(s.outputs[0],b.inputs[0])
scene.render.engine='CYCLES';scene.cycles.samples=22;scene.cycles.use_denoising=bool(getattr(bpy.app.build_options,'openimagedenoise',False))
scene.render.resolution_x=1460;scene.render.resolution_y=940;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=94
scene.view_settings.view_transform='AgX';scene.view_settings.look='AgX - Medium High Contrast';scene.view_settings.exposure=.57
views=[('overview',(-13.7,-18.6,10.1),(0,0,3.11),43),('facade',(1.9,-17.8,4.1),(0,-2,2.75),37)]
view(*views[0][1:])
scene['coordinate_origin_world_metres']=[center_x,center_y,datum];scene['world_rotation_degrees']=ref['rotationDegrees']
scene['scope']='Sungdeokjeon main hall historic public exterior only; no adjacent gates, memorial artifacts, rooms or activities'
bpy.ops.wm.save_as_mainfile(filepath=str(out/'gyeongju-sungdeokjeon-exterior.blend'),compress=True)
for o in assets:o.location=(center_x*.001,center_y*.001,datum*.001);o.rotation_euler.z=theta;o.scale=(.001,.001,.001);o.select_set(True)
bpy.ops.export_scene.gltf(filepath=str(out/'gyeongju-sungdeokjeon-exterior.glb'),export_format='GLB',use_selection=True,export_yup=True,export_apply=False)
for o in assets:o.location=(0,0,0);o.rotation_euler.z=0;o.scale=(1,1,1);o.select_set(False)
print('GROUND',datum,'podium',floor,'meshes',len(assets))
if args.render:
 for name,eye,at,lens in views:
  view(eye,at,lens);scene.render.filepath=str(out/('gyeongju-sungdeokjeon-exterior-'+name+'.jpg'));bpy.ops.render.render(write_still=True)
