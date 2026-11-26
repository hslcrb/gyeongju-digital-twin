"""Cafe Misil, photographed exterior face of west wing only."""
import argparse,importlib.util,json,math,random,sys
from pathlib import Path
import bpy
from mathutils import Vector,noise,Matrix
A='misil-cafe-frontage'
p=argparse.ArgumentParser(description=__doc__)
for k in ('terrain','ground-script','font','out'):p.add_argument('--'+k,type=Path,required=True)
params=p.parse_args(sys.argv[sys.argv.index('--')+1:]);params.out.mkdir(parents=True,exist_ok=True)
d=json.loads((Path(__file__).resolve().parents[1]/'data'/f'{A}.json').read_text())
bpy.ops.wm.read_factory_settings(use_empty=True)
sp=importlib.util.spec_from_file_location('g',params.ground_script);G=importlib.util.module_from_spec(sp);sp.loader.exec_module(G)
terrain=G.from_asset(params.terrain,lambda n:n.startswith('terrain'))
P,Q=d['courtyardWestWingFaceXYM']
W=math.dist(P,Q);ue,un=(Q[0]-P[0])/W,(Q[1]-P[1])/W;ve,vn=-un,ue
X,Y=(P[0]+Q[0])*.5,(P[1]+Q[1])*.5
def en(u,v):return ue*u+ve*v,un*u+vn*v
def ground(u,v):
 e,n=en(u,v);h=terrain.ray_cast((X+e,Y+n,2500),(0,0,-1),4000)[0]
 if h is None:raise ValueError((u,v))
 return h.z
Z=ground(0,0)
root=bpy.data.objects.new('misil-cafe-frontage-focus',None);bpy.context.collection.objects.link(root);root.location=(X*.001,Y*.001,Z*.001)
root['public_address']=d['publicAddress'];root['osm_host_way']=str(d['osmHostWay'])
root['host_retained']=True;root['visible_photo_scope']='exterior timber, reflective opaque glass, sign, tile and doorstep only'
root['brand_sign_is_text_mesh']=True
mats={}
C={
 'wood1':(.215,.100,.057),'wood2':(.258,.119,.068),'wood3':(.166,.073,.048),'woodDeep':(.115,.054,.038),
 'woodEdge':(.267,.133,.078),'stain':(.159,.075,.048),'endWood':(.601,.486,.344),
 'granite0':(.313,.306,.267),'granite1':(.398,.382,.327),'granite2':(.351,.332,.287),
 'metal':(.103,.103,.086),'glass0':(.116,.154,.143),'glass1':(.169,.215,.199),'glass2':(.200,.213,.171),
 'glassDeep':(.071,.095,.091),'shadow':(.070,.050,.036),'classicCanvas':(.414,.405,.324),
 'earthPlaster':(.430,.378,.291),'signOffwhite':(.87,.830,.729),'signText':(.717,.596,.369),'visibleGold':(.665,.532,.267),'darkGold':(.384,.309,.169),'tileGutter':(.184,.190,.185),'english':(.921,.897,.758),'tile0':(.155,.150,.136),'tile1':(.193,.182,.152),'tile2':(.228,.223,.190),
 'tile3':(.130,.132,.124),'tile4':(.185,.181,.160),'tile5':(.209,.190,.164),'tileSeam':(.104,.096,.083),
 'tileEdge':(.282,.264,.212),'ridge':(.137,.128,.108),'lampAmber':(.738,.380,.113)}
for k,color in C.items():
 mat=bpy.data.materials.new(k);mat.diffuse_color=(*color,1);mat.use_nodes=True;bs=mat.node_tree.nodes['Principled BSDF'];bs.inputs['Base Color'].default_value=(*color,1);bs.inputs['Roughness'].default_value=.9
 if k in ('visibleGold','darkGold','signText'):bs.inputs['Metallic'].default_value=.59;bs.inputs['Roughness'].default_value=.43
 if 'glass' in k:bs.inputs['Metallic'].default_value=.40;bs.inputs['Roughness'].default_value=.37
 if k.startswith('wood') or k=='stain':bs.inputs['Roughness'].default_value=.84
 if k=='lampAmber':bs.inputs['Emission Color'].default_value=(*color,1);bs.inputs['Emission Strength'].default_value=.65
 mats[k]=mat
