"""Present-day Hyangilmun and the nearby east wall, aligned to the city-detail DSM."""
import argparse,importlib.util,json,math,random,sys
from pathlib import Path
import bpy
from mathutils import Matrix,Vector
A='gyeongju-eupseong-exterior'
p=argparse.ArgumentParser(description=__doc__)
for k in ('terrain','out','ground-script'):p.add_argument('--'+k,type=Path,required=True)
p.add_argument('--plaque-font',type=Path)
a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);a.out.mkdir(parents=True,exist_ok=True)
d=json.loads((Path(__file__).resolve().parents[1]/'data'/f'{A}.json').read_text())
bpy.ops.wm.read_factory_settings(use_empty=True)
sp=importlib.util.spec_from_file_location('ground',a.ground_script);ref=importlib.util.module_from_spec(sp);sp.loader.exec_module(ref)
base=ref.from_asset(a.terrain,lambda n:n.startswith('terrain'))
mlon,mlat=d['originLonLat'];f=111194.926644559
def xy(lon,lat):return ((lon-mlon)*f*math.cos(math.radians(mlat)),(lat-mlat)*f)
X,Y=xy(*d['gateCenterLonLat'])
def dsm(e,n):
 h=base.ray_cast((e,n,2500),(0,0,-1),4000)[0]
 if h is None:raise ValueError(f'missing city terrain at {e,n}')
 return h.z
Z=dsm(X,Y);R=math.radians(d['frontAxisDegrees']);S,C=math.sin(R),math.cos(R)
def e_n(u,v):return(S*u+C*v,-C*u+S*v)
def local(e,n):return(S*e-C*n,C*e+S*n)
def to_local(lon,lat):
 e,n=xy(lon,lat);return local(e-X,n-Y)
def ground(u,v):
 e,n=e_n(u,v);return dsm(X+e,Y+n)
root=bpy.data.objects.new('gyeongju-eupseong-focus',None);bpy.context.collection.objects.link(root);root.location=(X*.001,Y*.001,Z*.001)
root['osm_public_footprint']='1136622202';root['date_of_feature']='2018 restored East Gate, surrounding public exterior only'
mat={}
for n,col in {
 'granite':(.44,.391,.319),'granitewarm':(.493,.435,.350),'granitecool':(.379,.366,.332),'granitegray':(.43,.435,.42),'granitedark':(.322,.313,.284),'graniteedge':(.58,.536,.452),'joint':(.288,.266,.234),
 'blackbrick':(.104,.105,.096),'brickwarm':(.183,.159,.134),'brickjoint':(.56,.522,.405),'roof':(.055,.069,.078),'tile':(.107,.123,.132),'tileblue':(.130,.148,.164),'tiledark':(.070,.083,.100),'cap':(.172,.173,.161),
 'beigeplaster':(.71,.680,.565),'vermilion':(.49,.063,.046),'redshade':(.286,.037,.035),'beam':(.057,.244,.160),'woodlight':(.52,.35,.156),'timber':(.248,.10,.067),
 'glazegreen':(.094,.45,.36),'glazeblue':(.055,.332,.460),'ocher':(.59,.355,.105),'yellow':(.77,.602,.233),'behind':(.083,.046,.040),'black':(.036,.032,.023),'glyph':(.83,.713,.475),
 'turf':(.178,.203,.08),'dust':(.243,.219,.157)}.items():
 m=bpy.data.materials.new(n);m.diffuse_color=(*col,1);m.use_nodes=True
 bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(*col,1);bs.inputs['Roughness'].default_value=.87;mat[n]=m
