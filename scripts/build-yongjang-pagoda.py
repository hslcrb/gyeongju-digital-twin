"""Yongjangsagok Three-story Stone Pagoda and limited natural-rock contact."""
import argparse,json,math,random,sys
from pathlib import Path
import bpy
from mathutils import Vector
from mathutils.geometry import tessellate_polygon
p=argparse.ArgumentParser();p.add_argument('output',type=Path);p.add_argument('--render',action='store_true')
p.add_argument('--font',type=Path,default=Path('/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc'))
args=p.parse_args(sys.argv[sys.argv.index('--')+1:]);out=args.output.resolve();out.mkdir(parents=True,exist_ok=True)
R=Path(__file__).resolve().parents[1]
ref=json.loads((R/'data/yongjang-pagoda.json').read_text());context=json.loads((R/'data/yongjang-context.json').read_text())
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene;scene.unit_settings.system='METRIC'
rng=random.Random(6478262287)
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
'granite':(.449,.404,.328,.93),'granite-light':(.532,.487,.402,.92),'granite-grey':(.396,.375,.319,.93),
'granite-shadow':(.315,.305,.263,.95),'granite-rose':(.463,.391,.306,.94),'edge-mid':(.385,.354,.277,.94),
'edge-muting':(.345,.327,.270,.95),'joint':(.221,.223,.194,.96),'lichen':(.379,.370,.260,.95),'relief-highlight':(.521,.462,.369,.94),
'rock-buff':(.402,.359,.288,.96),'rock-olive':(.331,.315,.263,.96),
'rock-quartz':(.445,.403,.323,.96),'rock-dark':(.347,.319,.258,.97),'ground':(.105,.143,.066,.97)
}
mats={}
for n,(*c,r) in palette.items():
 m=bpy.data.materials.new(n);m.use_nodes=True;m.diffuse_color=(*c,1);bs=m.node_tree.nodes.get('Principled BSDF')
 bs.inputs['Base Color'].default_value=(*c,1);bs.inputs['Roughness'].default_value=r
 if n!='ground':
  nt=m.node_tree;tc=nt.nodes.new('ShaderNodeTexCoord')
  N=nt.nodes.new('ShaderNodeTexNoise');N.inputs['Scale'].default_value=26.;N.inputs['Detail'].default_value=4.4
  M=nt.nodes.new('ShaderNodeTexNoise');M.inputs['Scale'].default_value=1.3;M.inputs['Detail'].default_value=4.
  R=nt.nodes.new('ShaderNodeValToRGB')
  R.color_ramp.elements[0].position=.16;R.color_ramp.elements[0].color=tuple(x*.62 for x in c)+(1,)
  R.color_ramp.elements[1].position=.83;R.color_ramp.elements[1].color=tuple(x*1.16 for x in c)+(1,)
  B=nt.nodes.new('ShaderNodeBump');B.inputs['Strength'].default_value=.28;B.inputs['Distance'].default_value=.023
  for x in (N,M):nt.links.new(tc.outputs['Object'],x.inputs['Vector'])
  nt.links.new(N.outputs['Fac'],B.inputs['Height']);nt.links.new(B.outputs[0],bs.inputs['Normal'])
  nt.links.new(M.outputs['Fac'],R.inputs['Fac']);nt.links.new(R.outputs['Color'],bs.inputs['Base Color'])
 elif n=='ground':
  nt=m.node_tree;tc=nt.nodes.new('ShaderNodeTexCoord')
  N=nt.nodes.new('ShaderNodeTexNoise');N.inputs['Scale'].default_value=.124;N.inputs['Detail'].default_value=4.4
  R=nt.nodes.new('ShaderNodeValToRGB')
  R.color_ramp.elements[0].position=.16;R.color_ramp.elements[0].color=(.058,.086,.055,1)
  R.color_ramp.elements[1].position=.83;R.color_ramp.elements[1].color=(.139,.175,.088,1)
  nt.links.new(tc.outputs['Object'],N.inputs['Vector']);nt.links.new(N.outputs['Fac'],R.inputs['Fac']);nt.links.new(R.outputs['Color'],bs.inputs['Base Color'])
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
def rect(w):return ring([[-w,-w],[w,-w],[w,w],[-w,w]])
def quadZ(g,m,p,q,L,H):
 face(g,m,[p+Z*L,q+Z*L,q+Z*H,p+Z*H])
