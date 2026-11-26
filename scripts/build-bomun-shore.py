"""Locally expose the already-exported lake, no added water and no bathymetry claim."""
import bpy,sys,os,json,math
from pathlib import Path
from mathutils import Vector
sys.path.insert(0,os.environ['BLENDER_VENDOR'])
from shapely import constrained_delaunay_triangles
from shapely.geometry import Polygon,Point,box
from shapely.ops import unary_union
root=Path.cwd();R=json.loads((root/'data/bomun-north-shore-terrain.json').read_text());D=json.loads((root/'data/bomun-north-shore.odbl.json').read_text())
G,W=(next(v for k,v in R.items() if key in k) for key in ('DSM','28419792'))
z0=D['surfaceZ'];a,b,c,d=D['cut'];X,Y,Z=6010,1830,z0
allowed=unary_union([Polygon(q['outer'],q['holes']) for q in D['allowed']]);rect=box(a,b,c,d)
P=[Polygon([G['v'][i][:2] for i in f]) for f in G['f']]
def factors(x,y,i):
 q,r,s=[G['v'][k] for k in G['f'][i]];u=(r[0]-q[0],r[1]-q[1]);v=(s[0]-q[0],s[1]-q[1]);w=(x-q[0],y-q[1]);det=u[0]*v[1]-u[1]*v[0];e=(w[0]*v[1]-w[1]*v[0])/det;f=(u[0]*w[1]-u[1]*w[0])/det
 return 1-e-f,e,f
def linear(attr,i,x,y):
 f=factors(x,y,i);q=[G[attr][k] for k in G['f'][i]]
 return tuple(sum(a*b for a,b in zip(f,j)) for j in zip(*q))
def smooth(x):x=max(0,min(1,x));return x*x*(3-2*x)
def depth(k,x,y,z):
 p=Point(x,y)
 if not allowed.covers(p) or z<z0-.28:return z,0
 edge=allowed.boundary.distance(p);nd=d-20+22*math.sin(math.pi*(x-a)/(c-a))**1.4
 t=smooth(edge/5.5)*smooth((x-a)/37)*smooth((nd-y)/36)*smooth((y-b)/17)*smooth((c-x)/20)
 return z+(z0-.28-z)*t,t
bpy.ops.wm.read_factory_settings(use_empty=True)
def group(n):
 o=bpy.data.collections.new(n);bpy.context.scene.collection.children.link(o);return o
C=group('01 새 보문호 지표 접합 · 배포');Q=group('02 원 지표와 물 · Cycles 검수 전용')
parent=bpy.data.objects.new('BomunNorthShore_WorldAnchor',None);C.objects.link(parent);parent.location=(X/1000,Y/1000,Z/1000);parent['original_water_display_metres']=z0;parent['not_bathymetry']=True
def mat(n,rough):
 r=bpy.data.materials.new(n);r.use_nodes=True;s=r.node_tree.nodes.get('Principled BSDF');s.inputs['Roughness'].default_value=rough
 c=r.node_tree.nodes.new('ShaderNodeVertexColor');c.layer_name='Col';r.node_tree.links.new(c.outputs['Color'],s.inputs['Base Color'])
 return r
earth=mat('표고·경계 시각화 · 기존 색 그대로',.87)
lakeM=mat('검수용 원 보문호 수면',.49)
def make(n,v,f,rgb,g,m,nn=None):
 q=bpy.data.meshes.new(n);q.from_pydata([((x-X)/1000,(y-Y)/1000,(z-Z)/1000) for x,y,z in v],[],f);q.update();q.materials.append(m)
 col=q.color_attributes.new(name='Col',domain='POINT',type='FLOAT_COLOR')
 for a0,r0 in zip(col.data,rgb):a0.color=(*r0,1)
 for p in q.polygons:p.use_smooth=True
 if nn is not None:q.normals_split_custom_set_from_vertices(nn)
 o=bpy.data.objects.new(n,q);g.objects.link(o);o.parent=parent
 return o
def polys(q):return [p for p in getattr(q,'geoms',[q]) if p.geom_type=='Polygon' and p.area>1e-8]
v=[];f=[];cols=[];ns=[];index={};maxDiff=0;maxGuard=0
def vertex(x,y,i):
 global maxDiff
 x=round(x,6);y=round(y,6);q=(x,y)
 if q in index:return index[q]
 old=linear('v',i,x,y)[2];new,weight=depth(i,x,y,old)
 original=Vector(linear('normals',i,x,y)).normalized()
 if weight>.0001:
  h=.07
  dx=(depth(i,x+h,y,linear('v',i,x+h,y)[2])[0]-depth(i,x-h,y,linear('v',i,x-h,y)[2])[0])/(h*2)
  dy=(depth(i,x,y+h,linear('v',i,x,y+h)[2])[0]-depth(i,x,y-h,linear('v',i,x,y-h)[2])[0])/(h*2)
  revised=Vector((-dx,-dy,1)).normalized(); normal=original.lerp(revised,smooth(weight*4)).normalized()
 else:normal=original
 index[q]=len(v);v.append((x,y,new));cols.append(linear('rgb',i,x,y));ns.append(tuple(normal));maxDiff=max(maxDiff,old-new)
 return index[q]
