"""Munhwa Stationery, documented south eave and street-side signs only."""
import argparse,importlib.util,json,math,random,sys
from pathlib import Path
import bpy
from mathutils import Vector,noise,Matrix
A='munhwa-stationery-frontage'
p=argparse.ArgumentParser(description=__doc__)
for k in ('terrain','ground-script','font','out'):p.add_argument('--'+k,type=Path,required=True)
params=p.parse_args(sys.argv[sys.argv.index('--')+1:]);params.out.mkdir(parents=True,exist_ok=True)
d=json.loads((Path(__file__).resolve().parents[1]/'data'/f'{A}.json').read_text())
bpy.ops.wm.read_factory_settings(use_empty=True)
sp=importlib.util.spec_from_file_location('g',params.ground_script);G=importlib.util.module_from_spec(sp);sp.loader.exec_module(G)
terrain=G.from_asset(params.terrain,lambda n:n.startswith('terrain'))
P,Q=d['courtyardSouthFaceXYM']
W=math.dist(P,Q);ue,un=(Q[0]-P[0])/W,(Q[1]-P[1])/W;ve,vn=-un,ue
X,Y=(P[0]+Q[0])*.5,(P[1]+Q[1])*.5
def en(u,v):return ue*u+ve*v,un*u+vn*v
def ground(u,v):
 e,n=en(u,v);h=terrain.ray_cast((X+e,Y+n,2500),(0,0,-1),4000)[0]
 if h is None:raise ValueError((u,v))
 return h.z
