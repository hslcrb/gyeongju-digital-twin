"""Only the city-photo public-facing hanok facade and its roof skin. Original city host stays."""
import argparse,importlib.util,json,math,random,sys
from pathlib import Path
import bpy
from mathutils import Vector,noise
A='ryomi-hanok-front'
p=argparse.ArgumentParser(description=__doc__)
for k in ('terrain','ground-script','out'):p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);a.out.mkdir(parents=True,exist_ok=True)
d=json.loads((Path(__file__).resolve().parents[1]/'data'/f'{A}.json').read_text())
bpy.ops.wm.read_factory_settings(use_empty=True)
sp=importlib.util.spec_from_file_location('g',a.ground_script);G=importlib.util.module_from_spec(sp);sp.loader.exec_module(G)
terrain=G.from_asset(a.terrain,lambda n:n.startswith('terrain'))
P,Q=d['streetVisibleWingFrontCornersXYM']
W=math.dist(P,Q);ue,un=(Q[0]-P[0])/W,(Q[1]-P[1])/W;ve,vn=-un,ue
X,Y=(P[0]+Q[0])*.5,(P[1]+Q[1])*.5
def en(u,v):return ue*u+ve*v,un*u+vn*v
def ground(u,v):
 e,n=en(u,v);h=terrain.ray_cast((X+e,Y+n,2500),(0,0,-1),4000)[0]
 if h is None:raise ValueError((u,v))
 return h.z
Z=ground(0,0)
root=bpy.data.objects.new('ryomi-hanok-front-focus',None);bpy.context.collection.objects.link(root);root.location=(X*.001,Y*.001,Z*.001)
root['public_address']=d['officialAddress'];root['osm_host_way']=str(d['osmMainWay'])
root['host_retained']=True;root['visible_photo_scope']='public-facing lattice glazing, timber, and one roof surface only'
root['brand_text_reproduction']=False
mats={}
C={
 'wood1':(.215,.100,.057),'wood2':(.258,.119,.068),'wood3':(.166,.073,.048),'woodDeep':(.115,.054,.038),
 'woodEdge':(.267,.133,.078),'stain':(.159,.075,.048),'endWood':(.601,.486,.344),
 'granite0':(.313,.306,.267),'granite1':(.398,.382,.327),'granite2':(.351,.332,.287),
 'metal':(.103,.103,.086),'glass0':(.116,.154,.143),'glass1':(.169,.215,.199),'glass2':(.200,.213,.171),
 'glassDeep':(.071,.095,.091),'shadow':(.070,.050,.036),'classicCanvas':(.414,.405,.324),
 'earthPlaster':(.430,.378,.291),'tile0':(.155,.150,.136),'tile1':(.193,.182,.152),'tile2':(.228,.223,.190),
 'tile3':(.130,.132,.124),'tile4':(.185,.181,.160),'tile5':(.209,.190,.164),'tileSeam':(.104,.096,.083),
 'tileEdge':(.282,.264,.212),'ridge':(.137,.128,.108),'lampAmber':(.738,.380,.113)}
for k,color in C.items():
 mat=bpy.data.materials.new(k);mat.diffuse_color=(*color,1);mat.use_nodes=True;bs=mat.node_tree.nodes['Principled BSDF'];bs.inputs['Base Color'].default_value=(*color,1);bs.inputs['Roughness'].default_value=.9
 if 'glass' in k:bs.inputs['Metallic'].default_value=.40;bs.inputs['Roughness'].default_value=.37
 if k.startswith('wood') or k=='stain':bs.inputs['Roughness'].default_value=.84
 if k=='lampAmber':bs.inputs['Emission Color'].default_value=(*color,1);bs.inputs['Emission Strength'].default_value=.65
 mats[k]=mat