rnd=random.Random(1136622202)
class Batch:
 def __init__(self):self.verts=[];self.faces=[];self.cols=[]
 def add(self,v,f,col,smooth=False):
  z=len(self.verts);self.verts+=v
  for q in f:self.faces.append(tuple(z+i for i in q));self.cols.append((col,smooth))
 def quad(self,a,b,c,d,col,smooth=False):self.add([a,b,c,d],[(0,1,2,3)],col,smooth)
 def box(self,u,v,z,w,h,d,col):
  pts=[(u+du*w/2,v+dv*h/2,z+dz*d/2) for dz in (-1,1) for du,dv in [(-1,-1),(1,-1),(1,1),(-1,1)]]
  self.add(pts,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],col)
 def cylinder(self,u,v,z,h,r1,r2,col,n=16):
  q=[(u+r*math.cos(i*math.tau/n),v+r*math.sin(i*math.tau/n),z+a) for a,r in [[0,r1],[h,r2]] for i in range(n)]
  self.add(q,[tuple(reversed(range(n))),tuple(range(n,n+n))],col)
  q=[]
  for i in range(n):j=(i+1)%n;q.append((i,j,j+n,i+n))
  self.add([(u+r*math.cos(i*math.tau/n),v+r*math.sin(i*math.tau/n),z+a) for a,r in [[0,r1],[h,r2]] for i in range(n)],q,col,True)
 def strip(self,p,w,h,col,direction=0):
  # Raised ribbon with a narrow crown so the repeating tile course reads three-dimensionally.
  v=[];f=[]
  for u,y,z in p:
   for off,elev in ((-.5,0),(-.27,.72),(0,1),(.27,.72),(.5,0)):
    v.append((u+off*w if not direction else u,y if not direction else y+off*w,z+elev*h))
  for j in range(len(p)-1):
   n=j*5
   for k in range(4):
    face=(n+k,n+k+1,n+k+6,n+k+5)
    if (p[-1][1]<p[0][1]) ^ bool(direction):face=tuple(reversed(face))
    f.append(face)
  self.add(v,f,col,True)
 def emit(self,name,**extras):
  me=bpy.data.meshes.new(name);me.from_pydata([(*(q*.001 for q in e_n(u,v)),(z-Z)*.001) for u,v,z in self.verts],[],self.faces);me.update()
  o=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(o);o.parent=root
  names=list(dict.fromkeys(n for n,_ in self.cols))
  for n in names:me.materials.append(mat[n])
  for q,(c,s) in zip(me.polygons,self.cols):q.material_index=names.index(c);q.use_smooth=s
  for k,v in extras.items():o[k]=v
  return o
def roofgeo(u0,v0,ww,dd,z0,rr,detail=True):
 skin=Batch();tile=Batch();rim=Batch()
 def edge(t):return ww/2*(1-.39*t**1.13)
 def level(t,q):return z0+rr*(.22*t+.78*t**1.63)+.48*abs(q)**5*(1-t)+.33*abs(q)**8*t
 def P(t,q,sg):return (u0+q*edge(t),v0+sg*(1-t)*dd/2,level(t,q))
 N=25 if detail else 15
 for sg in (-1,1):
  for j in range(N):
   t0,t1=j/N,(j+1)/N
   for q,r in zip([2*i/40-1 for i in range(40)],[2*i/40-1 for i in range(1,41)]):
    face=[P(t0,q,sg),P(t0,r,sg),P(t1,r,sg),P(t1,q,sg)]
    if sg>0:face.reverse()
    skin.quad(*face,'roof',True)
   for side in (-1,1):
    uu=u0+side*edge(t0);uut=u0+side*edge(t1)
    face=[(uu,v0+sg*(1-t0)*dd/2,level(t0,side)),(uu,v0,level(t0,side)-.12*(1-t0)),(uut,v0,level(t1,side)-.12*(1-t1)),(uut,v0+sg*(1-t1)*dd/2,level(t1,side))]
    if sg*side<0:face.reverse()
    skin.quad(*face,'roof',True)
  n=round(ww/(.365 if detail else .47))
  for i in range(n+1):
   q=.986*(2*i/n-1);row=[];width=.27 if detail else .29
   for j in range(N+1):
    t=j/N;u,v,z=P(t,q,sg);row.append((u,v,z+.018))
   tile.strip(row,width,.092 if detail else .066,['tile','tile','tileblue','tiledark'][i%4])
   if detail:
    u,v,z=P(0,q,sg);tile.cylinder(u,v,z-.060,.11,.095,.100,'tiledark',6)
  # The hips and eaves are independent, editable geometry.
  rim.strip([P(j/N,s,sg) for j in range(N+1) for s in [-1]],.22,.21,'cap')
  rim.strip([P(j/N,1,sg) for j in range(N+1)],.22,.21,'cap')
  eave=[(p[0],p[1],p[2]-.04) for p in [P(0,2*i/40-1,sg) for i in range(41)]]
  rim.strip(eave,.37,.21,'cap',1)
  rim.strip([(u,v*.998+v0*.002,z-.13) for u,v,z in eave],.32,.15,'beam',1)
  if detail:
   for i in range(39):
    q=(2*i/38-1)*.99;u,v,z=P(0,q,sg)
    rim.box(u,v-sg*.16,z-.25,.108,.38,.16,'glazegreen')
 for side in (-1,1):
  z=level(1,side)
  rim.box(u0+side*edge(1),v0,z+.19,.26,.45,.42,'cap')
 rim.strip([(u0+edge(1)*(2*i/32-1),v0,level(1,2*i/32-1)+.16) for i in range(33)],.39,.30,'cap',1)
 return skin,tile,rim

