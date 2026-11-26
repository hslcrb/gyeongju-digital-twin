"""Build the current Tongiljeon public facade and front terrace, in city-world metres."""
import argparse,importlib.util,json,math,random,sys
from pathlib import Path
import bpy
from mathutils import Matrix,Vector

A='tongiljeon-exterior'
p=argparse.ArgumentParser(description=__doc__)
for k in ('terrain','out','ground-script'):p.add_argument('--'+k,type=Path,required=True)
p.add_argument('--plaque-font',type=Path,default=None)
a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);a.out.mkdir(parents=True,exist_ok=True)
d=json.loads((Path(__file__).resolve().parents[1]/'data'/f'{A}.json').read_text())
bpy.ops.wm.read_factory_settings(use_empty=True)
sp=importlib.util.spec_from_file_location('ground',a.ground_script);ref=importlib.util.module_from_spec(sp);sp.loader.exec_module(ref)
base=ref.from_asset(a.terrain,lambda n:'DSM' in n)
lon,lat=d['hallCenterLonLat'];mlon,mlat=d['originLonLat']
X,Y=(lon-mlon)*111194.926644559*math.cos(math.radians(mlat)),(lat-mlat)*111194.926644559
def dsm(e,n):
 h=base.ray_cast((e,n,2500),(0,0,-1),4000)[0]
 if h is None: raise ValueError('missing DSM')
 return h.z
Z=dsm(X,Y);R=math.radians(d['frontAxisDegrees']);S,C=math.sin(R),math.cos(R)
def e_n(u,v):return (S*u+C*v,-C*u+S*v)
def local(e,n):return (S*e-C*n,C*e+S*n)
def clamp(x):return max(0,min(1,x))
def smooth(x):x=clamp(x);return x*x*(3-2*x)
def tgrade(v):
 if v<8:return Z-.9
 if v<29:return Z-.9-(v-8)*.017
 if v<43:return Z-1.257-(v-29)*.23
 return Z-4.477-(v-43)*.29
x0,y0,x1,y1=d['cutRelativeEastNorthM']
def terrain(e,n):
 u,v=local(e,n)
 circ=min(e-x0,x1-e,n-y0,y1-n)
 edge=smooth(circ/11)
 courtyard=smooth((40-abs(u))/15)*smooth((v+30)/10)*smooth((62-v)/11)
 f=edge*courtyard
 return (1-f)*dsm(X+e,Y+n)+f*tgrade(v)
root=bpy.data.objects.new('tongiljeon-focus',None);bpy.context.collection.objects.link(root);root.location=(X*.001,Y*.001,Z*.001)
root['osm_public_footprint']='712571649';root['present_day']='1977 commemorative hall facade'
mat={}
for n,col,rough in [
 ('granite',(.35,.39,.37),.91),('granitevein',(.42,.445,.41),.91),('graniteedge',(.50,.511,.473),.92),('stonejoint',(.20,.22,.21),.93),
 ('stonewarm',(.388,.399,.338),.85),('stonecool',(.37,.40,.39),.95),('roof',(.043,.057,.060),.87),('tile',(.092,.119,.134),.72),
 ('tileblue',(.112,.138,.158),.76),('tiledark',(.067,.084,.091),.77),('cap',(.075,.088,.083),.78),('timber',(.69,.523,.242),.82),
 ('woodlight',(.79,.672,.380),.84),('wooddark',(.45,.322,.142),.86),('trim',(.838,.736,.485),.88),('base-red',(.235,.057,.041),.85),
 ('wallbuff',(.685,.629,.450),.94),('doorpale',(.614,.655,.571),.83),('window-dark',(.105,.094,.073),.79),('lattice',(.422,.432,.342),.82),
 ('plate',(.057,.105,.070),.72),('glyph',(.824,.777,.578),.75),('lawn',(.152,.203,.062),.98),('sunlawn',(.231,.260,.087),.98),
 ('deeplawn',(.117,.146,.040),.98),('sidedirt',(.194,.166,.114),.96),('frontgrass',(.171,.206,.056),.98)]:
 m=bpy.data.materials.new(n);m.diffuse_color=(*col,1);m.use_nodes=True
 q=m.node_tree.nodes.get('Principled BSDF');q.inputs['Base Color'].default_value=(*col,1);q.inputs['Roughness'].default_value=rough;mat[n]=m
