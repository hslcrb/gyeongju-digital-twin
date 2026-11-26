"""Present Sannae administrative welfare centre, public front exterior only."""
import argparse,json,math,random,sys
from pathlib import Path
import bpy
from mathutils import Vector
from mathutils.geometry import tessellate_polygon
p=argparse.ArgumentParser();p.add_argument('output',type=Path);p.add_argument('--render',action='store_true')
p.add_argument('--font',type=Path,default=Path('/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc'))
args=p.parse_args(sys.argv[sys.argv.index('--')+1:]);out=args.output.resolve();out.mkdir(parents=True,exist_ok=True)
R=Path(__file__).resolve().parents[1]
ref=json.loads((R/'data/sannae-office.json').read_text());context=json.loads((R/'data/sannae-context.json').read_text())
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene;scene.unit_settings.system='METRIC'
rng=random.Random(1822)
center_x,center_y=ref['projectedCenter'];theta=math.radians(ref['orientationDegrees']);U,V=math.cos(theta),math.sin(theta)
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
 'stone':(.570,.558,.522,.89),'stone-cool':(.526,.526,.502,.92),'stone-warm':(.592,.566,.512,.90),
 'stone-shadow':(.492,.485,.454,.94),'joint':(.377,.366,.337,.93),'base-dark':(.408,.384,.351,.95),
 'aluminum':(.495,.511,.500,.66),'aluminum-shadow':(.303,.341,.340,.75),'aluminum-light':(.614,.623,.603,.59),
 'glass-main':(.111,.228,.218,.29),'glass-light':(.196,.310,.298,.36),'glass-dark':(.073,.161,.157,.32),
 'blind':(.293,.365,.355,.54),'blind-dark':(.188,.278,.270,.60),'roof':(.092,.121,.124,.86),
 'roof-dark':(.066,.090,.095,.90),'roof-edge':(.117,.132,.134,.86),
 'sign-bronze':(.147,.114,.071,.71),'sign-letter':(.644,.521,.266,.63),'ground':(.142,.189,.088,.97)
}
mats={}
for n,(*c,r) in palette.items():
 m=bpy.data.materials.new(n);m.use_nodes=True;m.diffuse_color=(*c,1);bs=m.node_tree.nodes.get('Principled BSDF')
 bs.inputs['Base Color'].default_value=(*c,1);bs.inputs['Roughness'].default_value=r
 if n.startswith(('stone','base-dark','roof')):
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
def rect(a,b,c,d):return ring([(a,b),(c,b),(c,d),(a,d)])
def box(g,m,x1,y1,z1,x2,y2,z2):
 p=rect(x1,y1,x2,y2)
 for a,b in zip(p,p[1:]+p[:1]):quad(g,m,a,b,z1,z2)
 face(g,m,[p+Z*z2 for p in p]);face(g,m,[p+Z*z1 for p in p[::-1]])
def panel(g,m,X0,X1,y,z0,z1):
 face(g,m,[(X0,y,z0),(X1,y,z0),(X1,y,z1),(X0,y,z1)])
def polyfloor(g,m,P,z):
 for t in tess(ccw(P)):face(g,m,[p+Z*z for p in t])
def rr(g,m,a,b,r1,r2,n=11):taper(g,m,a,b,r1,r2,n)
def span(g,m,x1,x2,y,z,w,d=None):prism(g,m,(x1,y,z),(x2,y,z),w,d or w)


terrain=[ccw([local(v) for v in t]) for t in context['previewGround']]
P=ccw(ring(ref['footprint']));mn=min(p.x for p in P);mx=max(p.x for p in P);fy=min(p.y for p in P);by=max(p.y for p in P)
W,D=ref['roofHalfWidth'],ref['roofHalfDepth']
G=[height(p.x,p.y) for p in P]
core=max(G)+.070
for j,(a,b) in enumerate(zip(P,P[1:]+P[:1])):
 n=nrm(a,b);v=(b-a).normalized()
 face('00_Inline_DSM_Masonry_Foot','base-dark',[a+Z*(height(a.x,a.y)-.092),b+Z*(height(b.x,b.y)-.092),b+Z*(core+.13),a+Z*(core+.13)])
 for k in range(max(2,int((b-a).length/.86))):
  count=max(2,int((b-a).length/.86));u=a.lerp(b,k/count+.001);p=a.lerp(b,(k+1)/count-.001)
  p0=height(u.x,u.y)+.023;p1=height(p.x,p.y)+.023
  if max(p0,p1)>core+.10:continue
  face('00_Inline_DSM_Masonry_Foot','stone-shadow' if k%3 else 'base-dark',[u+n*.013+Z*p0,p+n*.013+Z*p1,p+n*.013+Z*(core+.117),u+n*.013+Z*(core+.117)])
