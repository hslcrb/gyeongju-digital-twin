"""Model the mapped public Mulneoul footbridge, including its open arch and rail panels."""
import json, math, sys, random, os
from pathlib import Path
import bpy
from mathutils import Vector

if "BLENDER_VENDOR" in os.environ:sys.path.insert(0,os.environ["BLENDER_VENDOR"])
from shapely import constrained_delaunay_triangles
from shapely.geometry import Polygon,box

source,out=map(Path,sys.argv[sys.argv.index('--')+1:sys.argv.index('--')+3]);out.mkdir(parents=True,exist_ok=True)
data=json.loads(source.read_text());path=data['bridgePathENH'];W=data['approxDeckWidthM'];L=data['modelSpanLengthFromOSMM']
bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene
rng=random.Random(441854112)
def mat(name,col,rough=.75,metal=0,alpha=1.):
 m=bpy.data.materials.new(name);m.diffuse_color=(*col,alpha);m.use_nodes=True
 b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=m.diffuse_color
 b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal
 if alpha<1:
  m.surface_render_method='DITHERED'
  b.inputs['Alpha'].default_value=alpha
 return m
steel=mat('Mulneoul matte white painted steel',(.79,.81,.80),.42,.45)
tread=[mat('Mulneoul deck plank '+str(i),(.25+i*.013,.165+i*.010,.119+i*.009),.83) for i in range(5)]
gray=mat('Mulneoul zinc railing and joints',(.27,.34,.35),.34,.56)
strand=mat('Thin silver diagonal hanger',(.43,.48,.47),.43,.63)
blue=mat('Mulneoul photos: translucent blue pane',(.041,.25,.39),.17,.0,.48)
clear=mat('Mulneoul photos: muted pale glass pane',(.26,.37,.39),.21,.0,.38)
bed=mat('Mulneoul visible concrete piers',(.42,.43,.40),.87)
faces6=[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
class Batch:
 def __init__(self):self.v=[];self.f=[];self.m=[]
 def add(self,vs,fs,k):
  a=len(self.v);self.v.extend(vs)
  self.f.extend(tuple(i+a for i in f) for f in fs);self.m.extend([k]*len(fs))
 def tube(self,a,b,r,k,sides=7,base=None):
  A,B=Vector(a),Vector(b);d=(B-A)
  if d.length<.0002:return
  d.normalize();u=d.cross(Vector((0,0,1)))
  if u.length<.005:u=d.cross(Vector((1,0,0)))
  u.normalize();v=d.cross(u).normalized()
  vs=[p+(u*math.cos(i*math.tau/sides)+v*math.sin(i*math.tau/sides))*t for p,t in ((A,base or r),(B,r)) for i in range(sides)]
  fs=[tuple(range(sides-1,-1,-1)),tuple(range(sides,sides*2))]+[(i,(i+1)%sides,(i+1)%sides+sides,i+sides) for i in range(sides)]
  self.add(vs,fs,k)
 def hex(self,a,b,lo,hi,index):
  self.add([Vector((v[0],v[1],z)) for z in (lo,hi) for v in (a,b,(b[0],a[1]),(a[0],b[1]))],faces6,index)
 def make(self,name,materials):
  g=bpy.data.meshes.new(name);g.from_pydata([tuple(i*.001 for i in x) for x in self.v],[],self.f);g.update()
  o=bpy.data.objects.new(name,g);scene.collection.objects.link(o)
  for m in materials:g.materials.append(m)
  for p,k in zip(g.polygons,self.m):p.material_index=k
  return o
cum=[0.]
for a,b in zip(path,path[1:]):cum.append(cum[-1]+math.dist(a[:2],b[:2]))
deck0=path[0][2]+1.05;deck1=path[-1][2]+1.18
def place(t,offset=0,up=0):
 t=max(0,min(1,t));s=t*cum[-1]
 i=next((i for i,x in enumerate(cum[1:]) if x>=s),len(cum)-2)
 q=(s-cum[i])/(cum[i+1]-cum[i])
 a,b=Vector(path[i][:2]),Vector(path[i+1][:2])
 A,B=Vector(path[max(0,i-1)][:2]),Vector(path[min(len(path)-1,i+2)][:2])
 # Cubic Hermite along all pinned intermediate controls.
 m0=(b-A).normalized()*(b-a).length
 m1=(B-a).normalized()*(b-a).length
 p=(2*q**3-3*q*q+1)*a+(q**3-2*q*q+q)*m0+(-2*q**3+3*q*q)*b+(q**3-q*q)*m1
 d=(6*q*q-6*q)*a+(3*q*q-4*q+1)*m0+(-6*q*q+6*q)*b+(3*q*q-2*q)*m1
 n=Vector((-d.y,d.x)).normalized();p+=n*offset
 return Vector((p.x,p.y,deck0+(deck1-deck0)*t+1.37*math.sin(math.pi*t)+up))
def bay(batch,t,u,a,b,bottom,top,k):
 vs=[place(v,s,up) for up in (bottom,top) for v,s in ((t,a),(u,a),(u,b),(t,b))]
 batch.add(vs,faces6,k)
deck=Batch(); trim=Batch(); rail=Batch(); panes=Batch()
n=405
for i in range(n):
 t,u=i/n,(i+1)/n
 bay(deck,t,u,-W/2,W/2,-.49,-.056,0)
 bay(deck,t+.000017,u-.000017,-W*.44,W*.44,-.057,0,rng.randrange(5)+1)
 for k in (-1,1):
  a,b=sorted((W*.45*k,W*.50*k))
  bay(trim,t,u,a,b,-.52,.065,0)
objects=[deck.make('Mulneoul_OSM_ROUTE_Pedestrian_Wood_deck',[gray,*tread]),trim.make('Mulneoul_edge_girders_and_rails_base',[steel])]
for side in (-1,1):
 for i in range(61):
  t=i/60;u=min(1,(i+1)/60)
  if i<60:
   for z,r in ((.28,.031),(.52,.028),(1.12,.055)):
    rail.tube(place(t,side*W*.493,z),place(u,side*W*.493,z),r,0)
   if 6<i<53:
    a,b=t+.001,u-.001;s=side*W*.478
    panes.add([place(a,s,.19),place(b,s,.19),place(b,s,.98),place(a,s,.98)],[(0,1,2,3),(3,2,1,0)],0 if i%7!=1 else 1)
  rail.tube(place(t,side*W*.49,.055),place(t,side*W*.49,1.08),.042,1,8)
objects.extend((rail.make('Mulneoul_visible_metal_guardrails',[steel,gray]),panes.make('Mulneoul_blue_glass_panel_inserts',[blue,clear])))
st,en=data['approxArchSpanFraction']; P,Q=place(st,-W*.74,-.70),place(en,W*.74,-.74)
axis=(Q-P);flat=Vector((axis.x,axis.y,0)).normalized();side=Vector((-flat.y,flat.x,0.))
def arch(t):
 a=P.lerp(Q,t);a.z+=data['archRiseM']*(max(0,math.sin(t*math.pi))**.88)
 return a
curved=Batch(); cables=Batch(); studs=Batch()
rings=[]
for i in range(97):
 t=i/96;v=arch(t);D=(arch(min(1,t+.005))-arch(max(0,t-.005))).normalized()
 J=side.cross(D).normalized()
 w=1.10+.34*abs(2*t-1);d=.88+.56*abs(2*t-1)
 rings.append([v+r*side*w/2+s*J*d/2 for r,s in ((-1,-1),(1,-1),(1,1),(-1,1))])
 if i%4==0:
  p=v-J*(d/2+.011)
  studs.tube(p,p+Vector((0,0,.17)),.029,0)
for a,b in zip(rings,rings[1:]):curved.add([*a,*b],faces6[2:],0)
curved.add(rings[0],[(3,2,1,0)],0);curved.add(rings[-1],[(0,1,2,3)],0)
for i in range(1,21):
 t=i/21;a=arch(t);q=st+(en-st)*t
 b=place(min(en,q+(.016 if i%2 else -.016)),(-1 if i%2 else 1)*W*.48, .11)
 cables.tube(a,b,.020,0,7)
objects.append(curved.make('Mulneoul_single_open_white_moon_arch',[steel]))
objects.append(cables.make('Mulneoul_oblique_visible_hangers',[strand]))
objects.append(studs.make('Mulneoul_small_visible_silhouette_tabs',[gray]))
piers=Batch()
for t in (.095,.19,.82,.93):
 a=place(t,0,-.47);g=a.z-6.5
 piers.tube((a.x,a.y,g),a,1.1,0,4,base=1.2)
objects.append(piers.make('Mulneoul_public_concrete_pier_forms',[bed]))
# The exposed concrete is a draped exterior-only landscape surface. It
# does not change the DEM hydraulics, represent systems, or alter the lake mesh.
slab=Batch();outline=Polygon(data['publicVisibleConcreteEN'])
samples=data['concreteRegionalHeightGrid'];X,Y=samples['origin'];S=samples['step'];G=samples['values']
def soil(zx,zy):
 u,v=(zx-X)/S,(zy-Y)/S;i,j=int(u),int(v);a,b=u-i,v-j
 p,q,r,s=G[j][i],G[j][i+1],G[j+1][i],G[j+1][i+1]
 return (p+(q-p)*a+(s-q)*b if a>=b else p+(s-r)*a+(r-p)*b)+.085
matlist=[mat('Public concrete landscape (approximate) '+str(i),(v,v*.95,v*.84),.90)
         for i,v in enumerate((.37,.386,.404,.42))]
loX,loY,hiX,hiY=outline.bounds
def polys(geom):
 if geom.geom_type=='Polygon' and not geom.is_empty:yield geom
 elif hasattr(geom,'geoms'):
  for x in geom.geoms:yield from polys(x)
for iy in range(math.floor(loY/4),math.ceil(hiY/4)):
 for ix in range(math.floor(loX/4),math.ceil(hiX/4)):
  samp=outline.intersection(box(ix*4,iy*4,ix*4+4,iy*4+4))
  for piece in polys(samp):
   for face in constrained_delaunay_triangles(piece).geoms:
    if face.area<=.00003:continue
    ring=list(face.exterior.coords)[:-1]
    if not face.exterior.is_ccw:ring.reverse()
    slab.add([(x,y,soil(x,y)) for x,y in ring],[(0,1,2)],max(0,min(3,int(2+.67*math.sin((ix*1.7+iy)*.33)+rng.uniform(-.62,.61)))))
objects.append(slab.make('Mulneoul_visible_concrete_context',[*matlist]))
bpy.ops.object.select_all(action='DESELECT')
for o in objects:o.select_set(True)
bpy.ops.export_scene.gltf(filepath=str((out/'bomun-mulneoul.raw.glb').resolve()),export_format='GLB',use_selection=True)
# Render context only. Use the actual regional DEM snippets and the mapped Bomun water
# when an unpacked regional GLB is supplied, never export that duplicate context.
if len(sys.argv)>sys.argv.index('--')+3:
 p=Path(sys.argv[sys.argv.index('--')+3])
 before=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=str(p.resolve()))
 for o in set(bpy.data.objects)-before:
  if o.type=='MESH' and not (('DSM' in o.name) or ('28419792' in o.name)):
   bpy.data.objects.remove(o,do_unlink=True)
