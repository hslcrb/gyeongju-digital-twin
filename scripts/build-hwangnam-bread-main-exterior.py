"""Generate the public exterior skin of the two proven front wings, not shop internals."""
import argparse,importlib.util,json,math,random,sys
from pathlib import Path
import bpy
from mathutils import Matrix,Vector
A='hwangnam-bread-main-exterior'
p=argparse.ArgumentParser(description=__doc__)
for k in ('terrain','ground-script','font','out'):p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);a.out.mkdir(parents=True,exist_ok=True)
r=Path(__file__).resolve().parents[1]
d=json.loads((r/'data'/f'{A}.json').read_text())
proof=json.loads((r/'data/hwangnam-bread-proxy-source.json').read_text())
bpy.ops.wm.read_factory_settings(use_empty=True)
g=importlib.util.spec_from_file_location('g',a.ground_script);G=importlib.util.module_from_spec(g);g.loader.exec_module(G)
bvh=G.from_asset(a.terrain,lambda n:n.startswith('terrain'))
X,Y=d['facadeAnchorXYM']
def terrain(x,y):
 pos=bvh.ray_cast((X+x,Y+y,2500),(0,0,-1),4000)[0]
 if pos is None:raise ValueError((x,y))
 return pos.z
Z=terrain(0,0);rng=random.Random(1414185327)
def local(x,y):return ((x-X),(y-Y))
def frontage(x):return -.088-x*.00993
def ground(x,y):return terrain(x,y)-Z
def wallz(x):
 if x<-8.99:return 7.22+1.97*(x+14.76)/5.77
 if x<-2.92:return 9.19
 return 9.01-1.79*(x+2.92)/17.47
root=bpy.data.objects.new('hwangnam-bread-main-focus',None);bpy.context.collection.objects.link(root);root.location=(X*.001,Y*.001,Z*.001)
root['official_public_address']=d['officialPublicAddress'];root['existing_rear_volume_preserved']=True;root['scope']='public facade and closed blank shell only'
M={}
for k,col,metal,r0 in [
 ('joint',(.434,.374,.292),.04,.82),('limestone0',(.795,.746,.619),.05,.72),('limestone1',(.827,.774,.654),.05,.68),
 ('limestone2',(.745,.695,.566),.04,.76),('limestone3',(.790,.736,.633),.05,.69),('shellBeige',(.656,.604,.488),.03,.78),
 ('terraceStone',(.344,.326,.297),.06,.80),('concrete',(.44,.406,.351),.09,.77),('metalDark',(.111,.132,.134),.42,.68),
 ('zinc0',(.158,.185,.182),.46,.59),('zinc1',(.189,.212,.201),.47,.56),('zinc2',(.127,.156,.152),.44,.63),('zincSeam',(.306,.328,.298),.53,.61),
 ('bronzeDark',(.204,.175,.120),.55,.65),('bronze0',(.502,.412,.256),.50,.61),('bronze1',(.452,.374,.222),.52,.62),
 ('blackFrame',(.034,.046,.043),.36,.63),('glassDeep',(.052,.078,.085),.31,.44),('glassGreen',(.082,.191,.170),.42,.39),
 ('glassGold',(.254,.236,.163),.37,.47),('glassSmoke',(.104,.155,.162),.41,.42),('redOrange',(.79,.088,.028),.15,.56),
 ('smallOrange',(.719,.177,.078),.16,.58),('letterShadow',(.212,.062,.047),.3,.58),('letterGold',(.407,.344,.147),.5,.63),
 ('glassBlue0',(.224,.326,.365),.40,.36),('glassBlue1',(.174,.278,.324),.42,.40),('glassBlue2',(.131,.228,.266),.41,.42)]:
 o=bpy.data.materials.new(k);o.diffuse_color=(*col,1);o.use_nodes=True;bs=o.node_tree.nodes['Principled BSDF'];bs.inputs['Base Color'].default_value=(*col,1)
 bs.inputs['Roughness'].default_value=r0;bs.inputs['Metallic'].default_value=metal;M[k]=o