rng=random.Random(1480372764)
class Batch:
 def __init__(self):self.v=[];self.f=[];self.m=[]
 def add(self,v,f,k,s=False):
  n=len(self.v);self.v+=v
  for t in f:self.f.append(tuple(n+i for i in t));self.m.append((k,s))
 def quad(self,v,k,s=False):self.add(v,[(0,1,2,3)],k,s)
 def bar(self,a,b,y0,y1,w,k):
  x,z=a;u,t=b;dx,dz=u-x,t-z;L=math.hypot(dx,dz)
  du,dv=-dz*w*.5/L,dx*w*.5/L
  p=[(x+du,z+dv),(x-du,z-dv),(u-du,t-dv),(u+du,t+dv)]
  v=[(x,y,z) for y in (y0,y1) for x,z in p]
  self.add(v,[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],k)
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
L=W*.5-.093
# Traditional timber lower step above the actual local city grade; no serving furniture or paving.
P=Batch();contacts=[]
for i in range(22):
 a0=-L+2*L*i/22;b0=-L+2*L*(i+1)/22
 y=-.322;g0=ground(a0,y)-Z;g1=ground(b0,y)-Z
 c=['granite0','granite2','granite1'][i%3]
 P.add([(a0+.004,y,g0-.026),(b0-.004,y,g1-.026),(b0-.004,y,.255),(a0+.004,y,.255),
   (a0+.004,-.082,.255),(b0-.004,-.082,.255)],[(0,1,2,3),(3,2,5,4),(0,3,4),(1,5,2)],c)
 if i%4==0:
  u=(a0+b0)*.5;e,n=en(u,y+.026);contacts.append([X+e,Y+n,ground(u,y+.026)])
P.emit('MisilCafe_Physical_Threshold_Foundation')
# Two visual halves: small dark wood windows, bright warm brass-framed door.
Tim=Batch();Gl=Batch();F=Batch();Lattice=Batch()
Tim.box(-L,L,-.288,-.046,.254,.408,'woodEdge')
Tim.box(-L,L,-.262,-.034,2.875,3.112,'woodDeep')
Tim.box(-L,L,-.268,-.031,2.473,2.541,'wood2')
Tim.box(-L,L,-.257,-.040,2.245,2.351,'woodDeep')
Tim.box(-L,L,-.098,-.032,2.451,3.15,'wood3')
Tim.box(-.059,.027,-.077,-.034,.402,2.240,'woodDeep')
for i,u in enumerate([-L,-2.16,-.579,.081,2.16,L]):
 Tim.box(u-.074,u+.075,-.288,-.040,.332,2.986,'wood2' if i%3 else 'wood1')
 Tim.box(u-.102,u+.101,-.273,-.057,.281,.387,'woodDeep')
 for off in (-.029,.026):Tim.box(u+off-.002,u+off+.003,-.289,-.282,.44,2.93,'wood3')
for i,(u,v) in enumerate(zip([-L,-2.16,-.579,.081,2.16],[-2.16,-.579,.081,2.16,L])):
 Gl.box(u+.078,v-.077,-.160,-.096,2.348,2.476,'glassDeep')
 groups=max(2,round((v-u)/.281))
 for n in range(groups):
  p=u+.081+(v-u-.161)*n/groups;q=u+.081+(v-u-.161)*(n+1)/groups;a=(p+q)*.5;lo=2.352;hi=2.477
  Lattice.bar((p,lo),(a,hi),-.226,-.181,.010,'wood1')
  Lattice.bar((a,hi),(q,lo),-.225,-.180,.009,'wood3')
  Lattice.bar((p,hi),(a,lo),-.225,-.180,.009,'woodEdge')
  Lattice.bar((a,lo),(q,hi),-.224,-.180,.009,'wood1')
  for k in range(3):
   S=p+(q-p)*(.20+k*.30);Lattice.box(S-.003,S+.003,-.237,-.208,lo,hi,'woodDeep')
for u,v in [(-L+.084,-2.22),(-2.09,-.650)]:
 Gl.box(u,v,-.162,-.108,.438,2.22,'glassDeep')
 Gl.box(u+.02,v-.02,-.173,-.153,.945,2.219,'glass1')
 F.box(u,v,-.271,-.082,.423,.510,'woodDeep')
 F.box(u,v,-.258,-.164,1.110,1.181,'wood1')
 mid=(u+v)/2
 for x in [u,mid,v]:F.box(x-.014,x+.014,-.265,-.122,.493,2.238,'wood2')
 for j in range(7):
  x=u+(v-u)*(j+0.5)/7;Lattice.box(x-.006,x+.006,-.221,-.185,1.187,2.197,'woodDeep')
