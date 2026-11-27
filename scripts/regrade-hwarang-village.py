"""Rebase existing above-ground hall onto a continuous local terrain/road datum."""
import bpy,sys,os,json,bisect,math
from pathlib import Path
from mathutils import Vector
if 'BLENDER_VENDOR' in os.environ:sys.path.insert(0,os.environ['BLENDER_VENDOR'])
from shapely import constrained_delaunay_triangles
from shapely.geometry import box,Polygon,Point,LineString
from shapely.ops import unary_union

L,P,R,OUT=map(Path,sys.argv[sys.argv.index('--')+1:][:4]);OUT.mkdir(parents=True,exist_ok=True)
D=json.loads(L.read_text());A=json.loads(P.read_text());B=json.loads(R.read_text())
assert B['rect']==A['rect']
assert B['terrain']['sha256']=='b2e79981c04bf62e4ec4c8206dc733eb985987b83d953fd7ea3ad4bec4c8b880'
assert B['road']['sha256']=='7f6e98440fdeb6695ec8efd99f39da890936935a577ddef39116c8ea410aec4c'

def sample(faces,x,y,position_only=False):
 best=None
 for a,b,c in faces:
  if x<min(a[0],b[0],c[0])-1e-6 or x>max(a[0],b[0],c[0])+1e-6 or y<min(a[1],b[1],c[1])-1e-6 or y>max(a[1],b[1],c[1])+1e-6:continue
  dx=x-a[0];dy=y-a[1];p=b[0]-a[0];q=b[1]-a[1];r=c[0]-a[0];s=c[1]-a[1]
  det=p*s-q*r
  if abs(det)<1e-8:continue
  u=(dx*s-dy*r)/det;v=(p*dy-q*dx)/det
  if min(u,v,1-u-v)<-1e-6:continue
  seq=tuple(a[i]+u*(b[i]-a[i])+v*(c[i]-a[i]) for i in range(2,len(a)))
  if not best or seq[0]>best[0]:best=seq
 return best
def base(x,y):
 v=sample(B['terrain']['triangles'],x,y)
 if v is None:raise ValueError('No published terrain at '+str((x,y)))
 return v
def poly(u):return Polygon([(p[0],p[1]) for p in u])
cover=unary_union([poly(t) for t in B['road']['triangles'] if poly(t).area>.002])
foot=Polygon(D['rings']['outer'])
courtyard=Polygon(D['rings']['arrival']).difference(foot.buffer(.08))
outer=box(*A['rect'])
minx,miny,maxx,maxy=A['rect']
route=LineString(A['roadCentreline'])
fallback=route.buffer(A['surfaceWidthMetres']*.5,cap_style=2).intersection(box(*D['rect'])).difference(foot).difference(courtyard)
# Ties to the model's currently authoritative asphalt, not a survey altitude.
# Median of three known curb-adjacent near-approach contacts, with 18 cm lip.
tie_points=[(-2873.1,3181.95),(-2869.6,3185.63),(-2866.6,3188.8)]
tie=[sample(B['road']['triangles'],x,y) for x,y in tie_points]
assert all(t is not None for t in tie),tie
datum=sorted(t[0] for t in tie)[1]+.18
shift=datum-D['plazaLevel']
assert 12<shift<27
scene=bpy.context.scene
for obj in list(bpy.data.objects):
 if obj.name.startswith(('Hwarang_DSM_','Hwarang_Mapped_','Hwarang_Visible_EntryApron','Context','Hwarang_Regional_DSM_Context')):
  bpy.data.objects.remove(obj,do_unlink=True)
 elif obj.type=='MESH' and obj.name.startswith('Hwarang_'):
  obj.location.z+=shift*.001
for col in list(bpy.data.collections):
 if col.name.startswith('90 ·'):bpy.data.collections.remove(col,do_unlink=True)
terraincol=bpy.data.collections.new('06 · 배포 도로와 접지하는 전시관 사면');scene.collection.children.link(terraincol)
pathcol=bpy.data.collections.new('07 · 자료 확인된 석현로 접근과 광장');scene.collection.children.link(pathcol)

def smooth(v):
 v=min(1,max(0,v));return v*v*(3-2*v)
def grid(x,y):
 X,Y=A['x'],A['y'];g=A['highGrid']
 i=max(0,min(len(X)-2,bisect.bisect_right(X,x)-1));j=max(0,min(len(Y)-2,bisect.bisect_right(Y,y)-1))
 u=(x-X[i])/(X[i+1]-X[i]);v=(y-Y[j])/(Y[j+1]-Y[j])
 return (1-v)*((1-u)*g[j][i]+u*g[j][i+1])+v*((1-u)*g[j+1][i]+u*g[j+1][i+1])
def ground(x,y):
 z,*_ = base(x,y)
 p=Point(x,y);de=min(x-minx,maxx-x,y-miny,maxy-y)
 w=smooth(de/90)
 # Retain GLO-30's relative relief where corroborated by the wider map; do not
 # cut a local cliff into the city when two viewing resolutions disagree.
 high=grid(x,y)+shift
 local=z+max(-10,min(10,high-z))*.52*w
 terrace=foot.distance(p)
 new=local+(datum-local)*(1-smooth(terrace/53))*w
 # Complete roadway owns its continuous grade. Hold both edges before
 # diffusing into the wide surrounding ground; no road triangles are cut.
 distance=cover.distance(p)
 k=smooth((distance-2.8)/17)
 return z+(new-z)*k

