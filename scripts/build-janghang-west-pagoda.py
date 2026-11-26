"""West Five-story Stone Pagoda in Janghang-ri: limited standing monument exterior."""
import argparse,json,math,random,sys
from pathlib import Path
import bpy
from mathutils import Vector
from mathutils.geometry import tessellate_polygon
p=argparse.ArgumentParser();p.add_argument('output',type=Path);p.add_argument('--render',action='store_true')
p.add_argument('--font',type=Path,default=Path('/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc'))
args=p.parse_args(sys.argv[sys.argv.index('--')+1:]);out=args.output.resolve();out.mkdir(parents=True,exist_ok=True)
R=Path(__file__).resolve().parents[1]
ref=json.loads((R/'data/janghang-west-pagoda.json').read_text());context=json.loads((R/'data/janghang-west-context.json').read_text())
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene;scene.unit_settings.system='METRIC'
rng=random.Random(10689844429)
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
'ground':(.247,.259,.156,.95)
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
  R.color_ramp.elements[0].position=.18;R.color_ramp.elements[0].color=tuple(x*.77 for x in c)+(1,)
  R.color_ramp.elements[1].position=.81;R.color_ramp.elements[1].color=tuple(x*1.12 for x in c)+(1,)
  B=nt.nodes.new('ShaderNodeBump');B.inputs['Strength'].default_value=.28;B.inputs['Distance'].default_value=.023
  for x in (N,M):nt.links.new(tc.outputs['Object'],x.inputs['Vector'])
  nt.links.new(N.outputs['Fac'],B.inputs['Height']);nt.links.new(B.outputs[0],bs.inputs['Normal'])
  nt.links.new(M.outputs['Fac'],R.inputs['Fac']);nt.links.new(R.outputs['Color'],bs.inputs['Base Color'])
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
groundLocal=max(height(p.x,p.y) for p in P)+.039
def S(z):return groundLocal+z
# Ground-contact casing matches the active regional mesh only within the
# identified footprint. No replacement terrain, pad or campus ground.
for i,(a,b) in enumerate(zip(P,P[1:]+P[:1])):
 N=nrm(a,b)
 face('00_Aerial_Registered_Ground_Contact','granite-shadow',[a+Z*(height(a.x,a.y)-.17),b+Z*(height(b.x,b.y)-.17),b+Z*S(.087),a+Z*S(.087)])
# A short non-historical grade-fit collar only within the monument footprint.
# The existing 250 m rendered terrain crosses the 5.5 m plinth by ~1.95m.
# This has no collision/terrain export; texture sits on exterior collar, not
# on archaeological masonry purported to exist outside its visible footprint.
for j,(a,b) in enumerate(zip(P,P[1:]+P[:1])):
 N=nrm(a,b);u=(b-a).normalized()
 for row in range(11):
  top=S(.056)-.183*row
  lo=top-.173
  for k in range(11):
   t0=max(0.,(k-.5*(row%2))/10+.006);t1=min(1.,(k+.963-.5*(row%2))/10)
   if t1<t0+.004:continue
   A=a.lerp(b,t0);B=a.lerp(b,t1);z0=max(lo,height(A.x,A.y)+.011);z1=max(lo,height(B.x,B.y)+.011)
   if min(z0,z1)>top-.014:continue
   q=min(.034,.008+(k*5+j*3+row)%7*.004)
   mat=['edge-mid','edge-muting','granite-grey','granite-shadow'][(j*51+k*7+row*13)%13%4]
   face('07_World_Grade_Fit_Stone_Collar',mat,[A+N*.012+u*q+Z*min(z0,top-.010),B+N*.013-u*q+Z*min(z1,top-.010),B+N*.013-u*q+Z*top,A+N*.012+u*q+Z*(top-.006)])