def shapeFoot(g,m,a,b,bottom,top):
 A=rect(a);B=rect(b)
 for i in range(4):
  j=(i+1)%4
  face(g,m,[A[i]+Z*bottom,A[j]+Z*bottom,B[j]+Z*top,B[i]+Z*top])
 polyZ(g,m,B,top)
def polyZ(g,m,P,z):
 for t in tess(ccw(P)):face(g,m,[u+Z*z for u in t])
def localFace(side,x,y,z):
 return Vector(((x,y,z),(-y,x,z),(-x,-y,z),(y,-x,z))[side])
def squareProfile(g,profiles,k):
 # Near-horizontal eave with weathered corners and subtle turnover.
 point=lambda t,ii,h,z: localFace(ii,t*h,h,z)
 phases=[0,1.12,2.17,3.14]
 tt=[-1,-.917,-.755,-.536,-.276,0,.245,.501,.755,.914,1]
 for j,((w,z,delta,m),(W,H,Delta,M)) in enumerate(zip(profiles,profiles[1:])):
  for side in range(4):
   for u,v in zip(tt,tt[1:]):
    def xyz(t,w,h,d,phase):
     cov=abs(t)
     # No disjoint corners: shifts are along Z and same at both endpoints.
     x0=point(t,side,w,h+d*cov**5)
     x0.z+=.006*math.sin(math.pi*(t+1)*2)*math.sin(phases[side]+phase)
     return x0
    a,b=xyz(u,w,z,delta,j),xyz(v,w,z,delta,j)
    c,d=xyz(u,W,H,Delta,j+1),xyz(v,W,H,Delta,j+1)
    mat=m if (int((v+1)*71)+k*7+side)%11 else 'edge-muting'
    face(g,mat,[b,a,c,d])
 polyZ(g,profiles[-1][3],rect(profiles[-1][0]),profiles[-1][1])
def extPanel(g,m,side,A,B,W,L,H):
 face(g,m,[localFace(side,B,W,S(L)),localFace(side,A,W,S(L)),localFace(side,A,W,S(H)),localFace(side,B,W,S(H))])



terrain=[ccw([local(v) for v in t]) for t in context['previewGround']]
contact=ccw(ring(ref['rockRing']))
r=ref['basePanelWidth']/2
gradeCorners=[height(p.x,p.y) for p in rect(r)]
z0=max(gradeCorners)+.54
def floor(z):return z+z0
# Thirteen-point natural granite area with a slightly eroded edge. This is a
# local registered illustration of the documented material contact, not a
# scan or alternative terrain. Existing DSM reaches the edges independently.
rr=ref['rockRing']
R=[]
for i,(a,b) in enumerate(zip(rr,rr[1:]+rr[:1])):
 for j in range(6):
  t=j/6;x=a[0]*(1-t)+b[0]*t;y=a[1]*(1-t)+b[1]*t
  p=Vector((x,y,0));N=(-p).normalized()
  p+=N*(.07*math.sin((i*6+j)*1.53)*math.sin(t*math.pi))
  R.append(p)
def inner_on_ray(v,L):
 k=L/max(abs(v.x),abs(v.y));return v*k
rings=[]
for ii,t in enumerate([0,.085,.19,.32,.48,.65,.80,.91,1]):
 row=[]
 for j,p in enumerate(R):
  v=p.lerp(inner_on_ray(p,1.48),t)
  grade=height(v.x,v.y)
  weather_noise=(math.sin(j*.32+ii*.45)*.074+math.sin(j*.86+ii*1.61)*.037+math.cos(j*2.85-ii)*.020)
  smooth=t*t*(3-2*t)
  # The local top may be a little lower toward the seam, but rises on the
  # exposed side in the reference views. No vertical perimeter wall.
  H=grade*(1-smooth)+z0*smooth+weather_noise*math.sin(t*math.pi)
  H+=math.sin(t*math.pi)**1.55*(.11*math.sin(j*.095+.1)+.08)
  if ii==0:H-=.06
  else:H=max(H,grade+.032)
  row.append(Vector((v.x,v.y,H)))
 rings.append(row)
