"""Current exterior of Gyeongju HICO, from mapped perimeter and civic photographs."""
import argparse,json,math,random,sys
from pathlib import Path
import bpy
from mathutils import Vector
from mathutils.geometry import tessellate_polygon
p=argparse.ArgumentParser();p.add_argument('output',type=Path);p.add_argument('--render',action='store_true')
p.add_argument('--font',type=Path,default=Path('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'))
args=p.parse_args(sys.argv[sys.argv.index('--')+1:]);out=args.output.resolve();out.mkdir(parents=True,exist_ok=True)
R=Path(__file__).resolve().parents[1]
ref=json.loads((R/'data/gyeongju-hico-exterior.json').read_text());context=json.loads((R/'data/gyeongju-hico-context.json').read_text())
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene;scene.unit_settings.system='METRIC'
rng=random.Random(639680027)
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
 'glass-sky':(.127,.262,.373,.34),'glass-clear':(.088,.184,.255,.27),'glass-azure':(.105,.230,.334,.31),
 'glass-deep':(.043,.091,.118,.29),'glass-charcoal':(.064,.107,.111,.35),'glass-light':(.174,.315,.383,.31),
 'glass-base':(.072,.154,.171,.38),'glass-shadow':(.070,.107,.128,.36),
 'aluminum':(.437,.501,.538,.61),'aluminum-light':(.547,.601,.628,.52),'silver-dark':(.286,.333,.368,.61),
 'metal-dark':(.082,.106,.124,.66),'gold-steel':(.49,.414,.297,.59),'fin-soft':(.354,.386,.386,.64),
 'zinc':(.389,.397,.385,.82),'roof-bright':(.590,.561,.505,.89),'roof-depth':(.36,.371,.375,.89),
 'roof-dark':(.198,.238,.260,.89),'roof-silver':(.539,.568,.578,.84),'seen-copper':(.436,.324,.247,.82),
 'seen-copper-light':(.478,.365,.294,.81),'seen-copper-dark':(.344,.252,.195,.91),
 'metal-limestone':(.595,.596,.582,.86),'joint':(.35,.352,.326,.92),'foundation':(.458,.465,.451,.92),
 'stone-light':(.444,.438,.412,.93),'stone-mid':(.384,.374,.344,.93),'stone-beige':(.483,.457,.405,.94),
 'stone-cool':(.386,.399,.404,.95),'inlay':(.316,.318,.300,.95),'white-type':(.791,.817,.834,.72),
 'ground':(.229,.315,.205,.95),
}
mats={}
for n,c in palette.items():
 m=bpy.data.materials.new(n);m.use_nodes=True;m.diffuse_color=(*c[:3],1)
 bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(*c[:3],1);bs.inputs['Roughness'].default_value=c[3]
 if n.startswith('glass'):
  bs.inputs['Metallic'].default_value=.26;bs.inputs['Coat Weight'].default_value=.42
 elif n.startswith(('alum','silver','metal-dark','gold-steel','fin-')):
  bs.inputs['Metallic'].default_value=.29
 if n in ('seen-copper','seen-copper-light','seen-copper-dark','metal-limestone','foundation','stone-light','stone-mid','stone-beige','stone-cool','ground'):
  n0=m.node_tree.nodes.new('ShaderNodeTexNoise');n0.inputs['Scale'].default_value=7.0 if n=='ground' else 19.
  n0.inputs['Detail'].default_value=3.4;t=m.node_tree.nodes.new('ShaderNodeTexCoord');b=m.node_tree.nodes.new('ShaderNodeBump')
  b.inputs['Strength'].default_value=.24;b.inputs['Distance'].default_value=.030
  nt=m.node_tree;nt.links.new(t.outputs['Object'],n0.inputs['Vector']);nt.links.new(n0.outputs['Fac'],b.inputs['Height']);nt.links.new(b.outputs[0],bs.inputs['Normal'])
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
P=ring(ref['shell']['ring'])
assert sum(a.x*b.y-b.x*a.y for a,b in zip(P,P[1:]+P[:1]))>0
# Mapped exact outer edges are independent and retain every source corner.
for i,(a,b) in enumerate(zip(P,P[1:]+P[:1])):
 N=nrm(a,b);ha,hb=height(a.x,a.y),height(b.x,b.y)
 face('01_OSM639680027_EnvelopeBaseEdge','foundation',[(a.x,a.y,ha-.43),(b.x,b.y,hb-.43),(b.x,b.y,hb+.32),(a.x,a.y,ha+.32)])
 if i not in (10,11,12,13,14,15):
  face('02_ExactMappedOpaqueFacades','metal-limestone' if i>6 else 'seen-copper-dark',[(a.x,a.y,ha-.27),(b.x,b.y,hb-.27),(b.x,b.y,24.56),(a.x,a.y,24.56)])
