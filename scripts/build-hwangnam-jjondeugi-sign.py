"""Replace the sign details on the original, untouched Hwangnam Jjondeugi storefront."""
import argparse,json,math,random,sys
from pathlib import Path
import bpy
from mathutils import Matrix,Quaternion,Vector,noise
A='hwangnam-jjondeugi-sign'
p=argparse.ArgumentParser(description=__doc__)
for k in ('font','out'):p.add_argument('--'+k,type=Path,required=True)
params=p.parse_args(sys.argv[sys.argv.index('--')+1:]);params.out.mkdir(parents=True,exist_ok=True)
d=json.loads((Path(__file__).resolve().parents[1]/'data'/f'{A}.json').read_text())
bpy.ops.wm.read_factory_settings(use_empty=True)
C=Matrix.Rotation(math.pi/2,4,'X')
old=d['rootQuaternion'];q=Quaternion((old[3],*old[:3]))
tm=Matrix.Translation(Vector(d['rootTranslation']))@q.to_matrix().to_4x4()@Matrix.Scale(d['rootScale'][0],4)
world=C@tm@C.inverted()
root=bpy.data.objects.new(d['patchNode'],None);bpy.context.collection.objects.link(root);root.matrix_world=world
root['paired_original']=d['targetNode'];root['public_address']=d['address'];root['osm_way']=str(d['osmWay']);root['scene_scope']='right service bay sign channel only'
root['source_variant']='KTO front + 2026 February detail + 2026 June street crop';root['no_logo_or_interiors']=True
mats={}
tab={
 'rail':((.122,.126,.124),.74,.21),'rail_edge':((.184,.185,.166),.58,.33),
 'flat_screw':((.239,.242,.230),.47,.42),'mount_dark':((.035,.031,.028),.72,.25),
 'frame_chamfer':((.052,.046,.041),.59,.20),'letter_face':((.86,.88,.86),.38,.09),
 'warm_light':((.86,.600,.235),.68,.03),'rail_warm_edge':((.222,.181,.124),.81,.09)}
for k,(rgb,rough,metal) in tab.items():
 m=bpy.data.materials.new(k);m.diffuse_color=(*rgb,1);m.use_nodes=True
 s=m.node_tree.nodes['Principled BSDF'];s.inputs['Base Color'].default_value=(*rgb,1)
 s.inputs['Roughness'].default_value=rough;s.inputs['Metallic'].default_value=metal
 if k in ('warm_light','letter_face'):
  s.inputs['Emission Color'].default_value=(*rgb,1)
  s.inputs['Emission Strength'].default_value=.39 if k=='warm_light' else .33
 mats[k]=m
class Batch:
 def __init__(self):self.v=[];self.f=[];self.m=[]
 def add(self,v,f,k):
  n=len(self.v);self.v.extend(v)
  for r in f:self.f.append(tuple(n+i for i in r));self.m.append(k)
 def box(self,x0,x1,y0,y1,z0,z1,k):
  if min(x1-x0,y1-y0,z1-z0)<.0002:return
  v=[(x,y,z)for y in (y0,y1)for x,z in [(x0,z0),(x1,z0),(x1,z1),(x0,z1)]]
  self.add(v,[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],k)
 def pin(self,x,y,z,r,t,k):
  N=13;pts=[(x+r*math.cos(j*math.tau/N),y+d,z+r*math.sin(j*math.tau/N))for d in(0,t)for j in range(N)]
  tris=[tuple(range(N)),tuple(reversed(range(N,2*N)))]+[(j,j+N,(j+1)%N+N,(j+1)%N) for j in range(N)]
  self.add(pts,tris,k)
 def emit(self,name,**extras):
  me=bpy.data.meshes.new(name);me.from_pydata(self.v,[],self.f);me.update()
  ob=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(ob);ob.parent=root
  mm=list(dict.fromkeys(self.m));[me.materials.append(mats[k])for k in mm]
  for p,k in zip(me.polygons,self.m):p.material_index=mm.index(k)
  for k,v in extras.items():ob[k]=v
  return ob
# 2026 relief: the dark part is a low thin metal channel underneath the five characters,
# NOT a billboard up to the fascia. No original promotional artwork is embedded.
Support=Batch();Rails=Batch();Strip=Batch()
Rails.box(.154,3.459,-.139,-.064,2.517,2.620,'rail')
Rails.box(.151,3.465,-.143,-.062,2.613,2.629,'rail_edge')
Rails.box(.158,3.464,-.145,-.063,2.514,2.526,'rail_warm_edge')
for x in [.239,.749,1.313,1.797,2.265,2.759,3.299]:
 Support.pin(x,-.148,2.569,.013,.011,'flat_screw')
for x in [.185,3.421]:
 Support.box(x-.023,x+.024,-.142,-.071,2.539,2.638,'mount_dark')
# Warm under-eave quality is a shallow fixture hinted by 2026 night image; not a new roof or beam.
Strip.box(.175,3.440,-.326,-.290,2.898,2.911,'mount_dark')
Strip.box(.178,3.437,-.329,-.324,2.896,2.906,'warm_light')
Rails.emit('JjondeugiSign_Low_Charcoal_Mounting_Channel',not_whole_signboard=True)
Support.emit('JjondeugiSign_Exterior_Channel_Fasteners')
Strip.emit('JjondeugiSign_Warm_Eave_Light_Strip',emissive_surface_only=True)
ft=bpy.data.fonts.load(str(params.font.resolve()))
def make_char(ch,u,center,dy,target_h,mat,k,kind):
 # Each letter is converted to its own mesh. Use a scaled repeat from one font outline for the casing
 # instead of curve offset: large Hangul strokes can self-intersect with an offset.
 c=bpy.data.curves.new(k,'FONT');c.body=ch;c.font=ft;c.size=1.0;c.align_x='CENTER';c.align_y='CENTER'
 c.extrude=.027 if kind=='housing' else .009;c.bevel_depth=.013 if kind=='housing' else .003; c.bevel_resolution=1;c.resolution_u=5
 c.materials.append(mats[mat]);o=bpy.data.objects.new(k,c);bpy.context.collection.objects.link(o)
 bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o;bpy.ops.object.convert(target='MESH');o.select_set(False)
 P=[v.co for v in o.data.vertices];xmin=min(v.x for v in P);xmax=max(v.x for v in P);ymin=min(v.y for v in P);ymax=max(v.y for v in P)
 a=(xmin+xmax)*.5;b=(ymin+ymax)*.5;s=target_h/(ymax-ymin)
 for v in P:v.x=(v.x-a)*s;v.y=(v.y-b)*s;v.z*=.62
 o.parent=root;o.rotation_euler.x=math.pi/2;o.location=(u,dy,center)
 o['plain_surface_text']=ch;o['part']=kind
for i,(ch,u) in enumerate(zip('황남쫀드기',[1.449,1.846,2.244,2.644,3.044]),1):
 make_char(ch,u,2.730,-.157,.323,'frame_chamfer',f'JjondeugiSign_{i:02d}_Outer_Channel','housing')
 make_char(ch,u,2.730,-.184,.265,'letter_face',f'JjondeugiSign_{i:02d}_White_Face','face')
bpy.context.scene.unit_settings.system='METRIC';bpy.context.scene.unit_settings.scale_length=1000
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str((params.out/f'{A}.blend').resolve()),compress=True)
bpy.ops.export_scene.gltf(filepath=str((params.out/f'{A}.glb').resolve()),export_extras=True)