for k,(A,B) in enumerate(zip(rings,rings[1:])):
 for j in range(len(R)):
  i=(j+1)%len(R)
  m='rock-buff'
  if (abs(j-21-k)<1 or abs(j-62+2*k)<1) and k<6:m='rock-dark'
  elif math.sin(j*.093+.61*k)>.94:m='rock-olive'
  elif math.sin(j*.12-.62*k)>.93:m='rock-quartz'
  face('00_Natural_rock_DSM_contact',m,[A[j],A[i],B[i]])
  face('00_Natural_rock_DSM_contact',m,[A[j],B[i],B[j]])
center=Vector((0,0,z0))
for i in range(len(R)):face('00_Natural_rock_DSM_contact','rock-buff',[rings[-1][i],rings[-1][(i+1)%len(R)],center])
# Actual carved six-centimetre contact, not a second constructed base.
shapeFoot('01_6cm_Cut_Support','rock-quartz',1.355,1.326,floor(-.004),floor(.060))
# Seven facing blocks: central line on the three two-piece sides, no
# purported seam on the one single attached face. Direction is modeled.
for n,(a,b,l,h,m) in enumerate([(1.326,1.293,.060,.124,'granite-shadow'),(1.277,1.257,.124,1.137,'granite'),
  (1.268,1.331,1.137,1.207,'granite-shadow'),(1.399,1.438,1.207,1.311,'granite-rose'),
  (1.438,1.410,1.311,1.359,'granite-light'),(1.410,.844,1.359,1.427,'granite-light'),
  (.842,.749,1.427,1.480,'granite-grey'),(.751,.711,1.480,1.508,'granite')]):
 g='02_Single_Constructed_Upper_Base' if n<3 else '03_Two_Slab_Cap_and_Two_Steps'
 shapeFoot(g,m,a,b,floor(l),floor(h))
 A,B=rect(a),rect(b)
 for j,(P,Q) in enumerate(zip(A,A[1:]+A[:1])):
  N=nrm(P,Q);C,D=B[j],B[(j+1)%4]
  if n==1:
   panels=[(.010,.99)] if j==2 else [(.010,.496),(.506,.989)]
   for k,(u,v) in enumerate(panels):
    col=['granite-light','granite','granite-rose','granite-grey'][(j+2*k)%4]
    face(g,col,[P.lerp(Q,u)+N*.009+Z*floor(l+.009),P.lerp(Q,v)+N*.010+Z*floor(l+.010),C.lerp(D,v)+N*.010+Z*floor(h-.009),C.lerp(D,u)+N*.011+Z*floor(h-.007)])
   for t in (.053,.5,.947):
    u=P.lerp(Q,t)+N*.026;v=C.lerp(D,t)+N*.029
    prism('04_Base_Engaged_Corner_and_Centre_Pilasters','granite-light',u+Z*floor(l+.016),v+Z*floor(h-.017),.103 if t!=.5 else .111,.028)
  if n in (3,4,5) and j in (0,2):
   u=.496
   lP=P.lerp(Q,u)+N*.009;lQ=C.lerp(D,u)+N*.009
   prism('05_Exposed_Faint_Cap_Joint','granite-shadow',lP+Z*floor(l),lQ+Z*floor(h),.013,.013)
# Individual body stones and distinct roofs. The final upper surface is
# plain; no imaginary finial or subsurface is reconstructed.
profiles=[(.692,.665,1.507,2.748,1.126,3.277),
          (.490,.453,3.276,3.490,.923,3.912),
          (.350,.329,3.911,4.071,.714,4.42)]
for i,(a,b,L,H,W,T) in enumerate(profiles):
 name=f'{i+1:02d}';g=f'10{name}_Body_stone';r=f'20{name}_Stone_Roof_Four_Steps'
 shapeFoot(g,['granite','granite-grey','granite-light'][i],a,b,floor(L),floor(H))
 for j in range(4):
  for u in (-.893,.893):
   P=localFace(j,u*a,a+.009,floor(L+.015));Q=localFace(j,u*b,b+.011,floor(H-.016))
   prism(g,'granite-light' if (j+i)%3==0 else 'granite-grey',P,Q,.057 if i==0 else .033,.018)
 d=T-H;w=b*1.08;A=(W*.890-w)/4
 profile=[(w,H-.011,0.,'granite-shadow')]
 for k in range(4):
  z=H+d*(.044+.100*k)
  profile.extend([(w,z,0.,'granite-grey'),(w+A,z+.004,.002*k,'granite-shadow')]);w+=A
 profile.extend([(W*.961,H+d*.462,.026,'edge-mid'),(W,H+d*.546,.043,'edge-muting'),(W*.988,H+d*.664,.074,'granite-light'),
                 (W*.833,H+d*.757,.045,'granite-grey'),(b*1.101,H+d*.930,.013,'granite'),(b*.995,T,0.,'granite-light')])
 squareProfile(r,[(w,floor(h),d,m) for w,h,d,m in profile],i)