H=core+7.42
box('01_Closed_Administrative_Block_No_Rooms','stone',mn,fy,core+.115,mx,by,H)
# Public facade's documented broad glass vestibule, recessed upper row, and
# narrow punched east lights. No thermal or room detail behind the shell.
entryC=5.20;entryW=3.13
z1=core+3.72;z2=core+7.36
def cbox(g,m,a,b,y,L,H,D=.05):
 box(g,m,a,y-D,L,b,y,H)
entryL=entryC-entryW;entryR=entryC+entryW
# External joints are shown on the open stone faces. All adjoining sides
# remain neutral shells, with no claimed fenestration or other passages.
for i in range(12):
 L=core+.15+i*.604;h=L+.595
 N=40; width=(mx-mn)/N
 for j in range(N+1):
  a=max(mn,mn+(j-.5*(i%2))*width+.0035);b=min(mx,mn+(j+1-.5*(i%2))*width-.0035)
  if b-a<.009:continue
  p=[(a,b)]
  if L<core+3.82:
   l=entryL+.02;r=entryR-.02
   p=[(x,y) for x,y in ((a,min(b,l)),(max(a,r),b)) if y>x+.004]
  for x,y in p:
   mat=['stone','stone','stone-warm','stone-cool','stone','stone-shadow'][(i*47+j*19)%23%6]
   cbox('02_Repeated_Fine_Facade_Stone_Cladding',mat,x,y,fy-.006,L,h,.012)
# The clear public terrazzo frame above the entrance stops at the smaller
# dark glass entrance below. This opaque volume gives a real shadow break.
cbox('03_Slightly_Projecting_Stone_Vestibule_Platform','stone',entryL-.32,entryR+.30,fy+.037,core+3.54,core+4.92,.99)
cbox('03_Slightly_Projecting_Stone_Vestibule_Platform','stone-cool',entryL-.37,entryR+.35,fy-.884,core+4.897,core+4.963,.127)
cbox('04_Bare_Canopy_Silhouette_No_Event_Text','aluminum-shadow',entryL-.42,entryR+.42,fy+.03,core+3.26,core+3.59,.817)
cbox('04_Bare_Canopy_Silhouette_No_Event_Text','aluminum-light',entryL-.39,entryR+.39,fy-.755,core+3.307,core+3.571,.050)
def public_window(tag,a,b,y,L,H,n,style):
 glass=('glass-dark','glass-main','glass-light')
 cbox(tag,glass[0],a,b,y,L,H,.034)
 th=.066 if style=='entry' else .047
 for z in (L,H):cbox(tag,'aluminum',a-.036,b+.036,y-.026,z-th,z+th,.040)
 for j in range(n+1):
  X=a+(b-a)*j/n
  cbox(tag,'aluminum-light',X-th,X+th,y-.029,L,H,.047)
  if j==n:continue
  x=a+(b-a)*(j+1)/n;cbox(tag,glass[(j*5+int(100*H))%3],X+th,x-th,y-.008,L+th,H-th,.012)
  if style=='entry':
   for z in (L+(H-L)*.65,):
    cbox(tag,'aluminum-light',X+th,x-th,y-.032,z-.129,z+.113,.046)
  else:
   for k in range(4):
    z=L+(H-L)*(.19+.16*k)
    cbox(tag,'blind' if (k+j)%3 else 'blind-dark',X+th,x-th,y-.032,z,z+.072,.010)
# Dark reflective planes are opaque, particularly under the entrance.
public_window('05_Public_Entry_Glass_Panels',entryL+.068,entryR-.068,fy-.136,core+.155,core+3.214,6,'entry')
public_window('06_Recessed_Upper_Central_Glass_Panels',entryL+.36,entryR-.35,fy-.039,core+4.913,core+7.19,5,'adjoining')
# Broad horizontal group at the left and narrow upper vertical group on the
# right visibly distinguish the current front. Extensions use conservative
# family/proportions, not asserted measurements.
for j,(a,b) in enumerate([(-17.5,-13.38),(-12.88,-8.72),(-7.91,-4.72),(-3.95,1.26)]):
 public_window('07_West_Window_Bands',a,b,fy-.026,core+4.60,core+6.97,2 if j<3 else 3,'wide')
 if j<3:public_window('08_Ground_Floor_Window_Bands',a+.03,b-.015,fy-.028,core+.865,core+2.78,2,'wide')
