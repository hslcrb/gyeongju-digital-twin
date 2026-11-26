"""Public street-facing Seorabeol auditorium exterior in Gyeongju project world."""
import argparse,importlib.util,json,math,sys,random
from pathlib import Path
import bpy
from mathutils import Matrix
A='sorabol-cultural-hall-exterior'
p=argparse.ArgumentParser(description=__doc__)
for k in ('terrain','out','ground-script'):p.add_argument('--'+k,type=Path,required=True)
p.add_argument('--plaque-font',type=Path)
a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);a.out.mkdir(parents=True,exist_ok=True)
d=json.loads((Path(__file__).resolve().parents[1]/'data'/f'{A}.json').read_text())
bpy.ops.wm.read_factory_settings(use_empty=True)
sp=importlib.util.spec_from_file_location('base',a.ground_script);m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m)
bvh=m.from_asset(a.terrain,lambda n:n.startswith('terrain'))
road=m.from_asset(a.terrain,lambda n:n.startswith(('streets','street-joints','mapped-green')))
lon,lat=d['centerLonLat'];mlon,mlat=d['originLonLat']
X,Y=(lon-mlon)*111194.926644559*math.cos(math.radians(mlat)),(lat-mlat)*111194.926644559
def dsm(e,n):
 hit=bvh.ray_cast((e,n,2000),(0,0,-1),3500)[0]
 if hit is None:raise ValueError((e,n))
 return hit.z
Z=dsm(X,Y)
R=math.radians(d['frontAxisDegreesFromEast']);s,c=math.sin(R),math.cos(R)
def e_n(u,v):return (c*v+s*u,s*v-c*u)
def grade(u,v):
 e,n=e_n(u,v);return dsm(X+e,Y+n)
root=bpy.data.objects.new('sorabol-cultural-hall-focus',None);bpy.context.collection.objects.link(root);root.location=(X*.001,Y*.001,Z*.001)
root['front_only']=True;root['osm_main_building']='1167498411';root['city_cultural_public_venue']=True
mat={}
for n,col,rough in [
 ('shell',(.592,.521,.410),.87),('limestone',(.75,.685,.539),.82),('castedge',(.665,.585,.443),.91),
 ('joint',(.238,.176,.132),.95),('brickclay',(.369,.172,.123),.91),('bricklight',(.462,.211,.148),.89),('brickdust',(.302,.123,.096),.92),
 ('window',(.055,.108,.126),.31),('glassblue',(.109,.186,.204),.44),('glasssmoke',(.118,.163,.168),.39),('metal',(.285,.303,.282),.72),('dark',(.016,.042,.041),.75),
 ('roof',(.042,.052,.053),.90),('roofedge',(.086,.093,.084),.91),('roofrib',(.065,.073,.064),.81),('roofribgray',(.083,.096,.094),.84),
 ('step',(.355,.354,.319),.93),('steplight',(.468,.454,.382),.94),('apron',(.309,.318,.290),.96),('apronwarm',(.383,.365,.313),.92),('letter',(.853,.831,.692),.76)]:
 color=(.016,.042,.041) if n=='dark' else col
 bm=bpy.data.materials.new(n);bm.diffuse_color=(*color,1);bm.use_nodes=True
 bs=bm.node_tree.nodes['Principled BSDF'];bs.inputs['Base Color'].default_value=(*color,1);bs.inputs['Roughness'].default_value=rough
 mat[n]=bm
rnd=random.Random(1167498411)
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
# Geo-fixed exterior: no auditorium, annex, and no rear route.
w,l=d['wallLengthM'],d['mainDepthM'];front=l/2
F=grade(0,front);bottom=min(grade(u,v) for u in [-25,0,25] for v in [-11.9,0,11.9])-.46
B=Batch();B.box(0,0,(bottom+F+8.1)/2,w,l,F+8.1-bottom,'shell')
for u in [-24.85,24.85]:
 B.box(u,0,F+1.0,.68,24.14,.77,'castedge')
