"""Model only the existing Kim Yusin mound top and externally visible stonework."""
import argparse,importlib.util,json,math,sys
from pathlib import Path
import bpy
from mathutils import noise,Vector
A='kim-yusin-tomb-exterior'
p=argparse.ArgumentParser(description=__doc__)
for k in ('terrain','out','ground-script'):p.add_argument('--'+k,type=Path,required=True)
params=p.parse_args(sys.argv[sys.argv.index('--')+1:]);params.out.mkdir(parents=True,exist_ok=True)
d=json.loads((Path(__file__).resolve().parents[1]/'data'/f'{A}.json').read_text())
bpy.ops.wm.read_factory_settings(use_empty=True)
sp=importlib.util.spec_from_file_location('ground',params.ground_script);ref=importlib.util.module_from_spec(sp);sp.loader.exec_module(ref)
# Preserve the already shipped terrain colours, in linear RGB, on the small patch rim.
before=set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath=str(params.terrain.resolve()))
added=set(bpy.data.objects)-before
verts=[]; faces=[]; face_colors=[]; face_normals=[]
for ob in sorted(added,key=lambda item:item.name):
 if ob.type!='MESH' or 'DSM' not in ob.name:continue
 mesh=ob.data; attr=mesh.color_attributes.active_color
 if attr is None and len(mesh.color_attributes):attr=mesh.color_attributes[0]
 if attr is None or attr.domain not in {'CORNER','POINT'}:raise ValueError('Regional DSM lacks its vertex colour')
 offset=len(verts);verts.extend((ob.matrix_world@v.co)*1000 for v in mesh.vertices)
 mesh.calc_loop_triangles(); normal_matrix=ob.matrix_world.to_3x3().inverted().transposed()
 for tri in mesh.loop_triangles:
  faces.append(tuple(offset+i for i in tri.vertices))
  ids=tri.loops if attr.domain=='CORNER' else tri.vertices
  face_colors.append(tuple(tuple(attr.data[i].color[:3]) for i in ids))
  face_normals.append(tuple((normal_matrix@mesh.corner_normals[i].vector).normalized() for i in tri.loops))
for ob in added:bpy.data.objects.remove(ob,do_unlink=True)
if not faces:raise ValueError('No regional DSM faces')
base=ref.tree(verts,faces)
surface_cache={}
def dsm_surface(x,y):
 key=(x,y)
 if key in surface_cache:return surface_cache[key]
 hit,_,face,_=base.ray_cast((x,y,2500),(0,0,-1),4000)
 if hit is None:raise ValueError((x,y))
 a,b,c=(verts[i] for i in faces[face])
 det=(b.y-c.y)*(a.x-c.x)+(c.x-b.x)*(a.y-c.y)
 if abs(det)<1e-10:return face_colors[face][0],face_normals[face][0]
 u=((b.y-c.y)*(hit.x-c.x)+(c.x-b.x)*(hit.y-c.y))/det
 v=((c.y-a.y)*(hit.x-c.x)+(a.x-c.x)*(hit.y-c.y))/det
 weights=(u,v,1-u-v)
 rgb=tuple(sum(w*k[i] for w,k in zip(weights,face_colors[face])) for i in range(3))
 normal=sum((k*w for w,k in zip(weights,face_normals[face])),Vector()).normalized()
 surface_cache[key]=rgb,normal
 return rgb,normal

f=111194.926644559;mlon,mlat=d['originLonLat']
def xy(lon,lat):return ((lon-mlon)*f*math.cos(math.radians(mlat)),(lat-mlat)*f)
X,Y=xy(*d['moundCenterLonLat'])
def dsm(x,y):
 h=base.ray_cast((x,y,2500),(0,0,-1),4000)[0]
 if h is None:raise ValueError((x,y))
 return h.z
Z=dsm(X,Y)
root=bpy.data.objects.new('kim-yusin-tomb-focus',None);bpy.context.collection.objects.link(root);root.location=(X*.001,Y*.001,Z*.001)
root['osm_node']=str(d['osmCenterNode']);root['scope']='present public outer surfaces only; no subsurface or surrounding route'
mat={}
spec={'grass':(.199,.229,.082),'granite':(.355,.345,.302),'capstone':(.388,.381,.341),'paving':(.285,.273,.229),'inlay':(.202,.226,.093),'smallsoil':(.319,.289,.219),'darkstone':(.294,.287,.242),'railgranite':(.417,.411,.369)}
for n,c in spec.items():
 m=bpy.data.materials.new(n);m.diffuse_color=(*c,1);m.use_nodes=True
 bs=m.node_tree.nodes['Principled BSDF'];bs.inputs['Base Color'].default_value=(*c,1);bs.inputs['Roughness'].default_value=.87 if n=='inlay' else .88
 attr=m.node_tree.nodes.new('ShaderNodeVertexColor');attr.layer_name='COLOR_0';m.node_tree.links.new(attr.outputs['Color'],bs.inputs['Base Color'])
 mat[n]=m
