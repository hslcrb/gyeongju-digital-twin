"""Northern Gyeongju Welfare Centre, public concave facade and verified exterior footprint."""
import argparse,json,math,random,sys
from pathlib import Path
import bpy
from mathutils import Vector
from mathutils.geometry import tessellate_polygon
p=argparse.ArgumentParser();p.add_argument('output',type=Path);p.add_argument('--render',action='store_true')
p.add_argument('--font',type=Path,default=Path('/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc'))
args=p.parse_args(sys.argv[sys.argv.index('--')+1:]);out=args.output.resolve();out.mkdir(parents=True,exist_ok=True)
R=Path(__file__).resolve().parents[1]
ref=json.loads((R/'data/angang-office.json').read_text());context=json.loads((R/'data/angang-context.json').read_text())
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene;scene.unit_settings.system='METRIC'
rng=random.Random(1354179559)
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
 'stone':(.574,.493,.405,.89),'stone-cool':(.582,.528,.452,.92),'stone-warm':(.632,.543,.429,.90),
 'stone-shadow':(.492,.485,.454,.94),'joint':(.377,.366,.337,.93),'base-dark':(.408,.384,.351,.95),
 'aluminum':(.495,.511,.500,.66),'aluminum-shadow':(.303,.341,.340,.75),'aluminum-light':(.614,.623,.603,.59),
 'glass-main':(.089,.251,.397,.30),'glass-light':(.130,.319,.452,.27),'glass-dark':(.046,.143,.219,.34),
 'blind':(.293,.365,.355,.54),'blind-dark':(.188,.278,.270,.60),'roof':(.092,.121,.124,.86),
 'roof-dark':(.066,.090,.095,.90),'roof-edge':(.117,.132,.134,.86),
 'sign-bronze':(.086,.087,.086,.84),'sign-letter':(.75,.759,.722,.63),'ground':(.142,.189,.088,.97)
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
PO=ring(ref['footprint']);P=ccw(PO)
assert P[0]==PO[0]
A,C,B=(P[i] for i in ref['facadeVertexIndices'])
L=C.lerp(A,.242);R=C.lerp(B,.214)
F=[A,L]+[L*(1-t)**2+C*2*t*(1-t)+R*t*t for t in [k/40 for k in range(1,40)]]+[R,B]
ds=[0.]
for a,b in zip(F,F[1:]):ds.append(ds[-1]+(b-a).length)
from bisect import bisect_right
length=ds[-1];C0=(ds[1]+ds[-2])*.5
entry=(C0-3.56,C0+3.56)
def coord(s):
 k=max(0,min(len(ds)-2,bisect_right(ds,s)-1))
 df=F[k+1]-F[k];u=(s-ds[k])/(ds[k+1]-ds[k]);v=df.normalized()
 return F[k]+df*u,Vector((v.y,-v.x,0))
def pp(s,z,d=0):
 p,n=coord(s);return p+n*d+Z*z
def face2(g,m,a,b,L,H,d=0,flip=False):
 a=max(0.,a);b=min(length,b)
 if b<=a+.005:return
 I=[a]+[c for c in ds if a+1e-6<c<b-1e-6]+[b]
 for l,r in zip(I,I[1:]):
  v=[pp(l,L,d),pp(r,L,d),pp(r,H,d),pp(l,H,d)]
  face(g,m,v[::-1] if flip else v)
def line(g,m,a,b,Z0,d,w=.05,t=.06):
 I=[a]+[c for c in ds if a+.0001<c<b-.0001]+[b]
 for l,r in zip(I,I[1:]):prism(g,m,pp(l,Z0,d),pp(r,Z0,d),w,t)
