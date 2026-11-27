"""Make only the trace-constrained Songdaemal rocks and attached sea wash."""
import bpy,sys,os,math,json,runpy
from pathlib import Path
from mathutils import Vector
if 'BLENDER_VENDOR' in os.environ:sys.path.insert(0,os.environ['BLENDER_VENDOR'])
from shapely.geometry import Polygon,box
from shapely.ops import unary_union
ROOT=Path(__file__).resolve().parent.parent
kit=runpy.run_path(str(Path(__file__).with_name('intertidal-rock-kit.py')))
args=sys.argv[sys.argv.index('--')+1:]
data,host,output=map(Path,args[:3]);output.mkdir(parents=True,exist_ok=True)
D=json.loads(data.read_text());X,Y=27125,-2810
K=111320*math.cos(math.radians(35.832))
def project(p):return (K*(p[0]-129.211),111132*(p[1]-35.832))
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(host.resolve()))
src=list(bpy.context.scene.objects)
bpy.context.view_layer.update()
rocks=[];sea=[]
for o in src:
 if o.type!='MESH' or not ('DSM' in o.name or o.name.startswith('동해')):continue
 V=[(o.matrix_world@v.co)*1000 for v in o.data.vertices]
 o.data.calc_loop_triangles()
 for f in o.data.loop_triangles:
  p=[V[i] for i in f.vertices]
  if o.name.startswith('동해'):
   if max(v.x for v in p)>27070 and min(v.x for v in p)<27190 and max(v.y for v in p)>-2880 and min(v.y for v in p)<-2750:
    q=Polygon([(v.x,v.y) for v in p]);sea.append(q) if q.area>1e-8 else None
  else:rocks.append(p)
from mathutils.bvhtree import BVHTree
H=BVHTree.FromPolygons([x for t in rocks for x in t],[(i,i+1,i+2) for i in range(0,len(rocks)*3,3)],all_triangles=True)
def ground(x,y):
 hit,*_=H.ray_cast((x,y,1000),(0,0,-1),1200)
 return hit.z if hit is not None else None
assert sea
ocean=unary_union(sea)
mat=bpy.data.materials.new('RockCoast_Patina');mat.use_nodes=True
water=bpy.data.materials.new('Sea_RockCoast_Shore');water.use_nodes=True
for m in [mat,water]:
 N=m.node_tree.nodes;L=m.node_tree.links; p=N.get('Principled BSDF')
 c=N.new('ShaderNodeVertexColor');c.layer_name='Col';L.new(c.outputs['Color'],p.inputs['Base Color'])
 p.inputs['Roughness'].default_value=.84 if m==mat else .32
 if m==water:
  p.inputs['IOR'].default_value=1.333;p.inputs['Alpha'].default_value=.72
 else:
  noise=N.new('ShaderNodeTexNoise');coord=N.new('ShaderNodeTexCoord');bump=N.new('ShaderNodeBump')
  noise.inputs['Scale'].default_value=12500;bump.inputs['Strength'].default_value=.30;bump.inputs['Distance'].default_value=.00003
  L.new(coord.outputs['Object'],noise.inputs['Vector']);L.new(noise.outputs['Fac'],bump.inputs['Height']);L.new(bump.outputs['Normal'],p.inputs['Normal'])
S=bpy.context.scene;C=bpy.data.collections.new('송대말 · 해안 암반과 바다 접촉층');S.collection.children.link(C)
out=[]
def mesh(name,v,f,col,ma,smooth=False):
 me=bpy.data.meshes.new(name);me.from_pydata([((x-X)*.001,(y-Y)*.001,z*.001) for x,y,z in v],[],f);me.update()
 assert not me.validate()
 co=me.color_attributes.new(name='Col',type='FLOAT_COLOR',domain='POINT')
 for a,b in zip(co.data,col):a.color=(*b,1)
 for p in me.polygons:p.use_smooth=smooth
 o=bpy.data.objects.new(name,me);C.objects.link(o);o.location=(X*.001,Y*.001,0);me.materials.append(ma);out.append(o)
 o['survey_scope']='Mapped outline + visual approximation; no surveyed bathymetry'
 return o
P=[]; metrics={}
for i,r in enumerate(D['rockTraces']):
 g=Polygon([project(p) for p in r['outlineLonLat']]);assert g.is_valid
 P.append(g);v,f,c=kit['rock'](g,r['reliefModelM'],ground,seed=i*.775+1,dry=i==0)
 mesh('RockCoast_Intertidal_'+str(i)+'_'+r['id'],v,f,c,mat)
 metrics[r['id']]=dict(vertices=len(v),faces=len(f),area=g.area,minimum=min(p[2] for p in v),maximum=max(p[2] for p in v))
v,f,c=kit['wash'](ocean,unary_union(P[1:]))
mesh('동해_수평면_자연해안_송대말_암반접촉',v,f,c,water,True)
metrics['wash']=dict(vertices=len(v),faces=len(f),position='Gampo owner ocean polygon only',displayPlaneM=.18)
for o in src:bpy.data.objects.remove(o,do_unlink=True)
bpy.ops.object.select_all(action='DESELECT')
for o in out:o.select_set(True)
bpy.context.view_layer.objects.active=out[0]
bpy.ops.export_scene.gltf(filepath=str(output/'songdaemal-rock-shore.raw.glb'),export_format='GLB',use_selection=True,export_vertex_color='MATERIAL',export_extras=True)
# Native Blender previews read the same mesh, but do not display the packed
# red distance channel as literal red water.
n=water.node_tree.nodes.get('Principled BSDF');L=water.node_tree.links
for link in list(n.inputs['Base Color'].links):L.remove(link)
n.inputs['Base Color'].default_value=(.034,.185,.204,1)
for link in list(n.inputs['Alpha'].links):L.remove(link)
n.inputs['Alpha'].default_value=.57
bpy.ops.wm.save_as_mainfile(filepath=str(output/'songdaemal-rock-shore.blend'),compress=True)
(output/'songdaemal-rock-shore-metrics.json').write_text(json.dumps(metrics,ensure_ascii=False,indent=2)+'\n')
