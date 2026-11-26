"""Actual z19 observed paint against two exact pre-existing triangle height states."""
import bpy,sys,math,json,os
from pathlib import Path
from mathutils import Vector
sys.path.insert(0,os.environ['BLENDER_VENDOR'])
from shapely import constrained_delaunay_triangles
from shapely.geometry import Polygon,Point,box
from shapely.ops import unary_union
D,R,O=map(Path,sys.argv[sys.argv.index('--')+1:sys.argv.index('--')+4]);D=json.loads(D.read_text())
bpy.ops.wm.read_factory_settings(use_empty=True)
def col(n):
 c=bpy.data.collections.new(n);bpy.context.scene.collection.children.link(c);return c
C=col('01 현재 노면 두 상태 · 실제 흰 페인트');Ctx=col('02 원 노면·터미널 주변 검수 사본 (GLB 제외)')
X,Y=D['origin']
root=bpy.data.objects.new('terminal-gangbyeon-crossing-focus',None);C.objects.link(root)
fixture={}
for mode in ('central','city','regional'):
 fixture[mode]=json.loads((R/(mode+'-clip.json')).read_text())
def plane(t):
 p,q,r=t;u=q[0]-p[0];v=q[1]-p[1];s=r[0]-p[0];n=r[1]-p[1]
 m=u*n-v*s
 if abs(m)<1e-8:return None
 a=((q[2]-p[2])*n-(r[2]-p[2])*v)/m;b=(u*(r[2]-p[2])-s*(q[2]-p[2]))/m
 return(a,b,p[2]-a*p[0]-b*p[1])
def eval(A,x,y):return A[0]*x+A[1]*y+A[2]
def subtract(A,B):return tuple(a-b for a,b in zip(A,B))
def overlap(ga,gb):
 a,b,c,d=ga.bounds;e,f,g,h=gb.bounds
 return a<=g and e<=c and b<=h and f<=d
def clip_positive(v,co,threshold):
 # Half-plane clip of one convex competition triangle relative to another planar face.
 q=[]
 for i,a in enumerate(v):
  b=v[(i+1)%len(v)]
  f=eval(co,*a)-threshold;g=eval(co,*b)-threshold
  if f>=0:q.append(a)
  if (f<0)!=(g<0):
   t=f/(f-g);q.append((a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t))
 return Polygon(q) if len(q)>=3 else Polygon()
def flat(g):return [v for v in getattr(g,'geoms',[g]) if v.geom_type=='Polygon' and v.area>1e-9]
def facet(name,v,F,co,C,export=True,mask=False):
 m=bpy.data.meshes.new(name);m.from_pydata([((x-X)/1000,(y-Y)/1000,(z-Z)/1000) for x,y,z in v],[],F);m.update()
 rgb=m.color_attributes.new(name='Col',type='FLOAT_COLOR',domain='POINT')
 for i,c in enumerate(co):rgb.data[i].color=(*c,1)
 m.materials.append(P if export else Q)
 o=bpy.data.objects.new(name,m);C.objects.link(o);o.parent=root
 return o
def all_triangles(mode):
 table=[]
 for k,g in fixture[mode].items():
  host=k.startswith(('Surface_Public_Asphalt','streetsasphalt','street-jointsasphalt'))
  if not host and not k.startswith(('Surface_Public_Pavers','streetswalk','street-jointswalk','terrainland')):continue
  for face in g['f']:
   vv=[g['v'][i] for i in face];co=plane(vv)
   if co is None:continue
   pts=[tuple(v[:2]) for v in vv];tri=Polygon(pts)
   if tri.area>1e-7:table.append((tri,co,host,pts))
 return table
table={m:all_triangles(m) for m in ('central','city')}
def height(mode,x,y,hostOnly=False):
 p=Point(x,y)
 z=[eval(c,x,y) for g,c,host,_ in table[mode] if (host or not hostOnly) and g.buffer(.000002).covers(p)]
 if not z:return None
 return max(z)
Z=height('central',X,Y,True);assert Z
root.location=(X/1000,Y/1000,Z/1000)
root['source_crossing_node']='10831436517';root['visible_paint_only_not_routing']=True
root['VerifiedCentralRev']=D['hostRevision']['central'];root['VerifiedCityRev']=D['hostRevision']['city']
def mat(n,rough):
 q=bpy.data.materials.new(n);q.use_nodes=True
 bs=q.node_tree.nodes.get('Principled BSDF');bs.inputs['Roughness'].default_value=rough
 c=q.node_tree.nodes.new('ShaderNodeVertexColor');c.layer_name='Col';q.node_tree.links.new(c.outputs['Color'],bs.inputs['Base Color'])
 return q
P=mat('2024 항공에서 읽히는 퇴색한 흰색 교통 도료',.90);Q=mat('기존 지형·포장: QA 문맥 전용',.85)
keys=[];results={m:{} for m in table}
epsilon=.0000008;lift=.010
for k,row in D['panels'].items():
 S=Polygon(row['poly'])
 draft={}
 for mode,t in table.items():
  bits=[]
  for i,(G,c,active,pts) in enumerate(t):
   if not active or not overlap(G,S):continue
   g=S.intersection(G)
   if g.area<1e-8:continue
   for j,(H,k0,h0,uv) in enumerate(t):
    if i==j or not flat(g) or not overlap(H,g):continue
    # Asphalt takes the top height with deterministic ties. Pavers/walk are never painted
    # if their actual surface would cover protruding paint.
    alt=clip_positive(uv,subtract(k0,c),((-epsilon if j<i else epsilon) if h0 else lift-.0016))
    if not alt.is_empty:g=g.difference(alt)
   bits.extend((p,c) for p in flat(g))
  A=unary_union([a for a,_ in bits]);ratio=A.area/S.area
  draft[mode]=(bits,ratio,A)
 if min(q[1] for q in draft.values())<.996:
  print('excluded by top-surface support',k,{m:v[1] for m,v in draft.items()});continue
 for m,(bits,ratio,u) in draft.items():results[m][k]=(bits,ratio)
 keys.append(k)