for i,T in enumerate(P):
 for s in polys(T.intersection(rect)):
  u0,v0,u1,v1=s.bounds
  step=1.05
  for u in range(math.floor(u0/step),math.ceil(u1/step)):
   for vv in range(math.floor(v0/step),math.ceil(v1/step)):
    local=s.intersection(box(u*step,vv*step,(u+1)*step,(vv+1)*step))
    if local.is_empty:continue
    pack=[local] if allowed.covers(local) or allowed.disjoint(local) else [local.intersection(allowed),local.difference(allowed)]
    for e in [p for q in pack for p in polys(q)]:
     for T2 in constrained_delaunay_triangles(e).geoms:
      coords=list(T2.exterior.coords)[:-1]
      if not T2.exterior.is_ccw:coords.reverse()
      k=[vertex(x,y,i) for x,y in coords]
      if len(set(k))==3:f.append(k)
new=make('Terrain_BomunNorthShore_Reconciled',v,f,cols,C,earth,ns)
new['xmin_xmax_ymin_ymax_display_metres']=[a,c,b,d]
# Reference only — same original terrain beyond the rectangle and same original flat lake, without a cloned export.
QA=box(5750,1528,6400,2180)
def renderOrig(n,keep):
 vt=[];ft=[];ct=[];nt=[]
 for i,T in enumerate(P):
  for s in polys(T.intersection(QA).intersection(keep)):
   for T2 in constrained_delaunay_triangles(s).geoms:
    pts=list(T2.exterior.coords)[:-1]
    if not T2.exterior.is_ccw:pts.reverse()
    ii=len(vt);ft.append((ii,ii+1,ii+2))
    for x,y in pts:
      vt.append(linear('v',i,x,y));ct.append(linear('rgb',i,x,y));nt.append(linear('normals',i,x,y))
 return make(n,vt,ft,ct,Q,earth,nt)
original=renderOrig('검수 전용 원 DEM 전체',QA);original.hide_render=True;original.hide_viewport=True
rim=renderOrig('검수 전용 원 DEM 바깥 경계',QA.difference(rect))
wl=unary_union([Polygon([W['v'][k][:2] for k in f]) for f in W['f']]).intersection(QA)
wv=[];wf=[]
for s in polys(wl):
 for T2 in constrained_delaunay_triangles(s).geoms:
  pts=list(T2.exterior.coords)[:-1]
  if not T2.exterior.is_ccw:pts.reverse()
  i=len(wv);wv.extend((x,y,z0) for x,y in pts);wf.append((i,i+1,i+2))
make('검수 전용 원 보문호 수면',wv,wf,[(.038,.137,.163)]*len(wv),Q,lakeM,[(0,0,1)]*len(wv))
O=Path(os.environ.get('BOMUN_OUTPUT',root/'models'));O.mkdir(exist_ok=True,parents=True);bpy.ops.object.select_all(action='DESELECT');new.select_set(True);parent.select_set(True);bpy.context.view_layer.objects.active=parent
bpy.ops.export_scene.gltf(filepath=str(O/'bomun-north-shore.raw.glb'),export_format='GLB',use_selection=True,export_vertex_color='MATERIAL',export_yup=True,export_extras=True)
(O/'bomun-north-shore-metrics.json').write_text(json.dumps(dict(vertices=len(v),triangles=len(f),maxLocalDisplayLowering=maxDiff),indent=2)+'\n')
S=bpy.context.scene;S.render.engine='CYCLES';S.cycles.samples=20;S.cycles.use_denoising=False;S.render.image_settings.file_format='JPEG';S.render.image_settings.quality=93;S.render.resolution_x=1140;S.render.resolution_y=715
S.world=bpy.data.worlds.new('보문호 주광');S.world.use_nodes=True;a0=S.world.node_tree.nodes.get('Background');a0.inputs[0].default_value=(.58,.69,.87,1);a0.inputs[1].default_value=.48
l=bpy.data.lights.new('늦은 오후 사광','SUN');l.energy=2.6;l.angle=.12;o=bpy.data.objects.new(l.name,l);Q.objects.link(o);o.rotation_euler=Vector((.51,.63,-.54)).to_track_quat('-Z','Y').to_euler()
def cam(n,a,b,l):
 c=bpy.data.cameras.new(n);c.clip_start=.00018;c.clip_end=5;c.lens=l;ob=bpy.data.objects.new(n,c);Q.objects.link(ob);ob.location=Vector(a)*.001;ob.rotation_euler=(Vector(b)*.001-ob.location).to_track_quat('-Z','Y').to_euler();return ob
wide=cam('북안 정합 전후 같은 조망',(5895,1765,282),(5996,1830,195),36)
low=cam('기존 수면과 접지의 낮은 조망',(5920,1792,224),(6038,1844,194),32)
S.camera=wide;bpy.ops.wm.save_as_mainfile(filepath=str(O/'bomun-north-shore.blend'),compress=True)
if '--render' in sys.argv:
 for n,view,old in [('before',wide,True),('after',wide,False),('low',low,False)]:
  original.hide_render=not old;new.hide_render=old;rim.hide_render=old;S.camera=view;S.render.filepath=str(O/('bomun-north-shore-'+n+'.jpg'));bpy.ops.render.render(write_still=True)