def camera(name,eye,target,lens):
 bpy.ops.object.camera_add(location=eye*.001);cam=bpy.context.object;cam.name=name
 cam.rotation_euler=(target-eye).to_track_quat('-Z','Y').to_euler()
 cam.data.lens=lens;cam.data.clip_start=.00012;cam.data.clip_end=8
 return cam
view=camera('Approach over the mapped path',place(.083,0,1.78),arch(.57)+Vector((0,0,-8.0)),26)
C=place(.51);wider=camera('The single arch and regional lakeshore',C+Vector((-60,-96,45)),C+Vector((0,0,3.6)),39)
bpy.ops.object.light_add(type='SUN');sun=bpy.context.object;sun.rotation_euler=(.54,-.52,-.48);sun.data.energy=2.58;sun.data.angle=.104
scene.world=bpy.data.worlds.new('Open Bomun daylight');scene.world.use_nodes=True
bg=scene.world.node_tree.nodes.get('Background');bg.inputs['Color'].default_value=(.40,.57,.82,1.);bg.inputs['Strength'].default_value=.69
scene.render.engine='CYCLES';scene.cycles.samples=18
scene.cycles.use_denoising=bool(getattr(bpy.app.build_options,'openimagedenoise',False))
scene.render.resolution_x=1200;scene.render.resolution_y=800;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=92
scene.camera=wider
scene['Provenance']='Mapped public footbridge exterior. Widths, rise and supports are photo scale approximations, not engineering drawings.'
bpy.ops.wm.save_as_mainfile(filepath=str((out/'bomun-mulneoul.blend').resolve()),compress=True)
for name,cam in [('overview',wider),('deck',view)]:
 scene.camera=cam;scene.render.filepath=str((out/f'bomun-mulneoul-{name}.jpg').resolve())
 bpy.ops.render.render(write_still=True)
print('focus',tuple(C),'near',tuple(place(.083,0,1.78)))