G=[height(p.x,p.y) for p in P]
# Use the median grade as structural datum if the regional DSM is tilted.
# The foot itself follows every exact endpoint and holds the top watertight.
grade=max(G)+.067
core=grade+.142
ht=core+12.85
g0,g1,g2,zR=core+.28,core+3.56,core+7.77,ht-.22
def ground_under(v):return height(v.x,v.y)-.10
boundary=P[:2]+F[1:]+P[4:]
for i,(a,b) in enumerate(zip(boundary,boundary[1:]+boundary[:1])):
 face('00_DSM_Exact_Closed_Foundation','base-dark',[a+Z*ground_under(a),b+Z*ground_under(b),b+Z*g0,a+Z*g0])
 if i==0 or i>=len(F):
  face('01_Administrative_Block_Opaque_Side_Return','stone-shadow',[a+Z*g0,b+Z*g0,b+Z*ht,a+Z*ht])
  # Flat neutral side returns, no guessed openings or loading features.
  quad('01_Administrative_Block_Opaque_Side_Return','stone-cool',a,b,ht-.13,ht+.14,.022)
# Photo-proven external blue baseline glazing (opaque pane only).
face2('01_Administrative_Block_Opaque_Side_Return','stone-shadow',0,length,g0,ht,-1.41)
face2('02_Front_Baseline_Blue_Glazing','glass-dark',0,length,g0,g1,-.009)
for k in range(int(length/1.48)):
 s=k*length/int(length/1.48)
 prism('03_Thin_Metal_Front_Mullions','aluminum-light',pp(s,g0,.015),pp(s,g1,.015),.056,.06)
for k,z in enumerate([g0+.013,g1-.08,g1+.055,g2-.066,zR-.03]):
 line('03_Thin_Metal_Front_Mullions','aluminum' if k!=1 else 'aluminum-shadow',0,length,z,.038,.071,.066)
# Recessed central hall exterior wall; no accessible interior and no
# illumination hidden within the surrounding shell.
e0,e1=entry;cZ0=core+2.11;cZ1=core+11.36;dig=-1.13
face2('04_Main_Deep_Recess_Opaque_Grid_Glass','glass-dark',e0,e1,cZ0,cZ1,dig)
for k in range(7):
 s=e0+(e1-e0)*k/6
 prism('05_Fine_Central_Glazed_Grid','aluminum-light',pp(s,cZ0,dig+.055),pp(s,cZ1,dig+.055),.083,.066)
 if k==6:continue
 r=e0+(e1-e0)*(k+1)/6
 for j in range(8):
  a=cZ0+(cZ1-cZ0)*j/8;b=cZ0+(cZ1-cZ0)*(j+1)/8
  face2('06_Panes_Reference_Tinted_Steel_Blue',['glass-main','glass-light','glass-dark'][(k*5+j*7)%8%3],s+.046,r-.046,a+.041,b-.041,dig+.041)
for j in range(9):
 z=cZ0+(cZ1-cZ0)*j/8;line('05_Fine_Central_Glazed_Grid','aluminum-light',e0,e1,z,dig+.062,.071,.066)
for e,s in ((e0,-1),(e1,1)):
 p=[pp(e,cZ0,0),pp(e,cZ0,dig),pp(e,cZ1,dig),pp(e,cZ1,0)]
 face('07_Solid_Stone_Recess_Reveals','stone-warm',p if s==1 else p[::-1])
for z in (cZ0,cZ1):
 for a,b in zip([e0]+[d for d in ds if e0<d<e1],[d for d in ds if e0<d<e1]+[e1]):
  face('07_Solid_Stone_Recess_Reveals','stone-shadow',[pp(a,z),pp(b,z),pp(b,z,dig),pp(a,z,dig)])
face2('08_Stone_High_Band_Above_Deep_Reveal','stone',e0,e1,cZ1,zR,0)
# Light local limestone panel look from the photo. The interval table carries
# only outward-facing display-window proportions, not an interior layout.
cells=[]
for lo,hi,start,d in [(0,e0,1.12,0),(e1,length,e1+1.62,1)]:
 p=start;j=0
 while p<hi-.72:
  w=[.68,1.82,.89,2.06,1.33,2.36,.82,1.56][(j+3*d)%8]*.91
  q=min(p+w,hi-.24)
  if q-p>.27:cells.append((p,q,j,d))
  p+=w+(.68 if j%3==0 else 1.13);j+=1
def coverage(a,b,intervals):
 p=a
 for l,h in sorted(intervals):
  if h<=p:continue
  if l>=b:break
  if l>p+.003:yield p,min(b,l)
  p=max(p,h)
  if p>=b:return
 if p<b:yield p,b
