"""Public-facing cladding for one address. The generic host, roof and streets remain intact."""
import argparse,importlib.util,json,math,random,sys
from pathlib import Path
import bpy
from mathutils import Matrix,Vector
A='hwangnam-sand-storefront'
p=argparse.ArgumentParser(description=__doc__)
for k in ('terrain','ground-script','font','out'):p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);a.out.mkdir(parents=True,exist_ok=True)
d=json.loads((Path(__file__).resolve().parents[1]/'data'/f'{A}.json').read_text())
bpy.ops.wm.read_factory_settings(use_empty=True)
sp=importlib.util.spec_from_file_location('g',a.ground_script);G=importlib.util.module_from_spec(sp);sp.loader.exec_module(G)
land=G.from_asset(a.terrain,lambda n:n.startswith('terrain'))
S,N=d['streetEdgeSouthXYM'],d['streetEdgeNorthXYM']
E,W=math.hypot(N[0]-S[0],N[1]-S[1]),d['authoredWidthM']
# local +u = viewer's screen right (south), +v = inward (east)
ue,un=(S[0]-N[0])/E,(S[1]-N[1])/E
ve,vn=-un,ue
X,Y=(S[0]+N[0])*.5,(S[1]+N[1])*.5
z0=-.185
def en(u,v):return (u*ue+v*ve,u*un+v*vn)
def terrain(u,v):
 e,n=en(u,v);h=land.ray_cast((X+e,Y+n,2500),(0,0,-1),4000)[0]
 if h is None:raise ValueError((u,v))
 return h.z
Z=terrain(0,z0)
def grade(u,v):return terrain(u,v)-Z
root=bpy.data.objects.new('hwangnam-sand-storefront-focus',None);bpy.context.collection.objects.link(root);root.location=(X*.001,Y*.001,Z*.001)
root['public_address']=d['publicAddress'];root['host_wall_retained']=True;root['host_roof_retained']=True;root['scope']='shallow western facade only'
M={}
for k,col,r,metal,em in [
 ('brick0',(.291,.080,.054),.87,.02,0),('brick1',(.338,.106,.066),.84,.02,0),('brick2',(.251,.065,.053),.88,.02,0),
 ('brick3',(.371,.125,.086),.85,.02,0),('brick4',(.287,.093,.073),.86,.03,0),('brick5',(.311,.088,.070),.86,.02,0),
 ('mortar',(.137,.078,.068),.95,.01,0),('iron',(.061,.089,.100),.52,.58,0),('trim',(.102,.128,.127),.51,.45,0),
 ('edge',(.160,.182,.179),.59,.42,0),('topClay',(.404,.121,.071),.67,.11,0),('signRim',(.515,.207,.096),.53,.28,0),
 ('sign',(.897,.347,.028),.59,.02,.38),('ivory',(.955,.906,.751),.55,.01,.15),('letterRust',(.829,.348,.093),.60,.0,0),
 ('reveal',(.183,.105,.063),.76,.03,0),('shadow',(.076,.053,.039),.82,.02,0),
 ('glassAmber',(.148,.105,.046),.34,.39,.04),('glassGrey',(.102,.119,.111),.37,.38,0),
 ('glassSoft',(.121,.083,.053),.40,.20,.02),('glassDark',(.065,.061,.048),.40,.28,0),
 ('glassLight',(.184,.144,.102),.36,.39,.03),('step',(.429,.411,.345),.86,.02,0),
 ('lamp',(.946,.763,.501),.47,.0,1.7),('board',(.237,.093,.068),.82,.05,0)]:
 mat=bpy.data.materials.new(k);mat.diffuse_color=(*col,1);mat.use_nodes=True
 bs=mat.node_tree.nodes['Principled BSDF'];bs.inputs['Base Color'].default_value=(*col,1);bs.inputs['Roughness'].default_value=r;bs.inputs['Metallic'].default_value=metal
 if em:
  bs.inputs['Emission Color'].default_value=(*col,1);bs.inputs['Emission Strength'].default_value=em
 M[k]=mat