def coll(n):
 c=bpy.data.collections.new(n);scene.collection.children.link(c);return c
rock=coll('현존 노출암 | 풋프린트 접지 모사')
tower=coll('현존 삼층석탑 | 외피')
studio=coll('광역 DSM와 외관 스튜디오 | 웹 제외')
assets=[];G={}
for (g,m),part in buf.items():G.setdefault(g,[]).append((m,part))
for g,parts in G.items():
 vs=[];fs=[];mi=[]
 for i,(m,(v,f)) in enumerate(parts):
  k=len(vs);vs.extend(v);fs.extend(tuple(k+j for j in a) for a in f);mi.extend([i]*len(f))
 if g.startswith('00_'):
  coords=[];unique={};idx=[]
  for v in vs:
   if v not in unique:unique[v]=len(coords);coords.append(v)
   idx.append(unique[v])
  fs=[tuple(idx[k] for k in f) for f in fs];vs=coords
 mesh=bpy.data.meshes.new(g);mesh.from_pydata(vs,[],fs);mesh.update()
 if mesh.validate():print('Minor mesh repair',g)
 for m,_ in parts:mesh.materials.append(mats[m])
 for f,i in zip(mesh.polygons,mi):
  f.material_index=i
  if g.startswith('00_'):f.use_smooth=True
 o=bpy.data.objects.new(g,mesh);(rock if g.startswith('00_') else tower).objects.link(o)
 assets.append(o)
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
scene.render.engine='CYCLES';scene.cycles.samples=36;scene.cycles.use_denoising=bool(getattr(bpy.app.build_options,'openimagedenoise',False))
scene.render.resolution_x=1580;scene.render.resolution_y=950;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=94
scene.view_settings.view_transform='AgX';scene.view_settings.look='AgX - Medium High Contrast';scene.view_settings.exposure=.36
views=[('outcrop',(14.2,2.5,5.75),(0,0,.81+z0),29),('stonework',(-6.2,4.05,6.45),(0,0,2.12+z0),34)]
view(*views[0][1:])
scene['coordinate_origin_world_metres']=[center_x,center_y,datum];scene['world_rotation_degrees']=ref['orientationDegrees']
scene['scope']='Standing three-story exterior and limited exposed granite contact; public documented shape only.'
scene['modeled_visible_height_metres']=4.42
(out/'grade.json').write_text(json.dumps({'centre':datum,'towerBase':datum+z0,'corners':[c+datum for c in gradeCorners]},indent=2))
bpy.ops.wm.save_as_mainfile(filepath=str(out/'yongjang-pagoda.blend'),compress=True)
for o in assets:o.location=(center_x*.001,center_y*.001,datum*.001);o.rotation_euler.z=theta;o.scale=(.001,.001,.001);o.select_set(True)
# glTF cannot translate Blender's procedural stone albedo. Export the same
# calibrated base palette, then restore node links for native Cycles.
rewire=[]
for m in mats.values():
 nt=m.node_tree
 bs=nt.nodes.get('Principled BSDF')
 for link in list(bs.inputs['Base Color'].links):
  rewire.append((nt,link.from_socket,link.to_socket));nt.links.remove(link)
bpy.ops.export_scene.gltf(filepath=str(out/'yongjang-pagoda.glb'),export_format='GLB',use_selection=True,export_yup=True,export_apply=False)
for nt,u,v in rewire:nt.links.new(u,v)
for o in assets:o.location=(0,0,0);o.rotation_euler.z=0;o.scale=(1,1,1);o.select_set(False)
print('GROUND',datum,z0,'meshes',len(assets))
if args.render:
 for name,eye,at,lens in views:
  view(eye,at,lens)
  if name=='stonework':scene.render.resolution_x=1060;scene.render.resolution_y=1340
  scene.render.filepath=str(out/('yongjang-pagoda-'+name+'.jpg'));bpy.ops.render.render(write_still=True)
