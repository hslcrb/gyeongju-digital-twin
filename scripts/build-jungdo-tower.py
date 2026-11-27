"""Nine-tier modern Jungdo Tower: closed public shell in Bomun, Gyeongju."""
import argparse,json,math,random,sys
from pathlib import Path
import bpy
from mathutils import Vector
from mathutils.geometry import tessellate_polygon
p=argparse.ArgumentParser();p.add_argument('output',type=Path);p.add_argument('--render',action='store_true')
p.add_argument('--font',type=Path,default=Path('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'))
args=p.parse_args(sys.argv[sys.argv.index('--')+1:]);out=args.output.resolve();out.mkdir(parents=True,exist_ok=True)
R=Path(__file__).resolve().parents[1]
ref=json.loads((R/'data/gyeongju-jungdo-tower-exterior.json').read_text());context=json.loads((R/'data/gyeongju-jungdo-tower-context.json').read_text())
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene;scene.unit_settings.system='METRIC'
rng=random.Random(566064600)
center_x,center_y=ref['projectedCenter'];theta=math.radians(ref['rotationDegrees']);U,V=math.cos(theta),math.sin(theta)
def world(x,y):return (center_x+U*x-V*y,center_y+V*x+U*y)
def regional_height(x,y):
 x,y=world(x,y)
 for A,B,C in context['ground']:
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
'stone-mid':(.41,.43,.429,.88),'stone-light':(.54,.566,.555,.87),'stone-dark':(.316,.340,.339,.91),
'stone-rail':(.68,.697,.692,.85),'stone-joint':(.31,.324,.309,.94),'timber-red':(.30,.12,.054,.83),
'timber-light':(.43,.196,.083,.80),'timber-deep':(.191,.073,.035,.90),'timber-shadow':(.104,.045,.026,.88),
'rafter-gold':(.434,.243,.105,.88),'dark-eave':(.079,.083,.079,.86),'white-end':(.608,.466,.287,.91),
'roof-slate':(.033,.048,.064,.74),'tile-blue':(.047,.068,.085,.76),'tile-grey':(.060,.076,.092,.78),
'tile-edge':(.053,.066,.067,.83),'closed-window':(.043,.065,.059,.55),'glazing-high':(.080,.136,.129,.28),
'glazing-low':(.055,.088,.090,.30),'gold-mid':(.740,.476,.049,.43),'gold-line':(.906,.662,.102,.39),
'gold-deep':(.378,.200,.024,.64),'gold-front':(.937,.696,.098,.41),'bronze':(.310,.199,.061,.62),
'gold-metal':(.675,.429,.101,.35),'gold-highlight':(.86,.595,.168,.32),'ground':(.211,.241,.135,.95),
}
mats={}
for n,(*c,r) in palette.items():
 m=bpy.data.materials.new(n);m.use_nodes=True;m.diffuse_color=(*c,1);bs=m.node_tree.nodes.get('Principled BSDF')
 bs.inputs['Base Color'].default_value=(*c,1);bs.inputs['Roughness'].default_value=r
 if n.startswith('glazing'):bs.inputs['Metallic'].default_value=.20;bs.inputs['Coat Weight'].default_value=.36
 if n.startswith('gold'):bs.inputs['Metallic'].default_value=.55 if n in ('gold-metal','gold-highlight') else .19
 if n.startswith(('stone-','timber-','roof-')):
  nt=m.node_tree;tc=nt.nodes.new('ShaderNodeTexCoord');N=nt.nodes.new('ShaderNodeTexNoise');N.inputs['Scale'].default_value=13.;N.inputs['Detail'].default_value=3.
  B=nt.nodes.new('ShaderNodeBump');B.inputs['Strength'].default_value=.29;B.inputs['Distance'].default_value=.021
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
terrain=[ccw([local(v) for v in tri]) for tri in context['previewGround']]
Z=Vector((0,0,1))
def rect(a,b,c,d):return [Vector((x,y,0)) for x,y in ((a,b),(c,b),(c,d),(a,d))]
def shelf(g,m,p,z): 
 for T in tess(ccw(p)):face(g,m,[q+Z*z for q in T])
def sq(r):return rect(-r,-r,r,r)
def qxy(side,x,y,z):
 return Vector(((x,y,z),(-y,x,z),(-x,-y,z),(y,-x,z))[side])
def band(g,m,s,A,B,Y,lo,hi):
 face(g,m,[qxy(s,B,Y,lo),qxy(s,A,Y,lo),qxy(s,A,Y,hi),qxy(s,B,Y,hi)])