class Batch:
 def __init__(self):self.v=[];self.f=[];self.c=[]
 def add(self,pts,f,mat,smooth=False):
  n=len(self.v);self.v+=pts
  for t in f:self.f.append(tuple(n+i for i in t));self.c.append((mat,smooth))
 def q(self,P,mat,smooth=False):self.add(P,[(0,1,2,3)],mat,smooth)
 def emit(self,name,x0=X,y0=Y,z0=Z,angle=0,**ex):
  cs,sn=math.cos(angle),math.sin(angle);delta=[x0-X,y0-Y,z0-Z]
  me=bpy.data.meshes.new(name);me.from_pydata([((delta[0]+x*cs-y*sn)*.001,(delta[1]+x*sn+y*cs)*.001,(delta[2]+z)*.001) for x,y,z in self.v],[],self.f);me.update()
  o=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(o);o.parent=root
  names=list(dict.fromkeys(c for c,_ in self.c))
  for k in names:me.materials.append(mat[k])
  col=me.color_attributes.new(name='COLOR_0',type='BYTE_COLOR',domain='CORNER'); rim_normals={}
  for q,(k,s) in zip(me.polygons,self.c):
   q.material_index=names.index(k);q.use_smooth=s
   for i in q.loop_indices:
    x,y,z=self.v[me.loops[i].vertex_index];u=noise.noise(Vector((x*1.6+.2,y*1.6-3,z*1.6)));v=noise.noise(Vector((x*.19+5,y*.19-.2,z*.19+10)))
    q0=1+.15*u+.23*v+.115*noise.noise(Vector((x*18+7,y*18-4,z*18+1)))
    c=spec[k]
    if name=='Yusin_DSM_PhysicalInset':
     r=math.hypot(x,y);s=max(abs(x),abs(y))
     a=ease((r-9.70)/.35)*(1-ease((r-10.15-.37*v)/.78))*(1-ease((s-10.75)/.60))
     c=tuple(a*b+(1-a)*w for w,b in zip(c,spec['smallsoil']))
    tint=tuple(min(1,p*q0) for p in c)
    if name=='Yusin_DSM_PhysicalInset':
     edge=ease((max(abs(x),abs(y))-8.90)/(Rcut-8.90))
     if edge>0:
      rgb,normal=dsm_surface(x0+x*cs-y*sn,y0+x*sn+y*cs)
      tint=tuple((1-edge)*p+edge*b for p,b in zip(tint,rgb))
      local=Vector((cs*normal.x+sn*normal.y,cs*normal.y-sn*normal.x,normal.z))
      rim_normals[i]=(local,edge)
    col.data[i].color=(*tint,1)
  if rim_normals:
   normals=[(item.vector.lerp(*rim_normals[i]).normalized() if i in rim_normals else item.vector)
            for i,item in enumerate(me.corner_normals)]
   me.normals_split_custom_set(normals)
  for k,v in ex.items():o[k]=v
  return o