class Batch:
 def __init__(self):self.v=[];self.f=[];self.m=[]
 def add(self,v,f,k):
  n=len(self.v);self.v+=v
  for t in f:self.f.append(tuple(n+i for i in t));self.m.append(k)
 def face(self,v,k):self.add(v,[tuple(range(len(v)))],k)
 def plate(self,p,offset,depth,k):
  n=len(p);v=[(x,frontage(x)+y,z) for y in (offset,offset+depth) for x,z in p]
  self.add(v,[tuple(range(n)),tuple(reversed(range(n,n*2)))]+[(i,i+n,(i+1)%n+n,(i+1)%n) for i in range(n)],k)
 def rect(self,x0,x1,z0,z1,off,depth,k):
  if x1-x0>.003 and z1-z0>.003:self.plate([(x0,z0),(x1,z0),(x1,z1),(x0,z1)],off,depth,k)
 def emit(self,name,**meta):
  me=bpy.data.meshes.new(name);me.from_pydata([(x*.001,y*.001,z*.001) for x,y,z in self.v],[],self.f);me.update()
  o=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(o);o.parent=root
  mats=list(dict.fromkeys(self.m))
  for k in mats:me.materials.append(M[k])
  for poly,k in zip(me.polygons,self.m):poly.material_index=mats.index(k)
  for k,v in meta.items():o[k]=v
  return o

# Actual OSM outline of the proven west and fore wings. Long unobserved outer faces are simply blank.
# Set one closed display shell, with calibrated height only on the road-facing silhouette.
owners={i['way']:i for i in proof['candidates']}
for idx,osm in enumerate(d['frontOwnerWays']):
 B=Batch();P=[local(x,y) for x,y in owners[osm]['ring']]
 area=sum((p[0]*q[1]-p[1]*q[0]) for p,q in zip(P,P[1:]+P[:1]))
 if area<0:P.reverse()
 # The outer skin on a shared front edge is handled below; the lightweight shell is a visual backing.
 nearest=sorted(range(len(P)),key=lambda i:P[i][1])[:2]
 xMin,xMax=min(x for x,y in P),max(x for x,y in P)
 def top(x):return wallz(x)-.036
 for j,p in enumerate(P):
  q=P[(j+1)%len(P)];x,y=p;u,v=q
  if j in nearest and (j+1)%len(P) in nearest:
   y=frontage(x)+.022;v=frontage(u)+.022
  B.face([(x,y,ground(x,y)-.035),(u,v,ground(u,v)-.035),(u,v,top(u)),(x,y,top(x))],'shellBeige' if (j not in nearest or (j+1)%len(P) not in nearest) else 'joint')
 B.face([(x,y,ground(x,y)-.045) for x,y in reversed(P)],'concrete')
 # Sliced UV-free roof sewn between exact side lines, maintaining the photo’s two slopes.
 Xs=sorted({xMin,xMax,*([-.0] if xMin<0<xMax else []),*(x for x,_ in P),*(v for v in [-8.99,-2.92] if xMin<v<xMax)})
 def yspan(x):
  out=[]
  for p,q in zip(P,P[1:]+P[:1]):
   if abs(q[0]-p[0])>1e-6 and min(p[0],q[0])-1e-7<=x<=max(p[0],q[0])+1e-7:
    out.append(p[1]+(q[1]-p[1])*(x-p[0])/(q[0]-p[0]))
   elif abs(p[0]-x)<1e-6:out.extend([p[1],q[1]])
  return (min(out),max(out))
 for x,u in zip(Xs,Xs[1:]):
  yy,zz=yspan(x);yv,zv=yspan(u)
  B.face([(x,yy,top(x)),(u,yv,top(u)),(u,zv,top(u)),(x,zz,top(x))],'zinc0')
 B.emit(f'HwangnamBread_Closed_Public_Wing_Shell_{osm}',osm_way=str(osm),back_and_side_finish_estimated=True)

# Cream slabs and matching staggered grid on the visible street-side plane.
lo,hi=-14.74,14.458
B=Batch();C=Batch();Black=Batch()
def panels(x0,x1,z0,z1,w=1.06,h=.86):
 B.rect(x0,x1,z0,z1,-.032,.108,'joint')
 row=0
 while z0+row*h<z1-.009:
  b=z0+row*h;t=min(z1,b+h);cur=x0-(w*.51 if row%2 else 0)
  while cur<x1-.008:
   u=max(x0,cur);v=min(x1,cur+w)
   B.rect(u+.006,v-.006,b+.006,t-.004,-.055-rng.random()*.012,.045,['limestone0','limestone0','limestone1','limestone1','limestone2','limestone3'][rng.randrange(6)])
   cur+=w
  row+=1
