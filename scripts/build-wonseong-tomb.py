"""Wonseong royal tomb: extant outer mound and immediately adjacent stone surfaces."""
import argparse,json,math,random,sys
from pathlib import Path
import bpy
from mathutils import Vector, noise
from mathutils.geometry import tessellate_polygon
p=argparse.ArgumentParser();p.add_argument('output',type=Path);p.add_argument('--render',action='store_true')
p.add_argument('--font',type=Path,default=Path('/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc'))
args=p.parse_args(sys.argv[sys.argv.index('--')+1:]);out=args.output.resolve();out.mkdir(parents=True,exist_ok=True)
R=Path(__file__).resolve().parents[1]
ref=json.loads((R/'data/wonseong-tomb.json').read_text());context=json.loads((R/'data/wonseong-context.json').read_text())
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene;scene.unit_settings.system='METRIC'
rng=random.Random(5923867786)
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
 'granite':(.411,.383,.317,.95),'granite-lighter':(.506,.455,.357,.95),'granite-brown':(.384,.344,.271,.94),
 'granite-cool':(.387,.377,.330,.95),'stone-edge':(.320,.308,.268,.97),'stone-joint':(.220,.207,.161,.98),
 'slab':(.390,.365,.315,.94),'grass':(.198,.237,.079,.97),'ground':(.121,.149,.056,.99),
}
mats={}
for n,(*c,r) in palette.items():
 m=bpy.data.materials.new(n);m.use_nodes=True;m.diffuse_color=(*c,1);bs=m.node_tree.nodes.get('Principled BSDF')
 bs.inputs['Base Color'].default_value=(*c,1);bs.inputs['Roughness'].default_value=r
 if n not in ('ground','grass'):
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
 elif n=='grass':
  nt=m.node_tree;tc=nt.nodes.new('ShaderNodeTexCoord')
  A=nt.nodes.new('ShaderNodeVertexColor');A.layer_name='COLOR_0';nt.links.new(A.outputs['Color'],bs.inputs['Base Color'])
  N=nt.nodes.new('ShaderNodeTexNoise');N.inputs['Scale'].default_value=73;N.inputs['Detail'].default_value=3
  B=nt.nodes.new('ShaderNodeBump');B.inputs['Strength'].default_value=.35;B.inputs['Distance'].default_value=.043
  nt.links.new(tc.outputs['Object'],N.inputs['Vector']);nt.links.new(N.outputs['Fac'],B.inputs['Height']);nt.links.new(B.outputs[0],bs.inputs['Normal'])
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
tau=math.tau
radius=ref['radius'];rail=12.63
def pt(r,t,z=0):return Vector((r*math.cos(t),r*math.sin(t),z))
def ground(t,r):p=pt(r,t);return height(p.x,p.y)
def stoneDatum(t):return ground(t,rail)+.044
def rad(r,t,z):return pt(r,t,stoneDatum(t)+z)
def arcPart(g,m,r1,r2,t,u,lo,hi):
 A,B,C,D=rad(r1,t,lo),rad(r2,t,lo),rad(r2,u,lo),rad(r1,u,lo)
 H=[rad(r,t0,hi) for r,t0 in [(r1,t),(r2,t),(r2,u),(r1,u)]]
 points=[A,B,C,D]+H
 for fs in [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]:
  face(g,m,[points[i] for i in fs])