class Batch:
 def __init__(self): self.v=[];self.faces=[];self.m=[]
 def add(self,V,F,k):
  i=len(self.v);self.v+=V
  for f in F:self.faces.append(tuple(i+j for j in f));self.m.append(k)
 def box(self,x0,x1,y0,y1,z0,z1,k):
  if min(x1-x0,y1-y0,z1-z0)<.001:return
  V=[(x,y,z) for y in (y0,y1) for x,z in [(x0,z0),(x1,z0),(x1,z1),(x0,z1)]]
  self.add(V,[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],k)
 def brick(self,u,v,z,h,k,deep):
  # Bevelled thin brick, four visible chamfers and real staggered joints.
  w=.007;yn=z0-deep;yb=z0+.04
  V=[(u+w,yn,z+w),(v-w,yn,z+w),(v-w,yn,z+h-w),(u+w,yn,z+h-w),(u,yn+.009,z),(v,yn+.009,z),(v,yn+.009,z+h),(u,yn+.009,z+h),(u,yb,z),(v,yb,z),(v,yb,z+h),(u,yb,z+h)]
  F=[(0,1,2,3),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0),(4,8,9,5),(5,9,10,6),(6,10,11,7),(7,11,8,4),(11,10,9,8)]
  self.add(V,F,k)
 def plate(self,points,y0,y1,k):
  n=len(points);V=[(u,v,z) for v in (y0,y1) for u,z in points]
  self.add(V,[tuple(range(n)),tuple(reversed(range(n,n*2)))]+[(i,i+n,(i+1)%n+n,(i+1)%n) for i in range(n)],k)
 def emit(self,name,**meta):
  vs=[]
  for u,v,z in self.v:
   e,n=en(u,v);vs.append((e*.001,n*.001,z*.001))
  me=bpy.data.meshes.new(name);me.from_pydata(vs,[],self.faces);me.update()
  o=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(o);o.parent=root
  mats=list(dict.fromkeys(self.m))
  for k in mats:me.materials.append(M[k])
  for poly,k in zip(me.polygons,self.m):poly.material_index=mats.index(k)
  for k,v in meta.items():o[k]=v
  return o
lo,hi=-W/2,W/2
# Optical bays are only surface terminals. No internal room, fixture or stair is made.
dA,dB=2.48,3.54;wA,wB=-3.49,-.29;wLo,wHi=.51,2.00
def zones(z,k):
 if z<.04:return [(lo,dA),(dB,hi)]
 if z<wLo-.01:return [(lo,dA),(dB,hi)]
 if z<wHi-.013:return [(lo,wA),(wB,dA),(dB,hi)]
 if z<2.07:return [(lo,dA),(dB,hi)]
 return [(lo,hi)]
B,C=Batch(),Batch()
rng=random.Random(1480931698)
q=.066
for row in range(53):
 # Bottom courses track the physical terrain gently, but architectural rails remain level.
 z=-.096+row*q
 if z>=3.32:break
 regions=zones(z+.014,row)
 for u,v in regions:
  off=.032 if z<2.20 else 0
  B.box(u,v,z0+.009+off,z0+.086+off,z,z+q,'mortar')
  steps=.445
  start=lo-steps*(row%2)*.50
  while start<v-.028:
   x=max(u,start)+.0045;xx=min(v,start+steps)-.0045
   if xx-x>.025:
    deep=.027+rng.random()*.010-off
    C.brick(x,xx,z+.005,q-.010,rng.choice(['brick0','brick0','brick1','brick2','brick3','brick4','brick5']),deep)
   start+=steps