rnd=random.Random(712571649)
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
# Boundary stitches to unmodified DSM at every outer sample. Inside, publicly visible terraces are approximate.
B=Batch();nx,nz=78,63;grid=[]
for j in range(nz+1):
 for i in range(nx+1):
  e=x0+(x1-x0)*i/nx;n=y0+(y1-y0)*j/nz;u,v=local(e,n);grid.append((u,v,terrain(e,n)))
ff=[];co=[]
for j in range(nz):
 for i in range(nx):
  b=j*(nx+1)+i;t=b+nx+1
  ff.extend(((b,b+1,t),(t,b+1,t+1)))
  u,v,_=grid[b];q=math.sin(u*.17+v*.22)+math.cos(v*.35+math.sin(u*.50))
  if -27<u<27 and -21<v<35: co+=['frontgrass' if q<.97 else 'sunlawn']*2
  else:co+=['lawn' if q<.65 else 'deeplawn' if q>1.5 else 'frontgrass']*2
B.verts=grid;B.faces=ff;B.cols=[(c,True) for c in co]
B.emit('Tongiljeon_DSM_PhysicalInset',terrain_description='edge-stitched public courtyard approximation')
F=tgrade(0);Floor=F+1.25
# Granitic stereobate: broad low masonry bands with visible joints and six central stair steps.
B=Batch()
B.box(0,.17,F+.16,23.10,16.7,.32,'granite');B.box(0,.10,F+.76,22.33,15.95,1.03,'granitevein')
B.box(0,.10,Floor-.07,22.63,16.25,.15,'graniteedge')
for z,row in [(F+.41,0),(F+.79,1)]:
 for i in range(18):
  u=(i-8.5)*1.22
  if abs(u)<2.35:continue
  B.box(u,8.098,z,1.19,.16,.338,'granite' if (i+row)%3 else 'granitevein')
for i in range(7):
 vv=10.34-i*.35;top=F+.17*(i+1);B.box(0,vv,(top+F)/2,3.55,.46,top-F,'graniteedge' if i in (0,3,6) else 'stonecool' if i%2 else 'granitevein')
 for uu in [-1.9,1.9]:B.box(uu,vv,(top+F)/2+.05,.20,.48,top-F+.10,'granitevein')
B.emit('Tongiljeon_main_granite_terrace_steps')
# Exterior only, opaque behind the photographed open/closed bays.
B=Batch()
B.box(0,-.12,Floor+2.04,17.56,10.58,4.07,'wallbuff')
for k,u in enumerate([-8.37,-5.02,-1.67,1.67,5.02,8.37]):
 for v in (6.25,-5.68):
  B.cylinder(u,v,Floor,.19,.413,.39,'graniteedge',14)
  B.cylinder(u,v,Floor+.18,.105,.345,.343,'base-red',14)
  B.cylinder(u,v,Floor+.277,3.53,.34,.257,'woodlight',16)
  B.box(u,v,Floor+3.94,.77,.68,.32,'timber')
  for level in [0,1,2]:
   B.box(u,v+.02,Floor+4.1+level*.22,.78+level*.29,.84+level*.31,.16,'trim' if level==2 else 'timber')
B.emit('Tongiljeon_six_forecourt_columns_and_brackets')
B=Batch()
for v in [6.25,-5.70]:
 for z,h,w,m in [(3.62,.25,18.45,'wooddark'),(3.87,.29,19.4,'timber'),(4.66,.31,21.3,'woodlight'),(4.94,.16,22.2,'timber')]:
  B.box(0,v,Floor+z,w,.34,h,m)