def beam(g,m,s,A,B,Y,zz,w,depth):
 prism(g,m,qxy(s,A,Y,zz),qxy(s,B,Y,zz),w,depth)

floor0=max(height(p.x,p.y) for p in P)+.48
edges=[(p,q) for p,q in zip(P,P[1:]+P[:1])]
# Original map base, grade-conforming, with only the surrounding identifiable
# stone rim. The mesh is not an implied building access plan.
for i,(A,B) in enumerate(edges):
 n=nrm(A,B)
 face('00_Mapped_Stone_Footing','stone-dark',[A+Z*(height(A.x,A.y)-.25),B+Z*(height(B.x,B.y)-.25),B+Z*(floor0-.18),A+Z*(floor0-.18)])
 quad('00_Mapped_Stone_Footing','stone-mid',A,B,floor0-.18,floor0-.06)
 quad('00_Mapped_Stone_Footing','stone-light',A,B,floor0-.06,floor0+.088,.025)
 for j in range(13):
  a=A.lerp(B,j/13+.002);b=A.lerp(B,(j+1)/13-.002)
  quad('01_Base_Weakened_Granite_Joints','stone-light' if j%4==0 else 'stone-mid',a,b,floor0-.174,floor0-.074,.013)
 # Shallow visible pale granite sill, with no additional grounds/outbuilding.
 h=floor0+.94
 pos=[A.lerp(B,k/14)+Vector((-n.x*.32,-n.y*.32,0)) for k in range(15)]
 for j,C in enumerate(pos):
  taper('02_Public_Stone_Balustrade','stone-rail',C+Z*(floor0+.063),C+Z*h,.093,.074,8)
  taper('02_Public_Stone_Balustrade','stone-light',C+Z*h,C+Z*(h+.134),.14,.089,8)
  if j>=len(pos)-1:continue
  D=pos[j+1]
  for dz in (.29,.755):prism('02_Public_Stone_Balustrade','stone-rail',C+Z*(floor0+dz),D+Z*(floor0+dz),.131,.119)
shelf('03_Mapped_Stone_Floor','stone-light',P,floor0+.057)

