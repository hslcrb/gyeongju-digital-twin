"""Visible public stone front only; registered to current rendered mound/terrain."""
import bpy,math,sys,json,random
from pathlib import Path
from mathutils import Matrix,Vector
from mathutils.bvhtree import BVHTree
D,city,mounds,out,font=map(Path,sys.argv[sys.argv.index('--')+1:]);D=json.loads(D.read_text());out.mkdir(exist_ok=True,parents=True)
bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene
x,y=D['center'];ang=D['yaw'];cs,sn=math.cos(ang),math.sin(ang);W=D['visibleWidthEstimateM'];H=2.67;S=W/2
def xy(a,b):return x+cs*a-sn*b,y+sn*a+cs*b
def ingest(path):
 prior=set(scene.objects);bpy.ops.import_scene.gltf(filepath=str(path));return set(scene.objects)-prior
T=ingest(city); M=ingest(mounds)
def lookup(values,keep):
 vv=[];ff=[]
 for o in values:
  if o.type!='MESH' or not keep(o):continue
  n=len(vv);vv.extend((o.matrix_world@v.co)*1000 for v in o.data.vertices)
  ff.extend(tuple(n+i for i in p.vertices) for p in o.data.polygons)
 if not ff:raise ValueError('Missing context triangles')
 return BVHTree.FromPolygons(vv,ff)
ground=lookup(T,lambda q:q.name.startswith('terrain') or q.parent and q.parent.name.startswith('terrain'))
mound=lookup(M,lambda q:q.name.startswith('cheonmachong') or q.parent and q.parent.name.startswith('cheonmachong'))
def sample(tree,a,b):
 u,v=xy(a,b);h=tree.ray_cast((u,v,800),(0,0,-1),1000)[0];return None if h is None else h.z
G=lambda a,b: sample(ground,a,b)
base=max(G(-S,0),G(S,0),G(0,0))+.081
print('GRADE',base,[(j,sample(mound,0,j),G(0,j)) for j in [-2,-1,0,.5,1,2,3,4]])
# The model doesn't guess a tunnel; the opaque shadow inserts stop behind the public face.
# Fit a shallow roof header into the mound, but never remove mound or path geometry.
for q in T|M:
 if q.type=='MESH':
  q.hide_render=q in T and not q.name.startswith('terrain')
C=bpy.data.collections.new('01 · 천마총 공개 석재 입면');scene.collection.children.link(C)
def material(n,r):
 m=bpy.data.materials.new(n);m.use_nodes=True;m.diffuse_color=(*r,1);b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*r,1);b.inputs['Roughness'].default_value=.86;return m
stone=[material('Granite '+str(i),c) for i,c in enumerate([( .41,.416,.391),(.34,.357,.33),(.47,.475,.449),(.32,.332,.309)])]
joint=material('Recess shadow',(.19,.192,.18));ink=material('Stone carved inscription',(.034,.034,.029))
black=material('Opaque exterior shadow abstraction',(.012,.014,.012));brick=[material('Apron slab '+str(i),r) for i,r in enumerate([(.183,.185,.174),(.218,.22,.209),(.20,.199,.184)])]
record=[]
def mesh(n,v,f,mat):
 m=bpy.data.meshes.new(n);m.from_pydata(v,[],f);m.update();o=bpy.data.objects.new(n,m);C.objects.link(o);m.materials.append(mat);record.append(o);return o
def world(a,b,h):
 xx,yy=xy(a,b);return (xx*.001,yy*.001,(base+h)*.001)