for lev,(low,high) in enumerate(((g1,g2),(g2,zR))):
 active=[(l,r) for l,r,j,d in cells if (lev+j+2*d)%7!=0]
 # Alternating stone width plus tight, shallow joints.
 blocked=sorted([(e0,e1)]+active)
 factor=1.27
 for scalePass,(a,b) in enumerate(coverage(0,length,blocked)):
  p=a
  while p<b-.004:
   h=min(b,p+factor)
   for k in range(6):
    z=low+(high-low)*k/6;q=low+(high-low)*(k+1)/6
    m=['stone','stone-cool','stone','stone-warm'][(int(p*13)+k*7+lev*11)%4]
    face2('09_Small_Varying_Beige_Stone_Panels',m,p+.001,h-.003,z+.003,q-.004)
   p=h
 for j,(a,b) in enumerate(active):
  face2('10_Punched_Tall_Blue_Exterior_Lights','glass-dark',a,b,low,high,-.012)
  for k in range(4):
   v=low+(high-low)*k/4;w=low+(high-low)*(k+1)/4
   face2('10_Punched_Tall_Blue_Exterior_Lights',['glass-main','glass-light','glass-dark'][(lev+2*k+j)%3],a+.035,b-.035,v+.026,w-.021,.016)
  for t in (a,b):prism('11_Visible_White_Glazing_Frames','aluminum-light',pp(t,low,.037),pp(t,high,.037),.068,.052)
  for k in range(5):line('11_Visible_White_Glazing_Frames','aluminum-light',a,b,low+(high-low)*k/4,.047,.045,.054)
# Simple opaque lower portion of the central public front. No functional
# physical path or internal layout.
face2('12_Closed_Public_Entry_Reflective_Panels','glass-dark',e0+.25,e1-.25,g0,cZ0,.14)
for i in range(7):
 s=e0+.25+(e1-e0-.50)*i/6
 prism('12_Closed_Public_Entry_Reflective_Panels','aluminum-light',pp(s,g0,.174),pp(s,core+2.78,.174),.079,.069)
line('12_Closed_Public_Entry_Reflective_Panels','aluminum-light',e0+.24,e1-.24,core+1.14,.193,.080,.107)
face2('08_Stone_High_Band_Above_Deep_Reveal','stone-shadow',0,length,zR,ht,0)
# Roof geometry adheres to the full OSM exterior, while the dark fascia
# gently overhangs the public curved front. No unverified roof apparatus.
Q=list(P)
polyfloor('13_Dark_Tracked_Roof_Silhouette','roof-edge',Q,ht+1.36)
polyfloor('13_Dark_Tracked_Roof_Silhouette','roof-dark',Q,ht+.02)
for tri in tess(Q):face('14_Dark_Broad_Continuous_Exterior_Cornice','roof-dark',[p+Z*(ht+.86) for p in tri[::-1]])
for i,(a,b) in enumerate(zip(Q,Q[1:]+Q[:1])):
 quad('14_Dark_Broad_Continuous_Exterior_Cornice','roof-dark',a,b,ht+.86,ht+1.35)
 for u in [0,.25,.50,.75]:
  if i not in (1,2):continue
  f=a.lerp(b,u)
  taper('14_Dark_Broad_Continuous_Exterior_Cornice','aluminum-shadow',tuple(f+Z*(ht-.02)),tuple(f+Z*(ht+.96)),.245,.245,12)
 for off in (.88,1.30):
  prism('14_Dark_Broad_Continuous_Exterior_Cornice','roof-edge',a+Z*(ht+off),b+Z*(ht+off),.066,.094)
# Public-facing slender canopy and two columns from the photograph.
M,N=coord(C0);T=Vector((-N.y,N.x,0))
def locF(x,y,z):return M+T*x+N*y+Z*z
def vestibule(g,m,W,Y0,Y1,Z0,Z1):
 V=[locF(a,b,Z0) for a,b in [(-W,Y0),(W,Y0),(W,Y1),(-W,Y1)]]
 H=[v+Z*(Z1-Z0) for v in V]
 for i in range(4):
  j=(i+1)%4
  face(g,m,[V[i],V[j],H[j],H[i]])
 face(g,m,H);face(g,m,V[::-1])