# Hand-set rooflines in metres; public measurements describe 68 m roof body
# and roughly 85 m to finial. Intermediate taper/eaves are photo interpretation.
eaves=[10.35,18.62,25.96,33.20,39.98,46.31,52.42,58.08,63.73]
radii=[15.30,13.78,12.82,12.08,11.41,10.84,10.36,9.91,9.35]
walls=[10.88,9.98,9.18,8.43,7.99,7.42,7.07,6.69,6.32]
for i,(h,R,W) in enumerate(zip(eaves,radii,walls)):
 g=f'{i+1:02d}'
 roofg=g+'_Roof_Curved_Giwa_Surface'
 trim=g+'_Eave_Barrel_Tile_and_Hip'
 structure=g+'_Timber_Exterior_Cornice'
 panel=g+'_Closed_Wood_and_Glazing'
 balcony=g+'_Golden_Exterior_Balustrade'
 lower=(floor0+.067) if i==0 else eaves[i-1]+1.82
 upper=h-.84
 RY=.993*R
 # Each exterior tier has closed background without any furnished space.
 for s in range(4):
  band(panel,'timber-deep',s,-W,W,W,lower,upper+.34)
  low=lower+.38;top=upper-.78
  count=7 if i==0 else (7 if i<4 else 5)
  margin=.35;w=(2*W-2*margin)/count
  for j in range(count):
   x0=-W+margin+j*w;x1=x0+w
   for a,material in ((x0,'timber-red'),(x1,'timber-light')):
    taper(structure,material,qxy(s,a,W+.102,lower-.053),qxy(s,a,W+.102,upper+.16),.160 if i else .23,.145 if i else .20,8)
   if i:
    # Closed reddish panel below the glazed register and exposed timber ties
    # above it; the exterior window silhouette stays deeper than the section.
    band(panel,'timber-red',s,x0+.14,x1-.15,W+.061,low+.06,low+(top-low)*.24)
    band(panel,'timber-light',s,x0+.15,x1-.16,W+.062,top-.14,top+.37)
    for xx in (x0+.29,x1-.30):
     prism(structure,'rafter-gold',qxy(s,xx,W+.132,top+.17),qxy(s,xx+(.28 if xx<x0+w/2 else -.28),W+.193,upper-.22),.081,.101)
    for xx in (x0+w*.39,x0+w*.64):
     prism(panel,'timber-light',qxy(s,xx,W+.057,low+.31),qxy(s,xx,W+.077,top-.062),.047,.054)
   band(panel,'glazing-high' if (i+j+s)%5==0 else 'glazing-low' if i==0 else 'closed-window',s,x0+.232,x1-.226,W+.047,low,top)
   for z in (low-.02,top-.08,top-.61):
    beam(panel,'timber-light',s,x0+.18,x1-.19,W+.083,z,.125,.091)
   if i==0:
    # Recognizable exterior gold grid and seven framed first-story bays: no interior.
    for c in range(8):
     X0=x0+.303+c*(w-.58)/7
     prism(panel,'gold-mid',qxy(s,X0,W+.112,low+.031),qxy(s,X0,W+.112,top),.057,.066)
    for jj in range(7):
     zz=low+(top-low)*jj/7
     beam(panel,'gold-line',s,x0+.247,x1-.246,W+.134,zz,.043,.059)
   # Three shallow corbel layers in alternating red-brown timbers.
   Xc=(x0+x1)/2
   for x in (x0+.11,Xc):
    for k in range(3):
     zz=upper-.56+k*.219
     beam(structure,['timber-light','timber-red','rafter-gold'][k],s,x-.28-k*.085,x+.28+k*.085,W+.32+k*.174,zz,.165,.226)
     prism(structure,'timber-deep',qxy(s,x,W-.02,zz+.071),qxy(s,x,W+.63+k*.16,zz+.071),.175,.146)
  for z,m,d in [(lower+.13,'timber-shadow',.155),(upper-.76,'timber-red',.21),(upper+.02,'timber-light',.24),(h-.59,'timber-deep',.23)]:
   beam(structure,m,s,-W-.45,W+.45,W+.041,z,d,d)
  if i:
   # Distinctive external gold apron. It is a solid closed cladding with shallow
   # raised geometry, preserving its silhouette/visual rhythm as LOD distance grows.
   bb=W+.68;zz=lower-.02
   for a,m,d in [(zz-.11,'gold-deep',.111),(zz+.14,'gold-line',.091),(zz+.91,'gold-front',.121),(zz+1.018,'gold-mid',.116)]:
    beam(balcony,m,s,-bb,bb,bb,a,d,d)
   band(balcony,'gold-mid',s,-bb,bb,bb-.06,zz+.18,zz+.86)
   repeats=max(15,round(2*bb/.885))
   for j in range(repeats):
    a=-bb+(2*bb*j/repeats);b=-bb+(2*bb*(j+1)/repeats);x=(a+b)/2
    prism(balcony,'gold-front',qxy(s,a,bb+.037,zz+.12),qxy(s,a,bb+.037,zz+.95),.054,.050)
    face(balcony,'gold-deep',[qxy(s,x-.24,bb-.022,zz+.29),qxy(s,x-.24,bb-.022,zz+.77),qxy(s,x+.24,bb-.022,zz+.77),qxy(s,x+.24,bb-.022,zz+.29)])
    # A generic shallow geometric tracery, not an exact motif transcription.
    for rr in range(2):
     z=zz+.403+rr*.235
     prism(balcony,'gold-line',qxy(s,x-.155,bb+.019,z),qxy(s,x+.155,bb+.019,z),.026,.031)
    prism(balcony,'gold-line',qxy(s,x,bb+.019,zz+.34),qxy(s,x,bb+.019,zz+.72),.036,.035)

  rise=1.82 if i<8 else 68-h
  corner=1.27-.053*i
  def rr(u,t):
   f=(R+(W-.17-R)*u) if i<8 else R*(1-u)
   z=h+rise*(u**1.29)+corner*(abs(t)**4)*(1-u)**2
   return qxy(s,t*f,f*.993,z)
  NX,NY=22,9
  for j in range(NX):
   v=-1+j*2/NX;w=v+2/NX
   for k in range(NY):
    a=k/NY;b=(k+1)/NY
    face(roofg,'roof-slate',[rr(a,w),rr(a,v),rr(b,v),rr(b,w)] if i<8 or k<NY-1 else [rr(a,w),rr(a,v),rr(b,v)])
  # Batched real convex rib rows and small eave nose cap. Finer than distant
  # canopy silhouette, without thousands of new scene objects.
  count=max(33,round(2*R/.76))
  for j in range(1,count):
   t=-1+2*j/count
   d=.34/count
   A=rr(0,t);B=rr(0,t+.12/count)
   taper(trim,'tile-edge',A-Z*.15,A-Z*.045,.132 if i<4 else .110,.116 if i<4 else .093,6)
   for k in range(7):
    a=k/7;b=(k+1)/7
    if i==8 and k==6:b=.986
    p0,p1,p2,p3=rr(a,t-d),rr(b,t-d),rr(b,t+d),rr(a,t+d)
    q0=rr(a,t)+Z*.054;q1=rr(b,t)+Z*.054
    face(roofg,'tile-grey' if (j+i)%5 else 'tile-blue',[p0,q0,q1,p1])
    face(roofg,'tile-blue',[q0,p3,p2,q1])
  # Main silhouette edge and rafter undersides in timber.
  for j in range(24):
   t=-1+2*j/24;u=t+2/24
   A=rr(0,t);B=rr(0,u)
   prism(trim,'tile-edge',A-Z*.063,B-Z*.063,.191,.193)
   prism(trim,'timber-light',A-Z*.222,B-Z*.222,.161,.113)
   prism(trim,'timber-deep',A-Z*.338,B-Z*.338,.168,.111)
   if j<16:
    A=rr(j/16,-1);B=rr((j+1)/16,-1)
    prism(trim,'tile-edge',A+Z*.078,B+Z*.078,.284,.281)
  for j in range(33):
   t=-1+(j+.5)*2/33
   A=rr(.027,t)-Z*.39
   B=qxy(s,t*(W+.3),W+.28,upper-.29)
   taper(structure,'timber-light',A,B,.074,.102,6)
   taper(structure,'white-end',A-Z*.006,A+Z*.03,.076,.075,6)
  # Corner direction has one tapered upturned charcoal accent.
  C=rr(0,-1)
  taper(trim,'tile-edge',C-Z*.039,C+(C-B).normalized()*.213+Z*.232,.158,.082,8)
 if i<8:shelf(roofg,'roof-slate',sq(W-.16),h+rise)