B.emit('HwangnamSand_Mortar_Facade_Backskin',partial_wall_overlay=True)
C.emit('HwangnamSand_Staggered_Red_Brick_Relief',courses=52,shallow_openings=True)
# The blunt dark canopy line and orange coping to the extent verified in public photos.
B=Batch()
B.box(lo-.005,hi+.005,z0-.081,z0+.08,3.259,3.55,'topClay')
B.box(lo-.011,hi+.011,z0-.094,z0+.10,3.547,3.579,'topClay')
B.box(lo,hi,z0-.111,z0+.048,3.209,3.266,'iron')
B.box(lo-.012,hi+.012,z0-.262,z0+.024,2.188,2.305,'iron')
B.box(lo-.018,hi+.018,z0-.276,z0+.025,2.162,2.193,'edge')
B.box(lo-.012,hi+.012,z0-.268,z0+.06,2.144,2.165,'trim')
for u in [-2.06,-.77,.60,1.94,3.23]:
 B.box(u-.017,u+.016,z0-.246,z0+.035,2.149,2.155,'edge')
B.emit('HwangnamSand_Thin_Canopy_And_Coping',max_front_projection_m=.276)
# Left window in charcoal, with dark reflective amber recess and independent dark sill.
B=Batch();T=Batch()
for x0,x1 in [(wA-.035,wA+.024),(wB-.026,wB+.036)]:
 B.box(x0,x1,z0-.033,z0+.039,wLo-.056,wHi+.046,'iron')
for h0,h1 in [(wLo-.055,wLo+.024),(wHi-.031,wHi+.045)]:
 B.box(wA-.048,wB+.044,z0-.039,z0+.042,h0,h1,'iron')
 B.box(wA-.019,wB+.022,z0-.042,z0-.015,h0+.014,h1-.012,'edge')
T.box(wA+.024,wB-.026,z0+.024,z0+.082,wLo+.028,wHi-.034,'glassAmber')
T.plate([(wA+.027,1.70),(wB-.027,1.86),(wB-.027,wHi-.036),(wA+.027,wHi-.036)],z0+.020,z0+.029,'glassSoft')
T.plate([(wA+.026,.91),(wB-.028,.73),(wB-.028,.89),(wA+.026,1.11)],z0+.017,z0+.028,'glassLight')
B.emit('HwangnamSand_Charcoal_Window_Frame_And_Sill')
T.emit('HwangnamSand_Left_Reflective_Window_Skin',opaque=True)
# Only the immediate public door and jamb. Keep the existing host behind and omit a room.
B=Batch();T=Batch()
for x0,x1 in [(dA-.053,dA+.068),(dB-.068,dB+.041)]:
 B.box(x0,x1,z0-.020,z0+.120,.009,2.092,'iron')
B.box(dA-.048,dB+.040,z0-.022,z0+.119,2.01,2.087,'trim')
B.box(dA+.017,dB-.016,z0+.012,z0+.129,1.918,1.99,'reveal')
T.box(dA+.065,dB-.067,z0+.032,z0+.111,.018,1.918,'glassDark')
T.plate([(dA+.068,.61),(dB-.069,.50),(dB-.069,1.916),(dA+.068,1.917)],z0+.027,z0+.036,'glassAmber')
B.box(dA+.50,dA+.536,z0+.008,z0+.093,.033,1.906,'trim')
B.box(dA+.593,dA+.624,z0-.022,z0+.038,.89,1.169,'edge')
B.emit('HwangnamSand_Right_Public_Door_And_Reveal',interior_beyond_skin=False)
T.emit('HwangnamSand_Door_Reflective_Glass',opaque=True)
# Narrow local threshold only, sampled against the same exact DSM. No sidewalk strip.
B=Batch();samples=[]
for j in range(12):
 u=dA+(dB-dA)*j/12;v=dA+(dB-dA)*(j+1)/12
 edge=z0-.079
 a0=grade(u,edge);a1=grade(v,edge);b0=grade(u,z0+.082);b1=grade(v,z0+.082)
 B.add([(u,edge,a0-.024),(v,edge,a1-.024),(v,edge,a1+.023),(u,edge,a0+.023),
        (u,z0+.082,b0+.032),(v,z0+.082,b1+.032)],[(0,1,2,3),(3,2,5,4),(0,3,4),(1,5,2)],'step')
 if j%3==0:
  u0=(u+v)/2;e,n=en(u0,edge+.008);samples.append([X+e,Y+n,terrain(u0,edge+.008)])