def clamp(x,lo=0,hi=1):return min(hi,max(lo,x))
def ease(t):t=clamp(t);return t*t*(3-2*t)
def polar(r,q,z):return (math.cos(q)*r,math.sin(q)*r,z)
def zdem(x,y):return dsm(X+x,Y+y)-Z
def add_prism(B,pts,zs,mat):
 n=len(pts);V=[(x,y,z) for z in zs for x,y in pts]
 faces=[tuple(reversed(range(n))),tuple(range(n,n*2))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
 B.add(V,faces,mat)
def arc_piece(B,a,b,r,R,z0,z1,mat):
 pts=[polar(R,a+(b-a)*k/3,0)[:2] for k in range(4)] + [polar(r,a+(b-a)*k/3,0)[:2] for k in range(3,-1,-1)]
 add_prism(B,pts,[z0,z1],mat)
# Minimal regional DSM replacement. Interior is a level terrace from the public photograph.
# Continuous feather toward the exact native coarse DSM around an independent full rectangle.
Rcut=d['visibleGradeInlayHalfExtentM'];wall=d['retainingWallRadiusM'];rail=d['stoneFenceRadiusM']
B=Batch();N=60
def grade(x,y):
 u=max(abs(x),abs(y))
 blend=ease((u-9.9)/(Rcut-9.9))
 return zdem(x,y)*blend+.003*blend
for v in range(N+1):
 for u in range(N+1):
  x=(u/N*2-1)*Rcut;y=(v/N*2-1)*Rcut
  B.v.append((x,y,grade(x,y)))
for v in range(N):
 for u in range(N):
  a=v*(N+1)+u;b=a+N+1
  k='inlay'
  B.f.extend([(a,a+1,b),(b,a+1,b+1)]);B.c += [(k,True),(k,True)]
B.emit('Yusin_DSM_PhysicalInset',extent_m=Rcut*2,is_model_terrain=True)
# Rounded mound is defined as the present upper exterior turf and does not include a subsurface.
B=Batch();N=128;L=38
def turf(t,q):
 r=(d['nrichMoundDiameterM']/2)*t*(1+.011*math.cos(3*q+.3)+.006*math.sin(4*q))
 return polar(r,q,1.16+(5.32-1.16)*math.cos((math.pi/2)*t)**1.04+.04*t*(1-t)*math.sin(7*q))
B.v=[turf(0,0)]+[turf(j/L,k/N*math.tau) for j in range(1,L+1) for k in range(N)]
for i in range(N):B.f.append((0,1+i,1+(i+1)%N));B.c.append(('grass',True))
for j in range(L-1):
 p=j*N+1
 for i in range(N):
  k=(i+1)%N
  B.f += [(p+i,p+N+i,p+N+k),(p+i,p+N+k,p+k)];B.c += [('grass',True),('grass',True)]
B.emit('Yusin_GrassMound_Exterior',height_m=5.32,diameter_m=15.8,geometry_scope='outer turf only')
# Real retaining outline: 24 face sectors interleaved with 24 darker support sectors.
B=Batch();C=Batch()
for j in range(24):
 q=(j/24)*math.tau;d0=math.tau/24
 arc_piece(B,q-d0*.30,q+d0*.30,7.86,wall,.085,1.133,'granite')
 if j%2==0:arc_piece(B,q-.044,q+.044,wall-.019,wall+.062,.109,1.088,'granite')
 arc_piece(B,q+d0*.30,q+d0*.70,7.84,wall+.054,.085,1.145,'darkstone' if j%2 else 'granite')
 arc_piece(C,q-d0*.49,q+d0*.49,7.78,wall+.114,1.087,1.202,'capstone')
 arc_piece(C,q-d0*.49,q+d0*.49,7.87,wall+.178,.028,.161,'capstone')
B.emit('Yusin_Hoseok_Face_and_Support_Stones',face_count=24,support_count=24)
C.emit('Yusin_Hoseok_Sill_and_Coping')
# Visible annular circulation stone fabric, no routes exported.
B=Batch()
for j in range(72):
 q=j/72*math.tau;s=math.tau/72
 arc_piece(B,q+s*.008,q+s*.992,wall+.126,9.58,.003,.058,'paving' if j%7 else 'darkstone')
B.emit('Yusin_Annular_Exterior_Flagstones')
# Two parallel horizontal bands and posts with rounded weathered shoulders, not a secure barrier.
B=Batch();C=Batch();post_count=d['railPostCount']
for j in range(post_count):
 q=(j+.25)*math.tau/post_count
 s=math.tau/post_count
 for z,h in ((.353,.16),(.91,.183)):
  arc_piece(B,q+.010,q+s-.010,rail-.110,rail+.106,z,z+h,'railgranite')
 arc_piece(B,q+.006,q+s-.006,rail-.21,rail+.214,0,.154,'railgranite')
 # local bevel profile, extruded radially with an ornamental rounded shoulder
 cross=[(-.148,.104),(.148,.104),(.144,1.270),(.118,1.365),(.061,1.412),(-.048,1.416),(-.113,1.381),(-.147,1.293)]
 V=[(r*math.cos(q)-x*math.sin(q),r*math.sin(q)+x*math.cos(q),z) for r in [rail-.149,rail+.149] for x,z in cross]
 n=len(cross)
 C.add(V,[tuple(reversed(range(n))),tuple(range(n,n*2))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],'railgranite')
B.emit('Yusin_Two_Rails_and_Visible_Ring_Sill',visible_rails=2)
C.emit('Yusin_Stone_Rail_Posts',post_count=post_count,basis='NRICH count, exhibit-like spacing')
# 12 shallow outward-facing robe figures, individually modelled via 2D silhouettes and
# signed distance ridges; no raster, rubbing, scan, or claimed exact copies.
heads=[
 [(-.11,.74),(-.12,.87),(-.06,.92),(-.023,.883),(.044,.888),(.12,.829),(.082,.79),(.04,.78),(.02,.72)], # rat
 [(-.13,.74),(-.13,.84),(-.17,.91),(-.078,.88),(-.024,.894),(.054,.91),(.044,.865),(.13,.829),(.117,.774),(.034,.761),(.01,.727)],
 [(-.123,.73),(-.127,.823),(-.115,.896),(-.071,.876),(-.004,.889),(.062,.856),(.147,.797),(.071,.77),(.042,.74)],
 [(-.095,.725),(-.118,.825),(-.153,.986),(-.124,.974),(-.076,.882),(-.053,.992),(-.020,.981),(.002,.871),(.086,.853),(.124,.796),(.059,.752),(.023,.732)],
 [(-.13,.735),(-.137,.78),(-.142,.85),(-.092,.872),(-.104,.942),(-.042,.896),(.019,.928),(.021,.879),(.159,.918),(.129,.871),(.085,.84),(.164,.82),(.137,.781),(.042,.775),(.018,.73)],
 [(-.103,.724),(-.128,.837),(-.078,.89),(-.005,.904),(.089,.891),(.141,.831),(.095,.80),(.049,.814),(.016,.764),(.024,.725)],
 [(-.122,.736),(-.132,.828),(-.142,.933),(-.083,.891),(-.050,.928),(-.031,.878),(.051,.872),(.122,.808),(.142,.764),(.096,.740),(.038,.772),(.021,.730)],
 [(-.107,.723),(-.139,.834),(-.157,.899),(-.127,.939),(-.033,.884),(.033,.902),(.078,.850),(.114,.798),(.063,.750),(.047,.711),(.016,.728)],
 [(-.109,.732),(-.135,.766),(-.109,.813),(-.102,.873),(-.052,.89),(.014,.873),(.081,.803),(.129,.774),(.078,.736),(.012,.740)],
 [(-.115,.726),(-.139,.831),(-.126,.932),(-.064,.897),(-.049,.947),(.016,.893),(.055,.87),(.077,.832),(.151,.796),(.080,.770),(.038,.717),(.012,.752)],
 [(-.113,.732),(-.123,.842),(-.107,.923),(-.066,.871),(-.005,.893),(.069,.844),(.142,.809),(.104,.778),(.050,.766),(.028,.745)],
 [(-.110,.730),(-.123,.828),(-.07,.909),(-.039,.859),(.023,.882),(.098,.823),(.143,.805),(.148,.761),(.073,.746),(.031,.755),(.017,.730)]]
robe=[(-.135,.045),(-.157,.16),(-.12,.33),(-.099,.42),(-.173,.497),(-.205,.585),(-.159,.702),(-.081,.75),(.054,.741),(.136,.697),(.157,.617),(.115,.573),(.185,.493),(.156,.423),(.113,.476),(.108,.355),(.163,.157),(.164,.078),(.087,.071),(.043,.114),(.012,.066),(-.068,.06)]
def sd_poly(x,z,ps):
 hit=False;dist=10;p=ps[-1]
 for b in ps:
  u,v=p;w,s=b
  if (z>v)!=(z>s) and x < (w-u)*(z-v)/(s-v)+u:hit=not hit
  dx=w-u;dz=s-v;length=dx*dx+dz*dz
  t=clamp(((x-u)*dx+(z-v)*dz)/length) if length else 0
  dist=min(dist,(x-u-t*dx)**2+(z-v-t*dz)**2);p=b
 return math.sqrt(dist)*(1 if hit else -1)
def ridge(x,z,P,r):
 d2=20
 for (u,v),(w,s) in zip(P,P[1:]):
  dx=w-u;dy=s-v;f=clamp(((x-u)*dx+(z-v)*dy)/(dx*dx+dy*dy))
  d2=min(d2,(x-u-f*dx)**2+(z-v-f*dy)**2)
 return math.exp(-d2/(r*r))
folds=[
 ([(-.107,.11),(-.064,.37),(-.076,.51)],.020,.014),
 ([(-.043,.10),(.001,.28),(.019,.48)],.023,.018),
 ([(.058,.10),(.057,.33),(.035,.45)],.018,.012),
 ([(.127,.14),(.109,.27),(.086,.42)],.018,.015),
 ([(-.098,.505),(-.044,.475),(.068,.479),(.110,.500)],.015,.016),
 ([(-.13,.673),(-.153,.589),(-.121,.55),(-.075,.589),(-.061,.640)],.017,.021),
 ([(.041,.72),(.085,.652),(.080,.58),(.124,.51)],.018,.020)]
animals=['Rat','Ox','Tiger','Rabbit','Dragon','Snake','Horse','Goat','Monkey','Rooster','Dog','Pig']
for j,(animal,profile) in enumerate(zip(animals,heads)):
 q=math.pi/2-j*math.tau/12
 B=Batch();U=29;V=49
 for i in range(V+1):
  fz=i/V;z=.122+fz*.945
  for k in range(U+1):
   x=(k/U-.5)*.478
   body=sd_poly(x,fz,robe);head=sd_poly(x,fz,profile)
   # Relief is on the exposed face of the support stones, never a full statue.
   y=.029*ease((body+.009)/.031)+.034*ease((head+.010)/.028)
   y+=sum(height*ridge(x,fz,P,r) for P,r,height in folds)*ease((body+.018)/.042)
   y+=.021*ridge(x,fz,[(.138,.084),(.183,.68),(.178,.887-.013*(j%4))],.012)
   if animal=='Dragon':
    y+=.013*ridge(x,fz,[(.013,.858),(.068,.877),(.108,.901)],.015)
    y-=.009*ridge(x,fz,[(.059,.807),(.107,.817),(.141,.834)],.011)*ease((head+.016)/.023)
   y+=.014*ridge(x,fz,[(.033,.842),(.059,.845)],.018)*ease((head+.023)/.050)
   y+=.0039*noise.noise(Vector((x*30, fz*28,j*.7+.2)))+.0022*noise.noise(Vector((x*85,fz*86,j+2)))
   # The round outer face continues the contacted granite; no panel rectangle appears raised.
   q0=q+(x*1.31)/wall;r=wall+.070+y
   B.v.append(polar(r,q0,z))
 for i in range(V):
  for k in range(U):
   p=i*(U+1)+k
   B.f.append((p,p+1,p+U+2,p+U+1));B.c.append(('granite',True))
 B.emit('Yusin_Zodiac_Exterior_Relief_'+animal,animal=animal,model='approximate present external shallow relief; no rubbing/scan',
        azimuth_deg_from_north=j*30,sourced_photo=(animal=='Dragon'))
# Public-facing topographic metrics and editable source.
bpy.context.preferences.filepaths.save_version=0;bpy.context.scene.unit_settings.system='METRIC';bpy.context.scene.unit_settings.scale_length=1000
bpy.ops.wm.save_as_mainfile(filepath=str((params.out/f'{A}.blend').resolve()),compress=True)
bpy.ops.export_scene.gltf(filepath=str((params.out/f'{A}.glb').resolve()),export_extras=True)
me={'focusNode':root.name,'centerXYM':[X,Y],'centerLonLat':d['moundCenterLonLat'],'visualBaseM':Z,'placeElevation':Z*.5,'meshCount':len(root.children),
    'inlayRect':[(X-Rcut)*.001,-(Y+Rcut)*.001,(X+Rcut)*.001,-(Y-Rcut)*.001],
    'dsmBoundaryProbeM':[[X+x,Y+y,dsm(X+x,Y+y)] for y in (-Rcut,-Rcut/2,0,Rcut/2,Rcut) for x in (-Rcut,-Rcut/2,0,Rcut/2,Rcut) if abs(x)==Rcut or abs(y)==Rcut],
    'railRadiusM':rail,'wallRadiusM':wall,'moundHeightM':5.32,'flightPriorityMeshes':['Yusin_DSM_PhysicalInset','Yusin_GrassMound_Exterior']}
(params.out/f'{A}-metrics.json').write_text(json.dumps(me,indent=2)+'\n')