panels(lo,-8.73,5.50,6.62)
panels(lo,-8.73,2.44,3.49)
panels(-8.73,-2.67,.115,9.18,1.06,.88)
panels(-2.67,1.16,.115,6.43,1.15,.94)
panels(1.16,hi,2.62,3.38)
panels(1.16,hi,6.46,7.12)
panels(13.83,hi,.121,6.46,.79,.84)
for aa,bb in [(lo,-11.72),(-11.20,-9.22),(-8.93,-6.95)]:panels(aa,bb,.113,2.47,.92,.76)
for aa,bb in [(-11.72,-11.20),(-9.22,-8.73)]:
 Black.rect(aa+.03,bb-.02,.735,2.45,-.077,.041,'blackFrame')
 C.rect(aa+.030,bb-.02,.13,.734,-.083,.072,'bronze0')
B.emit('HwangnamBread_Public_Ivory_Cladding',panel_joints_are_mesh=True)
Black.emit('HwangnamBread_West_Opaque_Slit_Windows')
# The left sign and narrow central champagne-coloured rail backing.
C.rect(lo+.035,-8.755,3.51,5.489,-.087,.052,'bronzeDark')
for i in range(54):
 x=lo+.041+(5.88/54)*i
 C.rect(x,x+.058,3.51,5.489,-.11,.026,'bronze0' if i%3 else 'bronze1')
for a0,b0,k in [(.106,.712,'bronze1'),(.713,2.49,'blackFrame'),(2.49,4.13,'bronze1'),(4.13,5.91,'blackFrame'),(5.91,9.167,'bronze0')]:
 C.rect(-5.24,-4.635,a0,b0,-.105,.037,k)
 if 'bronze' in k:
  for i in range(7):
   u=-5.23+i*.086
   C.rect(u,u+.026,a0+.012,b0-.012,-.119,.018,'bronze0')
C.emit('HwangnamBread_Bronze_Flutes_And_Vertical_Accent')
# Sloped roof forehead: seams are geometry, not painted lines.
P=Batch()
for a0,b0 in [(lo,-8.73),(-2.67,hi)]:
 steps=max(2,round((b0-a0)/.39))
 for i in range(steps):
  x=a0+(b0-a0)*i/steps;u=a0+(b0-a0)*(i+1)/steps;floor=6.59 if x<-8 else 7.08
  P.plate([(x,floor),(u,floor),(u,wallz(u)),(x,wallz(x))],-.033,.128,['zinc0','zinc0','zinc1','zinc2'][i%4])
  z=wallz(x)
  if z>floor+.03:P.rect(x+.013,x+.027,floor,z-.026,-.053,.024,'zincSeam')
P.emit('HwangnamBread_Asymmetric_Zinc_Roof_Fascia',peak=9.19)
# Premium glass character used only as an opaque reflection-like skin: no interior visibility.
Glass=Batch();Mullion=Batch()
xa,xb=1.22,13.82;za,zb=3.395,6.45
seps=[xa+i*(xb-xa)/16 for i in range(17)]
for i,(u,v) in enumerate(zip(seps,seps[1:])):
 u+=.017;v-=.017
 # Four muted reflection-like tonal patches per unit. Actual facade photos are never textures.
 pts=[(u,za),(v,za),(v,zb),(u,zb)]
 Glass.plate(pts,-.061,.049,['glassBlue0','glassBlue1','glassBlue2','glassBlue1','glassBlue0'][i%5])
 def grad(x):return za+.21+.018*(x-xa)+.13*math.sin(x*.38)+.065*math.cos(x*.76)
 Glass.plate([(u,za),(v,za),(v,grad(v)),(u,grad(u))],-.064,.008,'glassSmoke')
for u in seps:Mullion.rect(u-.019,u+.019,za,zb,-.083,.034,'blackFrame')
for z in [za,zb]:Mullion.rect(xa,xb,z-.034,z+.032,-.093,.059,'metalDark')
# Readable dark entrance band and mint side columns, fully opaque so no interior detail.
for u,v,k in [(1.21,2.08,'glassGreen'),(2.08,5.80,'glassGold'),(5.80,8.64,'glassDeep'),(8.64,11.58,'glassDeep'),(11.58,12.22,'glassGreen'),(12.22,13.82,'glassSmoke')]:
 Glass.rect(u+.027,v-.027,.16,2.61,-.045,.04,k)
 Mullion.rect(u-.026,u+.027,.14,2.62,-.072,.04,'blackFrame')