for j,x in enumerate([9.73,11.56,13.54,15.36,17.45]):
 public_window('09_Documented_East_Punched_Upper_Lights',x,x+.79,fy-.031,core+4.75,core+7.065,1,'tall')
for a,b in [(9.86,12.53),(12.98,15.49),(15.96,18.27)]:
 public_window('08_Ground_Floor_Window_Bands',a,b,fy-.036,core+1.09,core+2.91,2,'wide')
for z,d in ((core+.260,.088),(core+3.779,.120),(H-.143,.202)):
 cbox('10_Narrow_Stone_Sill_and_Stringer_Bands','stone-shadow',mn,mx,fy+.012,z,z+d,.067)
# A small front sign is redrawn as plain building-name lettering, no logos.
cbox('11_External_Building_Name_Backplate','sign-bronze',entryR+.24,entryR+.72,fy+.008,core+.505,core+2.79,.119)
cbox('11_External_Building_Name_Backplate','sign-letter',entryR+.271,entryR+.689,fy-.102,core+.535,core+.570,.026)
def font_mesh():
 font=bpy.data.fonts.load(str(args.font)) if args.font.exists() else None
 if not font:return
 cv=bpy.data.curves.new('Office name plain text','FONT');cv.body=chr(10).join('산내면행정복지센터');cv.align_x='CENTER';cv.align_y='CENTER'
 cv.size=.233;cv.space_line=.89;cv.extrude=.0015
 cv.font=font;ob=bpy.data.objects.new('12_Originally_Redrawn_Korean_Facade_Name',cv);bpy.context.collection.objects.link(ob)
 ob.location=(entryR+.480,fy-.131,core+1.65);ob.rotation_euler.x=math.pi/2;cv.materials.append(mats['sign-letter'])
 bpy.context.view_layer.objects.active=ob;ob.select_set(True);bpy.ops.object.convert(target='MESH');ob.select_set(False)
 return ob
# Documented dark exterior roof silhouette only. Unverified apparatus or
# other auxiliary elements are not reproduced.
E=H+.267;R=E+2.62;rw=W;rd=D;u=W-8.14
ends=[Vector(v) for v in [(-rw,-rd,E),(rw,-rd,E),(rw,rd,E),(-rw,rd,E)]]
left=Vector((-u,0,R));right=Vector((u,0,R))
roofFaces=[(ends[0],ends[1],right,left),(ends[1],ends[2],right),(ends[2],ends[3],left,right),(ends[3],ends[0],left)]
for i,f in enumerate(roofFaces):
 face('13_Matte_Hip_Roof_Silhouette','roof' if i%2==0 else 'roof-dark',f)
 face('14_Thin_Roof_Edge_Rim','roof-edge',[f[0],f[1],f[1]-Z*.252,f[0]-Z*.252])
 prism('14_Thin_Roof_Edge_Rim','roof-dark',f[0]-Z*.085,f[1]-Z*.085,.16,.20)
for a,b in [(left,right),(ends[0],left),(ends[3],left),(ends[1],right),(ends[2],right)]:
 prism('14_Thin_Roof_Edge_Rim','roof-edge',a+Z*.029,b+Z*.029,.126,.099)
# Dark capped soffit lights remain exterior only; no lighting bodies exported.
cbox('14_Thin_Roof_Edge_Rim','roof-dark',-W,W,rd,H+.119,H+.190,2*rd)
def coll(n):
 c=bpy.data.collections.new(n);scene.collection.children.link(c);return c
objColl=coll('산내면 행정동의 닫힌 외관 메시')
studio=coll('실제 DSM 근접 프리뷰 · 오프라인만')
assets=[];G={}
for (g,m),part in buf.items():G.setdefault(g,[]).append((m,part))
for g,parts in G.items():
 vs=[];fs=[];mi=[]
 for i,(m,(v,f)) in enumerate(parts):
  k=len(vs);vs.extend(v);fs.extend(tuple(k+j for j in a) for a in f);mi.extend([i]*len(f))
 mesh=bpy.data.meshes.new(g);mesh.from_pydata(vs,[],fs);mesh.update()
 if mesh.validate():print('Minor mesh repair',g)
 for m,_ in parts:mesh.materials.append(mats[m])
 for f,i in zip(mesh.polygons,mi):f.material_index=i
 o=bpy.data.objects.new(g,mesh);objColl.objects.link(o);assets.append(o)
sign=font_mesh()
if sign:
 for c in list(sign.users_collection):c.objects.unlink(sign)
 objColl.objects.link(sign);assets.append(sign)
