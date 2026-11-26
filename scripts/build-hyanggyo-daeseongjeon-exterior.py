"""The standing Daeseongjeon south-facing public exterior; no compound replication."""
import argparse,importlib.util,json,math,random,sys
from pathlib import Path
import bpy
from mathutils import Matrix
A='hyanggyo-daeseongjeon-exterior'
p=argparse.ArgumentParser(description=__doc__)
for k in ('terrain','out','ground-script'):p.add_argument('--'+k,type=Path,required=True)
p.add_argument('--plaque-font',type=Path)
a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);a.out.mkdir(parents=True,exist_ok=True)
d=json.loads((Path(__file__).resolve().parents[1]/'data'/f'{A}.json').read_text())
bpy.ops.wm.read_factory_settings(use_empty=True)
sp=importlib.util.spec_from_file_location('base',a.ground_script);m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m)
bvh=m.from_asset(a.terrain,lambda n:n.startswith('terrain'))
roads=m.from_asset(a.terrain,lambda n:n.startswith(('streets','street-joints')))
lon,lat=d['centerLonLat'];mlon,mlat=d['originLonLat']
X,Y=(lon-mlon)*111194.926644559*math.cos(math.radians(mlat)),(lat-mlat)*111194.926644559
def dsm(e,n):
 hit=bvh.ray_cast((e,n,2000),(0,0,-1),3500)[0]
 if hit is None:raise ValueError((e,n))
 return hit.z
Z=dsm(X,Y);A0=math.radians(d['frontAxisDegreesFromEast']);s,c=math.sin(A0),math.cos(A0)
def e_n(u,v):return (u*s+v*c,-u*c+v*s)
def grade(u,v):
 e,n=e_n(u,v);return dsm(X+e,Y+n)
root=bpy.data.objects.new('hyanggyo-daeseongjeon-focus',None);bpy.context.collection.objects.link(root);root.location=(X*.001,Y*.001,Z*.001)
root['osm_main_way']='1157435580';root['front_public_only']=True
mat={}
for n,col,rough in [
 ('granite',(.374,.326,.251),.94),('granitecool',(.342,.329,.301),.97),('graniteedge',(.596,.537,.422),.94),('stonewarm',(.453,.378,.286),.98),
 ('plaster',(.795,.779,.688),.92),('vermilion',(.284,.066,.039),.85),('redshade',(.186,.041,.025),.88),('woodred',(.342,.098,.057),.87),
 ('gree',(.061,.206,.136),.94),('greenlight',(.136,.317,.207),.92),('draftGold',(.493,.373,.186),.89),
 ('roof',(.073,.083,.088),.92),('tileshadow',(.08,.085,.091),.86),('tile',(.129,.142,.147),.88),('tileweather',(.166,.176,.171),.87),('ridge',(.132,.149,.147),.94),
 ('board',(.039,.047,.042),.89),('letter',(.819,.701,.443),.86)]:
 bm=bpy.data.materials.new(n);bm.diffuse_color=(*col,1);bm.use_nodes=True
 bs=bm.node_tree.nodes['Principled BSDF'];bs.inputs['Base Color'].default_value=(*col,1);bs.inputs['Roughness'].default_value=rough;mat[n]=bm
rnd=random.Random(1157435580)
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
F=grade(0,6.6);floor=F+.92
B=Batch()
lower=min(grade(u,v) for u in (-10,0,10) for v in (-6,0,7))-.22
B.box(0,.15,(lower+floor)*.5,20.82,14.5,floor-lower,'granite')
for j in range(3):
 for i in range(17):
  u=(i-8)*1.21;B.box(u,7.442,floor-.18-j*.34,1.184,.24,.320,rnd.choice(['granite','granitecool','stonewarm','graniteedge']))
B.box(0,.20,floor-.074,20.96,14.71,.154,'graniteedge')
B.box(0,7.79,floor-.505,.57,1.7,1.01,'graniteedge')
for j in range(4):
 h=.19*(j+1);v=8.54-j*.30
 for u in [-.81,.81]:B.box(u,v,F+(h-.07)*.5,.84,.39,h+.07,'graniteedge' if j in (0,3) else 'granitecool')
