"""Blender 4.3+ public Wooyang entry and immediately visible roof massing."""
import bpy, math, json, random, sys
from pathlib import Path
from mathutils import Vector, Matrix
from mathutils.geometry import tessellate_polygon
S=Path(__file__).resolve().parents[1]; O=S/'out'; O.mkdir(exist_ok=True)
D=json.loads((S/'data/wooyang-museum-exterior.odbl.json').read_text())
bpy.ops.wm.read_factory_settings(use_empty=True)
root=bpy.data.collections.new('Wooyang Museum - public facade');bpy.context.scene.collection.children.link(root)
r=random.Random(260627); DATUM=208.64; FOOT=-.72
def mat(name, rgb, rough=.74,metal=0):
 m=bpy.data.materials.new(name);m.diffuse_color=(*rgb,1);m.use_nodes=True;p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*rgb,1);p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal;return m
stones=[mat('Buff limestone %02d'%i,(.47*k,.365*k,.27*k)) for i,k in enumerate([.87,.93,.98,1,1.03,1.08,1.12])]
dark=[mat('Charcoal volcanic slabs %02d'%i,(.073*k,.08*k,.084*k),.85) for i,k in enumerate([.73,.86,.96,1.03,1.11,1.25,1.35])]
silver=mat('Brushed pale zinc / perimeter metal',(.53,.56,.55),.42,.51)
cap=mat('Roof and canopy neutral zinc',(.56,.595,.587),.43,.34)
silver2=mat('Welded seams cool zinc',(.37,.415,.42),.44,.48)
steel=mat('Darkened metal mullion',(.113,.131,.128),.53,.45)
glass=mat('Facade glass as opaque dark green reflection',(.055,.103,.11),.19,.31)
glasses=[glass,mat('Opaque pale sky reflection',(.108,.169,.179),.27,.21),mat('Opaque shade reflection',(.044,.071,.074),.25,.18)]
roofglass=mat('Exterior roof glass appearance opaque',(.235,.405,.45),.24,.29)
joints=mat('Raked mortar and shadow joints',(.245,.218,.18))
charbase=mat('Stone charcoal mortar core',(.038,.047,.049))
soffit=mat('Soffit light mineral finish',(.48,.45,.377))
plats=[mat('Exterior apron warm limestone %i'%i,(.55*k,.48*k,.37*k)) for i,k in enumerate([.9,.95,1,1.02,1.08])]
class Batch:
 def __init__(self):self.v=[];self.f=[];self.ms=[]
 def polygon(self,p,m):
  a=len(self.v);self.v+=list(p);self.f.append(tuple(range(a,len(self.v))));self.ms.append(m)
 def prism(self,xy,b,t,m):
  n=len(xy);a=len(self.v);b=[b]*n if isinstance(b,(int,float)) else b;t=[t]*n if isinstance(t,(int,float)) else t
  v=[Vector((x,y)) for x,y in xy]; mp={tuple(q):i for i,q in enumerate(v)}
  self.v.extend((x,y,z) for zs in (b,t) for (x,y),z in zip(xy,zs))
  for tri in tessellate_polygon([v]):
   q=[o if isinstance(o,int) else mp[tuple(o)] for o in tri]; self.f.extend([tuple(a+i for i in q[::-1]),tuple(a+n+i for i in q)]);self.ms.extend([m,m])
  for i in range(n):
   j=(i+1)%n;self.f.append((a+i,a+j,a+n+j,a+n+i));self.ms.append(m)
 def box(self,x0,y0,z0,x1,y1,z1,m):self.prism([(x0,y0),(x1,y0),(x1,y1),(x0,y1)],z0,z1,m)
 def object(self,name,collection=root):
  msh=bpy.data.meshes.new(name);msh.from_pydata(self.v,[],self.f);msh.update()
  unique=list(dict.fromkeys(self.ms)); [msh.materials.append(m) for m in unique]; index={m:i for i,m in enumerate(unique)}
  for p,m in zip(msh.polygons,self.ms):p.material_index=index[m]
  ob=bpy.data.objects.new(name,msh);collection.objects.link(ob);return ob