def plaza(x,y):
 # The public plaza around the masonry portal is visually level; taper locally
 # at curb and around its perimeter instead of creating a vertical slab side.
 p=Point(x,y);near=cover.distance(p)
 w=smooth(near/17)*smooth(courtyard.boundary.distance(p)/4)
 z=ground(x,y)
 return z+(datum-z)*w+.066
def shade(x,y,z):
 _,*c=base(x,y)
 if len(c)!=3:c=[.155,.24,.095]
 de=min(x-minx,maxx-x,y-miny,maxy-y)
 w=smooth(de/90)
 return tuple(max(0,min(1,v*(1.0+w*(.09*math.sin(x*.043+y*.037)+.04*math.sin(x*.17-y*.09))))) for v in c)
def create(name,shape,unit,height,mat,col,colors=None):
 v=[];f=[];idx={};C=[]
 xx,yy,x1,y1=shape.bounds
 def polys(o):
  if o.geom_type=='Polygon' and not o.is_empty:yield o
  else:
   for q in getattr(o,'geoms',[]):yield from polys(q)
 for j in range(math.floor(yy),math.ceil(y1),unit):
  for i in range(math.floor(xx),math.ceil(x1),unit):
   for s in polys(shape.intersection(box(i,j,i+unit,j+unit))):
    for t in constrained_delaunay_triangles(s).geoms:
     if t.area<.0002:continue
     row=[];vs=list(t.exterior.coords)[:-1]
     if not t.exterior.is_ccw:vs.reverse()
     for x,y in vs:
      p=(round(x,5),round(y,5));k=idx.get(p)
      if k is None:
       z=height(x,y);k=len(v);idx[p]=k;v.append((x*.001,y*.001,z*.001))
       if colors:C.extend((*colors(x,y,z),1))
      row.append(k)
     if len(set(row))==3:f.append(row)
 m=bpy.data.meshes.new(name);m.from_pydata(v,[],f);m.update()
 ob=bpy.data.objects.new(name,m);col.objects.link(ob);m.materials.append(mat)
 if colors:
  make=m.color_attributes.new(name='WallColor',type='FLOAT_COLOR',domain='POINT');make.data.foreach_set('color',C)
 for t in m.polygons:t.use_smooth=True
 return ob
def mat(n,c,color=False):
 m=bpy.data.materials.new(n);m.use_nodes=True;m.diffuse_color=(*c,1)
 p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*c,1);p.inputs['Roughness'].default_value=.94
 if color:
  v=m.node_tree.nodes.new('ShaderNodeVertexColor');v.layer_name='WallColor'
  m.node_tree.links.new(v.outputs['Color'],p.inputs['Base Color'])
 return m
terrain=create('Hwarang_DSM_PhysicalInset',outer.difference(foot).difference(courtyard),5,ground,
 mat('Hwarang grade/ground matching published city',(.16,.23,.12),True),terraincol,shade)
terrace=create('Hwarang_Visible_EntryApron',courtyard,2,plaza,mat('Hwarang public path stone',(.30,.28,.23)),pathcol)
road=create('Hwarang_Mapped_VisitorApproach_971088526',fallback,2,
 lambda x,y: (sample(B['road']['triangles'],x,y) or (base(x,y)[0]+.39,))[0]+.015,
 mat('Hwarang mapped service road, no surveyed markings',(.085,.086,.08)),pathcol)
for o in (terrain,terrace,road):
 o['anchored_regional_sha256']=B['terrain']['sha256'];o['exact_central_road_sha256']=B['road']['sha256']
scene['grade_model_reference']='Exact rendered regional terrain plus central asphalt + geographic high DEM; virtual terrain, not an engineering elevation survey.'
scene['old_display_datum_m']=D['plazaLevel'];scene['new_display_datum_m']=datum
scene['new_inset_world_m']='|'.join(str(x) for x in A['rect'])
bpy.ops.wm.save_as_mainfile(filepath=str((OUT/'hwarang-village-grade.blend').resolve()),compress=True)
bpy.ops.object.select_all(action='DESELECT')
for o in bpy.data.objects:
 if o.type=='MESH' and o.name.startswith('Hwarang_'):o.select_set(True)
bpy.ops.export_scene.gltf(filepath=str((OUT/'hwarang-village-grade-raw.glb').resolve()),export_format='GLB',use_selection=True,
 export_extras=True,export_apply=True)
proof={'rect':A['rect'],'oldDatum':D['plazaLevel'],'newDatum':datum,'displayShift':shift,'witness':tie_points,'meshCounts':[len(x.data.polygons) for x in (terrain,terrace,road)],'centralRoadUntouched':True,
 'regionalSHA256':B['terrain']['sha256'],'centralRoadSHA256':B['road']['sha256']}
(OUT/'hwarang-grade-summary.json').write_text(json.dumps(proof,indent=2)+'\n')
print(proof)