# Golden tower finial: plain architectural approximation to public photos.
spire='10_Gold_Finial_Design'
C=lambda z:(0,0,z)
taper(spire,'bronze',C(67.85),C(68.62),.92,.78,20)
taper(spire,'gold-metal',C(68.39),C(70.49),.81,.66,24)
for j in range(12):
 zz=70.38+j*.865;r=.85-j*.041
 taper(spire,'gold-metal',C(zz),C(zz+.272),r*.87,r,20)
 taper(spire,'gold-highlight',C(zz+.272),C(zz+.46),r,r*.79,20)
 taper(spire,'bronze',C(zz+.46),C(zz+.856),r*.57,r*.58,16)
taper(spire,'gold-metal',C(80.32),C(83.99),.382,.14,20)
for h,R in ((81.21,.42),(82.42,.31),(83.76,.217)):
 taper(spire,'gold-highlight',C(h-.141),C(h),R*.72,R,16)
 taper(spire,'gold-metal',C(h),C(h+.147),R,R*.68,16)
taper(spire,'gold-highlight',C(83.99),C(85.0),.153,.002,16)

def coll(n):
 c=bpy.data.collections.new(n);scene.collection.children.link(c);return c
plinth=coll('석조 기단 · 실제 OSM 윤곽');studio=coll('Cycles 공개 외관 구도 | 웹 제외')
levels=[coll(f'{i+1:02d}층 | 외피만') for i in range(9)]
spireC=coll('상륜부 · 공개 전경 형상')
assets=[];G={}
for (g,m),part in buf.items():G.setdefault(g,[]).append((m,part))
for g,parts in G.items():
 vs=[];fs=[];mi=[]
 for i,(m,(v,f)) in enumerate(parts):
  k=len(vs);vs.extend(v);fs.extend(tuple(k+j for j in a) for a in f);mi.extend([i]*len(f))
 mesh=bpy.data.meshes.new(g);mesh.from_pydata(vs,[],fs);mesh.update()
 if mesh.validate():print('Repair minor clipped face',g)
 for m,_ in parts:mesh.materials.append(mats[m])
 for f,i in zip(mesh.polygons,mi):f.material_index=i
 o=bpy.data.objects.new(g,mesh)
 K=int(g[:2])
 (plinth if 'Stone' in g or '_Granite_' in g else spireC if K==10 else levels[K-1]).objects.link(o)
 assets.append(o)
vs=[];fs=[]
for t in terrain:
 j=len(vs);vs.extend([(p.x,p.y,p.z-.023) for p in t]);fs.append((j,j+1,j+2))