for T in tess(P):face('03_LowRoofVisibleBed','roof-depth',[p+Z*24.52 for p in T])
# Geographic front edge uses the OSM's pre-existing curvature. Subdivision
# eases the frame rhythm but does not relocate a surveyed border.
sequence=ref['mainFrontOutlineSequence'];front=[P[i] for i in sequence]
trace=[]
for i,(b,c) in enumerate(zip(front,front[1:])):
 a=front[max(0,i-1)];d=front[min(i+2,len(front)-1)]
 count=max(2,round((c-b).length/1.48))
 for k in range(count):
  u=k/count;L=b.lerp(c,u)
  q=.5*(2*b+(-a+c)*u+(2*a-5*b+4*c-d)*u*u+(-a+3*b-3*c+d)*u*u*u)
  disp=q-L
  if i!=0 and disp.length>.00001:L+=disp.normalized()*min(.46,disp.length)
  trace.append(L)
trace.append(front[-1])
ztiers=(3.61,6.55,9.71,12.91,16.19,19.11,21.57,24.34)
front_cum=[0.]
for a,b in zip(trace,trace[1:]):front_cum.append(front_cum[-1]+(b-a).length)
def Nf(idx):
 return nrm(trace[max(0,idx-1)],trace[min(idx+1,len(trace)-1)])
def skin(i,z):
 a=trace[i];w=z/24.34
 # Upper planes lean by half a metre in their own normal direction; the
 # closed outer shell is not an inhabitable curtain wall.
 return a+Nf(i)*(.04+.27*math.sin(w*math.pi/2)) + Z*z