# Narrow matte pillar on the gold door’s left, as seen in the current same-address close-up.
F.box(-.468,-.051,-.282,-.098,.405,2.231,'signOffwhite')
F.box(-.508,-.451,-.176,-.079,.405,2.231,'woodDeep')
# Gold door surround and framed right glass wall, deliberately opaque and monotonically reflective.
for u,v in [(.159,1.43),(1.49,2.143),(2.215,L-.082)]:
 Gl.box(u,v,-.164,-.036,.431,2.223,'glass0')
 Gl.box(u+.018,v-.022,-.174,-.147,.469,1.035,'glassDeep')
 Gl.quad([(u+.019,-.181,1.742),(v-.028,-.181,1.64),(v-.028,-.181,1.984),(u+.019,-.181,2.12)],'glass2')
 for y0,y1 in [(u-.032,u+.017),(v-.018,v+.028)]:
  F.box(y0,y1,-.215,-.075,.402,2.258,'visibleGold')
 F.box(u-.024,v+.023,-.216,-.074,2.208,2.283,'visibleGold')
 F.box(u-.024,v+.025,-.208,-.081,.420,.470,'darkGold')
 F.box(u,v,-.200,-.090,1.013,1.045,'darkGold')
F.box(1.375,1.408,-.289,-.204,.79,1.31,'darkGold')
F.box(1.382,1.401,-.300,-.276,.806,1.295,'visibleGold')
Tim.emit('MisilCafe_Dark_Timber_and_Sill')
Gl.emit('MisilCafe_Opaque_Glazing',closed_surface=True,no_interiors=True)
F.emit('MisilCafe_Brass_and_Wood_Front_Frames')
Lattice.emit('MisilCafe_Diamond_Transom_Lattice',physical_mesh=True)
# Front slope only; roof backs from original city host and perpendicular wing remain.
R=Batch();T=Batch();U=Batch();J=Batch();K=Batch()
def roof(s,t):
 half=3.74-.94*t
 z=2.994+1.435*t+.093*t*t+.135*abs(s)**5*(1-.25*t)
 return s*half-.075*(1-t),-.354+2.969*t,z
for i in range(28):
 for j in range(10):
  sa,sb=-1+2*i/28,-1+2*(i+1)/28;ta,tb=j/10,(j+1)/10
  R.quad([roof(sa,ta),roof(sb,ta),roof(sb,tb),roof(sa,tb)],'tileSeam',True)
R.emit('MisilCafe_West_Wing_Visible_Roof_Skin',original_host_retained=True)
N,Jr=27,14
for j in range(Jr):
 ta=j/Jr;tb=min(1,(j+1.35)/Jr)
 for i in range(N):
  sa,sb=-1+2*i/N,-1+2*(i+1)/N
  V=[]
  for row,t in enumerate([ta,tb]):
   for k in range(7):
    s=sa+(sb-sa)*k/6;u,v,z=roof(s,t)
    V.append((u,v,z+.030+.089*abs(k/3-1)**1.6+(.045 if row==0 else 0)))
  V += [(u,v,z-.027) for u,v,z in V[:7]]
  F=[(k,k+1,k+8,k+7) for k in range(6)]+[(k+1,k,k+14,k+15) for k in range(6)]
  T.add(V,F,rng.choice(['tile0','tile1','tile2','tile3','tile4','tile0','tile5']),True)
  for k in range(6):T.m[-1-k]=('tileEdge' if (i+j)%3 else 'tile1',True)
for i in range(N+1):
 s=-1+2*i/N;ts=[(j+a)/Jr for j in range(Jr) for a in (0,.32)] + [1]
 coords=[roof(s,t) for t in ts]
 U.tube([(u,v,z+.128+(.026 if j%2==0 else -.009)) for j,(u,v,z) in enumerate(coords)],.054,'tile0' if i%3 else 'tile2',6)
 for j in range(len(ts)-1):
  if j%2==0:
   p=len(U.m)-(len(ts)-1-j)*6
   for k in range(6):U.m[p+k]=('tileEdge' if (i+j)%3 else 'tile1',True)
 x,y,z=roof(s,0);U.disc(x,y-.012,z+.150,.061,.040,'tileEdge',12)