# Weathered square courses with individual irregular seam divisions.
rows=[(2.745,2.70,.066,.27),(2.68,2.58,.27,.432),(2.55,2.43,.435,.602),(2.42,2.28,.601,.771)]
for q,(a,b,lo,top) in enumerate(rows):
 A=rect(a);B=rect(b)
 base=['edge-mid','granite-shadow','granite-grey','granite-rose'][q]
 shapeFoot('01_Lower_Square_Stone_Courses',base,a,b,S(lo),S(top))
 for i,(p,r) in enumerate(zip(A,A[1:]+A[:1])):
  o,n=B[i],B[(i+1)%4];N=nrm(p,r)
  for j in range(8):
   t0=max(0,(j+(q%2)*.36)/8);t1=min(1,(j+.974+(q%2)*.36)/8)
   if t1<t0+.009:continue
   j0=p.lerp(r,t0);j1=p.lerp(r,t1);k0=o.lerp(n,t0);k1=o.lerp(n,t1)
   mats0=['edge-mid','edge-muting','granite-grey','lichen','granite-shadow']
   m=mats0[(j*53+i*11+q*13)%17%5]
   t=S(top)-.011
   face('02_Visible_Dressed_Stone_Joints',m,[j0+N*.009+Z*(S(lo)+.009),j1+N*.012+Z*(S(lo)+.011),k1+N*.012+Z*t,k0+N*.010+Z*(t-.002)])
# Two main granite foundation levels with corner and intermediate seams.
shapeFoot('03_Lower_Foundation_Cap','granite-grey',2.28,2.10,S(.771),S(.879))
shapeFoot('03_Lower_Foundation_Cap','granite',2.10,2.00,S(.879),S(.981))
shapeFoot('03_Lower_Foundation_Cap','granite-grey',2.00,1.87,S(.981),S(1.061))
shapeFoot('04_Tall_Upper_Foundation_Panels','granite',1.87,1.72,S(1.061),S(2.080))
foundationLow=rect(1.87);V0=rect(1.72)
for i,(a,b) in enumerate(zip(foundationLow,foundationLow[1:]+foundationLow[:1])):
 c,d=V0[i],V0[(i+1)%4];N=nrm(a,b)
 for j in range(3):
  t0=j/3+.009;t1=(j+1)/3-.009
  A=a.lerp(b,t0)+N*.012;B=a.lerp(b,t1)+N*.010
  C=c.lerp(d,t0)+N*.021;D=c.lerp(d,t1)+N*.019
  face('04_Tall_Upper_Foundation_Panels',['granite','granite-light','granite-rose','granite-grey'][(i+3*j)%4],[A+Z*S(1.075),B+Z*S(1.075),D+Z*S(2.077),C+Z*S(2.077)])
 # Discrete projecting pilaster lines read from photographs, not conjectural
 # internal vertical separation. Three on each publicly photographed panel.
 for u in (.064,.341,.670,.934):
  A=a.lerp(b,u)+N*.030;B=c.lerp(d,u)+N*.026
  prism('05_Shallow_Foundation_Pilaster_Lines','granite-light',A+Z*S(1.089),B+Z*S(2.064),.075,.040)
for a,b,L,H,mat in [(1.80,1.83,2.072,2.174,'granite-grey'),(1.99,2.013,2.174,2.290,'granite-light'),
                   (2.016,1.986,2.290,2.366,'edge-mid'),(1.389,1.339,2.366,2.416,'granite-grey'),
                   (1.300,1.258,2.416,2.473,'granite')]:
 shapeFoot('06_Upper_Foundation_Two_Steps_and_Cap',mat,a,b,S(L),S(H))
# Five extant visible superstructure profiles. Dimensions between landmark
# points are photo-fit modelling dimensions, never presented as a survey.
body=[(1.205,1.094,2.473,4.250,1.846,4.960),
 (0.952,0.921,4.960,5.485,1.558,6.091),
 (0.797,0.771,6.091,6.479,1.344,7.041),
 (0.696,0.673,7.041,7.368,1.139,7.911),
 (0.604,0.591,7.911,8.150,.985,8.675)]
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
     x0=point(t,side,w,S(h)+d*cov**5)
     x0.z+=.010*math.sin(math.pi*(t+1)*2)*math.sin(phases[side]+phase)
     return x0
    a,b=xyz(u,w,z,delta,j),xyz(v,w,z,delta,j)
    c,d=xyz(u,W,H,Delta,j+1),xyz(v,W,H,Delta,j+1)
    mat=m if (int((v+1)*71)+k*7+side)%11 else 'edge-muting'
    face(g,mat,[b,a,c,d])
 polyZ(g,profiles[-1][3],rect(profiles[-1][0]),S(profiles[-1][1]))