Z=ground(0,0)
root=bpy.data.objects.new('munhwa-stationery-frontage-focus',None);bpy.context.collection.objects.link(root);root.location=(X*.001,Y*.001,Z*.001)
root['public_address']=d['publicAddress'];root['osm_host_way']=str(d['osmHostWay'])
root['host_retained']=True;root['visible_photo_scope']='public exterior: paper lattice, toe-maroo, eave and two signboards'
root['brand_sign_is_text_mesh']=True
mats={}
C={
 'wall':(.84,.83,.77),'paper':(.60,.565,.461),'paperDark':(.50,.45,.38),'black':(.039,.041,.036),'white':(.895,.902,.869),'iron':(.074,.067,.053),'grey':(.39,.383,.359),'stone':(.21,.20,.173),'wood1':(.350,.173,.071),'wood2':(.258,.119,.068),'wood3':(.166,.073,.048),'woodDeep':(.115,.054,.038),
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
rng=random.Random(1481128577)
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
L=W*.5-.12
# Shallow south face of the [1481128577] building only. The roof behind / adjacent buildings survive.
Fr=Batch();Pa=Batch();Sl=Batch();St=Batch();Md=Batch();roofRafters=Batch()
Fr.box(-L,L,-.715,-.032,2.520,2.72,'woodDeep')
Fr.box(-L,L,-.214,-.034,2.342,2.425,'wood2')
Fr.box(-L,L,-.172,-.031,2.265,2.546,'wood1')
Fr.box(-L,L,-.246,-.040,.438,.487,'woodDeep')
divs=[-L,-3.13,-1.36,-.51,1.14,2.08,3.49,L]
for i,u in enumerate(divs):
 Fr.box(u-.044,u+.046,-.240,-.038,.395,2.496,('wood1','woodDeep','wood2')[i%3])
for j,(l,r) in enumerate(zip(divs[:-1],divs[1:])):
 l+=.050;r-=.050
 if j in (1,3,5):
  Pa.box(l,r,-.157,-.040,.485,2.274,'paper' if j==1 else 'paperDark')
  for x in (l,r,(l+r)/2):Fr.box(x-.023,x+.023,-.235,-.094,.492,2.272,'wood1')
  for i in range(round((r-l)/.073)):
   x=l+(i+.5)*(r-l)/round((r-l)/.073)
   Sl.box(x-.006,x+.006,-.208,-.161,.555,2.228,'wood1' if i%3 else 'wood2')
  for j2,y in enumerate([.557,1.147,1.182,2.217]):
   Sl.box(l,r,-.211,-.142,y,y+(.024 if j2 in (0,3) else .016),'wood1')
  for q in [-.040,.054]:Sl.disc((l+r)/2+q,-.246,1.172,.018,.018,'iron')
 else:
  Pa.box(l,r,-.157,-.034,.487,2.271,'wall')
  Pa.box(l,r,-.208,-.037,.485,.508,'grey')
# Wooden deck/threshold is supported against city DSM rather than grading the yard.
contacts=[]
for i in range(44):
 a=-L+.04+(2*L-.08)*i/44;b=-L+.04+(2*L-.08)*(i+1)/44
 Md.box(a,b-.004,-.842,-.027,.321,.424,['wood1','wood2','wood3','woodEdge'][i%4])
Md.box(-L,L,-.879,-.728,.219,.355,'wood3')
for i in range(12):
 u=-L+.093+(2*L-.186)*(i+.5)/12
 v=-.534;g=ground(u,v)-Z
 St.box(u-.10,u+.105,-.731,-.306,g-.032,max(g+.12,.168),'stone')
 St.box(u-.066,u+.064,-.68,-.34,g+.083,.323,'wood2')
 e,n=en(u,v);contacts.append([X+e,Y+n,g+Z])
Fr.emit('MunhwaStationery_Exposed_Honey_Timber')
Pa.emit('MunhwaStationery_Plaster_and_Closed_Exterior_Paper',no_interiors=True)
Sl.emit('MunhwaStationery_Sliding_Paper_Door_Lattice',physical_mesh=True)
Md.emit('MunhwaStationery_Toemaru_Timber_Planks',physical_mesh=True)
St.emit('MunhwaStationery_DSM_Deck_Foundation')
R=Batch();T=Batch();U=Batch();J=Batch();K=Batch()
def roof(s,t):
 half=4.73-1.05*t
 z=2.579+1.233*t+.085*t*t+.143*abs(s)**5*(1-.25*t)
 return s*half-.15*(1-t),-.735+2.962*t,z
for i in range(28):
 for j in range(10):
  sa,sb=-1+2*i/28,-1+2*(i+1)/28;ta,tb=j/10,(j+1)/10
  R.quad([roof(sa,ta),roof(sb,ta),roof(sb,tb),roof(sa,tb)],'tileSeam',True)
R.emit('MunhwaStationery_South_Eave_Roof_Skin',original_host_retained=True)
N,Jr=31,13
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
 K.disc(u*.978,v+.09,z-.124,.040,.285,'woodDeep',12)
 K.disc(u*.978,v+.076,z-.123,.034,.029,'endWood',12)
for (l,r) in [(-4.85,-1.59),(-1.58,1.65),(1.66,4.60)]:K.box(l,r,-.813,-.746,2.547,2.616,'tileGutter')
T.emit('MunhwaStationery_Overlapping_Roof_Tiles',rows=Jr,pan_tiles=Jr*N)
U.emit('MunhwaStationery_Roll_Tiles_and_Clay_Eave_Discs')
J.emit('MunhwaStationery_Visible_Ridge_and_Hip_Ends')
K.emit('MunhwaStationery_Visible_Rafters_Timber')
# East alley street-facing assembly. Photo shows white enclosure, worn vertical door and two black/white boards;
# courtyard/appliance/adjacent brands not reconstructed. Within site line, offset landward from approximate road center.
Q=Batch();Wl=Batch();Dr=Batch();Fb=Batch();Cl=Batch()
def side(u,v,z):return (3.52-v,-5.82+u,z)
def emit_side(b,name,**kw):
 b.v=[side(*p) for p in b.v];return b.emit(name,**kw)
def side_g(u,v=0):
 a,b,_=side(u,v,0);return ground(a,b)-Z
# From south to north along east alley, photographed portion only.
for a,b in [(-2.95,-.71),(.42,2.55)]:
 for i in range(8):
  u=a+(b-a)*i/8;t=a+(b-a)*(i+1)/8
  z=min(side_g(u),side_g(t))
  Wl.box(u,t,-.153,.067,z-.028,1.36,'wall')
  Wl.box(u,t,-.196,.093,1.349,1.408,'white')
  Wl.box(u,t,-.164,.078,z,z+.070,'grey')
 # Rectangular off-cream panel paint/division.
 for u in (a,b):
  Wl.box(u-.028,u+.028,-.164,.079,side_g(u)-.018,1.390,'white')
for i in range(19):
 u=-.704+(1.109*i/19);t=u+1.109/19-.006
 Dr.box(u,t,-.102,.031,side_g(u)+.017,1.516,['wood3','woodEdge','woodDeep','wood2'][i%4])
for x in (-.740,.428):Dr.box(x-.031,x+.032,-.167,.087,side_g(x)-.025,1.54,'woodDeep')
Dr.box(-.774,.465,-.173,.091,1.506,1.551,'wood3')
Dr.box(-.766,.447,-.171,-.096,.38,.405,'woodDeep')
Dr.disc(.285,-.112,.795,.035,.026,'iron',17)
# Photo-confirmed sign identity. Geometry not photo images/normal map.
S=1.74
Fb.box(S-.712,S+.712,-.225,-.106,.262,1.351,'grey')
Fb.box(S-.682,S+.681,-.241,-.218,.284,1.326,'white')
Fb.box(S-.757,S+.755,-.245,-.106,1.397,2.441,'white')
Fb.box(S-.704,S+.702,-.262,-.240,1.444,2.392,'black')
Fb.box(S-.676,S+.673,-.277,-.256,1.473,2.365,'white')
emit_side(Wl,'MunhwaStationery_Off_White_Alley_Enclosure',existing_road_retained=True)
emit_side(Dr,'MunhwaStationery_Public_Elevation_Worn_Wood_Leaf',mesh_only=True)
emit_side(Fb,'MunhwaStationery_Street_Black_Bordered_Double_Panels',location_approx_from_photo=True)
ft=bpy.data.fonts.load(str(params.font.resolve()))
def sign(body,u,v,z,sz,name):
 cu=bpy.data.curves.new(body,'FONT');cu.body=body;cu.font=ft;cu.size=sz;cu.align_x='CENTER';cu.align_y='CENTER';cu.extrude=.002;cu.resolution_u=4;cu.materials.append(mats['black'])
 o=bpy.data.objects.new(name,cu);bpy.context.collection.objects.link(o);o.parent=root
 x,y,_=side(u,v,z);e,n=en(x,y)
 mat=Matrix(((ve,0,ue,e*.001),(vn,0,un,n*.001),(0,1,0,z*.001),(0,0,0,1)))
 o.matrix_basis=mat@Matrix.Scale(.001,4)
 bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o;bpy.ops.object.convert(target='MESH');o.select_set(False)
 o['surface_text']=body
for body,u,v,z,sz,n in [
 ('문화문구',S+.128,-.292,2.092,.495,'Name'),('소품샵',S+.092,-.292,1.773,.438,'Descriptor'),
 ('慶州',S-.406,-.253,1.187,.168,'City'),('Boutique de cadeaux',S-.173,-.253,.99,.117,'French'),
 ('Tourist shop',S-.222,-.253,.861,.115,'English'),('문화문구',S+.389,-.253,.760,.119,'Small_Korean'),
 ('文化文具',S-.126,-.253,.594,.265,'Hanja')]:
 sign(body,u,v,z,sz,'MunhwaStationery_Sign_'+n)
# Three-panel roof silhouette mark over the script; simplified from municipal public board photo.
Cl.add([(S-.608,-.287,2.051),(S-.608,-.287,2.158),(S-.554,-.287,2.205),(S-.501,-.287,2.159),(S-.453,-.287,2.201),(S-.393,-.287,2.150),(S-.393,-.287,2.051)],[(0,1,2,3,4,5,6)],'black')
emit_side(Cl,'MunhwaStationery_Sign_Roof_Icon')
bpy.context.scene.unit_settings.system='METRIC';bpy.context.scene.unit_settings.scale_length=1000
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str((params.out/f'{A}.blend').resolve()),compress=True)
bpy.ops.export_scene.gltf(filepath=str((params.out/f'{A}.glb').resolve()),export_extras=True)
u,v,_=side(S,-.42,0);e,n=en(u,v)
ll=[d['originLonLat'][0]+(X+e)/(111194.926644559*math.cos(math.radians(d['originLonLat'][1]))),d['originLonLat'][1]+(Y+n)/111194.926644559]
m=dict(focusNode=root.name,frontNodeXYM=[X,Y],placeXYM=[X+e,Y+n],placeLonLat=ll,visualBaseM=Z,placeElevation=Z*.5,
 frontThree=[ue,.17,-un],localAxes=[[ue,un],[ve,vn]],meshCount=len(root.children),terrainCut=None,cityProxyCut=None,
 foundationGroundProbesM=contacts,tilePanCount=N*Jr,hostWay=d['osmHostWay'],streetAssemblyLocal=[3.52,-5.82],alleySignPlacementInferred=True)
(params.out/f'{A}-metrics.json').write_text(json.dumps(m,indent=2)+'\n')
