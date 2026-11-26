"""Photo-referenced public front end at Barada, Gampo Harbor."""
import argparse,importlib.util,json,math,random,sys
from pathlib import Path
import bpy
from mathutils import Vector,noise,Matrix
A='gampo-barada-frontage'
p=argparse.ArgumentParser(description=__doc__)
for k in ('terrain','ground-script','font','out'):p.add_argument('--'+k,type=Path,required=True)
params=p.parse_args(sys.argv[sys.argv.index('--')+1:]);params.out.mkdir(parents=True,exist_ok=True)
d=json.loads((Path(__file__).resolve().parents[1]/'data'/f'{A}.json').read_text())
bpy.ops.wm.read_factory_settings(use_empty=True)
sp=importlib.util.spec_from_file_location('g',params.ground_script);G=importlib.util.module_from_spec(sp);sp.loader.exec_module(G)
terrain=G.from_asset(params.terrain,lambda n:'DSM' in n)
P,Q=d['facadeFaceXYM']
W=math.dist(P,Q);ue,un=(Q[0]-P[0])/W,(Q[1]-P[1])/W;ve,vn=-un,ue
X,Y=(P[0]+Q[0])*.5,(P[1]+Q[1])*.5
def en(u,v):return ue*u+ve*v,un*u+vn*v
def ground(u,v):
 e,n=en(u,v);h=terrain.ray_cast((X+e,Y+n,2500),(0,0,-1),4000)[0]
 if h is None:raise ValueError((u,v))
 return h.z