mesh=bpy.data.meshes.new('Preview compatible DSM')
unique={};smooth_verts=[];smooth_faces=[]
for f in fs:
 q=[]
 for i in f:
  v=vs[i];k=tuple(round(n,6) for n in v)
  if k not in unique:unique[k]=len(smooth_verts);smooth_verts.append(v)
  q.append(unique[k])
 smooth_faces.append(tuple(q))
mesh.from_pydata(smooth_verts,[],smooth_faces);mesh.materials.append(mats['ground'])
for p in mesh.polygons:p.use_smooth=True
# Neutral grass color for the render studio only, no mesh terrain changes.
mn=mats['ground'].node_tree;bs=mn.nodes.get('Principled BSDF');coord=mn.nodes.new('ShaderNodeTexCoord')
noi=mn.nodes.new('ShaderNodeTexNoise');noi.inputs['Scale'].default_value=.035;noi.inputs['Detail'].default_value=3.7
ramp=mn.nodes.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].position=.19
ramp.color_ramp.elements[0].color=(.172,.200,.094,1.);ramp.color_ramp.elements[1].position=.83
ramp.color_ramp.elements[1].color=(.238,.271,.168,1.)
mn.links.new(coord.outputs['Object'],noi.inputs['Vector']);mn.links.new(noi.outputs['Fac'],ramp.inputs['Fac'])
mn.links.new(ramp.outputs['Color'],bs.inputs['Base Color'])
o=bpy.data.objects.new('Preview only limited regional terrain',mesh);studio.objects.link(o)
cam=bpy.data.objects.new('Public pagoda photographic angles',bpy.data.cameras.new('Public ground elevation lens'));studio.objects.link(cam);scene.camera=cam
def view(eye,at,lens):
 cam.location=eye;cam.rotation_euler=(Vector(at)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=lens;cam.data.clip_end=2000
def light(name,tp,loc,power,color,at):
 l=bpy.data.lights.new(name,tp);o=bpy.data.objects.new(name,l);studio.objects.link(o);o.location=loc;o.rotation_euler=(Vector(at)-o.location).to_track_quat('-Z','Y').to_euler();l.energy=power;l.color=color;return l
l=light('Public morning warm sun','SUN',(-37,-85,79),2.75,(1.,.868,.708),(0,0,22));l.angle=.13
fill=light('Soft reflected courtyard fill','SUN',(79,-32,64),.66,(.66,.76,1.),(0,0,26));fill.angle=.30
w=bpy.data.worlds.new('Open sky preview');w.use_nodes=True;scene.world=w
nt=w.node_tree;b=nt.nodes.get('Background');s=nt.nodes.new('ShaderNodeTexSky');s.sky_type='HOSEK_WILKIE';s.turbidity=2.65;s.sun_direction=Vector((-.35,-.54,.76));b.inputs[1].default_value=.59;nt.links.new(s.outputs[0],b.inputs[0])
scene.render.engine='CYCLES';scene.cycles.samples=27;scene.cycles.use_denoising=bool(getattr(bpy.app.build_options,'openimagedenoise',False))
scene.render.resolution_x=1130;scene.render.resolution_y=1510;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=94
scene.view_settings.view_transform='AgX';scene.view_settings.look='AgX - Medium High Contrast';scene.view_settings.exposure=.66
views=[('overview',(78,-124,73),(0,0,43),42),('public-angle',(-59,-99,9),(0,0,43.5),34)]
view(*views[0][1:])
scene['coordinate_origin_world_metres']=[center_x,center_y,datum];scene['world_rotation_degrees']=ref['rotationDegrees']
scene['scope']='Contemporary Jungdo Tower in Hwangnyongwon; public exterior only, closed exterior shell'
bpy.ops.wm.save_as_mainfile(filepath=str(out/'gyeongju-jungdo-tower-exterior.blend'),compress=True)
for o in assets:o.location=(center_x*.001,center_y*.001,datum*.001);o.rotation_euler.z=theta;o.scale=(.001,.001,.001);o.select_set(True)
bpy.ops.export_scene.gltf(filepath=str(out/'gyeongju-jungdo-tower-exterior.glb'),export_format='GLB',use_selection=True,export_yup=True,export_apply=False)
for o in assets:o.location=(0,0,0);o.rotation_euler.z=0;o.scale=(1,1,1);o.select_set(False)
print('GROUND',datum,'podium',floor0,'meshes',len(assets))
if args.render:
 for name,eye,at,lens in views:
  view(eye,at,lens);scene.render.filepath=str(out/('gyeongju-jungdo-tower-exterior-'+name+'.jpg'));bpy.ops.render.render(write_still=True)