rng=random.Random(1481128754)
class Batch:
 def __init__(self):self.v=[];self.f=[];self.m=[]
 def add(self,v,f,k,s=False):
  n=len(self.v);self.v+=v
  for t in f:self.f.append(tuple(n+i for i in t));self.m.append((k,s))
 def quad(self,v,k,s=False):self.add(v,[(0,1,2,3)],k,s)
 def box(self,x0,x1,y0,y1,z0,z1,k):
  if min(x1-x0,y1-y0,z1-z0)<.001:return
  v=[(x,y,z) for y in (y0,y1) for x,z in [(x0,z0),(x1,z0),(x1,z1),(x0,z1)]]
  self.add(v,[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],k)
 def disc(self,x,y,z,r,w,k,N=12):
  v=[(x+r*math.cos(q*math.tau/N),v,z+r*math.sin(q*math.tau/N)) for v in [y,y+w] for q in range(N)]
  self.add(v,[tuple(range(N)),tuple(reversed(range(N,N*2)))]+[(i,i+N,(i+1)%N+N,(i+1)%N) for i in range(N)],k,True)
 def tube(self,pts,r,k,N=9):
  V=[];F=[]
  for i,q in enumerate(pts):
   p=Vector(q);f=(Vector(pts[min(i+1,len(pts)-1)])-Vector(pts[max(i-1,0)])).normalized()
   j=f.cross(Vector((0,0,1))).normalized();v=f.cross(j).normalized()
   for u in range(N):
    th=math.tau*u/N;V.append(tuple(p+r*(j*math.cos(th)+v*math.sin(th))))
  for i in range(len(pts)-1):
   for j in range(N):F.append((i*N+j,i*N+(j+1)%N,(i+1)*N+(j+1)%N,(i+1)*N+j))
  self.add(V,F,k,True)
 def emit(self,name,**meta):
  v=[]
  for u,w,z in self.v:
   e,n=en(u,w);v.append((e*.001,n*.001,z*.001))
  me=bpy.data.meshes.new(name);me.from_pydata(v,[],self.f);me.update()
  o=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(o);o.parent=root
  keys=list(dict.fromkeys(k for k,_ in self.m))
  tint=me.color_attributes.new(name='COLOR_0',type='BYTE_COLOR',domain='CORNER') if name.endswith('Foundation') or 'Timber' in name else None
  for k in keys:
   mat=mats[k]
   if tint is not None:
    key=k+'_tinted'
    if key not in mats:
     mat=mat.copy();mat.name=key;mats[key]=mat
     bs=mat.node_tree.nodes.get('Principled BSDF')
     node=mat.node_tree.nodes.new('ShaderNodeVertexColor');node.layer_name='COLOR_0';mat.node_tree.links.new(node.outputs['Color'],bs.inputs['Base Color'])
    else:mat=mats[key]
   me.materials.append(mat)
  for poly,(k,s) in zip(me.polygons,self.m):
   poly.material_index=keys.index(k);poly.use_smooth=s
   if tint is None:continue
   for i in poly.loop_indices:
    x,y,z=self.v[me.loops[i].vertex_index]
    mul=1+.10*noise.noise(Vector((x*3.4,y*3,z*4)))+.08*noise.noise(Vector((x*17+2,y*12,z*3.1)))
    tint.data[i].color=(*(min(1,v*mul) for v in C[k]),1)
  for k,v in meta.items():o[k]=v
  return o
L=W*.5-.145
# At photo front the stone plinth is shallow and stopped before the courtyard.
P=Batch();contact=[]
for i in range(28):
 a0=-L+2*L*i/28;b0=-L+2*L*(i+1)/28
 v=-.430;z0=ground(a0,v)-Z;z1=ground(b0,v)-Z
 stone=['granite0','granite1','granite2'][i%3]
 P.add([(a0+.006,v,z0-.030),(b0-.004,v,z1-.030),(b0-.004,v,.376),(a0+.006,v,.376),
   (a0+.006,-.137,.376),(b0-.004,-.137,.376)],[(0,1,2,3),(3,2,5,4),(0,3,4),(1,5,2)],stone)
 if i%5==0:
  s=(a0+b0)*.5;e,n=en(s,v+.022);contact.append([X+e,Y+n,ground(s,v+.022)])
P.emit('Ryomi_Shallow_Granite_Foundation')
# Timber envelope: glazed end bay with opaque reflections and multiple visible lattice-door bays.
B=Batch();Wn=Batch();Lattice=Batch();D=Batch()
xs=[-L,-4.18,-1.30,1.58,4.47,L]
B.box(-L-.04,L+.05,-.372,-.084,.379,.487,'woodEdge')
B.box(-L-.075,L+.085,-.385,-.062,2.401,2.553,'woodDeep')
B.box(-L-.093,L+.096,-.408,-.034,2.839,3.007,'wood3')
B.box(-L-.050,L+.052,-.379,-.048,2.667,2.728,'wood1')
B.box(-L-.058,L+.061,-.113,-.035,2.674,3.161,'woodDeep')
for i,u in enumerate(xs):
 B.box(u-.091,u+.094,-.416,-.082,.349,2.968,'wood2' if i%2==0 else 'wood1')
 B.box(u-.106,u+.104,-.405,-.081,.340,.427,'woodDeep')
 for dx in [-.048,.047]:
  B.box(u+dx-.006,u+dx+.005,-.419,-.408,.483,2.703,'wood3')