# 36 visible ring subdivisions: 12 subtly projecting relief pilasters with
# two exposed dressed stones between each. Individual seam widths are mesh.
phase=-math.pi/2
for k in range(36):
 t=phase+(k-.5)*tau/36;u=t+tau/36;j=k%3
 delta=.0011 if j==0 else .0014
 mat=['granite','granite-brown','granite-cool','granite-lighter'][(k*131+k//6)%8%4]
 R=radius+.085 if j==0 else radius
 arcPart('01_Grade_Fit_Narrow_Ring_Foundation','stone-joint',R-.47,R+.092,t,u,-.36,.098)
 arcPart('02_Basal_Dressed_Stone_Seat','stone-edge',R-.345,R+.158,t+.0006,u-.0006,.072,.199)
 arcPart('03_Outer_Protective_Stone_Faces',mat,R-.285,R,t+delta,u-delta,.188,1.138)
 arcPart('04_Continuous_Cap_Masonry','granite-cool',R-.375,R+.113,t+.0013,u-.0013,1.135,1.307)
for j in range(144):
 t=phase+j*tau/144;u=t+tau/144
 parts=[(11.63,12.15),(12.15,12.74)]
 for k,(lo,hi) in enumerate(parts):
  p=t+.00050;v=u-.00048
  aa,bb,cc,dd=pt(lo,p),pt(hi,p),pt(hi,v),pt(lo,v)
  for z in [aa,bb,cc,dd]:
   z.z=height(z.x,z.y)+.053+(j%5)*.003
  face('05_Documented_Narrow_Stone_Apron',['slab','granite-brown','granite-cool'][(j*7+k*11)%9%3],[aa,bb,cc,dd])
# Original stone post configuration and two current rail levels. No extra
# apertures, path or free-standing perimeter wall.
for k in range(ref['railingPosts']):
 t=phase+(k+.50)*tau/ref['railingPosts'];u=t+tau/ref['railingPosts']
 z=stoneDatum(t);P=pt(rail,t);R=pt(rail,u)
 a=Vector((math.cos(t),math.sin(t),0));b=Vector((-math.sin(t),math.cos(t),0))
 marks=[((-1,-1),(1,-1),(1,1),(-1,1))][0]
 def rr(z0,w):
  return [P+x*w*a+y*w*b+Z*(z+z0) for x,y in marks]
 levels=[rr(-.078,.180),rr(.099,.181),rr(1.537,.168),rr(1.692,.120)]
 for l,(A,B) in enumerate(zip(levels,levels[1:])):
  for j in range(4):
   i=(j+1)%4
   face('06_25_Exposed_Stone_Railing_Posts','granite-lighter' if k%5==0 else 'granite-cool',[A[j],A[i],B[i],B[j]])
 face('06_25_Exposed_Stone_Railing_Posts','granite-lighter',levels[-1])
 for i,H in enumerate((.535,1.043)):
  p0=pt(rail,t+.010,stoneDatum(t)+H);p1=pt(rail,u-.010,stoneDatum(u)+H)
  prism('07_Two_Stone_Rail_Levels','granite-cool' if (k+i)%4 else 'granite',p0,p1,.196,.152)
# The visible low-relief body form is original geometry, not copied imagery.
# Only the publicly identified south-facing horse head is individually
# described. Remaining soft silhouettes do not assert a precise likeness.
def E(x,z,a,b,c,d):return max(0,1-((x-a)/c)**2-((z-b)/d)**2)**1.4
def L(x,z,A,B,r):
 dx,dz=B[0]-A[0],B[1]-A[1]
 f=max(0,min(1,((x-A[0])*dx+(z-A[1])*dz)/(dx*dx+dz*dz)))
 return max(0,1-((x-(A[0]+dx*f))**2+(z-(A[1]+dz*f))**2)/r**2)**1.25
for s in range(12):
 t=phase+s*tau/12;w=.373;H=.892
 def shape(x,z):
  q=(-1 if s>5 else 1)*x
  head=.052*E(q,z,.008,.758,.134,.152)
  if s==0:
   head+=.045*E(q,z,.065,.769,.091,.083)+.036*E(q,z,-.05,.870,.026,.082)+.030*E(q,z,.027,.877,.027,.077)
  else:
   head+=.019*E(q,z,-.035+.015*math.sin(s),.811,.107,.069)
  robe=.072*E(q,z,-.037,.491,.168,.246)+.034*E(q,z,.010,.372,.190,.17)
  arms=.038*L(q,z,(-.11,.612),(-.245,.416),.073)+.044*L(q,z,(.092,.596),(.194,.470),.075)+.029*L(q,z,(.192,.466),(.043,.479),.072)
  legs=.039*L(q,z,(-.080,.365),(-.124,.139),.080)+.038*L(q,z,(.085,.352),(.119,.144),.077)
  shoes=.039*E(q,z,-.131,.130,.086,.051)+.042*E(q,z,.115,.130,.080,.042)
  line=.021*L(q,z,(-.222,.174),(-.177,.644-.022*(s%4)),.028)
  return head+robe+arms+legs+shoes+line
 # Project against actual straight outer face of this panel.
 e=pt(1,t);u=Vector((-math.sin(t),math.cos(t),0))
 at=e*(radius+.085)*math.cos(tau/72);Z0=stoneDatum(t)+.186
 def f(x,z):
  a=shape(x,z)
  return at+u*x+Z*(Z0+z+stoneDatum(t+x/radius)-stoneDatum(t))+e*(.004+a)
 nx,ny=(42,60) if s==0 else (22,31)
 k=s*3
 sameStone=['granite','granite-brown','granite-cool','granite-lighter'][(k*131+k//6)%8%4]
 for j in range(ny):
  h=j*H/ny;H1=(j+1)*H/ny
  for i in range(nx):
   x=-w+i*2*w/nx;X=-w+(i+1)*2*w/nx
   if max(shape(a,b) for a,b in ((x,h),(X,h),(X,H1),(x,H1)))<.005:continue
   face('08_South_Horse_Exterior_Relief' if s==0 else '09_Visible_Zodiac_Silhouette_Recesses',sameStone,[f(x,h),f(X,h),f(X,H1),f(x,H1)])
# Mound shape recorded by literature and circles seen above. Approximated
# short layer above the exact graded foot: land mesh is never cut or copied.
rings=[];ns=156;nr=41
for k in range(1,nr+1):
 f0=k/nr
 R=11.37*f0
 A=[]
 for j in range(ns):
  t=tau*j/ns
  r=R*(1+.0049*math.sin(t*3+.24)*f0+.0051*math.cos(t*8-.63)*f0*f0)
  P=pt(r,t)
  b=.02*math.sin(t*17.7+f0*29.)*f0*(1-f0)
  # A low softly convex grass section, its edge touching the coping.
  z=1.255+4.745*(max(0,1-(r/11.50)**1.52)**1.12)
  z+=stoneDatum(t)*f0**2.66+b
  P.z=z;A.append(P)
 rings.append(A)
tip=Vector((0,0,6.))
for j in range(ns):face('10_Standing_Grass_Mound_23m','grass',[tip,rings[0][j],rings[0][(j+1)%ns]])
for A,B in zip(rings,rings[1:]):
 for j in range(ns):
  i=(j+1)%ns;face('10_Standing_Grass_Mound_23m','grass',[A[j],B[j],B[i],A[i]])
# Immediate tablet seen separately in the official full-front views.
X,Y=ref["stoneOffset"];frontGrade=height(X,Y)
def slab(gName,m,W,D,lo,hi):
 P=rect(W);Q=[Vector((v.x+X,v.y*D/W+Y,0)) for v in P]
 for j,(a,b) in enumerate(zip(Q,Q[1:]+Q[:1])):
  h0=(height(a.x,a.y)-.068) if lo is None else frontGrade+lo;h1=(height(b.x,b.y)-.068) if lo is None else frontGrade+lo
  face(gName,m,[a+Z*h0,b+Z*h1,b+Z*(frontGrade+hi),a+Z*(frontGrade+hi)])
 polyZ(gName,m,Q,frontGrade+hi)
for W,D,lo,hi,mat in [(1.29,.816,None,.147,'stone-edge'),(1.143,.695,.147,.247,'slab'),(.862,.489,.245,.864,'granite'),(1.018,.583,.864,1.058,'granite-cool')]:
 slab('11_Public_Front_Stone_Slab_Only',mat,W,D,lo,hi)
def coll(n):
 c=bpy.data.collections.new(n);scene.collection.children.link(c);return c
mound=coll('봉분과 사진에서 확인되는 석조 외피')
studio=coll('Cycles 외관 확인 · 광역 미리보기 지역 DSM')
assets=[];G={}
for (g,m),part in buf.items():G.setdefault(g,[]).append((m,part))
for g,parts in G.items():
 vs=[];fs=[];mi=[]
 for i,(m,(v,f)) in enumerate(parts):
  k=len(vs);vs.extend(v);fs.extend(tuple(k+j for j in a) for a in f);mi.extend([i]*len(f))
 isSmooth=g.startswith(('08_','09_','10_'))
 if isSmooth:
  coords=[];unique={};idx=[]
  for v in vs:
   if v not in unique:unique[v]=len(coords);coords.append(v)
   idx.append(unique[v])
  fs=[tuple(idx[k] for k in f) for f in fs];vs=coords
 mesh=bpy.data.meshes.new(g);mesh.from_pydata(vs,[],fs);mesh.update()
 if mesh.validate():print('Minor mesh repair',g)
 for m,_ in parts:mesh.materials.append(mats[m])
 for f,i in zip(mesh.polygons,mi):
  f.material_index=i;f.use_smooth=isSmooth
 if g.startswith('10_'):
  attr=mesh.color_attributes.new(name='COLOR_0',type='FLOAT_COLOR',domain='POINT')
  mesh.color_attributes.active_color=attr
  for i,p in enumerate(vs):
   a=noise.noise_vector(Vector(p)*.31+Vector((5.2,11.6,-4)))[0]*.72
   a+=noise.noise_vector(Vector(p)*2.12+Vector((19,27.4,8)))[0]*.24
   dry=max(0,min(1,.34+a*.65));v=max(.7,min(1.31,1+(.30*a)))
   rgb=tuple(v*((1-dry)*b+dry*c) for b,c in zip((.185,.234,.067),(.299,.272,.105)))
   attr.data[i].color=(*rgb,1.)
 o=bpy.data.objects.new(g,mesh);mound.objects.link(o);assets.append(o)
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
scene.view_settings.view_transform='AgX';scene.view_settings.look='AgX - Medium High Contrast';scene.view_settings.exposure=.36
views=[('mound',(-10.8,-39.,11.2),(0,-.5,2.25),38),('stonework',(.73,-15.8,2.37),(0,-11.48,-.97),45)]
view(*views[0][1:])
scene['coordinate_origin_world_metres']=[center_x,center_y,datum];scene['world_rotation_degrees']=ref['orientationDegrees']
scene['scope']='Entire exposed mound and contiguous extant rail/stones plus immediate front slab; no detached statues or underground.'
(out/'grade.json').write_text(json.dumps({'centre':datum,'ringMin':datum+min(stoneDatum(tau*i/72) for i in range(72)),'ringMax':datum+max(stoneDatum(tau*i/72) for i in range(72)),"front":frontGrade+datum},indent=2))
bpy.ops.wm.save_as_mainfile(filepath=str(out/'wonseong-tomb.blend'),compress=True)
for o in assets:o.location=(center_x*.001,center_y*.001,datum*.001);o.rotation_euler.z=theta;o.scale=(.001,.001,.001);o.select_set(True)
# glTF cannot translate Blender's procedural stone albedo. Export the same
# calibrated base palette, then restore node links for native Cycles.
rewire=[]
for m in mats.values():
 if m.name=='grass':continue
 nt=m.node_tree
 bs=nt.nodes.get('Principled BSDF')
 for link in list(bs.inputs['Base Color'].links):
  rewire.append((nt,link.from_socket,link.to_socket));nt.links.remove(link)
bpy.ops.export_scene.gltf(filepath=str(out/'wonseong-tomb.glb'),export_format='GLB',use_selection=True,export_yup=True,export_apply=False,export_vertex_color='ACTIVE')
for nt,u,v in rewire:nt.links.new(u,v)
for o in assets:o.location=(0,0,0);o.rotation_euler.z=0;o.scale=(1,1,1);o.select_set(False)
print('GROUND',datum,'meshes',len(assets))
if args.render:
 for name,eye,at,lens in views:
  view(eye,at,lens)
  if name=='stonework':scene.render.resolution_x=1320;scene.render.resolution_y=950
  scene.render.filepath=str(out/('wonseong-tomb-'+name+'.jpg'));bpy.ops.render.render(write_still=True)