for k,(a,b) in enumerate(zip(trace,trace[1:])):
 s0=front_cum[k];w=front_cum[-1]
 q=(s0+((b-a).length)/2)/w
 d=(b-a).normalized()
 Qa,Qb=skin(k,ztiers[0]),skin(k+1,ztiers[0])
 qa,qb=height(a.x,a.y),height(b.x,b.y)
 face('04_ShadowBaseGlazingOutside','glass-base' if k%6!=2 else 'glass-clear',[(a.x,a.y,qa-.23),(b.x,b.y,qb-.23),Qb,Qa])
 if (b-a).length>.49:
  p=skin(k,.3)+Nf(k)*.024;Q=skin(k,3.49)+Nf(k)*.024
  prism('04_LowerExternalMetalMullions','silver-dark',p,Q,.088,.091)
 for z,zi in enumerate(zip(ztiers,ztiers[1:])):
  lo,hi=zi
  Vals=['glass-azure','glass-clear','glass-sky','glass-sky','glass-light','glass-deep','glass-charcoal']
  mat=Vals[z]
  p=rng.random()
  if .13<p<.26 and z<5:mat='glass-light'
  if p>.88 and z>=3:mat='glass-shadow'
  L,R=skin(k,lo),skin(k+1,lo)
  H,J=skin(k+1,hi),skin(k,hi)
  face('05_Curved_Mirrored_Curtain_Panels',mat,[L,R,H,J])
  prism('06_HorizontalSilverMullions','silver-dark' if z%2 else 'metal-dark',L,R,.057,.085)
 # Sculptural light metallic fins track a broad waving diagonal rhythm
 # interpreted from the 2025 public exterior photograph, not event graphics.
 for z in range(8):
  lo=ztiers[min(z,6)] if z<7 else 24.34
  hi=ztiers[min(z+1,7)] if z<7 else 25.05
  s=(lo+hi)/2
  wave=math.sin(q*math.tau*2.95+s*.31)+.43*math.cos(q*math.tau*4.1-s*.39)
  slip=lambda h:.28*math.sin(h*.23+q*7.08)+.14*math.sin(h*.25-q*3.74)
  mat='aluminum-light' if wave>.52 else 'aluminum' if wave>.08 else 'fin-soft' if wave>-.67 else 'metal-dark'
  p=skin(k,lo)+Nf(k)*.33+d*slip(lo);Q=skin(k,hi)+Nf(k)*(.36+.13*math.cos(z*.8+q*4))+d*slip(hi)
  prism('07_Sculptural_Wave_Fins',mat,p,Q,.258 if mat=='aluminum-light' else .177 if z<6 else .146,.305 if mat!='metal-dark' else .126)
 for z in (3.50,24.22,25.04):
  p0=skin(k,z);p1=skin(k+1,z);prism('08_Sweeping_Roof_Edge_and_Sill','aluminum-light' if z<4 else 'silver-dark',p0,p1,.49,.25)
 if k%6==2:
  a0=a+Nf(k)*.38
  p=Vector((a0.x,a0.y,height(a0.x,a0.y)-.08))
  prism('09_PublicPlazaVisibleWhitePillars','aluminum-light',p,p+Z*(3.65-p.z),.248,.26)