for i,(aa,bb) in enumerate(zip(xs,xs[1:])):
 a0,b0=aa+.115,bb-.122
 Wn.box(a0,b0,-.243,-.136,.499,2.385,'glassDeep')
 B.box(a0,b0,-.335,-.179,2.376,2.446,'wood3')
 B.box(a0,b0,-.309,-.211,2.507,2.676,'woodDeep')
 # Openwork transom keeps a readable dark lattice texture, without visible interior.
 for j in range(max(1,round((b0-a0)/.092))):
  u=a0+j*.090
  if u>b0-.01:continue
  Lattice.box(u,u+.009,-.322,-.310,2.525,2.655,'woodEdge' if j%4==0 else 'wood1')
 for z in [2.546,2.579,2.622,2.652]:
  Lattice.box(a0,b0,-.327,-.315,z,z+.010,'woodDeep')
 if i==0:
  # Unpatterned timber/glass entry bay in the official facade image, no shop apparatus.
  for j in range(2):
   u=a0+(b0-a0)*j/2+0.045;v=a0+(b0-a0)*(j+1)/2-.040
   Wn.box(u,v,-.268,-.215,.548,.985,'glass0' if j else 'glassDeep')
   Wn.box(u,v,-.272,-.223,1.061,2.334,'glass1' if j else 'glass0')
   Wn.quad([(u,-.276,1.908),(v,-.276,1.62),(v,-.276,1.910),(u,-.276,2.137)],'glass2')
  mid=(a0+b0)/2
  for u in [a0,mid,b0]:B.box(u-.031,u+.034,-.330,-.187,.480,2.410,'wood1')
  B.box(a0,b0,-.338,-.191,.985,1.064,'wood2')
  B.box(mid-.104,mid-.077,-.360,-.268,1.015,1.290,'metal')
 else:
  # Center paired lattice leaves and unequal cloth-like opaque peripheral panes.
  mid=(a0+b0)/2;span=(b0-a0)*.62
  for j,side in enumerate([-1,1]):
   U,V=(mid-span*.5,mid-.018) if side<0 else (mid+.018,mid+span*.5)
   D.box(U,V,-.337,-.219,.500,.741,'wood1' if j else 'wood3')
   D.box(U,V,-.332,-.215,2.233,2.357,'wood2')
   for q0,q1 in [(U,U+.060),(V-.055,V)]:
    D.box(q0,q1,-.349,-.221,.727,2.246,'wood2' if j else 'wood1')
   Wn.box(U+.06,V-.06,-.282,-.239,.742,2.231,'glassDeep')
   for n in range(1,12):
    u=U+.055+(V-U-.105)*n/12
    Lattice.box(u-.007,u+.007,-.344,-.309,.753,2.227,'wood1' if n%4 else 'woodEdge')
   for z in [.792,1.097,1.125,1.576,1.605,2.088,2.197]:
    Lattice.box(U+.047,V-.052,-.357,-.321,z,z+.013,'wood3')
   x=mid+.10*side;D.disc(x,-.369,1.195,.025,.034,'metal',10)
  for u,v in [(a0,mid-span*.5-.065),(mid+span*.5+.071,b0)]:
   Wn.box(u,v,-.282,-.244,.542,2.345,'glass0')
   Wn.quad([(u,-.286,.541),(v,-.286,.541),(v-.083,-.286,2.343),(u,-.286,2.343)],'glass1')
   B.box(u-.016,u+.014,-.307,-.235,.493,2.365,'woodDeep')
B.emit('Ryomi_Public_Frame_and_Underside_Timber')
D.emit('Ryomi_Paired_Lattice_Window_Stiles')
Lattice.emit('Ryomi_Window_Lattice_and_Lintel_Openwork',real_mesh=True)
Wn.emit('Ryomi_Opaque_Glazing_and_Reflection_Panels',opaque=True)
# Roof facing the courtyard, broad gray tile drops and exposed cream-coloured rafter ends.
R=Batch();T=Batch();U=Batch();K=Batch();J=Batch()
def roof(s,t):
 # Linear slope with a modest concavity and gentle upturned outer tips.
 half=7.89-2.57*t
 crest=3.145+1.915*t+.115*t*t
 tip=.164*abs(s)**6*(1-.33*t)
 return s*half,-.855+3.999*t,crest+tip
for i in range(32):
 for j in range(12):
  sa=-1+2*i/32;sb=-1+2*(i+1)/32;ta=j/12;tb=(j+1)/12
  R.quad([roof(sa,ta),roof(sb,ta),roof(sb,tb),roof(sa,tb)],'tileSeam',True)