Z=ground(0,0)
root=bpy.data.objects.new('gampo-barada-frontage-focus',None);bpy.context.collection.objects.link(root);root.location=(X*.001,Y*.001,Z*.001)
root['public_address']=d['publicAddress'];root['osm_gampo_ro']=str(d['adjacentMappedWays'][0])
root['original_gampo_preserved']=True;root['visible_photo_scope']='white end face, opaque blue gantry glazing and south return only'
root['brand_sign_is_text_mesh']=True
mats={}
C={
 'wall':(.84,.83,.77),'paper':(.60,.565,.461),'paperDark':(.50,.45,.38),'black':(.039,.041,.036),'white':(.895,.902,.869),'iron':(.074,.067,.053),'grey':(.39,.383,.359),'stone':(.21,.20,.173),'plaster0':(.746,.712,.642),'plaster1':(.707,.675,.609),'plaster2':(.801,.760,.679),'edge':(.611,.578,.511),'joint':(.461,.439,.386),'slate0':(.50,.479,.429),'slate1':(.447,.429,.376),'slate2':(.559,.536,.488),'gravel0':(.37,.309,.203),'gravel1':(.32,.271,.178),'gravel2':(.44,.387,.285),'gravel3':(.249,.227,.166),'gravel4':(.401,.344,.238),'concrete0':(.432,.416,.359),'concrete1':(.379,.369,.322),'blueSky':(.086,.218,.364),'blueSea':(.068,.169,.260),'blueGrey':(.107,.212,.250),'darkDoor':(.071,.117,.112),'steel':(.079,.095,.102),'trim':(.117,.121,.108),'warm':(.54,.409,.228),'blackText':(.049,.044,.034),'wood1':(.36,.148,.042),'woodLight':(.547,.315,.117),'clereDark':(.117,.096,.072),'clereGlass':(.127,.154,.160),'brick0':(.50,.399,.265),'brick1':(.53,.425,.299),'brick2':(.481,.372,.250),'brick3':(.59,.48,.327),'brick4':(.44,.34,.233),'mortar':(.455,.396,.300),'stone0':(.365,.345,.312),'stone1':(.310,.300,.280),'concrete':(.477,.458,.417),'maroon':(.117,.041,.038),'rubber':(.039,.033,.026),'paintedFrame':(.113,.058,.033),'glassTeal':(.142,.204,.213),'glassTan':(.253,.235,.188),'glassSky':(.195,.271,.31),'glassPanelDark':(.075,.100,.094),'signWhite':(.835,.849,.812),'pave0':(.125,.132,.134),'pave1':(.113,.119,.120),'pave2':(.145,.154,.156),'paveEdge':(.17,.173,.169),'roof0':(.086,.094,.099),'roof1':(.104,.111,.116),'roof2':(.120,.122,.124),'metalBlue':(.13,.176,.224),'railHighlight':(.53,.53,.50),'amber':(.9,.386,.078),'wood2':(.258,.119,.068),'wood3':(.166,.073,.048),'woodDeep':(.115,.054,.038),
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
 if k in ('blueSky','blueSea','blueGrey','darkDoor') or 'glass' in k.lower():bs.inputs['Metallic'].default_value=.40;bs.inputs['Roughness'].default_value=.37
 if k.startswith('wood') or k=='stain':bs.inputs['Roughness'].default_value=.84
 if k in ('lampAmber','amber'):bs.inputs['Emission Color'].default_value=(*color,1);bs.inputs['Emission Strength'].default_value=.65
 mats[k]=mat
rng=random.Random(1499253493)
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
  tint=me.color_attributes.new(name='COLOR_0',type='BYTE_COLOR',domain='CORNER') if name.endswith('Foundation') or 'Timber' in name or 'Concrete' in name or 'Plaster' in name or 'Mineral' in name else None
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
L=W*.5
# Stabilize the end façade on the existing 25m local DSM: 9cm exposed above the high edge,
# broad thin mineral apron follows the original profile; no area is cut / regraded.
peak=max(ground(u,v) for u in [-L,-L/2,0,L/2,L] for v in (-.32,0,1.0))
plinth=max(.13,peak-Z+.047)
bas=[];Foot=Batch();Curb=Batch();Exterior=Batch();Return=Batch();Top=Batch()
for i in range(37):
 a=-L+(W*i/37);b=-L+W*(i+1)/37;v=-.382
 lo=ground(a,v)-Z;hi=ground(b,v)-Z
 Foot.add([(a,v,lo-.046),(b,v,hi-.046),(b,v,plinth),(a,v,plinth),(a,-.025,plinth),(b,-.025,plinth)],[(0,1,2,3),(3,2,5,4),(1,5,2),(0,3,4)],('concrete0','concrete1','concrete0')[i%3])
 if i%4==2:
  u=(a+b)*.5;e,n=en(u,v+.045);bas.append([e+X,n+Y,ground(u,v+.045)])
# The narrow side returns need real skirting too: extend only to their local DSM contacts.
SideFt=Batch();sideChecks=[]
D=2.82
def edge_wall(a,b,depth=.16,c='concrete0'):
 u,v=a;q,r=b
 gl,gr=ground(u,v)-Z,ground(q,r)-Z
 m0,m1=plinth,plinth
 if max(gl,gr)>plinth-.001:
  gl=min(gl,plinth-.014);gr=min(gr,plinth-.014)
 dx,dy=q-u,r-v;l=math.hypot(dx,dy);nu,nv=-dy*depth/l,dx*depth/l
 SideFt.add([(u,v,gl-.045),(q,r,gr-.045),(q,r,m1),(u,v,m0),(u+nu,v+nv,m0),(q+nu,r+nv,m1)],
  [(0,1,2,3),(3,2,5,4),(1,5,2),(0,3,4)],c)
for i in range(15):
 a=D*i/15;b=D*(i+1)/15
 edge_wall((L,a),(L,b),.144,'concrete0' if i%4 else 'concrete1')
 edge_wall((-L,b),(-L,a),.144,'concrete0')
 for side in (-1,1):
  if i%4==2:
   u=side*(L-.055);v=(a+b)/2;e,n=en(u,v)
   sideChecks.append([e+X,n+Y,ground(u,v)])
for i in range(30):
 a=-L+i*W/30;b=-L+(i+1)*W/30
 edge_wall((b,D),(a,D),.131,'concrete0')
for a,b in [(-L,-L+.152),(L-.150,L)]:
  z=min(ground(x,v)-Z for x in (a,b) for v in (-.098,.078))
  SideFt.box(a,b,-.115,.091,z-.064,plinth,'concrete0')
SideFt.emit('Barada_DSM_Short_Returns_Foundation',physical_contact=True)
# The whole white wall is a conservative shallow shell; architectural apertures are separate.
D=2.82
U0,U1,U2,U3=-L, -.055,2.29,L
ridge=-.115
def top(u):
 return 15.37 - (15.37-12.37)*(ridge-u)/(L+ridge) if u<=ridge else 15.37-(15.37-13.28)*(u-ridge)/(L-ridge)
Dlo,Dhi=-.655,1.14
# Columns interrupted only visually by distinct opaque external glazing. Behind stays solid in this view.
Exterior.box(-L,L,-.047,.033,plinth,12.29,'plaster0')
for a,b in [(-L,ridge),(ridge,L)]:
 zs,ze=top(a),top(b)
 Exterior.add([(a,-.057,12.28),(b,-.057,12.28),(b,-.057,ze),(a,-.057,zs),
  (a,0,12.28),(b,0,12.28),(b,0,ze),(a,0,zs)],
  [(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(3,2,6,7),(0,3,7,4)],'plaster0')
# Recessed high sides are limited to observable corner; no unseen venue plan.
for side in (-1,1):
 a,b=(-L,-L+.20) if side<0 else (L-.19,L)
 if side < 0:
  Return.box(a,b,0,D,plinth,top(side*L)-.13,'plaster1')
 else:
  # The city's three-quarter exterior photograph shows two adjacent deep, high openings on this return.
  Return.box(a,b,0,D,plinth,11.88,'plaster1')
  Return.box(a,b,0,D,12.85,top(side*L)-.13,'plaster1')
  for c0,c1 in ((0,.213),(1.16,1.59),(2.55,D)):
   Return.box(a,b,c0,c1,11.87,12.86,'plaster1')
  for c0,c1 in ((.214,1.159),(1.591,2.548)):
   Return.box(a-.070,a-.018,c0,c1,11.88,12.85,'blueSky')
   Return.box(a,b-.021,c0,c1,11.87,11.925,'edge')
   Return.box(a,b-.019,c0,c1,12.806,12.85,'joint')
 Return.box(a,b,-.02,D,top(side*L)-.14,top(side*L)-.045,'edge')
 for off in [(-.08,.032),(.067,.081)]:
  z=plinth+.17+off[0];Return.box(a-.006,b+.006,.022,D,z,z+.026,'joint')
# Opaque cap closes the narrow digital mount from rear without depicting the rest of the building.
Return.box(-L,L,D-.09,D,plinth,12.31,'plaster1')
for i in range(25):
 a=-L+i*W/25;b=-L+(i+1)*W/25
 za,zb=top(a),top(b)
 Top.add([(a,-.071,za-.060),(b,-.071,zb-.060),(b,D,zb-.060),(a,D,za-.060),
  (a,-.071,za),(b,-.071,zb),(b,D,zb),(a,D,za)],
  [(3,2,1,0),(4,5,6,7),(0,1,5,4),(7,6,2,3),(1,2,6,5),(3,0,4,7)],'plaster2')
 Top.quad([(a,D-.001,12.29),(b,D-.001,12.29),(b,D-.001,zb),(a,D-.001,za)],'plaster1')
for y in [-.097,-.062]:
 Curb.box(-L+.011,L-.011,y,y+.026,plinth+.003,plinth+.044,'concrete1')
Foot.emit('Barada_DSM_Visible_Threshold_Foundation',physical_contact=True)
Curb.emit('Barada_Concrete_Sill_Exterior')
Exterior.emit('Barada_Warm_White_Front_Plaster',reference_depth_only=True)
Return.emit('Barada_Short_Opaque_Returns',no_interiors=True,pictured_side_reveals=2)
Top.emit('Barada_Asymmetric_Sloped_Parapet',photo_shape=True)
# Subtle projecting reveal bands in concrete, two little midlevel openings, and observed low door.
Gl=Batch();Frame=Batch();Inset=Batch();Reflect=Batch();Sill=Batch()
def darkwindow(l,r,b,t,key='blueSea',columns=1,rows=1):
 Inset.box(l-.049,r+.050,-.107,-.051,b-.047,t+.044,'edge')
 Frame.box(l,r,-.141,-.096,b,t,'steel')
 Gl.box(l+.040,r-.040,-.153,-.125,b+.040,t-.041,key)
 for i in range(1,columns):
  u=l+(r-l)*i/columns
  Frame.box(u-.011,u+.012,-.175,-.146,b+.034,t-.034,'steel')
 for i in range(1,rows):
  h=b+(t-b)*i/rows
  Frame.box(l+.038,r-.038,-.174,-.147,h-.013,h+.013,'steel')
 # These strips depict an invented ambient reflection, not the physical interior, signage or art.
 Reflect.quad([(l+.045,-.159,b+.06),(r-.047,-.159,b+.06),(r-.047,-.159,b+(t-b)*.38),(l+.045,-.159,b+(t-b)*.23)],'blueGrey')
 if t-b>.7:
  Reflect.quad([(l+.06,-.159,t-.32),(r-.055,-.159,t-.44),(r-.055,-.159,t-.38),(l+.06,-.159,t-.22)],'blueSky')
 Sill.box(l-.051,r+.051,-.163,-.096,b-.075,b-.044,'concrete0')
darkwindow(-3.72,-.121,7.53,10.44,'blueSky',3,3)
darkwindow(2.28,3.23,7.45,10.47,'blueSky')
darkwindow(-3.52,-3.018,5.30,5.83,'blueSea')
darkwindow(-.98,-.438,5.36,5.91,'blueSea')
darkwindow(Dlo,Dhi,plinth+.024,2.94,'darkDoor',2,2)
Dk=Batch()
for u in [.193,.307]:
 Dk.box(u-.011,u+.009,-.199,-.158,plinth+.97,plinth+1.31,'railHighlight')
Dk.emit('Barada_Metal_Exterior_Door_Handles')
Gl.emit('Barada_Opaque_Exterior_Blue_Glazing',no_interiors=True)
Frame.emit('Barada_Blue_Window_Grid_and_Dark_Frames')
Inset.emit('Barada_Window_Reveal_Edges')
Reflect.emit('Barada_Exterior_Reflection_Color_Only')
Sill.emit('Barada_Small_Mineral_Window_Sills')
# Visible wall details are minor and not fixtures that imply operation or security.
Light=Batch();Lines=Batch()
for y in (4.23,6.61,11.54,12.15):
 Lines.box(-L+.15,L-.13,-.071,-.057,y,y+.013,'joint')
for u in [-2.93,-.309,2.199]:
 Light.box(u-.031,u+.028,-.146,-.052,3.39,3.48,'trim')
 Light.box(u-.034,u+.034,-.193,-.147,3.393,3.457,'warm')
Lines.emit('Barada_Shallow_Plaster_Construction_Lines')
Light.emit('Barada_Visible_Exterior_Sconce_Silhouettes')

# The photo-confirmed coarse warm public forecourt is a 2.1 m front ribbon only.
# The pilot surface follows DSM; road and parcels beyond the photographed apron are unchanged.
gv=[];GateRng=random.Random(1925);pebbles=Batch();placeGround=[]
NU,NV=35,8
for i in range(NU+1):
 u=-L+.06+(W-.12)*i/NU
 width=1.42+.12*math.sin(i*.427)+.067*math.sin(i*1.67)
 for j in range(NV+1):
  v=-.414-width*(j/NV);z=ground(u,v)-Z+(.027 if 0<j<NV else .012)
  gv.append((u,v,z))
  if j==4 and i in [4,13,23,31]:
   e,n=en(u,v);placeGround.append([X+e,Y+n,ground(u,v)])
for i in range(NU):
 for j in range(NV):
  k=i*(NV+1)+j; b=k+NV+1
  c=GateRng.choices(['gravel0','gravel1','gravel2','gravel4'],[64,24,5,7])[0]
  pebbles.quad([gv[k],gv[k+1],gv[b+1],gv[b]],c if j>=4 else ['slate0','slate1','slate0','slate2'][(i//2+j)%4])
for i in range(472):
 u=GateRng.uniform(-L+.135,L-.135);v=GateRng.uniform(-1.69,-1.20)
 z=ground(u,v)-Z+.031; r=GateRng.uniform(.007,.021);
 dx=GateRng.uniform(.006,.018);dy=GateRng.uniform(-.009,.016)
 pebbles.add([(u-r,v-r,z-.002),(u+r,v-r,z-.001),(u+r,v+r,z+.002),(u-r,v+r,z),(u+dx,v+dy,z+GateRng.uniform(.007,.019))],
  [(0,1,4),(1,2,4),(2,3,4),(3,0,4)],GateRng.choice(['gravel0','gravel1','gravel2','gravel3','gravel4']))
pebbles.emit('Barada_Warm_Mineral_Forecourt_Excerpt',observed_forecourt_material=True,road_preserved=True)

# The same address has a later public exterior photograph: a short glazed gable hood in black aluminum.
# Old 2023 city photos show a bare door. Keep the new skin to the photographic outer hood only.
Hood=Batch();HFrame=Batch();roofPeak=3.587;hoodBase=2.813
center=.247;span=1.052;v0=-1.36;v1=-.153
for sg in [-1,1]:
 u=center+sg*span
 # Sloping opaque blue panel honoring the observed reflected sky, never exposing the interior.
 vtx=[(center,v0,roofPeak),(u,v0,hoodBase),(u,v1,hoodBase),(center,v1,roofPeak)]
 HFace=vtx if sg>0 else vtx[::-1]
 Hood.quad(HFace,'blueSea')
 Hood.quad([(w,y,h-.026) for w,y,h in HFace[::-1]],'blueGrey')
 HFrame.bar((center,roofPeak),(u,hoodBase),v0-.017,v0+.034,.061,'steel')
 HFrame.bar((center,roofPeak),(u,hoodBase),v1-.032,v1+.022,.052,'steel')
 HFrame.box(u-.026,u+.026,v0-.013,v1+.017,hoodBase-.027,hoodBase+.029,'steel')
 HFrame.box(u-.025,u+.025,v0-.018,v0+.026,plinth+.016,hoodBase+.020,'steel')
 HFrame.box(u-.022,u+.023,v1-.062,v1+.018,plinth+.013,hoodBase,'steel')
# The photo records a triangular dark-blue weather shield, two crossbars and two front posts.
Hood.add([(center-span,v0+.023,hoodBase),(center+span,v0+.023,hoodBase),(center,v0+.023,roofPeak)],[(0,1,2)],'blueGrey')
HFrame.box(center-.016,center+.019,v0-.022,v1+.009,roofPeak-.025,roofPeak+.025,'steel')
HFrame.box(center-span,center+span,v0-.028,v0+.019,hoodBase-.033,hoodBase+.019,'steel')
# Closed foundation surface of the photographed weather hood, still above the same DSM.
for u in [center-span,center+span]:
 gl=ground(u,v0)-Z
 HFrame.box(u-.031,u+.031,v0-.024,v0+.029,gl-.017,plinth+.029,'steel')
Hood.emit('Barada_Later_Photo_Blue_Gable_Entrance_Hood',public_exterior_only=True,verified_later_reference=True)
HFrame.emit('Barada_Later_Photo_Exterior_Hood_Aluminum_Frames')
ft=bpy.data.fonts.load(str(params.font.resolve()))
def txt(body,u,v,z,sz,name,rotation=0):
 c=bpy.data.curves.new(body,'FONT');c.body=body;c.font=ft;c.size=sz;c.align_x='CENTER';c.align_y='CENTER';c.extrude=.002;c.resolution_u=5;c.materials.append(mats['blackText'])
 o=bpy.data.objects.new(name,c);bpy.context.collection.objects.link(o);o.parent=root
 e,n=en(u,v);f=Matrix(((ue,0,-ve,e*.001),(un,0,-vn,n*.001),(0,1,0,z*.001),(0,0,0,1)))
 if rotation: f=f@Matrix.Rotation(rotation,4,'Z')
 o.matrix_basis=f@Matrix.Scale(.001,4)
 bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o;bpy.ops.object.convert(target='MESH');o.select_set(False)
 o['plain_scene_label']=body
txt('BARADA',1.247,-.066,11.164,1.84,'Barada_Visible_Plain_Shop_Name')
def side_text(body,u,v,z,sz):
 c=bpy.data.curves.new(body,'FONT');c.body=body;c.font=ft;c.size=sz;c.align_x='CENTER';c.align_y='CENTER';c.extrude=.0015;c.resolution_u=5;c.materials.append(mats['blackText'])
 o=bpy.data.objects.new('Barada_Visible_Plain_Side_Words',c);bpy.context.collection.objects.link(o);o.parent=root
 e,n=en(u,v);f=Matrix(((0,ve,ue,e*.001),(0,vn,un,n*.001),(-1,0,0,z*.001),(0,0,0,1)))
 o.matrix_basis=f@Matrix.Scale(.001,4)
 bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o;bpy.ops.object.convert(target='MESH');o.select_set(False)
 o['plain_scene_label']=body
side_text('Coffee & Bakery',L+.015,.33,8.036,1.096)
# Original circular branded badge and decorative logo omitted; literal words are independent type.
bpy.context.scene.unit_settings.system='METRIC';bpy.context.scene.unit_settings.scale_length=1000
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str((params.out/f'{A}.blend').resolve()),compress=True)
bpy.ops.export_scene.gltf(filepath=str((params.out/f'{A}.glb').resolve()),export_extras=True)
e,n=en(0,-.175);ll=[d['originLonLat'][0]+(X+e)/(111194.926644559*math.cos(math.radians(d['originLonLat'][1]))),d['originLonLat'][1]+(Y+n)/111194.926644559]
m=dict(focusNode=root.name,frontNodeXYM=[X,Y],placeXYM=[X+e,Y+n],placeLonLat=ll,visualBaseM=Z,placeElevation=Z*.5,
 frontThree=[-ve,.16,vn],localAxes=[[ue,un],[ve,vn]],meshCount=len(root.children),terrainCut=None,cityProxyCut=None,
 foundationGroundProbesM=bas,facadeWidthM=W,reviewedDepthM=D,adjacentMappedWays=d['adjacentMappedWays'],photoAerialInferred=True,
 thresholdTopWorldM=Z+plinth,canopyPresentInLaterExterior=True,forecourtGroundProbesM=placeGround,sideFootGroundProbesM=sideChecks)
(params.out/f'{A}-metrics.json').write_text(json.dumps(m,indent=2)+'\n')