for u in [-1.27,1.27]:B.box(u,7.96,F+.46,.28,1.35,.95,'graniteedge')
B.emit('Daeseongjeon_granite_platform_and_divided_central_steps')
# Opaque white infill and three closed red facades read from the published portrait.
B=Batch()
B.box(0,-.04,floor+1.77,16.62,10.90,3.56,'plaster')
for u in [-8.34,-2.78,2.78,8.34]:
 for v in [5.48,-5.62]:
  B.cylinder(u,v,floor-.016,.18,.343,.347,'graniteedge')
  B.cylinder(u,v,floor+.116,3.54,.279,.241,'vermilion')
  for j in range(4):B.box(u,v,floor+3.45+j*.144,.47+j*.16,.64+j*.20,.114,'gree' if j%2==0 else 'greenlight')
for sg in [-1,1]:
 for v in [3.25,5.88]:
  B.cylinder(sg*9.74,v,floor+.038,3.40,.166,.145,'woodred')
for k,u in enumerate([-5.56,0,5.56]):
 w=2.41 if k==1 else 2.17
 B.box(u,5.517,floor+1.35,w,.138,2.65,'redshade')
 for i in range(16):
  xx=u+(i-7.5)*w/16
  B.box(xx,5.610,floor+1.34,w/16-.012,.076,2.54,rnd.choice(['redshade','vermilion','woodred']))
 for sn in [-1,1]:
   B.box(u+sn*(w*.50+.042),5.665,floor+1.38,.135,.09,2.75,'vermilion')
 B.box(u,5.615,floor+.111,w,.126,.186,'vermilion');B.box(u,5.61,floor+2.69,w,.165,.15,'vermilion')
 B.box(u,5.658,floor+1.27,.045,.022,2.39,'redshade')
for z,depth,h,n in [(3.47,.47,.29,'gree'),(3.78,.55,.16,'greenlight'),(3.94,.48,.21,'draftGold')]:
 B.box(0,5.79,floor+z,20.57,depth,h,n)
B.emit('Daeseongjeon_white_infill_red_columns_and_closed_frontage')
# Dense exposed beam ends and muted jade under the cornice.
B=Batch()
for i in range(61):
 u=(i-30)*.352
 z=floor+3.93+.19*(abs(u)/10.5)**8
 B.box(u,6.17,z,.113,.48,.188,'greenlight' if i%3 else 'gree')
 B.box(u,6.435,z-.011,.069,.057,.063,'draftGold')
B.box(0,6.027,floor+3.275,3.17,.26,.89,'redshade')
B.box(0,6.184,floor+3.275,2.97,.095,.72,'board')
B.emit('Daeseongjeon_public_name_board_and_carved_eave_supports')
if a.plaque_font and a.plaque_font.is_file():
 cu=bpy.data.curves.new('殿成大','FONT');cu.body='殿成大';cu.font=bpy.data.fonts.load(str(a.plaque_font.resolve()))
 cu.size=.94;cu.space_character=1.12;cu.align_x='CENTER';cu.align_y='CENTER';cu.extrude=.019;cu.resolution_u=4;cu.materials.append(mat['letter'])
 o=bpy.data.objects.new('Daeseongjeon_plaque_relief_letters',cu);bpy.context.collection.objects.link(o);o.parent=root
 x,y=e_n(0,6.244)
 o.matrix_basis=Matrix(((-s,0,c,x*.001),(c,0,s,y*.001),(0,1,0,(floor+3.278-Z)*.001),(0,0,0,1)))@Matrix.Scale(.001,4)
 bpy.context.view_layer.objects.active=o;o.select_set(True);bpy.ops.object.convert(target='MESH');o.select_set(False)