R.emit('Ryomi_Visible_Front_Roof_Shell',shallow_visible_surface=True,original_back_roof_retained=True)
ncols,nrows=48,17
for j in range(nrows):
 ta=j/nrows;tb=min(1,(j+1.39)/nrows)
 for i in range(ncols):
  sa=-1+2*i/ncols;sb=-1+2*(i+1)/ncols
  V=[]
  for row,t in enumerate([ta,tb]):
   for k in range(7):
    s=sa+(sb-sa)*k/6;u,w,z=roof(s,t);frac=k/6
    arch=.092*(abs(frac-.5)*2)**1.70+.029
    tip=.047 if row==0 else 0
    V.append((u,w,z+arch+tip))
  F=[(r*7+k,r*7+k+1,(r+1)*7+k+1,(r+1)*7+k) for r in range(1) for k in range(6)]
  # Actual tile front lip: thin surface edge underneath the rounded leading plane.
  V+= [(u,w,z-.029) for u,w,z in V[:7]]
  F += [(k+1,k,k+14,k+15) for k in range(6)]
  T.add(V,F,rng.choice(['tile0','tile0','tile1','tile2','tile3','tile4','tile5']),True)
  for ix in range(6):T.m[-1-ix]=('tileEdge' if (i+j)%3 else 'tile1',True)
T.emit('Ryomi_Individual_Overlapping_Giwa',pan_tiles=ncols*nrows,rows=nrows)
# Rounded ribs, pitched ridge courses, trim and round earthen end caps.
for i in range(ncols+1):
 s=-1+2*i/ncols
 ts=[(j+a)/nrows for j in range(nrows) for a in (0,.28)]+[1.0]
 xyzt=[roof(s,t) for t in ts]
 U.tube([(x,y,z+.125+(.027 if j%2==0 else -.010)) for j,(x,y,z) in enumerate(xyzt)],.056,'tile0' if i%4 else 'tile2',5)
 for j in range(len(ts)-1):
  if j%2==0:
   first=len(U.m)-(len(ts)-1-j)*5
   for q in range(5):U.m[first+q]=('tileEdge' if (i+j)%3 else 'tile1',True)
 x,y,z=roof(s,0);U.disc(x,y-.012,z+.134,.068,.041,'tileEdge',14)
for k in range(4):
 J.tube([(s*5.39,3.139+.026*k,5.236+.067*k+.144*abs(s)**5) for s in (i/26-1 for i in range(53))],.064,['ridge','tile1','tile0','ridge'][k],10)
for sign in [-1,1]:
 for k in range(3):
  J.tube([(x,y,z+.091+k*.054) for x,y,z in (roof(sign,t/18) for t in range(19))],.098 if k==0 else .067,['ridge','tile1','tile0'][k],10)
 for sw in [-1,1]:
  x,y,z=roof(sign,0);J.disc(x+sw*.075,y-.031,z+.222,.082,.083,'tileEdge',14)
U.emit('Ryomi_Cover_Rolls_and_Clay_End_Discs')
J.emit('Ryomi_Visible_Ridge_Courses_and_Uplifted_Hips')
for i in range(39):
 s=-.974+1.948*i/38
 x,y,z=roof(s,0)
 K.disc(x*.973,y+.099,z-.156,.076,.389,'woodDeep',14)
 K.disc(x*.973,y+.084,z-.156,.058,.026,'endWood',16)
 K.box(x*.978-.061,x*.978+.060,y+.18,y+.47,z-.136,z-.036,'wood1')
K.emit('Ryomi_Exposed_Rafter_Ends_Timber')
# Small warm exterior sconces visible at timber divisions, no interior furniture or service graphics.
S=Batch()
for u in [-6.70,-4.23,-1.35,1.55,4.42]:
 S.box(u-.046,u+.047,-.468,-.387,2.484,2.638,'metal')
 S.box(u-.033,u+.034,-.488,-.457,2.508,2.607,'lampAmber')
 S.box(u-.057,u+.057,-.482,-.383,2.621,2.641,'metal')
S.emit('Ryomi_Exterior_Only_Wall_Lanterns')
bpy.context.scene.unit_settings.system='METRIC';bpy.context.scene.unit_settings.scale_length=1000
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str((a.out/f'{A}.blend').resolve()),compress=True)
bpy.ops.export_scene.gltf(filepath=str((a.out/f'{A}.glb').resolve()),export_extras=True)
x,n=en(0,-.3);ll=[d['originLonLat'][0]+(X+x)/(111194.926644559*math.cos(math.radians(d['originLonLat'][1]))),d['originLonLat'][1]+(Y+n)/111194.926644559]
m=dict(focusNode=root.name,frontNodeXYM=[X,Y],placeXYM=[X+x,Y+n],placeLonLat=ll,visualBaseM=Z,placeElevation=Z*.5,
 frontThree=[-ve,.16,vn],localAxes=[[ue,un],[ve,vn]],meshCount=len(root.children),terrainCut=None,cityProxyCut=None,
 foundationGroundProbesM=contact,tilePanCount=ncols*nrows,oldRoofSkylineOverlapMode='front cap spaced above old mapped pitch; preserve back and neighbor')
(a.out/f'{A}-metrics.json').write_text(json.dumps(m,indent=2)+'\n')