def extPanel(g,m,side,A,B,W,L,H):
 face(g,m,[localFace(side,B,W,S(L)),localFace(side,A,W,S(L)),localFace(side,A,W,S(H)),localFace(side,B,W,S(H))])

for i,(a,b,L,H,R,T) in enumerate(body):
 Num=f'{i+1:02d}';shell='1'+Num+'_Solid_Body';roof='2'+Num+'_Stone_Roof_Five_Underside_Steps'
 shapeFoot(shell,'granite' if i%3 else 'granite-light',a,b,S(L),S(H+.009))
 for side in range(4):
  for u in (-1,1):
   A=localFace(side,a*u*.91,a+.009,S(L+.051))
   B=localFace(side,b*u*.91,b+.010,S(H-.041))
   prism(shell,'granite-grey' if i>0 else 'granite',A,B,.045 if i else .068,.022)
 t=T-H;stepW=(R*.884-b*1.08)/5
 profile=[(b*1.067,H-.015,0.,'granite-grey')]
 w=b*1.08
 # Five deliberate support terraces under each extant roof.
 for k in range(5):
  zz=H+t*(.037+k*.096)
  profile.extend([(w,zz,0.0,'granite-rose'),(w+stepW,zz+.008,.004*k,'granite-grey')]);w+=stepW
 profile.extend([(R*.936,H+t*.510,.041,'edge-muting'),(R,H+t*.601,.069,'edge-mid'),
  (R*.973,H+t*.707,.082,'granite-light'),(R*.815,H+t*.777,.042,'granite'),
  (b*.962,H+t*.914,.015,'granite-grey'),(b*.832,T-.015,.0,'granite-light'),(b*.811,T,.0,'granite-grey')])
 squareProfile(roof,profile,i)

# A very shallow manually interpreted window of visible carving on each
# face. Deliberately no exact inscription, surface image, hollow cavities,
# guessed Buddhist interior or intact finial.
def stoneSurface(z):return 1.205+(1.094-1.205)*(max(2.473,min(z,4.25))-2.473)/(4.25-2.473)
def embed(side,x,z,depth):
 return localFace(side,x,stoneSurface(z)+depth,S(z))
def chisel(side,segments,m,depth=.031,d=.031):
 for (x,z),(X,Z0) in zip(segments,segments[1:]):
  A=embed(side,x,z,depth);B=embed(side,X,Z0,depth)
  prism('301_First_Body_Incised_Door_and_Fittings',m,A,B,d,d*.59)
for side in range(4):
 for wid,bot,top,d in [(.346,2.637,4.066,.024),(.302,2.675,4.028,.017)]:
  chisel(side,[(-wid,bot),(-wid,top),(wid,top),(wid,bot),(-wid,bot)],'granite-grey',.022,d)
 for x in (-.127,.126):
  z=3.268
  for j in range(18):
   a=j*math.tau/18;b=(j+1)*math.tau/18
   chisel(side,[(x+.068*math.cos(a),z+.075*math.sin(a)),(x+.068*math.cos(b),z+.075*math.sin(b))],'granite-grey',.033,.026)
 # No central split on the historical incision.
# Hand-built low-relief shapes via sampled sculpt profile; exact gestures and
# scratches are not inferred where the public views are too small.
def ellipse(x,z,X,Z0,wx,wz):
 t=((x-X)/wx)**2+((z-Z0)/wz)**2
 return max(0,1-t)**1.35