parts={}
def box(name,l,r,a,b,low,high,mat):
 key=(name,mat.name);vv,ff,mm=parts.setdefault(key,([],[],mat));i=len(vv)
 vv.extend(world(u,v,w) for w in [low,high] for u,v in [(l,a),(r,a),(r,b),(l,b)])
 ff.extend(tuple(i+k for k in q) for q in [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
for center,w in [(-S+.23,.46),(0,.315),(S-.23,.46)]:
 for j in range(3):
  stride=(H-.49)/3;q=j*stride
  box('Cheonmachong_Granite_Jambs_And_Central_Post',center-w/2,center+w/2,-.04,1.30,q-(.085 if j==0 else 0),q+stride-.003,stone[(j+int(center>0))%4])
box('Cheonmachong_Lintel_Granite',-S,S,-.075,1.75,H-.51,H,stone[0])
box('Cheonmachong_Threshold',-S,S,-.34,1.54,-.075,.014,joint)
for left,right in [(-S+.47,-.157),(.157,S-.47)]:
 box('Cheonmachong_Solid_No_Interior_Traversal',left,right,1.15,1.53,.014,H-.50,black)
 box('Cheonmachong_Deep_Reveal',left+.018,right-.018,.35,1.52,H-.64,H-.51,joint)
 # Subtle warm/dark peripheral reveal visible in the photo, no inferred interior.
 for v in [left+.011,right-.040]:
  box('Cheonmachong_Dark_Reveal_Strips',v,v+.028,-.024,.44,.01,H-.52,joint)
for j,ch in enumerate('天馬塚'):
 a=(j-1)*1.38
 box('Cheonmachong_Three_Inscription_Plaques',a-.245,a+.245,-.105,-.071,H-.445,H-.043,stone[2])
 txt=bpy.data.curves.new('Inscription '+ch,'FONT');txt.body=ch;txt.font=bpy.data.fonts.load(str(font));txt.align_x='CENTER';txt.align_y='CENTER';txt.size=.415*.001;txt.extrude=.000001;txt.resolution_u=4
 o=bpy.data.objects.new('Cheonmachong_Plaque_'+ch,txt);C.objects.link(o)
 o.location=world(a,-.109,H-.23);o.rotation_euler=(math.pi/2,0,ang)
 txt.materials.append(ink);bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o;bpy.ops.object.convert(target='MESH');record.append(o)
# Photo-visible dark stone paving outside only. Fade into actual ground on
# three outer edges by running slab bases below ground and limiting its depth.
R=random.Random(36)
slabs={}
for j in range(5):
 t0=-2.0+j*.40;t1=t0+.394
 for i in range(12):
  mix=(j+.25)/5;w=S+.22*(1-mix);l=-w+2*w*i/12;r=l+2*w/12-.008
  k=(j+i+R.randrange(3))%3;v,f=slabs.setdefault(k,([],[]));idx=len(v)
  for a,b in [(l,t0),(r,t0),(r,t1),(l,t1)]:
   z=max(G(a,b)-base+.038, t1*.031+.007 if b>-.8 else G(a,b)-base+.038)
   v.append(world(a,b,z))
  f.append(tuple(idx+i for i in range(4)))
for k,(v,f) in slabs.items():mesh('Cheonmachong_Photo_Stone_Apron_'+str(k),v,f,brick[k])
for (name,_),(v,f,mt) in parts.items():mesh(name,v,f,mt)
for o in record:o['scope']=D['scope']
# Editable standalone scene contains only new geometry.
bpy.ops.object.select_all(action='DESELECT')
for o in record:o.select_set(True)
bpy.ops.export_scene.gltf(filepath=str(out/'cheonmachong-portal-raw.glb'),export_format='GLB',use_selection=True,export_extras=True)
# Store independent native asset before rendering the shared public context.
for o in T|M:bpy.data.objects.remove(o,do_unlink=True)
bpy.ops.wm.save_as_mainfile(filepath=str(out/'cheonmachong-portal.blend'),compress=True)
T=ingest(city);M=ingest(mounds)
# Display current city terrain and all current Daereungwon meshes, not stale city blocks behind mound.
for q in T:
 if q.type=='MESH':q.hide_render=not (q.name.startswith('terrain') or q.parent and q.parent.name.startswith('terrain'))
scene.world=bpy.data.worlds.new('Clear cloud daylight');scene.world.use_nodes=True
scene.world.node_tree.nodes['Background'].inputs[0].default_value=(.58,.70,.84,1);scene.world.node_tree.nodes['Background'].inputs[1].default_value=.70
bpy.ops.object.light_add(type='SUN');sun=bpy.context.object;sun.rotation_euler=(.45,-.42,-.40);sun.data.energy=2.25;sun.data.angle=.17
bpy.ops.object.camera_add();cam=bpy.context.object;scene.camera=cam
cam.location=world(.35,-14.7,2.38);cam.rotation_euler=(Vector(world(0,1.1,2.8))-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.clip_start=.00009;cam.data.clip_end=1;cam.data.lens=32
scene.render.engine='CYCLES';scene.cycles.samples=22;scene.cycles.use_denoising=False;scene.render.resolution_x=1100;scene.render.resolution_y=676;scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=92
for label in ['before','after']:
 for o in record:o.hide_render=label=='before'
 scene.render.filepath=str(out/('cheonmachong-portal-'+label+'.jpg'));bpy.ops.render.render(write_still=True)
(out/'cheonmachong-portal-metrics.json').write_text(json.dumps(dict(center=D['center'],yaw=ang,width=W,heightVisualEstimate=H,currentTerrainM=base,facadeDepth=1.75,approachDepth=2.0,meshCount=len(record),internalAreaMade=False),indent=2)+'\n')