B.emit('HwangnamSand_DSM_Attached_Threshold')
# Small exterior fixture and lamp bars above entry/sign. Poster faces intentionally omitted.
B=Batch()
B.box(.82,1.12,z0-.073,z0-.021,1.872,1.938,'iron')
B.box(.859,1.083,z0-.084,z0-.029,1.867,1.882,'lamp')
B.box(2.84,3.12,z0-.048,z0-.009,1.986,2.011,'lamp')
B.emit('HwangnamSand_Public_Exterior_Light_Fittings')
B=Batch()
B.box(-2.931,-1.309,z0-.122,z0-.023,2.694,3.119,'signRim')
B.box(-2.910,-1.330,z0-.135,z0-.113,2.718,3.092,'sign')
B.box(-2.933,-1.308,z0-.138,z0-.098,2.689,2.715,'signRim')
B.emit('HwangnamSand_Orange_Exterior_Sign_Case',real_display_text=d['publicHeading'])
ft=bpy.data.fonts.load(str(a.font.resolve()))
def txt(body,u,v,z,size,k,name,spacing=1,extrude=.006,width_scale=1):
 C=bpy.data.curves.new(body,'FONT');C.body=body;C.font=ft;C.size=size;C.align_x='CENTER';C.align_y='CENTER';C.space_character=spacing;C.resolution_u=5;C.extrude=extrude;C.materials.append(M[k])
 o=bpy.data.objects.new(name,C);bpy.context.collection.objects.link(o);o.parent=root
 e,n=en(u,v)
 f=Matrix(((ue,0,-ve,e*.001),(un,0,-vn,n*.001),(0,1,0,z*.001),(0,0,0,1)))
 o.matrix_basis=f@Matrix.Diagonal((.001*width_scale,.001,.001,1))
 bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o;bpy.ops.object.convert(target='MESH');o.select_set(False)
 o['surface_text']=body
txt(d['publicHeading'],-2.121,z0-.152,2.905,.567,'ivory','HwangnamSand_Heading_Glyphs_황남샌드',1.04,.012,1.36)
for j,k in enumerate(['ivory','ivory','letterRust','ivory']):
 txt(d['publicWindowLettering'],-1.87,z0+.011,.627+j*.122,.241,k,'HwangnamSand_Window_Lettering_'+str(4-j),.93,.002,1.74)
bpy.context.scene.unit_settings.system='METRIC';bpy.context.scene.unit_settings.scale_length=1000
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str((a.out/f'{A}.blend').resolve()),compress=True)
bpy.ops.export_scene.gltf(filepath=str((a.out/f'{A}.glb').resolve()),export_extras=True)
x1,n1=en(0,z0);worldXY=[X+x1,Y+n1];lon,lat=d['originLonLat']
ll=[lon+worldXY[0]/(111194.926644559*math.cos(math.radians(lat))),lat+worldXY[1]/111194.926644559]
m=dict(focusNode=root.name,hostWallCenterXYM=[X,Y],facadeXYM=worldXY,facadeLonLat=ll,visualBaseM=Z,placeElevation=Z*.5,frontThree=[-ve,.13,vn],
 meshCount=len(root.children),terrainCut=None,cityProxyCut=None,radialForwardWMS=[-ve,-vn],thresholdGroundProbesM=samples,localAxes=[[ue,un],[ve,vn]],localPlaneVM=z0)
(a.out/f'{A}-metrics.json').write_text(json.dumps(m,indent=2)+'\n')