def stroke(x,z,p,q,width):
 dx,dz=q[0]-p[0],q[1]-p[1];t=min(1,max(0,((x-p[0])*dx+(z-p[1])*dz)/(dx*dx+dz*dz)))
 D=((x-p[0]-t*dx)**2+(z-p[1]-t*dz)**2)/width**2
 return max(0,1-D)**1.44
for side in range(4):
 for s in (-1,1):
  g=f'3{side+2:02d}_Faint_Paired_Exterior_Reliefs'
  ax=s*.725;bx=((-1)**side)*.017
  def H(x,z):
   y=s*(x-ax);u=bx*.7;y-=u
   hu=.066*ellipse(y,z,-.044,3.703,.109,.13)+.064*ellipse(y,z,-.005,3.416,.159,.237)
   hu+=.039*ellipse(y,z,.068,3.353,.149,.228)
   hu+=max(.040*stroke(y,z,(-.079,3.531),(-.195,3.644),.070),.039*stroke(y,z,(-.195,3.644),(-.224,3.782),.058))
   hu+=max(.036*stroke(y,z,(.096,3.49),(.208,3.394),.073),.030*stroke(y,z,(.208,3.394),(.127,3.255),.059))
   hu+=max(.047*stroke(y,z,(-.059,3.277),(-.120-.016*side,3.063),.105),.039*stroke(y,z,(-.120-.016*side,3.063),(-.164,2.844),.075))
   hu+=max(.047*stroke(y,z,(.065,3.264),(.164,3.082+.021*side),.100),.040*stroke(y,z,(.164,3.082+.021*side),(.124,2.844),.081))
   hu+=.043*ellipse(y,z,-.054,3.745,.095,.084)+.022*ellipse(y,z,-.174,2.839,.114,.044)+.021*ellipse(y,z,.108,2.844,.113,.041)
   hu+=.014*ellipse(y,z,.0,2.806,.244,.060)
   hu+=.009*stroke(y,z,(-.116,3.491),(.106,3.352),.032)
   hu+=.009*stroke(y,z,(-.071,3.247),(-.110,3.033),.028)
   hu+=.009*stroke(y,z,(.054,3.215),(.159,3.080),.026)
   return hu
  n,m=39,63
  for j in range(m):
   z=2.747+j*1.177/m;Z0=z+1.177/m
   for i in range(n):
    x=ax-.271+i*.542/n;X=x+.542/n
    cs=[(X,z),(x,z),(x,Z0),(X,Z0)];hs=[H(t,w) for t,w in cs]
    if max(hs)<.0038:continue
    q=[embed(side,t,w,.005+.85*u) for (t,w),u in zip(cs,hs)]
    ma='relief-highlight' if (i*23+j*41+side)%11 else 'granite'
    face(g,ma,q)
# The remaining square 노반 only. Existing discontinuities at edges are
# represented modestly; no ornamental finial and no inferred passage.
squareProfile('401_Surviving_Top_Base_Only',[(.526,8.672,0.,'granite-grey'),(.560,8.767,.034,'granite-shadow'),
 (.535,8.857,.031,'granite'),(.478,8.892,.022,'granite-grey'),(.451,9.083,.017,'granite-light')],7)
def coll(n):
 c=bpy.data.collections.new(n);scene.collection.children.link(c);return c