def prism(B,outline,v0,v1,m):
 p=[(u,v,z) for v in [v0,v1] for u,z in outline];n=len(outline)
 f=[tuple(range(n)),tuple(reversed(range(n,n+n)))];f += [(i,i+n,((i+1)%n)+n,(i+1)%n) for i in range(n)]
 B.add(p,f,m)
F=Z-.14;platform=Z+4.88
# Visible front arch is shallow and backed by an opaque closed presentation panel.
arch=[];arcR=2.15;spring=F+1.84
for i in range(31):
 a0=math.pi-i*math.pi/30;arch.append((arcR*math.cos(a0),spring+arcR*math.sin(a0)))
B=Batch()
B.box(0,-4.1,(F+platform)*.5,19.1,3,platform-F,'granitewarm')
for side in (-1,1):
 B.box(side*5.91,.91,(F+platform)*.5,7.55,8.23,platform-F,'granitewarm')
 B.box(side*3.98,.1,F+.20,3.39,7.2,.40,'granitecool')
for (u,z),(v,zz) in zip(arch,arch[1:]):
 prism(B,[(u,z),(v,zz),(v,platform),(u,platform)],-3.4,5.19,'granitewarm')
B.emit('Hyangilmun_arch_core_shallow_external')
# Arch facing blocks and dressed ashlar facade.
B=Batch();stone=['granite','granitewarm','granitecool','granitegray','graniteedge']
for side in (-1,1):
 for row in range(11):
  z=F+(.216 if row==0 else .42*row+.165);maxOpen=arcR+.45
  if z>spring:maxOpen=math.sqrt(max(0,(arcR+.46)**2-(z-spring)**2)) if z<spring+arcR+.46 else 0
  v= maxOpen+.08 if side>0 else -9.48
  end=9.48 if side>0 else -maxOpen-.08
  while v<end-.06:
   step=min(end-v,rnd.uniform(.68,1.33))
   B.box(v+step*.5,5.19,z,max(.031,step-.024),.36,.380,rnd.choices(stone,[30,30,12,21,7])[0]);v+=step
for i in range(13):
 s=math.pi-i*math.pi/13;t=math.pi-(i+1)*math.pi/13
 p=[(r*math.cos(q),spring+r*math.sin(q)) for r,q in [(arcR,s-.009),(arcR,t+.009),(arcR+.49,t+.009),(arcR+.49,s-.009)]]
 prism(B,p,5.12,5.47,'graniteedge' if i%5==2 else 'granitewarm')
for i in range(6):
 for sgn in (-1,1):
  B.box(sgn*(2.35+i*1.21),5.32,platform-.02,1.20,.57,.13,'graniteedge')
B.emit('Hyangilmun_individual_stone_ashlar_and_arch')
B=Batch()
prism(B,[(-arcR,F-.15),(arcR,F-.15),*reversed(arch)],4.22,4.28,'behind')
for i in range(14):
 u=(i-6.5)*.300;h=spring+math.sqrt(max(0,arcR**2-u*u))-F
 B.box(u,4.40,F+h*.5,.312,.24,h,'redshade' if i%3 else 'timber')
for z in (F+.82,F+1.55,F+2.27):B.box(0,4.534,z,4.10,.077,.195,'behind')
B.box(0,4.56,F+1.25,.078,.09,2.44,'behind')
B.emit('Hyangilmun_opaque_arch_exterior_backing')
# Small masonry parapet from the public image, no ramp/stair to its upper level.
B=Batch()
for v in [5.17,-4.9]:
 B.box(0,v,platform+.53,19.5,.49,1.06,'brickjoint')
 for j in range(7):
  for i in range(54):
   u=(i-26.5)*.356+(.176 if j%2 else 0);z=platform+.071+j*.146
   B.box(u,v+(.255 if v>0 else -.255),z,.330,.026,.119,'blackbrick' if (i+j)%7 else 'brickwarm')
 B.box(0,v,platform+1.102,19.51,.63,.13,'graniteedge')