def wall(b,x0,y0,x1,y1,bottom,top,width=1.21,row=.59,d=.055,mats=stones,ccw=True):
 dx=x1-x0;dy=y1-y0;L=math.hypot(dx,dy);u=(dx/L,dy/L);n=(u[1],-u[0])
 for j in range(math.ceil((top-bottom)/row)):
  z0=bottom+j*row+.012;z1=min(top,bottom+(j+1)*row)-.012
  if z1<=z0:continue
  shift=width*.44 if j%2 else 0
  for k in range(-1,math.ceil(L/width)+1):
   s0=max(0,k*width+shift+.014);s1=min(L,(k+1)*width+shift-.014)
   if s1<=s0:continue
   coords=[(x0+u[0]*s+n[0]*a,y0+u[1]*s+n[1]*a) for s,a in [(s0,d),(s1,d),(s1,-.016),(s0,-.016)]]
   b.prism(coords,z0,z1,r.choice(mats))
def sweep(b,name,x0,x1,y0,y1,base,h):
 # Convex fall from the near-vertical sawtooth face to the far eave, rather than a symmetric barrel.
 n=18
 def z(y):return base+h*math.sqrt(max(0,1-((y-y0)/(y1-y0))**2))
 ys=[y0+(y1-y0)*(.5-.5*math.cos(math.pi*i/n)) for i in range(n+1)]
 # Envelope and two trimmed end faces, closed by base.
 for lo,hi in zip(ys,ys[1:]):
  b.polygon([(x0,lo,z(lo)),(x1,lo,z(lo)),(x1,hi,z(hi)),(x0,hi,z(hi))],cap)
  for x in (x0,x1):
   pts=[(x,lo,base-.018),(x,hi,base-.018),(x,hi,z(hi)),(x,lo,z(lo))]
   b.polygon(pts if x==x1 else pts[::-1],silver2)
 b.polygon([(x0,y0,base-.018),(x1,y0,base-.018),(x1,y0,z(y0)),(x0,y0,z(y0))],silver2)
 b.polygon([(x0,y1,base-.018),(x0,y1,base),(x1,y1,base),(x1,y1,base-.018)],silver2)
 b.polygon([(x0,y1,base-.018),(x1,y1,base-.018),(x1,y0,base-.018),(x0,y0,base-.018)],silver2)
 # Raised standing seams, terminating cleanly against end cuts.
 for k in range(1,int((x1-x0)/.985)+1):
  x=x0+k*.985
  if x >= x1-.08:continue
  start=len(b.v)
  for y in ys:
   h0=z(y);b.v.extend([(x-.012,y,h0-.004),(x+.012,y,h0-.004),(x+.012,y,h0+.024),(x-.012,y,h0+.024)])
  for j in range(len(ys)-1):
   a=start+4*j
   for lo,hi in [(0,1),(1,2),(2,3),(3,0)]:
    b.f.append((a+lo,a+hi,a+4+hi,a+4+lo));b.ms.append(silver2)
  for a,order in [(start,(3,2,1,0)),(start+4*(len(ys)-1),(0,1,2,3))]:
   b.f.append(tuple(a+i for i in order));b.ms.append(silver2)
# Narrow public entry, closed glazing, and the two connected visible roof wings. No hotel geometry.
body=Batch()
body.box(.24,.18,FOOT,49.56,22.02,5.42,joints)
body.box(10.92,22.08,FOOT,71.90,42.19,9.12,joints)
body.box(40.0,42.1,FOOT,74.3,49.9,4.75,joints)
body.box(49.8,9.99,FOOT,74.2,23,4.56,soffit)
body.box(72.0,12.21,FOOT,79.94,44.18,4.60,charbase)
body.box(65.6,34.9,4.53,73.65,42.04,6.63,joints)
body.object('Stone museum shell - visible mass, no interior')
p=Batch()
wall(p,.31,.17,49.48,.17,.05,5.08)
wall(p,49.56,.27,49.56,10.04,.05,5.08)
# Show the visible east wall and the higher facade behind the plaza.
wall(p,10.94,22.105,71.83,22.105,5.67,8.93,width=.90,row=.66)
wall(p,71.88,22.18,71.88,34.73,4.99,8.92,width=.94,row=.69)
wall(p,65.68,34.88,73.56,34.88,4.65,6.55,width=.96,row=.64)
wall(p,79.945,12.4,79.945,43.90,.08,4.46,width=.72,row=.65,mats=dark)
wall(p,73.95,12.205,79.80,12.205,.03,4.47,width=.72,row=.63,mats=dark)
p.object('Natural pale ashlar and charcoal return - separate inset joints')
f=Batch()
for a,b,c,d,h in [(.38,.2,49.50,21.98,5.36),(11.02,22.17,71.83,42.11,9.06),(65.52,34.80,73.72,42.1,6.63),(40.04,42.15,74.27,49.95,4.70)]:
 f.box(a,b,h,c,d,h+.31,silver)
 f.box(a-.05,b-.06,h+.30,c+.05,d+.06,h+.39,cap)