Mullion.rect(1.2,13.85,2.386,2.453,-.072,.03,'blackFrame')
for u in [6.0,7.40,8.64,9.99,11.37]:
 Mullion.rect(u-.038,u+.035,.139,2.403,-.078,.068,'blackFrame')
for u in [7.15,7.58,9.42,9.67]:Mullion.rect(u-.027,u+.024,.744,1.212,-.127,.062,'zincSeam')
Glass.emit('HwangnamBread_Opaque_Public_Glazing',no_view_into_interior=True)
Mullion.emit('HwangnamBread_Glazing_Mullions_And_Door_Front_Trim')
# A narrow plinth (not a parking lot, road, or new ground layer), with individually DSM-conformed bottom.
Pl=Batch();samples=[]
for j in range(24):
 u=lo+(hi-lo)*j/24;v=lo+(hi-lo)*(j+1)/24
 y0,y1=frontage(u)-.19,frontage(v)-.19
 z0,z1=ground(u,y0)-.014,ground(v,y1)-.014
 h0,h1=max(.121,z0+.122),max(.121,z1+.122)
 Pl.add([(u,y0,z0),(v,y1,z1),(v,y1,h1),(u,y0,h0),(u,y0+.31,h0),(v,y1+.31,h1)],
        [(0,1,2,3),(3,2,5,4),(0,3,4),(1,5,2)],'terraceStone')
 if j%4==0:samples.append([X+(u+v)/2,Y+(y0+y1)/2,terrain((u+v)/2,(y0+y1)/2)])
Pl.emit('HwangnamBread_DSM_Fitted_Exterior_Plinth')
# Korean wall text captured from the 2025 public photo, cast solid from supplied font outlines.
ft=bpy.data.fonts.load(str(a.font.resolve()))
def text(body,x,z,size,k,off=-.177,extr=.016,spacing=1.1,source=None):
 c0=bpy.data.curves.new(body,'FONT');c0.body=body;c0.font=ft;c0.size=size;c0.align_x='CENTER';c0.align_y='CENTER';c0.space_character=spacing;c0.extrude=extr;c0.resolution_u=5;c0.materials.append(M[k])
 o=bpy.data.objects.new('HwangnamBread_Public_Letters_'+body,c0);bpy.context.collection.objects.link(o);o.parent=root
 f=Matrix(((1,0,0,x*.001),(0,0,-1,(frontage(x)+off)*.001),(0,1,0,z*.001),(0,0,0,1)))
 o.matrix_basis=f@Matrix.Scale(.001,4)
 bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o;bpy.ops.object.convert(target='MESH');o.select_set(False)
 if source:o['public_sign_group']=source
 return o
text('황남빵',-11.755,4.391,2.48,'redOrange',off=-.159,extr=.038,spacing=1.36,source='west-primary')
text('황남빵',11.827,4.952,1.75,'redOrange',off=-.114,extr=.026,spacing=1.19,source='east-primary')
text('경주시 지정 전통음식',8.605,4.944,1.01,'smallOrange',off=-.107,extr=.014,spacing=.92,source='east-prefix')
for x,k,i0 in [(-1.15,'천년약속경주의맛','korean-vertical'),(-.53,'千年約束慶州神味','hanja-vertical')]:
 for j,ch in enumerate(k):
  gap=.153 if j>=4 else 0
  text(ch,x,5.443-j*.487-gap,.82,'letterGold',off=-.112,extr=.011,source=i0)['reading_sequence']=j
bpy.context.scene.unit_settings.system='METRIC';bpy.context.scene.unit_settings.scale_length=1000
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str((a.out/f'{A}.blend').resolve()),compress=True)
bpy.ops.export_scene.gltf(filepath=str((a.out/f'{A}.glb').resolve()),export_extras=True)
ll=[d['originLonLat'][0]+X/(111194.926644559*math.cos(math.radians(d['originLonLat'][1]))),d['originLonLat'][1]+Y/111194.926644559]
m=dict(focusNode=root.name,frontXYM=[X,Y],frontLonLat=ll,visualBaseM=Z,placeElevation=Z*.5,frontThree=[.025,.18,.9997],meshCount=len(root.children),plinthGroundProbesM=samples,terrainCut=None,retainedOSMRearWay=d['rearRetainedWay'])
(a.out/f'{A}-metrics.json').write_text(json.dumps(m,indent=2)+'\n')