B.emit('Hyangilmun_charcoal_brick_front_parapet')
# Red column body and multicolored bracket silhouettes, outside faces only.
Dk=platform+.27;B=Batch()
for v in [-3.2,3.9]:
 for u in [-6.3,-2.17,2.17,6.3]:
  B.cylinder(u,v,Dk,.20,.32,.31,'graniteedge',12)
  B.cylinder(u,v,Dk+.197,2.22,.27,.217,'vermilion',16)
  B.box(u,v,Dk+2.42,.63,.58,.19,'beam')
  for j in range(4):
   z=Dk+2.57+j*.16; ext=.49+j*.22
   B.box(u,v,z,ext,.64+j*.16,.135,['redshade','beam','vermilion','glazegreen'][j])
   for sg in [-1,1]:
    B.box(u+sg*ext*.385,v+.39+j*.076,z,.22,.11,.139,['ocher','glazeblue','glazegreen','ocher'][j])
    B.box(u+sg*ext*.385,v+.454+j*.076,z,.091,.029,.063,'yellow')
 for z,h,width,m in [(2.22,.22,14.17,'vermilion'),(2.84,.26,16.4,'beam'),(3.11,.20,18.18,'glazegreen'),(3.32,.22,18.87,'beam')]:
  B.box(0,v,Dk+z,width,.37,h,m)
for q in (-1,1):
 for i in range(28):
  u=(i-13.5)*.63;z=Dk+2.87+(.07*(abs(u)/9)**5)
  B.box(u,q*4.127,z,.18,.09,.137,'vermilion')
  B.box(u-.088,q*4.156,z+.04,.074,.044,.079,'yellow')
  B.box(u+.088,q*4.156,z-.04,.076,.044,.076,'glazeblue')
  B.box(u,q*4.173,z,.067,.032,.067,'glazegreen')
B.box(0,0,Dk+2.04,12.85,3.4,2.5,'behind')
B.emit('Hyangilmun_red_columns_and_dancheong_geometry')
for o,n in zip(roofgeo(0,.2,21.45,12.92,Dk+3.47,2.72),['roof_curved_surface','roof_raised_tile_rows','roof_eaves_and_ridge']):o.emit('Hyangilmun_'+n)
# pale coping panels emphasise the observed raised ridge band.
B=Batch()
B.strip([(u,.2,Dk+6.40+.17*(abs(u)/6.4)**8) for u in [i*.4 for i in range(-16,17)]],.35,.19,'beigeplaster',1)

B.box(0,4.36,Dk+2.64,3.02,.16,.91,'redshade')
B.box(0,4.455,Dk+2.64,2.79,.064,.75,'black')
B.emit('Hyangilmun_coping_and_signboard')
if a.plaque_font and a.plaque_font.is_file():
 font=bpy.data.fonts.load(str(a.plaque_font.resolve()));cu=bpy.data.curves.new('門日向','FONT');cu.body='門日向';cu.font=font;cu.align_x='CENTER';cu.align_y='CENTER';cu.size=1.23;cu.extrude=.014;cu.resolution_u=4
 o=bpy.data.objects.new('Hyangilmun_plaque_relief_glyphs',cu);bpy.context.collection.objects.link(o);o.parent=root
 a0,b0=e_n(0,4.496);o.matrix_basis=Matrix((-Vector((S,-C,0,0)),Vector((0,0,1,0)),Vector((C,S,0,0)),Vector((a0*.001,b0*.001,(Dk+2.65-Z)*.001,1)))).transposed()@Matrix.Scale(.001,4)
 cu.materials.append(mat['glyph']);bpy.context.view_layer.objects.active=o;o.select_set(True);bpy.ops.object.convert(target='MESH');o.select_set(False)
# Visible low sections of the east wall following only agreed short centerline excerpts.
walls=d['visibleWallWays']
clp=d['wallTraceClipLatitude']
def at_lat(points,lat):
 for (x,y),(xx,yy) in zip(points,points[1:]):
  if min(y,yy)<=lat<=max(y,yy):return [x+(xx-x)*(lat-y)/(yy-y),lat]
 raise ValueError(lat)
line=walls['1136622197']
segments={'east_wall_north_restoration_slice':[at_lat(line,35.847318),*[q for q in line if 35.847318<q[1]<clp[1]],at_lat(line,clp[1])],
 'east_wall_south_restoration_slice':[at_lat(line,clp[0]),at_lat(line,35.847156)],
 'outer_curved_wall_public_trace':[walls['1136622200'][0],*walls['1136622200'][1:],walls['1136622199'][1]]}