for j in range(4):
 poly=[]
 for k in range(37):
  s=k/18-1;u,v,z=roof(s,1)
  poly.append((u,v+.009*j,z+.091+.061*j))
 J.tube(poly,.057,'tile0' if j%2 else 'ridge',9)
for sg in [-1,1]:
 for k in range(3):
  J.tube([(u,v,z+.065+.047*k) for u,v,z in (roof(sg,t/15) for t in range(16))],.062,'tile1' if k else 'ridge',9)
for i in range(21):
 s=-.982+1.964*i/20;u,v,z=roof(s,0)
 K.disc(u*.978,v+.116,z-.124,.052,.232,'woodDeep',12)
 K.disc(u*.978,v+.099,z-.123,.041,.030,'endWood',12)
for (l,r) in [(-3.81,-1.32),(-1.31,1.30),(1.31,3.67)]:K.box(l,r,-.385,-.319,2.872,2.947,'tileGutter')
T.emit('MisilCafe_Overlapping_Roof_Tiles',rows=Jr,pan_tiles=Jr*N)
U.emit('MisilCafe_Roll_Tiles_and_Clay_Eave_Discs')
J.emit('MisilCafe_Visible_Ridge_and_Hip_Ends')
K.emit('MisilCafe_Visible_Rafters_Timber')
B=Batch()
# Original small exposed exterior brass fixtures near the entrance.
for u,v,z,r in [(-.49,-.359,2.661,.048),(.022,-.344,2.694,.042),(3.15,-.306,2.615,.041)]:
 B.box(u-r,u+r,v+.002,v+.076,z-.102,z+.057,'darkGold')
 B.disc(u,v-.009,z-.056,r*.77,.036,'lampAmber',12)
B.emit('MisilCafe_Visible_Exterior_Brass_Lights')
ft=bpy.data.fonts.load(str(params.font.resolve()))
def txt(body,u,v,z,size,k,name):
 C0=bpy.data.curves.new(body,'FONT');C0.body=body;C0.font=ft;C0.size=size;C0.align_x='CENTER';C0.align_y='CENTER';C0.extrude=.009;C0.resolution_u=5;C0.materials.append(mats[k])
 o=bpy.data.objects.new(name,C0);bpy.context.collection.objects.link(o);o.parent=root
 e,n=en(u,v);f=Matrix(((ue,0,-ve,e*.001),(un,0,-vn,n*.001),(0,1,0,z*.001),(0,0,0,1)))
 o.matrix_basis=f@Matrix.Scale(.001,4)
 bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o;bpy.ops.object.convert(target='MESH');o.select_set(False)
 o['surface_text']=body
txt('미',-.235,-.306,1.84,.398,'signText','MisilCafe_Vertical_Sign_미')
txt('실',-.235,-.306,1.54,.398,'signText','MisilCafe_Vertical_Sign_실')
txt('MISIL CAFE',.801,-.197,1.71,.153,'english','MisilCafe_Exterior_Glass_Lettering')
bpy.context.scene.unit_settings.system='METRIC';bpy.context.scene.unit_settings.scale_length=1000
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str((params.out/f'{A}.blend').resolve()),compress=True)
bpy.ops.export_scene.gltf(filepath=str((params.out/f'{A}.glb').resolve()),export_extras=True)
e,n=en(0,-.28);ll=[d['originLonLat'][0]+(X+e)/(111194.926644559*math.cos(math.radians(d['originLonLat'][1]))),d['originLonLat'][1]+(Y+n)/111194.926644559]
m=dict(focusNode=root.name,frontNodeXYM=[X,Y],placeXYM=[X+e,Y+n],placeLonLat=ll,visualBaseM=Z,placeElevation=Z*.5,
 frontThree=[-ve,.16,vn],localAxes=[[ue,un],[ve,vn]],meshCount=len(root.children),terrainCut=None,cityProxyCut=None,
 foundationGroundProbesM=contacts,tilePanCount=N*Jr,hostWay=d['osmHostWay'])
(params.out/f'{A}-metrics.json').write_text(json.dumps(m,indent=2)+'\n')