# The southwest end blends copper outer panels with a four-sided glazed
# volume. The other sides use only a neutral external panel grid.
for idx in range(10):
 a,b=P[idx],P[idx+1]
 if (b-a).length<.5:continue
 N=nrm(a,b);u=(b-a).normalized();n=max(1,round((b-a).length/1.65))
 for j in range(n):
  E=a.lerp(b,(j+.02)/n);F=a.lerp(b,(j+.98)/n);q=E.lerp(F,.5)
  if idx==0: mode='wing-glass'
  elif idx==1:mode='wing-glass' if q.y>21 else 'dark-cut'
  elif idx==2 or idx==3:mode='dark-cut' if q.y>-13 else 'copper'
  elif idx>=6:mode='stucco'
  else:mode='copper'
  for z in range(9):
   lo,hi=0.44+2.70*z,0.44+2.70*(z+1)-.034
   m='metal-limestone' if mode=='stucco' else ('seen-copper','seen-copper-light','seen-copper-dark')[(j+idx+(z//4))%3]
   if mode=='wing-glass':m=['glass-azure','glass-clear','glass-deep','glass-light'][(j+min(z//2,2))%4]
   if mode=='dark-cut':
    local_threshold=8+12*math.sin((q.y+16)/43*math.pi*.74)**2
    if (lo+hi)/2<local_threshold:m='glass-charcoal' if (j+z)%3 else 'glass-shadow'
   if mode in ('wing-glass','dark-cut') or idx<9:
    quad('10_SouthwestGlassAndCopperScale',m,E,F,lo,hi,.147)
  if mode=='wing-glass':
   g=E+N*.17;prism('11_EndThinMetalFins','metal-dark',g+Z*.34,g+Z*24.85,.17,.22)
  for z in (3.58,24.65):prism('12_EndFacadeFrame','silver-dark',E+N*.07+Z*z,F+N*.07+Z*z,.184,.20)
L=ccw(ring(ref['roofWays'][1]['ring']))
def ZZ(x,y):
 u=max(0,min(1,(x+36.57)/101.91));z=33.55+7.76*(max(0,1-2.1*u))**1.45+3.13*(max(0,2*u-1))**1.70
 return z+.012*y
def rect(x,y,a,b):return [Vector((x,y,0)),Vector((a,y,0)),Vector((a,b,0)),Vector((x,b,0))]
# Irregular copper upper fascia descends along the public photo silhouette.
for A,B in zip(L,L[1:]+L[:1]):
 length=(B-A).length
 n=max(2,round(length/1.94));normal=nrm(A,B)
 for j in range(n):
  a,b=A.lerp(B,j/n),A.lerp(B,(j+1)/n)
  topa,topb=ZZ(a.x,a.y),ZZ(b.x,b.y)
  face('12_OSM1394158961_BentUpperCladding','seen-copper' if normal.y>0 else 'metal-limestone',
   [a+Z*24.48,b+Z*24.48,b+Z*topb,a+Z*topa])
  for zl in range(7):
   t0,t1=zl/7,(zl+.983)/7
   c,d=a.lerp(b,.018)+normal*.053,a.lerp(b,.987)+normal*.053
   z0a,z1a=24.65+(topa-24.70)*t0,24.65+(topa-24.70)*t1
   z0b,z1b=24.65+(topb-24.70)*t0,24.65+(topb-24.70)*t1
   mat=('seen-copper','seen-copper-light','seen-copper-dark')[(j+zl//4)%3] if normal.y>0 else ('metal-limestone','zinc')[0 if (j+zl)%6 else 1]
   face('13_Upper_Cladding_Panel_Joints',mat,[c+Z*z0a,d+Z*z0b,d+Z*z1b,c+Z*z1a])
  prism('14_Upper_Top_Swept_Edge','roof-silver',a+Z*topa,b+Z*topb,.252,.177)
# Alternating visible parallel roof bands are real surfaces clipped to the
# mapped roof perimeter; no scanning of installations or interior floor plan.
for i in range(26):
 x=-39+i*4.10
 for mat,dx,dy in [('roof-bright',0,2.34),('roof-dark',2.34,4.10)]:
  boundary=rect(x+dx,-36,x+dy,35)
  for T in tess(L):
   K=T
   for a,b in zip(boundary,boundary[1:]+boundary[:1]):
    if len(K)<3:break
    K=cut(K,a,b)
   if len(K)>2:face('15_Alternating_Publicly_Visible_Roof_Bands',mat,[(k.x,k.y,ZZ(k.x,k.y)+.029) for k in K])
T=ccw(ring(ref['roofWays'][0]['ring']))
for tri in tess(T):face('16_OSM1394158960_SmallRoof_PublicSilhouette','roof-silver',[(k.x,k.y,23.10+.023*k.y) for k in tri])
for A,B in zip(T,T[1:]+T[:1]):prism('16_OSM1394158960_SmallRoof_PublicSilhouette','silver-dark',A+Z*(23.10+.023*A.y),B+Z*(23.10+.023*B.y),.147,.162)
# Near-public apron, clipped against each underlying DSM triangle to retain
# an exact nonintersecting 6.5cm display separation over coarse terrain.
context_tri=[ccw([local(v) for v in tri]) for tri in context['ground']]
strip=ccw(ring(ref['publicApronApproximateRing']))
for q in tess(strip):
 for border in context_tri:
  subject=q
  for a,b in zip(border,border[1:]+border[:1]):
   if len(subject)<3:break
   subject=cut(subject,a,b)
  if len(subject)<3:continue
  # Preserve the apron slope and use multi-tone paver mesh facets, not
  # cropped daytime pictures or navigation/path signage.
  xl=math.floor(min(v.x for v in subject)/2.58);xh=math.ceil(max(v.x for v in subject)/2.58)
  yl=math.floor(min(v.y for v in subject)/1.87);yh=math.ceil(max(v.y for v in subject)/1.87)
  for i in range(xl,xh):
   for j in range(yl,yh):
    B=rect(i*2.58+.014,j*1.87+.013,(i+1)*2.58-.014,(j+1)*1.87-.013)
    V0=subject
    for a,b in zip(B,B[1:]+B[:1]):
     if len(V0)<3:break
     V0=cut(V0,a,b)
    if len(V0)>2:
     m=['stone-light','stone-mid','stone-beige','stone-cool'][((i*37+j*51)%13)//4]
     face('17_PhotoVisible_Public_Apron_ExactDrape',m,[(u.x,u.y,height(u.x,u.y)+.065) for u in V0])
def collection(n):
 c=bpy.data.collections.new(n);scene.collection.children.link(c);return c
facade=collection('화백컨벤션센터 | 현재 공개 외관');upper=collection('지도 확인 지붕과 외부 금속 띠')
place=collection('사진에서 확인된 정면 포장');studio=collection('Cycles 장면용 | 웹에는 미포함')
assets=[]
G={}
for (g,m),part in buf.items():G.setdefault(g,[]).append((m,part))
for g,parts in G.items():
 vs=[];fs=[];mi=[]
 for i,(m,(v,f)) in enumerate(parts):
  count=len(vs);vs.extend(v);fs.extend(tuple(n+count for n in q) for q in f);mi.extend([i]*len(f))
 mesh=bpy.data.meshes.new(g);mesh.from_pydata(vs,[],fs);mesh.update()
 for m,_ in parts:mesh.materials.append(mats[m])
 for p,i in zip(mesh.polygons,mi):p.material_index=i
 o=bpy.data.objects.new(g,mesh);(place if g.startswith('17_') else upper if 12<=int(g[:2])<=16 else facade).objects.link(o);assets.append(o)
if args.font.exists():
 # Original non-logo lettering for place identification. It does not
 # recreate public agency/event/venue trademark graphic forms.
 font=bpy.data.fonts.load(str(args.font),check_existing=True)
 tx=bpy.data.curves.new('경주화백컨벤션센터','FONT');tx.body='경주화백컨벤션센터';tx.font=font;tx.align_x='CENTER';tx.align_y='CENTER'
 tx.size=1.24;tx.extrude=.009;tx.resolution_u=5
 o=bpy.data.objects.new('18_Original_Korean_Place_Identification',tx);upper.objects.link(o);tx.materials.append(mats['white-type'])
 bpy.context.view_layer.objects.active=o;o.select_set(True);bpy.ops.object.convert(target='MESH')
 o=bpy.context.view_layer.objects.active;o.select_set(False)
 from mathutils import Euler
 rot=Euler((math.pi/2,0,math.pi),'XYZ').to_matrix()
 vx=[p.co.x for p in o.data.vertices];vy=[p.co.y for p in o.data.vertices]
 W=max(vx)-min(vx);H=max(vy)-min(vy)
 # Place on the mapped long opaque strip between (-31.48,18.37) and (34.05,14.55).
 cx=-19.3;cy=18.37+(14.55-18.37)*(cx+31.48)/(34.05+31.48)
 rot=Euler((math.pi/2,0,math.pi+math.atan2(14.55-18.37,34.05+31.48)),'XYZ').to_matrix()
 for v in o.data.vertices:v.co=rot@Vector((v.co.x*12.2/W,v.co.y*1.45/H,v.co.z))+Vector((cx,cy+.095,ZZ(cx,cy)-3.4))
 assets.append(o)

verts=[];faces=[]
for t in context_tri:
 j=len(verts);verts.extend([(v.x,v.y,v.z-.019) for v in t]);faces.append((j,j+1,j+2))
mesh=bpy.data.meshes.new('Exact regional ground reference');mesh.from_pydata(verts,[],faces);mesh.materials.append(mats['ground'])
ob=bpy.data.objects.new('Preview only Copernicus DSM context',mesh);studio.objects.link(ob)
# An additional neutral far backdrop is a display aid; exported model has
# only the building and paved near frontage, leaving neighbouring assets alone.
xs=[q[0] for t in context['ground'] for q in t];ys=[q[1] for t in context['ground'] for q in t]
loX,hiX,loY,hiY=min(xs),max(xs),min(ys),max(ys)
v=[];f=[]
for j in range(-11,11):
 for i in range(-11,11):
  x=X+i*64;y=Y+j*62;x1=x+64;y1=y+62
  if x1>=loX and x<=hiX and y1>=loY and y<=hiY:continue
  k=len(v)
  for xx,yy in [(x,y),(x1,y),(x1,y1),(x,y1)]:
   L0=local((xx,yy,datum-9.10));v.append((L0.x,L0.y,L0.z))
  f.append((k,k+1,k+2,k+3))
mesh=bpy.data.meshes.new('Distant ground visual pad only');mesh.from_pydata(v,[],f);mesh.materials.append(mats['ground'])
ob=bpy.data.objects.new('Preview only far context',mesh);studio.objects.link(ob)
cam=bpy.data.objects.new('HICO public forecourt camera',bpy.data.cameras.new('Architectural perspective'));studio.objects.link(cam);scene.camera=cam
def frame(eye,at,lens):
 cam.location=eye;cam.rotation_euler=(Vector(at)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=lens;cam.data.clip_end=1800
def light(name,type,pos,power,color):
 l=bpy.data.lights.new(name,type);o=bpy.data.objects.new(name,l);studio.objects.link(o);o.location=pos;o.rotation_euler=(-o.location).to_track_quat('-Z','Y').to_euler();l.energy=power;l.color=color;return l
sun=light('Warm blue-hour sun', 'SUN',(-120,183,134),2.9,(1.,.891,.780));sun.angle=.092
w=bpy.data.worlds.new('Natural regional sky');w.use_nodes=True;scene.world=w
nt=w.node_tree;b=nt.nodes.get('Background');s=nt.nodes.new('ShaderNodeTexSky');s.sky_type='HOSEK_WILKIE';s.turbidity=2.4;s.sun_direction=Vector((-.39,.57,.71));b.inputs[1].default_value=.62;nt.links.new(s.outputs[0],b.inputs[0])
scene.render.engine='CYCLES';scene.cycles.samples=27;scene.cycles.use_denoising=bool(getattr(bpy.app.build_options,'openimagedenoise',False))
scene.render.resolution_x=1600;scene.render.resolution_y=950;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=95;scene.view_settings.view_transform='AgX';scene.view_settings.look='AgX - Medium High Contrast';scene.view_settings.exposure=.72
views=[('overview',(-133,167,67),(7,6,16),43),('front',(-46,126,26),(8,24,15),35)]
frame(*views[0][1:])
scene['coordinate_origin_world_metres']=[X,Y,datum];scene['world_rotation_degrees']=ref['rotationDegrees']
scene['scope']='Street-facing closed HICO envelope and verified near public paving only'
bpy.ops.wm.save_as_mainfile(filepath=str(out/'gyeongju-hico-exterior.blend'),compress=True)
for o in assets:o.location=(X*.001,Y*.001,datum*.001);o.rotation_euler.z=theta;o.scale=(.001,.001,.001);o.select_set(True)
bpy.ops.export_scene.gltf(filepath=str(out/'gyeongju-hico-exterior.glb'),export_format='GLB',use_selection=True,export_yup=True,export_apply=False)
for o in assets:o.location=(0,0,0);o.rotation_euler.z=0;o.scale=(1,1,1);o.select_set(False)
if args.render:
 for name,eye,at,lens in views:
  frame(eye,at,lens);scene.render.filepath=str(out/('gyeongju-hico-exterior-'+name+'.jpg'));bpy.ops.render.render(write_still=True)