for i in range(5):
 u=(i-2)*3.35
 m='doorpale' if i in (0,4) else 'window-dark'
 B.box(u,5.211,Floor+1.6,2.75,.112,3.12,m);B.box(u,5.279,Floor+3.07,2.66,.092,.31,'doorpale')
 for q in (-1.41,0,1.41):B.box(u+q,5.302,Floor+1.61,.105,.072,3.16,'doorpale' if q else 'lattice')
 for z in (.26,2.91,3.22):B.box(u,5.319,Floor+z,2.82,.085,.105,'doorpale')
 for side in (-1,1):
  for t in range(3):
   B.box(u+side*(.35+.33*t),5.318,Floor+3.07,.034,.09,.30,'lattice')
 if i in (0,4):
  for dd in [-.68,.68]:
   for q in [-.29,0,.29]:B.box(u+dd+q,5.292,Floor+1.9,.026,.06,1.48,'lattice')
 for side in (-1,1):
  B.strip([(u+side*1.21,6.10,Floor+3.84),(u+side*.97,6.10,Floor+3.93),(u+side*.49,6.10,Floor+3.99),(u+side*.29,6.10,Floor+4.24)],.12,.10,'woodlight',1)
B.emit('Tongiljeon_exterior_opaque_bays_and_beams',osm_source='712571649')
def roofgeo(u0,v0,ww,dd,z0,rr,detail=True):
 skin=Batch();tile=Batch();rim=Batch()
 def edge(t):return ww/2*(1-.39*t**1.13)
 def level(t,q):return z0+rr*(.22*t+.78*t**1.63)+.48*abs(q)**5*(1-t)+.19*abs(q)**8*t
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
  rim.strip([(u,v*.998+v0*.002,z-.13) for u,v,z in eave],.32,.15,'timber',1)
  if detail:
   for i in range(39):
    q=(2*i/38-1)*.99;u,v,z=P(0,q,sg)
    rim.box(u,v-sg*.16,z-.25,.108,.38,.16,'woodlight')
 for side in (-1,1):
  z=level(1,side)
  rim.box(u0+side*edge(1),v0,z+.19,.26,.45,.42,'cap')
 rim.strip([(u0+edge(1)*(2*i/32-1),v0,level(1,2*i/32-1)+.16) for i in range(33)],.39,.30,'cap',1)
 return skin,tile,rim

roof=roofgeo(0,.05,24.2,18.2,Floor+5.03,3.17)
for b,n in zip(roof,['curved_hall_roof_skin','individual_tile_ribs','hip_and_ridge_eaves']):b.emit('Tongiljeon_main_'+n)
# Public name board from the civic photograph, without reproducing photo or photograph-specific glyph shapes.
B=Batch()
B.box(0,6.55,Floor+3.85,2.62,.18,.86,'timber')
B.box(0,6.661,Floor+3.85,2.41,.071,.69,'plate')
B.emit('Tongiljeon_exterior_name_board')
if a.plaque_font and a.plaque_font.is_file():
 fnt=bpy.data.fonts.load(str(a.plaque_font.resolve()))
 cu=bpy.data.curves.new('統一殿','FONT');cu.body='統一殿';cu.font=fnt;cu.align_x='CENTER';cu.align_y='CENTER';cu.extrude=.013;cu.resolution_u=4;cu.size=1.15
 o=bpy.data.objects.new('Tongiljeon_board_relief_glyphs',cu);bpy.context.collection.objects.link(o);o.parent=root
 a0,b0=e_n(0,6.714)
 # Up is world Z; board normal points toward the forecourt, local letter right points north.
 o.matrix_basis=Matrix((( -S,0,C,a0*.001),(C,0,S,b0*.001),(0,1,0,(Floor+3.86-Z)*.001),(0,0,0,1)))@Matrix.Scale(.001,4)
 cu.materials.append(mat['glyph'])
 bpy.context.view_layer.objects.active=o;o.select_set(True);bpy.ops.object.convert(target='MESH');o.select_set(False)