B.box(0,0,F+7.92,50.62,24.03,.55,'limestone')
B.emit('Sorabol_main_closed_exterior_shell',opaque_envelope=True,osm_way='1167498411')
# Recesses of upper brick rectangles with warm structural ribs.
B=Batch()
for i in range(10):
 u=(i-4.5)*5.018;ww=4.63
 B.box(u,front+.012,F+6.48,ww,.073,2.51,'joint')
 for j in range(11):
  # Individual staggered face geometry keeps the grout lines in normal web illumination.
  total=23;dx=ww/total
  for k in range(total+1):
   x=u-ww/2+(k+.5*(j%2))*dx
   a0=max(u-ww*.5,x);a1=min(u+ww*.5,x+dx-.011)
   if a1-a0<.03:continue
   z=F+5.24+(j+.5)*.226
   B.box((a0+a1)*.5,front+.074,z,a1-a0,.073,.213,rnd.choices(['brickclay','bricklight','brickdust'],[64,22,14])[0])
 B.box(u+2.49,front+.142,F+6.47,.34,.28,2.65,'limestone')
B.box(0,front+.174,F+7.86,50.5,.31,.24,'limestone')
B.box(0,front+.175,F+5.15,50.6,.32,.24,'castedge')
B.emit('Sorabol_repeating_high_brick_panels')
# Covered lower face: dark opaque glazing, beam posts and inclined canopy strips.
B=Batch();C0=Batch();sign=-11.0
def slope(u,v):return F+5.23-(v-front)*.71
for i in range(11):
 u=(i-5)*4.98
 B.box(u,front+.78,F+2.46,.48,1.62,4.83,'limestone')
for i in range(10):
 u=(i-4.5)*4.98
 B.box(u,front+.092,F+2.61,4.36,.111,3.17,'window')
 for j in range(6):
  du=(j-2.5)*.70
  B.box(u+du,front+.158,F+2.52,.657,.11,2.34,rnd.choice(['glassblue','glasssmoke','window']))
  B.box(u+du+.349,front+.24,F+2.41,.039,.078,2.7,'metal')
 B.box(u,front+.189,F+3.72,4.32,.068,.072,'metal');B.box(u,front+.192,F+1.38,4.34,.068,.09,'metal')
 # Photograph's inclined lower roof glazing is only an opaque reflective envelope from the street.
 for j in range(12):
  x=u+(j-5.5)*.371
  P=[(x-.176,front+.32,slope(x,front+.32)),(x+.176,front+.32,slope(x,front+.32)),(x+.176,front+2.64,slope(x,front+2.64)),(x-.176,front+2.64,slope(x,front+2.64))]
  C0.quad(*P,rnd.choice(['window','window','glasssmoke','glassblue']))
  C0.strip([(x+.178,front+.32,slope(x,front+.32)+.006),(x+.178,front+2.64,slope(x,front+2.64)+.006)],.055,.041,'metal')
for i in range(10):
 u=(i-4.5)*4.98
 C0.box(u,front+2.65,slope(u,front+2.65),4.94,.15,.169,'castedge')
B.emit('Sorabol_west_pillars_and_opaque_glazing')
C0.emit('Sorabol_inclined_glazed_canopy_rhythm')
# entrance canopy and legible physical nameplate; no functional entrance detail.
B=Batch()
for s0 in [-1,1]:
 B.box(sign+s0*4.02,front+3.62,F+1.92,.245,.243,3.8,'metal')
B.box(sign,front+2.81,F+3.79,8.42,3.67,.236,'dark')
B.box(sign,front+4.62,F+3.72,8.60,.203,.74,'dark')
B.box(sign,front+4.745,F+4.04,8.61,.05,.047,'metal')
B.box(sign,front+4.745,F+3.36,8.61,.05,.050,'metal')
B.emit('Sorabol_forecourt_entrance_canopy_and_signband')
if a.plaque_font and a.plaque_font.is_file():
 cu=bpy.data.curves.new('서라벌문화회관','FONT');cu.body='서라벌문화회관';cu.font=bpy.data.fonts.load(str(a.plaque_font.resolve()));cu.align_x='CENTER';cu.align_y='CENTER'
 cu.size=.75;cu.space_character=1.22;cu.extrude=.012;cu.resolution_u=4;cu.materials.append(mat['letter'])
 o=bpy.data.objects.new('Sorabol_main_sign_letters',cu);bpy.context.collection.objects.link(o);o.parent=root
 u,v=e_n(sign,front+4.786)
 o.matrix_basis=Matrix(((-s,0,c,u*.001),(c,0,s,v*.001),(0,1,0,(F+3.72-Z)*.001),(0,0,0,1)))@Matrix.Scale(.001,4)
 bpy.context.view_layer.objects.active=o;o.select_set(True);bpy.ops.object.convert(target='MESH');o.select_set(False)