assert 12<=len(keys)<=17,keys
branches=[]
for mode,rows in results.items():
 parent=bpy.data.objects.new('TerminalPaint_'+mode.title(),None);C.objects.link(parent);parent.parent=root;branches.append(parent)
 for k,(bits,ratio) in rows.items():
  v=[];f=[];cc=[]
  for G,c in bits:
   # Cross through the source triangle seams exactly; paint is only 10mm above the host.
   for tri in constrained_delaunay_triangles(G).geoms:
    if tri.area<1e-10:continue
    ring=list(tri.exterior.coords)[:-1]
    if not tri.exterior.is_ccw:ring.reverse()
    i=len(v);f.append((i,i+1,i+2))
    for x,y in ring:
     v.append((x,y,eval(c,x,y)+lift))
     fade=.88+.07*math.sin(x*6.3-y*5.61)+.030*math.cos(x*1.61+y*9.77)
     cc.append((.84*fade,.843*fade,.791*fade))
  o=facet('TerminalPaint_'+mode.title()+'_'+k,v,f,cc,C);o.parent=parent
  o['source_panel']=k;o['profile_offset_display_m']=lift
print('assigned supported panels',keys)
# Add real checked-out source geometry in proof-only collections. No fictitious adjoining roads.
for mode in ('regional','city','central'):
 for k,g in fixture[mode].items():
  if mode=='regional' and 'DSM' not in k:continue
  if mode=='city' and k.startswith(('street',)):continue
  if mode=='city' and k=='terrainland':pass
  if mode=='central' and not k.startswith('Surface_'):continue
  if mode=='regional':continue
  co=g['rgb'] if g['rgb'] else ([tuple(g['color'])]*len(g['v']))
  if k.startswith('Surface_Public_Asphalt'):co=[(.084,.087,.087)]*len(g['v'])
  elif k.startswith('Surface_Public_Pavers'):co=[(.29,.25,.21)]*len(g['v'])
  facet('Reference_only_'+mode+'_'+k,g['v'],g['f'],co,Ctx,False)
bpy.ops.object.select_all(action='DESELECT')
root.select_set(True)
for b in branches:
 b.select_set(True)
 for o in b.children:o.select_set(True)
bpy.context.view_layer.objects.active=root
bpy.ops.export_scene.gltf(filepath=str(O/'terminal-crossing-paint.raw.glb'),use_selection=True,export_format='GLB',export_extras=True,export_yup=True,export_vertex_color='MATERIAL')
for o in branches[1].children:o.hide_render=True;o.hide_set(True)
S=bpy.context.scene;S.render.engine='CYCLES';S.cycles.samples=32;S.cycles.use_denoising=False
S.render.image_settings.file_format='JPEG';S.render.image_settings.quality=94;S.render.resolution_x=1120;S.render.resolution_y=720
S.world=bpy.data.worlds.new('주간 하늘');S.world.use_nodes=True;BG=S.world.node_tree.nodes.get('Background');BG.inputs[0].default_value=(.57,.67,.85,1);BG.inputs[1].default_value=.74
sun=bpy.data.lights.new('사광','SUN');sun.energy=4.7;sun.angle=.15;ob=bpy.data.objects.new('사광',sun);Ctx.objects.link(ob);ob.rotation_euler=Vector((.53,-.52,-.67)).to_track_quat('-Z','Y').to_euler()
def cam(n,a,b,l):
 d=bpy.data.cameras.new(n);d.clip_start=.00018;d.clip_end=5;d.lens=l;ob=bpy.data.objects.new(n,d);Ctx.objects.link(ob)
 ob.location=Vector(a)*.001;ob.rotation_euler=(Vector(b)*.001-ob.location).to_track_quat('-Z','Y').to_euler();return ob
zC=Z
cams=[('overview',cam('고도 정합: 강변로 양 측의 실제 확인 구간',[X-7,Y-12,zC+15],[X+3,Y,zC+.020],35)),
      ('surface',cam('기존 아스팔트와 흰 도료 접점',[X+5,Y-9,zC+3.4],[X+4,Y+1,zC+.014],44))]
S.camera=cams[0][1];bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(O/'terminal-crossing-paint.blend'),compress=True)
(O/'terminal-paint-metrics.json').write_text(json.dumps(dict(origin=[X,Y,Z],supported=keys,projectedArea=sum(Polygon(D['panels'][k]['poly']).area for k in keys),lift=lift,coverage={m:{k:v[1] for k,v in rows.items()} for m,rows in results.items()}),indent=2)+'\n')
if '--render' in sys.argv:
 for n,c in cams:
  S.camera=c;S.render.filepath=str(O/f'terminal-crossing-{n}.jpg');bpy.ops.render.render(write_still=True)