# Short open faces of the galleries read in the city photograph; the rest is out of scope.
B=Batch();gRs=3.0
for sgn in [-1,1]:
 u=sgn*24.9;z=F+.29
 B.box(u,5.1,z-.12,4.63,27,.24,'granitevein')
 for i in range(11):
  v=-7.5+i*2.52;B.cylinder(u-sgn*1.80,v,z,2.39,.18,.14,'woodlight',10)
  B.box(u-sgn*1.80,v,z+2.27,.39,.59,.31,'timber')
 B.box(u+sgn*2.03,5.1,z+1.0,.34,26.7,2.08,'wallbuff')
 B.box(u-sgn*1.80,5.1,z+2.6,.23,26.8,.22,'timber')
 # Operate in swapped U/V axes for the side roofs.
 for idx,rb in enumerate(roofgeo(5.1,u,27.7,5.2,z+2.67,1.06,False)):
  rb.verts=[(v,_u,zz) for _u,v,zz in rb.verts]
  rb.faces=[tuple(reversed(q)) for q in rb.faces]
  rb.emit(f'Tongiljeon_gallery_{sgn:+d}_roof_{idx}',osm_public_gallery='712571654')
 B.box(sgn*17.0,-12.1,z+1.08,13.8,1.03,2.12,'wallbuff')
 for i in range(6):
  p=sgn*(10.5+i*2.5);B.cylinder(p,-10.25,z,2.34,.18,.14,'woodlight',10)
 for idx,rb in enumerate(roofgeo(sgn*17.2,-11.6,15.1,4.17,z+2.62,.98,False)):
  rb.emit(f'Tongiljeon_gallery_{sgn:+d}_return_roof_{idx}',osm_public_gallery='712571654')
B.emit('Tongiljeon_partial_courtyard_gallery_columns',osm_public_gallery='712571654')
# Mapped outside view's short forecourt stone axis; no visitor routing.
B=Batch()
for j in range(24):
 v=10.65+j*.68
 for i in range(6):
  u=(i-2.5)*.56+(j%2)*.016
  z=tgrade(v)
  B.box(u,v,z+.03,.548,.665,.075,rnd.choice(['granite','granitevein','stonewarm','stonecool']))
for sgn in [-1,1]:
 for j in range(14):
  v=11.0+j*1.14;z=tgrade(v)
  B.box(sgn*1.76,v,z+.039,.131,1.115,.087,'graniteedge')
B.emit('Tongiljeon_forecourt_granite_paving',osm_axis='712571648')
bpy.context.preferences.filepaths.save_version=0;bpy.context.scene.unit_settings.system='METRIC';bpy.context.scene.unit_settings.scale_length=1000
bpy.ops.wm.save_as_mainfile(filepath=str((a.out/f'{A}.blend').resolve()),compress=True)
bpy.ops.export_scene.gltf(filepath=str((a.out/f'{A}.glb').resolve()),export_extras=True)
out={'focusNode':root.name,'centerXYM':[X,Y],'visualBaseM': Z,'terraceGradeM':F,'stereobateTopM':Floor,'roofCrestM':Floor+8.57,'meshCount':len(root.children),
 'insetNode':'Tongiljeon_DSM_PhysicalInset','terrainCutKm':[(X+x0)*.001,-(Y+y1)*.001,(X+x1)*.001,-(Y+y0)*.001],
 'perimeterProbeM':[[X+e,Y+n,dsm(X+e,Y+n)] for e,n in [(x0,0),(0,y0),(x1,0),(0,y1)]],
 'samplesInside':[[X+e,Y+n,terrain(e,n)] for e,n in [(0,0),(15,-3),(25,-5),(35,-9)]]}
(a.out/f'{A}-metrics.json').write_text(json.dumps(out,indent=2)+'\n')