# Unified L-shaped cap, not overlapping coplanar rectangular tops.
flat=[(49.78,9.89),(69.62,9.89),(74.5,12.19),(79.99,12.19),(79.99,44.19),(71.93,44.19),(71.93,22.08),(49.78,22.08)]
f.prism(flat,4.57,4.90,silver)
f.prism([(49.73,9.83),(69.62,9.83),(74.50,12.11),(80.05,12.11),(80.05,44.25),(71.88,44.25),(71.88,22.14),(49.73,22.14)],4.90,4.99,cap)
for x in [11.06,17.45,23.83,30.21,36.59,42.97,49.35,55.73,62.11,68.49,71.83]:
 f.box(x-.071,22.011,5.66,x+.071,22.22,9.15,silver)
f.box(10.98,22.016,8.40,71.83,22.12,8.55,silver)
f.box(10.98,22.016,5.66,71.83,22.12,5.78,silver)
f.object('Cooling pale metal parapets and panel edges')
for name,x0,x1,y0,y1,z,h in [('Lower northwestern visible wing',.48,49.25,.46,21.82,5.75,1.58),('Higher visible clerestory wing',11.19,71.65,22.35,42.06,9.45,2.17)]:
 t=Batch();width=(y1-y0)/4
 for j in range(4):sweep(t,name,x0,x1,y0+j*width,y0+(j+1)*width-.10,z,h)
 t.object(name+' - four shaped zinc ridges')
# Entry glazing is visually opaque. The wall is for external reading only.
q=Batch(); t=Batch()
for i in range(16):
 x=50.39+i*1.123
 q.box(x,9.885,.07,x+1.081,9.928,4.41,r.choice(glasses))
 t.box(x-.020,9.861,.07,x+.023,9.931,4.45,steel)
t.box(50.27,9.86,2.88,68.39,9.97,2.93,silver2)
t.box(50.25,9.85,.045,68.45,9.95,.12,silver)
for x in [51.5,58.61,65.65]:
 t.box(x-.12,9.17,.01,x+.12,9.40,4.54,silver)
for y0,y1 in [(17.35,22.2),(24.2,29.2),(31.2,36.2),(38.25,43.1)]:
 q.box(80.015,y0,1.02,80.058,y1,3.93,r.choice(glasses))
 t.box(80.042,y0,.99,80.079,y1,1.04,silver2)
 t.box(80.042,y0,3.90,80.079,y1,3.95,silver2)
 for j in range(5):
  y=y0+(y1-y0)*j/4
  t.box(80.049,y-.023,1.01,80.088,y+.023,3.94,silver2)
for x in [57.27,57.98,58.72,59.46]:
 t.box(x-.023,9.795,.97,x+.024,9.838,1.32,silver)