foundation=coll('서 오층석탑 | 현존 이중기단');levels=[coll(f'{i+1}층 | 외부 부재') for i in range(5)]
details=coll('첫층 낮은 공개 외부 부조 | 근사');crown=coll('남아 있는 상부 노반');studio=coll('외관 Cycles 장면 | 온라인 제외')
assets=[];G={}
for (g,m),part in buf.items():G.setdefault(g,[]).append((m,part))
for g,parts in G.items():
 vs=[];fs=[];mi=[]
 for i,(m,(v,f)) in enumerate(parts):
  k=len(vs);vs.extend(v);fs.extend(tuple(k+j for j in a) for a in f);mi.extend([i]*len(f))
 mesh=bpy.data.meshes.new(g);mesh.from_pydata(vs,[],fs);mesh.update()
 if mesh.validate():print('Mesh repaired minor degeneracy',g)
 for m,_ in parts:mesh.materials.append(mats[m])
 for f,i in zip(mesh.polygons,mi):
  f.material_index=i
  if g.startswith(('302','303','304','305')):f.use_smooth=True
 o=bpy.data.objects.new(g,mesh)
 p=g.split('_',1)[0]
 (foundation if len(p)==2 else details if p.startswith('3') else crown if p.startswith('4') else levels[int(p[1:])-1]).objects.link(o)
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
 cam.location=eye;cam.rotation_euler=(Vector(at)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=lens;cam.data.clip_end=1300
def light(name,tp,loc,power,color,at):
 l=bpy.data.lights.new(name,tp);o=bpy.data.objects.new(name,l);studio.objects.link(o);o.location=loc;o.rotation_euler=(Vector(at)-o.location).to_track_quat('-Z','Y').to_euler();l.energy=power;l.color=color;return l
l=light('Soft slightly golden side sunlight','SUN',(-31,-13,38),2.6,(1.,.916,.818),(0,0,3));l.angle=.106
l=light('Sky reflection from valley','SUN',(22,-35,17),.62,(.72,.82,1.),(0,0,2));l.angle=.28
w=bpy.data.worlds.new('Open native valley sky');w.use_nodes=True;scene.world=w
nt=w.node_tree;b=nt.nodes.get('Background');s=nt.nodes.new('ShaderNodeTexSky');s.sky_type='HOSEK_WILKIE';s.turbidity=2.7;s.sun_direction=Vector((-.41,-.51,.75));b.inputs[1].default_value=.56;nt.links.new(s.outputs[0],b.inputs[0])
scene.render.engine='CYCLES';scene.cycles.samples=24;scene.cycles.use_denoising=bool(getattr(bpy.app.build_options,'openimagedenoise',False))
scene.render.resolution_x=1100;scene.render.resolution_y=1400;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=94
scene.view_settings.view_transform='AgX';scene.view_settings.look='AgX - Medium High Contrast';scene.view_settings.exposure=.66
views=[('overview',(-10.8,15.7,7.17),(0,0,4.65+groundLocal),37),('carving',(3.2,-6.45,3.6),(0,-.68,3.56+groundLocal),57)]
view(*views[0][1:])
scene['coordinate_origin_world_metres']=[center_x,center_y,datum];scene['world_rotation_degrees']=ref['orientationDegrees']
scene['scope']='Only the present West stone pagoda visible exterior; no eastern stones, site reconstruction, routes or underground'
scene['modeled_visible_height_metres']=9.1
bpy.ops.wm.save_as_mainfile(filepath=str(out/'janghang-west-pagoda.blend'),compress=True)
for o in assets:o.location=(center_x*.001,center_y*.001,datum*.001);o.rotation_euler.z=theta;o.scale=(.001,.001,.001);o.select_set(True)
# glTF cannot translate Blender's procedural stone albedo. Export the same
# calibrated base palette, then restore node links for native Cycles.
rewire=[]
for m in mats.values():
 nt=m.node_tree
 bs=nt.nodes.get('Principled BSDF')
 for link in list(bs.inputs['Base Color'].links):
  rewire.append((nt,link.from_socket,link.to_socket));nt.links.remove(link)
bpy.ops.export_scene.gltf(filepath=str(out/'janghang-west-pagoda.glb'),export_format='GLB',use_selection=True,export_yup=True,export_apply=False)
for nt,u,v in rewire:nt.links.new(u,v)
for o in assets:o.location=(0,0,0);o.rotation_euler.z=0;o.scale=(1,1,1);o.select_set(False)
print('GROUND',datum,groundLocal,'meshes',len(assets))
if args.render:
 for name,eye,at,lens in views:
  view(eye,at,lens);scene.render.filepath=str(out/('janghang-west-pagoda-'+name+'.jpg'));bpy.ops.render.render(write_still=True)