foot=[]
def curtain(name,ll,width,height,source,center_shift=0):
 B=Batch();C0=Batch();P=[to_local(*q) for q in ll]
 for ri,((u,v),(uu,vv)) in enumerate(zip(P,P[1:])):
  dx,dy=uu-u,vv-v;D=math.hypot(dx,dy)
  nx,ny=-dy/D,dx/D
  if name.startswith('east_wall') and ny>0:nx,ny=-nx,-ny
  u+=nx*center_shift;v+=ny*center_shift;uu+=nx*center_shift;vv+=ny*center_shift
  def pt(t,w,z):
   a,b=u+dx*t+nx*w,v+dy*t+ny*w
   return (a,b,ground(a,b)+z)
  ns=max(3,math.ceil(D/.84))
  for i in range(ns):
   t0,t1=i/ns,(i+1)/ns
   for sg in (-1,1):
    def q(t,z):
     return pt(t,sg*(width/2-(.34 if name.startswith('east_wall') else .18)*max(0,z)/height),z)
    face=[q(t0,-.18),q(t1,-.18),q(t1,height),q(t0,height)]
    if sg>0:face.reverse()
    C0.quad(*face,'joint')
    for j in range(round(height/.405)):
     low=j*.405+.056;high=min(height-.027,low+.36)
     s0=t0+.020/D+(0.008/D if j%2==0 else 0);s1=t1-.013/D
     vv0=[q(s0,low),q(s1,low),q(s1,high),q(s0,high)]
     vv0=[(a+nx*sg*.038,b+ny*sg*.038,z) for a,b,z in vv0]
     if sg>0:vv0.reverse()
     B.quad(*vv0,rnd.choices(stone,[30,20,12,34,4])[0])
   w=width/2-.30
   for B0 in (C0,):
    B0.quad(pt(t0,-w,height),pt(t1,-w,height),pt(t1,w,height),pt(t0,w,height),'granitegray')
   # one restrained coursed coping profile; irregular weathering in shades, not attribution as ancient stone.
   w0=w+.075
   B.quad(pt(t0,-w0,height+.12),pt(t1,-w0,height+.12),pt(t1,w0,height+.12),pt(t0,w0,height+.12),rnd.choice(['graniteedge','granitewarm','granite']))
   for s in (-1,1):
    f=[pt(t0,s*w0,height),pt(t1,s*w0,height),pt(t1,s*w0,height+.12),pt(t0,s*w0,height+.12)]
    if s>0:f.reverse()
    B.quad(*f,'granitewarm')
  for j,t0 in enumerate([0,1]):
   # Opaque end cap keeps the intentionally shortened survey area visually closed.
   f=[pt(t0,-width*.5,-.18),pt(t0,width*.5,-.18),pt(t0,width*.5-.30,height),pt(t0,-width*.5+.30,height)]
   if j==0:f.reverse()
   C0.quad(*f,'granitegray')
  for t in [.11,.5,.89]:
   e,n=e_n(u+dx*t,v+dy*t);foot.append([X+e,Y+n,ground(u+dx*t,v+dy*t),name])
 m0=C0.emit('Hyangilmun_'+name+'_mass',osm_source=source);B.emit('Hyangilmun_'+name+'_masonry',osm_source=source)
curtain('east_wall_north_restoration_slice',segments['east_wall_north_restoration_slice'],4.4,3.98,'1136622197',1.65)
curtain('east_wall_south_restoration_slice',segments['east_wall_south_restoration_slice'],4.4,3.64,'1136622197',1.65)
curtain('outer_curved_wall_public_trace',segments['outer_curved_wall_public_trace'],2.03,2.82,'1136622200;1136622199',0)
bpy.context.preferences.filepaths.save_version=0;bpy.context.scene.unit_settings.system='METRIC';bpy.context.scene.unit_settings.scale_length=1000
bpy.ops.wm.save_as_mainfile(filepath=str((a.out/f'{A}.blend').resolve()),compress=True)
bpy.ops.export_scene.gltf(filepath=str((a.out/f'{A}.glb').resolve()),export_extras=True)
data={'focusNode':root.name,'centerXYM':[X,Y],'visualBaseM':Z,'baseStoneTopM':platform,'mainRoofApproxCrestM':Dk+6.65,'meshCount':len(root.children),'wallGroundProbesM':foot,
'candidateProxyCutKm':[.2298,-1.7026,.2426,-1.6835],'wallSlicesLonLat':segments}
(a.out/f'{A}-metrics.json').write_text(json.dumps(data,indent=2)+'\n')