vestibule('15_Small_Exterior_Public_Canopy','roof-dark',3.97,.02,2.08,core+2.83,core+3.48)
vestibule('15_Small_Exterior_Public_Canopy','aluminum-shadow',4.01,2.056,2.145,core+2.91,core+3.46)
for x in (-3.56,3.56):
 taper('16_Exterior_Canopy_Two_Columns','aluminum-shadow',locF(x,1.91,g0),locF(x,1.91,core+2.91),.191,.181,16)
for x in (-3.5,0,3.5):
 # Anonymous exterior metal panel seams, not event display content.
 prism('15_Small_Exterior_Public_Canopy','roof-edge',locF(x,2.152,core+3.04),locF(x,2.152,core+3.29),.025,.019)
def font_mesh():
 font=bpy.data.fonts.load(str(args.font)) if args.font.exists() else None
 if not font:return
 cv=bpy.data.curves.new('Public facility name','FONT');cv.body='북경주행정복지센터';cv.align_x='CENTER';cv.align_y='CENTER'
 cv.size=.355;cv.extrude=.002;cv.font=font
 ob=bpy.data.objects.new('17_Plain_Korean_Public_Facility_Name',cv);bpy.context.collection.objects.link(ob)
 from mathutils import Matrix
 ob.matrix_world=Matrix(((T.x,0,N.x,0),(T.y,0,N.y,0),(T.z,1,N.z,0),(0,0,0,1)))
 ob.location=locF(0,2.157,core+3.212)
 cv.materials.append(mats['sign-letter']);bpy.context.view_layer.objects.active=ob;ob.select_set(True)
 bpy.ops.object.convert(target='MESH');ob.select_set(False)
 return ob
def coll(n):
 c=bpy.data.collections.new(n);scene.collection.children.link(c);return c
objColl=coll('비화원로 47 | 안강 본동의 공개 외피')
studio=coll('실제 DSM 프리뷰 · 카메라와 빛은 오프라인')
assets=[];GG={}
for (g,m),part in buf.items():GG.setdefault(g,[]).append((m,part))
for g,parts in GG.items():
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
scene.render.engine='CYCLES';scene.cycles.samples=20;scene.cycles.use_denoising=bool(getattr(bpy.app.build_options,'openimagedenoise',False))
scene.render.resolution_x=1580;scene.render.resolution_y=950;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=94
scene.view_settings.view_transform='AgX';scene.view_settings.look='AgX - Medium High Contrast';scene.view_settings.exposure=.63
views=[('facade',tuple(M+N*76+T*(-7)+Z*(core+15.2)),tuple(M+T*2.2+Z*(core+6.4)),35),('glazing',tuple(M+N*21+T*6+Z*(core+5.7)),tuple(M+Z*(core+6.02)),41)]
view(*views[0][1:])
scene['coordinate_origin_world_metres']=[center_x,center_y,datum]
scene['scope']='Only the standing main block and its public facade; no interior, routes, lot or operational features.'
(out/'grade.json').write_text(json.dumps({'centre':datum,'base':datum+core,'corners':[datum+c for c in G],'front':[M.x,M.y],'facadeNormal':[N.x,N.y]},indent=2))
bpy.ops.wm.save_as_mainfile(filepath=str(out/'angang-office.blend'),compress=True)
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
bpy.ops.export_scene.gltf(filepath=str(out/'angang-office.glb'),export_format='GLB',use_selection=True,export_yup=True,export_apply=False)
for nt,u,v in rewire:nt.links.new(u,v)
for o in assets:o.matrix_world=native[o];o.select_set(False)
print('GROUND',datum,core,'meshes',len(assets))
if args.render:
 for name,eye,at,lens in views:
  view(eye,at,lens)
  if name=='glazing':scene.render.resolution_x=1360;scene.render.resolution_y=980
  scene.render.filepath=str(out/('angang-office-'+name+'.jpg'));bpy.ops.render.render(write_still=True)