vs=[];fs=[];uniq={}
for t in terrain:
 I=[]
 for p in t:
  k=tuple(round(n,5) for n in (p.x,p.y,p.z-.016))
  if k not in uniq:uniq[k]=len(vs);vs.append(k)
  I.append(uniq[k])
 fs.append(tuple(I))
mesh=bpy.data.meshes.new('Native preview relaxed DSM normals');mesh.from_pydata(vs,[],fs);mesh.materials.append(mats['ground'])
for f in mesh.polygons:f.use_smooth=True
o=bpy.data.objects.new('Preview only actual regional interpolation',mesh);studio.objects.link(o)
cam=bpy.data.objects.new('Two public exterior perspectives',bpy.data.cameras.new('Photographic lens'));studio.objects.link(cam);scene.camera=cam
def view(eye,at,lens):
 cam.location=eye;cam.rotation_euler=(Vector(at)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=lens;cam.data.clip_end=2600
def light(name,tp,loc,power,color,at):
 l=bpy.data.lights.new(name,tp);o=bpy.data.objects.new(name,l);studio.objects.link(o);o.location=loc;o.rotation_euler=(Vector(at)-o.location).to_track_quat('-Z','Y').to_euler();l.energy=power;l.color=color;return l
l=light('Soft slightly golden side sunlight','SUN',(-31,-13,38),2.2,(1.,.916,.818),(0,0,3));l.angle=.106
l=light('Sky reflection from valley','SUN',(22,-35,17),.62,(.72,.82,1.),(0,0,2));l.angle=.28
l=light('Sunrise bounce near right face','SUN',(26,13,21),1.35,(1.,.95,.82),(0,0,2));l.angle=.31
w=bpy.data.worlds.new('Open native valley sky');w.use_nodes=True;scene.world=w
nt=w.node_tree;b=nt.nodes.get('Background');s=nt.nodes.new('ShaderNodeTexSky');s.sky_type='HOSEK_WILKIE';s.turbidity=2.6;s.sun_direction=Vector((-.41,-.51,.75));b.inputs[1].default_value=.56;nt.links.new(s.outputs[0],b.inputs[0])
scene.render.engine='CYCLES';scene.cycles.samples=24;scene.cycles.use_denoising=bool(getattr(bpy.app.build_options,'openimagedenoise',False))
scene.render.resolution_x=1580;scene.render.resolution_y=950;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=94
scene.view_settings.view_transform='AgX';scene.view_settings.look='AgX - Medium High Contrast';scene.view_settings.exposure=.63
views=[('front',(-11,-58,10.15),(0,-2,core+4.43),39),('portico',(8.1,-20.5,4.85),(entryC,fy+.08,core+3.18),39)]
view(*views[0][1:])
scene['coordinate_origin_world_metres']=[center_x,center_y,datum];scene['world_rotation_degrees']=ref['orientationDegrees']
scene['scope']='Only the current south public front and the administrative block roof envelope; no interior, cycle routes or other facilities.'
(out/'grade.json').write_text(json.dumps({'centre':datum,'base':datum+core,'corners':[height(p.x,p.y)+datum for p in P]},indent=2))
bpy.ops.wm.save_as_mainfile(filepath=str(out/'sannae-office.blend'),compress=True)
bpy.context.view_layer.update()
from mathutils import Matrix
origin=Matrix.Translation(Vector((center_x,center_y,datum))*.001) @ Matrix.Rotation(theta,4,'Z') @ Matrix.Scale(.001,4)
native={}
for o in assets:
 native[o]=o.matrix_world.copy();o.matrix_world=origin @ native[o];o.select_set(True)
# glTF cannot translate Blender's procedural stone albedo. Export the same
# calibrated base palette, then restore node links for native Cycles.
rewire=[]
for m in mats.values():
 nt=m.node_tree
 bs=nt.nodes.get('Principled BSDF')
 for link in list(bs.inputs['Base Color'].links):
  rewire.append((nt,link.from_socket,link.to_socket));nt.links.remove(link)
bpy.ops.export_scene.gltf(filepath=str(out/'sannae-office.glb'),export_format='GLB',use_selection=True,export_yup=True,export_apply=False)
for nt,u,v in rewire:nt.links.new(u,v)
for o in assets:o.matrix_world=native[o];o.select_set(False)
print('GROUND',datum,core,'meshes',len(assets))
if args.render:
 for name,eye,at,lens in views:
  view(eye,at,lens)
  if name=='portico':scene.render.resolution_x=1320;scene.render.resolution_y=940
  scene.render.filepath=str(out/('sannae-office-'+name+'.jpg'));bpy.ops.render.render(write_still=True)