# Sweep of dark hipped roof, slightly upswept eaves and weathered standing seams.
B=Batch();T=Batch();E=Batch();roofW,roofD=53.3,27.3
def R0(s0,t,sg):
 x=s0*roofW/2*(1-.28*t);q=sg*roofD/2*(1-t)
 return (x,q,F+8.32+3.82*t**.94 + .55*abs(s0)**9*(1-t)+.18*abs(s0)**9*t)
for sg in [-1,1]:
 for i in range(58):
  u,v=2*i/58-1,2*(i+1)/58-1
  for k in range(21):
   a0,b0=k/21,(k+1)/21
   P=[R0(u,a0,sg),R0(v,a0,sg),R0(v,b0,sg),R0(u,b0,sg)]
   if sg>0:P.reverse()
   B.quad(*P,'roof',True)
 for i in range(38):
  q=.995*(2*i/37-1)
  T.strip([(x,y,z+.035) for x,y,z in (R0(q,k/21,sg) for k in range(22))],.11,.086,['roofrib','roofribgray','roofrib'][i%3])
 for side in [-1,1]:
  for k in range(21):
   a0,b0=k/21,(k+1)/21
   x,y,z=R0(side,a0,sg);u,v,w0=R0(side,b0,sg)
   P=[(x,y,z),(x,0,z-.16*(1-a0)),(u,0,w0-.16*(1-b0)),(u,v,w0)]
   if side*sg<0:P.reverse()
   B.quad(*P,'roof',True)
  E.strip([R0(side,k/22,sg) for k in range(23)],.22,.14,'roofedge')
 E.strip([(x,y,z-.055) for x,y,z in (R0(2*i/58-1,0,sg) for i in range(59))],.32,.42,'limestone',1)
 E.strip([(x,y,z+.03) for x,y,z in (R0(2*i/58-1,0,sg) for i in range(59))],.28,.11,'roofedge',1)
E.strip([(x,y,z+.15) for x,y,z in (R0(2*i/44-1,1,1) for i in range(45))],.40,.16,'roofedge',1)
B.emit('Sorabol_hall_broad_hipped_roof_visible');T.emit('Sorabol_hall_visible_roof_seams');E.emit('Sorabol_raised_eave_edges')
# Nearby curb and short slab field only, separate from vehicle street and annex.
B=Batch();probes=[];kept=omitted=0
def conflicts(u,v):
 e,n=e_n(u,v)
 return road.ray_cast((X+e,Y+n,2000),(0,0,-1),3500)[0] is not None
for j in range(6):
 v=front+2.72+j*.63
 for i in range(38):
  u=(i-18.5)*1.20
  if any(conflicts(u+du,v+dv) for du in [-.57,0,.57] for dv in [-.30,0,.30]):
   omitted+=1;continue
  z=grade(u,v)
  B.box(u,v,z+.029,1.177,.607,.084,'apronwarm' if (i+j)%8==0 else 'apron');kept+=1
  if len(probes)<10 and (i+j)%5==0:
   e,n=e_n(u,v);probes.append([X+e,Y+n,z])
B.emit('Sorabol_short_forecourt_paving_at_ground')
bpy.context.preferences.filepaths.save_version=0;bpy.context.scene.unit_settings.system='METRIC';bpy.context.scene.unit_settings.scale_length=1000
bpy.ops.wm.save_as_mainfile(filepath=str((a.out/f'{A}.blend').resolve()),compress=True)
bpy.ops.export_scene.gltf(filepath=str((a.out/f'{A}.glb').resolve()),export_extras=True)
(A0:=a.out/f'{A}-metrics.json').write_text(json.dumps({'centerXYM':[X,Y],'visualBaseM':Z,'focusNode':root.name,'frontWorldUnit':[c,s],'forecourtGradeM':F,'crestApproxM':F+12.57,'meshCount':len(root.children),'forecourtGroundProbesM':probes,'pavingSlabsKept':kept,'pavingSlabsOmittedRoadOrGreen':omitted},indent=2)+'\n')