q.object('Opaque public entrance glazing and door leaves')
t.object('Entry soffit posts, glazed facade mullions and handles')
# Actually mapped corner volume. Retain the outline support points instead of substituting a cylinder.
P=D['local']; origin=(72.02,10.25); arc=[tuple(P[i]) for i in range(4,15)]
arc=list(reversed(arc)); ring=[*arc,(74.36,13.16),(73.10,13.62),(70.25,13.39),(68.55,11.55)]
def expand(p,s):return tuple(origin[i]+(p[i]-origin[i])*s for i in (0,1))
u=Batch();u.prism([expand(p,.985) for p in ring],FOOT,5.04,charbase)
for A,B in zip(arc,arc[1:]): wall(u,*A,*B,.028,4.94,width=.60,row=.49,d=.018,mats=dark)
u.object('Mapped curved entry turret - charcoal ashlar')
k=Batch()
k.prism([expand(p,1.005) for p in ring],4.97,5.11,silver2)
k.prism([expand(p,1.011) for p in ring],5.11,5.37,silver)
k.prism([expand(p,1.005) for p in ring],5.37,5.46,silver)
top=(72.19,10.87,6.18)
for A,B in zip(ring,ring[1:]+ring[:1]):
 k.polygon([(A[0],A[1],5.46),(B[0],B[1],5.46),top],roofglass)
 dx=top[0]-A[0];dy=top[1]-A[1];L=math.hypot(dx,dy);vx=.028*dy/L;vy=-.028*dx/L
 k.prism([(A[0]+vx,A[1]+vy),(A[0]-vx,A[1]-vy),(top[0]-vx,top[1]-vy),(top[0]+vx,top[1]+vy)],[5.46,5.46,top[2],top[2]],[5.505,5.505,top[2]+.045,top[2]+.045],steel)
k.object('Low opaque polygonal skylight and zinc rim')
# Real DSM-bounded public stone apron, set back more than nine metres from the local vehicle centreline.
g=json.loads((S/'data/wooyang-museum-ground.json').read_text())
def H(x,y):
 point=(D['centre'][0]+x*D['u'][0]+y*D['v'][0],D['centre'][1]+x*D['u'][1]+y*D['v'][1])
 for A,B,C in g['triangles']:
  a=[B[i]-A[i] for i in (0,1)];b=[C[i]-A[i] for i in (0,1)];q=[point[i]-A[i] for i in (0,1)]
  det=a[0]*b[1]-a[1]*b[0]
  if abs(det)<1e-8: continue
  u=(q[0]*b[1]-q[1]*b[0])/det;v=(a[0]*q[1]-a[1]*q[0])/det
  if min(u,v,1-u-v)>=-1e-6:return A[2]+u*(B[2]-A[2])+v*(C[2]-A[2])-DATUM
 raise ValueError(('not covered',x,y))
b=Batch()
for iy in range(6):
 y0=3.65+iy*.92;y1=y0+.90; edge=69.2 if y1<6.29 else 67.85
 for ix in range(21):
  x0=50.08+ix*.92+(.455 if iy%2 else 0);x1=min(x0+.902,edge)
  if x1<=x0:continue
  xy=[(x0,y0),(x1,y0),(x1,y1),(x0,y1)];z=[H(x,y)+.075 for x,y in xy]
  b.prism(xy,[v-.13 for v in z],z,r.choice(plats))
b.object('Public forecourt - closed limestone pavers conforming to DSM')
# Source stays in local editable metres. Export GLB into the same geospatial basis as region.
for ob in list(root.objects):
 ob.select_set(False)
structure=bpy.data.objects.new('Wooyang Museum / editable datum 208.64m',None);root.objects.link(structure);structure.empty_display_size=1.0
structure['datum_m']=DATUM;structure['WGS84_outline']=D['outerWay'];structure['public_exterior_only']=True
for ob in list(root.objects):
 if ob!=structure:ob.parent=structure
bpy.context.scene.unit_settings.system='METRIC'
bpy.ops.wm.save_as_mainfile(filepath=str(O/'wooyang-museum-exterior.blend'),compress=True)
e,n=D['centre'];u,v=D['u'],D['v']
structure.matrix_world=Matrix(((u[0]/1000,v[0]/1000,0,e/1000),(u[1]/1000,v[1]/1000,0,n/1000),(0,0,.001,DATUM/1000),(0,0,0,1)))
for ob in root.objects: ob.select_set(True)
bpy.context.view_layer.objects.active=structure
bpy.ops.export_scene.gltf(filepath=str(O/'wooyang-museum-exterior.raw.glb'),export_format='GLB',use_selection=True,export_yup=True,export_extras=True)