# True two-plane gable: ends are vertical filled triangles, not hips.
B=Batch();T=Batch();R=Batch()
W,D=21.92,15.66
def surf(p,t,sg):
 ww=W*.5*(1-.105*t**1.2)
 return (p*ww,sg*D*.5*(1-t),floor+4.08+3.42*t**1.38+.37*abs(p)**8*(1-t)+.29*abs(p)**8*t)
for sg in [-1,1]:
 for j in range(25):
  a0,b0=j/25,(j+1)/25
  for k in range(44):
   x,y=2*k/44-1,2*(k+1)/44-1
   P=[surf(x,a0,sg),surf(y,a0,sg),surf(y,b0,sg),surf(x,b0,sg)]
   if sg>0:P.reverse()
   B.quad(*P,'roof',True)
 for i in range(74):
  q=.989*(i/36.5-1)
  T.strip([(x,y,z+.016) for x,y,z in (surf(q,k/26,sg) for k in range(27))],.255,.114,['tile','tile','tileshadow','tileweather'][i%4])
  x,y,z=surf(q,0,sg);T.cylinder(x,y,z-.023,.119,.118,.112,'tileweather' if i%8 else 'tileshadow',8)
 for r in [-1,1]:
  R.strip([surf(r,k/24,sg) for k in range(25)],.27,.20,'ridge')
  for k in range(24):
   w0,v0,z0=surf(r,k/24,sg);w1,v1,z1=surf(r,(k+1)/24,sg)
   P=[(w0,v0,z0),(w0,v0,floor+3.975),(w1,v1,floor+3.975),(w1,v1,z1)]
   if sg*r<0:P.reverse()
   B.quad(*P,'redshade')
 R.strip([(x,y,z-.073) for x,y,z in (surf(i/25-1,0,sg) for i in range(51))],.25,.143,'gree',1)
for band in range(4):
 R.strip([(x,y,z+band*.083) for x,y,z in (surf(i/25-1,1,1) for i in range(51))],.39-band*.056,.11,'ridge' if band%2==0 else 'tile',1)
B.emit('Daeseongjeon_two_slope_gable_and_side_panels',two_slopes=True)
T.emit('Daeseongjeon_traditional_dark_tile_mesh_rows')
R.emit('Daeseongjeon_upswept_ridge_and_eaves')
# Small photo-backed public ground details, resting directly on the unmodified urban terrain.
B=Batch();probes=[]
for j in range(10):
 v=8.92+j*.54
 for i in range(4):
  u=(i-1.5)*.48
  e,n=e_n(u,v)
  if roads.ray_cast((X+e,Y+n,2000),(0,0,-1),3500)[0] is not None:continue
  z=grade(u,v);B.box(u,v,z+.028,.464,.527,.073,'graniteedge' if (i+j)%6==0 else 'granitecool')
  if i==1 and j in (0,2,5,7):probes.append([X+e,Y+n,z])
for u in [-5.32,5.32]:
 v=11.4;z=grade(u,v)
 B.cylinder(u,v,z-.046,.179,.314,.269,'graniteedge',10)
 B.cylinder(u,v,z+.122,1.11,.16,.147,'granitecool',10)
 B.cylinder(u,v,z+1.188,.188,.218,.379,'graniteedge',12)
B.emit('Daeseongjeon_short_court_paving_and_two_stone_posts')
bpy.context.preferences.filepaths.save_version=0;bpy.context.scene.unit_settings.system='METRIC';bpy.context.scene.unit_settings.scale_length=1000
bpy.ops.wm.save_as_mainfile(filepath=str((a.out/f'{A}.blend').resolve()),compress=True)
bpy.ops.export_scene.gltf(filepath=str((a.out/f'{A}.glb').resolve()),export_extras=True)
(a.out/f'{A}-metrics.json').write_text(json.dumps({'centerXYM':[X,Y],'visualBaseM':Z,'focusNode':root.name,'frontWorldUnit':[c,s],'visibleGradeM':F,'roofRidgeM':floor+8.,'meshCount':len(root.children),'courtGroundProbesM':probes},indent=2)+'\n')
