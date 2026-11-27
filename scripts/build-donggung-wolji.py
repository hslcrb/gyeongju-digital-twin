"""Mapped Wolji retaining shore and three authored, editable present-day pavilion exteriors."""
import bpy,sys,math,json,gzip,random,os
from pathlib import Path
from mathutils import Vector
if 'BLENDER_VENDOR' in os.environ:sys.path.insert(0,os.environ['BLENDER_VENDOR'])
from shapely.geometry import Polygon,Point,LineString,box
from shapely.ops import unary_union
from shapely import constrained_delaunay_triangles
args=sys.argv[sys.argv.index('--')+1:];layout,regional,out=map(Path,args[:3]);out.mkdir(exist_ok=True,parents=True)
D=json.loads(layout.read_text());G=json.load(gzip.open(regional,'rt'))['grid'];H=G['heights'];patch=box(*D['extent']); pond=Polygon(D['outer'],D['holes']);outer=Polygon(D['outer']); shore=LineString(D['outer']); Z=D['waterYMetres']
bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene;R=random.Random(863)
def coll(n):
 c=bpy.data.collections.new(n);scene.collection.children.link(c);return c
groundC=coll('01 · OSM 연못과 섬, 현장 지형');roadsC=coll('02 · 탐방로 및 수변 석축')
houses={p['key']:coll('03 · 누각 '+p['key']) for p in D['pavilions']};rig=coll('90 · 렌더 조명·검수 카메라')
def material(n,c,r=.82,metal=0):
 m=bpy.data.materials.new(n);m.diffuse_color=(*c,1);m.use_nodes=True;bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(*c,1);bs.inputs['Roughness'].default_value=r;bs.inputs['Metallic'].default_value=metal
 return m
M={}
for k,c in {'earth':(.22,.28,.109),'grass':(.16,.249,.097),'stone':(.28,.268,.221),'rock1':(.335,.309,.258),'rock2':(.355,.33,.278),'rock3':(.294,.286,.255),'paving':(.426,.382,.30),'mortar':(.207,.191,.162),'wood':(.24,.070,.027),'vermillion':(.42,.102,.063),'roof':(.039,.053,.049),'tile':(.072,.084,.076),'ridge':(.125,.137,.122),'green':(.079,.255,.165),'greenlight':(.182,.361,.153),'ochre':(.72,.375,.073),'cyan':(.102,.31,.34),'black':(.044,.031,.023),'glow':(.78,.42,.13)}.items():M[k]=material('Wolji · '+k,c)
M['water']=material('Wolji · pond water',(.046,.119,.086),.21,.35)
bs=M['water'].node_tree.nodes.get('Principled BSDF');bs.inputs['IOR'].default_value=1.333
geo=M['water'].node_tree.nodes.new('ShaderNodeNewGeometry')
no=M['water'].node_tree.nodes.new('ShaderNodeTexNoise');no.inputs['Scale'].default_value=3190;no.inputs['Detail'].default_value=2.
M['water'].node_tree.links.new(geo.outputs['Position'],no.inputs['Vector'])
bump=M['water'].node_tree.nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.19;bump.inputs['Distance'].default_value=.000073
M['water'].node_tree.links.new(no.outputs['Fac'],bump.inputs['Height']);M['water'].node_tree.links.new(bump.outputs['Normal'],bs.inputs['Normal'])
class Batch:
 def __init__(self):self.v=[];self.f=[];self.m=[]
 def add(self,v,f,m):
  n=len(self.v);self.v.extend(v);self.f.extend(tuple(n+i for i in q) for q in f);self.m.extend([m]*len(f) if isinstance(m,str) else m)
 def render(self,name,c,smooth=False):
  if not self.f:return
  mesh=bpy.data.meshes.new(name);mesh.from_pydata([tuple(x/1000 for x in p) for p in self.v],[],self.f);mesh.update()
  obj=bpy.data.objects.new(name,mesh);c.objects.link(obj)
  mats=list(dict.fromkeys(self.m));ind={k:i for i,k in enumerate(mats)}
  for m in mats:mesh.materials.append(M[m])
  for p,m in zip(mesh.polygons,self.m):p.material_index=ind[m];p.use_smooth=smooth
  return obj
def globH(x,y):
 u=(x-G['x'])/G['step'];v=(y-G['y'])/G['step'];i,j=int(u),int(v);a,b=u-i,v-j
 p,q,r,s=H[j][i],H[j][i+1],H[j+1][i],H[j+1][i+1]
 return 2*(p+(q-p)*a+(s-q)*b if a>=b else p+(s-r)*a+(r-p)*b)
def sm(x):
 x=max(0,min(1,x));return x*x*(3-2*x)
def h(x,y):
 t=Point(x,y);dist=shore.distance(t)
 xo,yo,xn,yn=D['extent']; edge=sm(min(x-xo,xn-x,y-yo,yn-y)/18)
 bank=Z+1.26+sm(dist/23)*1.35
 return globH(x,y)+(bank-globH(x,y))*(1-sm(dist/31))*edge
def polygons(g):
 if g.geom_type=='Polygon' and not g.is_empty:yield g
 elif hasattr(g,'geoms'):
  for a in g.geoms:yield from polygons(a)
def terrain(name,geom,step,height,pal,c):
 b=Batch();minx,miny,maxx,maxy=geom.bounds
 for y in range(math.floor(miny),math.ceil(maxy),step):
  for x in range(math.floor(minx),math.ceil(maxx),step):
   for pol in polygons(geom.intersection(box(x,y,x+step,y+step))):
    for f in constrained_delaunay_triangles(pol).geoms:
     if f.area<.00005:continue
     p=list(f.exterior.coords)[:-1]
     if not f.exterior.is_ccw:p.reverse()
     b.add([(a,v,height(a,v)) for a,v in p],[(0,1,2)],pal(a,v) if callable(pal) else pal)
 return b.render(name,c)
# Use the regional model's downtown vertex colour on the exact stitch line.
# Only the inner court diverges toward Wolji's own soil colour.
land=terrain('Wolji_Terrain_PhysicalInset',patch.difference(outer),6,h,'earth',groundC)
landmat=material('Wolji · colour-joined ground',(1,1,1),.87)
land.data.materials[0]=landmat
vd=land.data.color_attributes.new(name='WoljiEarthBlend',type='FLOAT_COLOR',domain='POINT')
for i,v in enumerate(land.data.vertices):
 x,y=v.co.x*1000,v.co.y*1000;xo,yo,xn,yn=D['extent']
 t=sm(min(x-xo,xn-x,y-yo,yn-y)/35)
 native=(.29,.31,.22);inner=(.22,.28,.109)
 vd.data[i].color=(*(a+(b-a)*t for a,b in zip(native,inner)),1.)
n=landmat.node_tree.nodes.new('ShaderNodeVertexColor');n.layer_name=vd.name
landmat.node_tree.links.new(n.outputs['Color'],landmat.node_tree.nodes.get('Principled BSDF').inputs['Base Color'])

for i,path in enumerate(D['holes']):
 p=Polygon(path);center=p.centroid
 terrain('Wolji_Island_'+str(i+1),p,3,lambda x,y:Z+1.0+min(3.8,p.boundary.distance(Point(x,y))*.39),'grass',groundC)
terrain('Wolji_Pond_OSM10997588',pond,10,lambda *_:Z,'water',groundC)
def cube(b,loc,dx,dy,dz,z,mat):
 x,y=loc;vs=[(x+i*dx/2,y+j*dy/2,z+k*dz) for k in (0,1) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))]
 b.add(vs,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],mat)
paths=unary_union([LineString(p['points']).buffer(1.45 if p['kind']=='pedestrian' else .95,cap_style=2) for p in D['paths']]).intersection(patch).difference(outer.buffer(.46))
if not paths.is_empty:terrain('Wolji_VisitorPath_Mapped',paths,5,lambda x,y:h(x,y)+.10,'paving',roadsC)
# Follow the river-bank geometry rather than replacing the entire pool with a box.
wall=Batch()
for rings,island in [(D['outer'],False),*((p,True) for p in D['holes'])]:
 line=LineString(rings)
 for a,b in zip(rings,rings[1:]):
  length=math.dist(a,b)
  if length<.018:continue
  n=math.ceil(length/1.23);dx,dy=b[0]-a[0],b[1]-a[1];nx,ny=-dy/length,dx/length
  for i in range(n):
   aa=(a[0]+dx*i/n,a[1]+dy*i/n);bb=(a[0]+dx*(i+1)/n,a[1]+dy*(i+1)/n)
   for lev in range(2 if island else 3):
    z=Z-.32+lev*.54
    inset=R.uniform(-.075,.059);w=.21
    vs=[(p[0]+nx*(j*w+inset),p[1]+ny*(j*w+inset),z+top*.51) for top in (0,1) for p,j in ((aa,-1),(bb,-1),(bb,1),(aa,1))]
    wall.add(vs,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],R.choice(('rock1','rock2','rock3')))
wall.render('Wolji_Shore_CoursedStone',roadsC)
def cyl(b,x,y,z,r,height,mat,topScale=.96,n=10):
 v=[(x+math.cos(i*math.tau/n)*r*s,y+math.sin(i*math.tau/n)*r*s,z+k*height) for k,s in ((0,1),(1,topScale)) for i in range(n)]
 f=[tuple(range(n-1,-1,-1)),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
 b.add(v,f,mat)
def pavilion(p):
 L,W=p['long'],p['wide'];cx,cy=p['center'];ca,sa=math.cos(p['angle']),math.sin(p['angle'])
 Zb=max(Z+1.5,h(cx,cy));U=L/2;V=W/2
 stone,frame,paint,roof,tiles=(Batch() for _ in range(5))
 cube(stone,(0,0),L*.92,W*.90,.64,0,'stone')
 cube(stone,(0,0),L*.86,W*.84,.21,.63,'rock2')
 for side in (-1,1):
  for x in range(math.ceil(-U*.46),math.floor(U*.46)+1):
   cube(stone,(2*x,side*V*.455),1.92,.14,.32,.34,R.choice(('rock1','rock2','rock3')))
 cube(frame,(0,0),L*.81,W*.78,.19,.83,'wood')
 cols=6 if p['key']=='Middle' else 4
 posts=[-U*.395*2+U*.79*2*i/(cols-1) for i in range(cols)]
 for side in (-1,1):
  yy=side*V*.69
  for i,x in enumerate(posts):
   cube(stone,(x,yy),.62,.66,.22,.89,'rock3')
   cyl(frame,x,yy,1.09,.23,3.26,'vermillion',.85)
   cube(paint,(x,yy),.91,.62,.15,4.33,'green')
   cube(paint,(x,yy),1.23,.74,.13,4.47,'cyan')
   cube(paint,(x,yy),1.54,.75,.10,4.59,'greenlight')
   if i<cols-1:
    d=posts[i+1]-x
    cube(frame,(x+d*.5,yy),d,.20,.10,1.78,'wood')
    for j in range(1,5):
     xx=x+d*j/5
     cube(frame,(xx,yy),.08,.10,.72,1.02,'vermillion')
     cube(paint,(xx,yy),.28,.66,.11,4.47,('ochre','greenlight','green','cyan')[j%4])
  cube(frame,(0,yy),L*.89,.39,.28,4.13,'wood')
  cube(paint,(0,yy),L*.91,.50,.13,4.745,'green')
 for s in (-1,1):
  for y in (-V*.33,0,V*.33):
   x=s*U*.78;cyl(frame,x,y,1.09,.19,3.25,'vermillion')
   cube(paint,(x,y),.68,.98,.18,4.41,'greenlight')
  cube(frame,(s*U*.78,0),.32,W*.83,.26,4.14,'wood')
  cube(paint,(s*U*.78,0),.46,W*.88,.11,4.73,'green')
  for j in range(4):
   cube(stone,(s*(U*.918+j*.25),0),.28,2.8,.15,.68-j*.167,'rock2')
 # Four roof fields share exact hip coordinates at each contour level.
 # End courses hold one Y pitch and terminate under the diagonal hip, rather
 # than squeezing into the ridge endpoints (the visible "comb fan" defect).
 RR=13
 def xp(t):return U*(1-.30*t)
 def height(t,u):
  return 4.95+2.52*t**1.48+abs(u)**6*.68*(1-t)**3
 def pp(e,u,t):
  if e in (0,2):return (u*xp(t),(-1 if e==0 else 1)*V*(1-t),height(t,u))
  return ((1 if e==1 else -1)*xp(t),u*V*(1-t),height(t,u))
 def ordered(b,pts,faces,m):
  a,v,c=(Vector(pts[i]) for i in faces[0][:3])
  b.add(pts,faces if (v-a).cross(c-a).z>0 else [q[::-1] for q in faces],m)
 for e in range(4):
  front=e in (0,2);n=math.ceil((L if front else W)/.39)
  # The end field has one shared tip and no zero-area quads.
  full=RR+int(front)
  n=max(8,math.ceil((L if front else W)/.58))
  skin=[pp(e,2*i/n-1,j/RR) for j in range(full) for i in range(n+1)]
  faces=[]
  for j in range(full-1):
   for i in range(n):
    a=j*(n+1)+i
    faces.append((a,a+1,a+n+2,a+n+1))
  if not front:
   tip=len(skin);skin.append(pp(e,0,1))
   faces.extend(((RR-1)*(n+1)+i,(RR-1)*(n+1)+i+1,tip) for i in range(n))
  ordered(roof,skin,faces,'roof')
  n=math.ceil((L if front else W)/.39)
  for i in range(n):
   q=2*(i+.5)/n-1;du=.34/n
   # Short courses finish a narrow distance from the hips. The 3-column
   # profile remains the same width in plan; no rays converge on the ridge.
   us=(q-du,q,q+du)
   end=.985 if front else max(0.,.982-max(map(abs,us)))
   if end<.025:continue
   tt=sorted({j/RR for j in range(RR) if j/RR<end}|{end}|({end-.028} if end>.028 else set()))
   pts=[]
   for t in tt:
    for k,u in enumerate(us):
     loc=pp(e,u if front else u/(1-t),t)
     pts.append((*loc[:2],loc[2]+(.025 if k!=1 else .080)*min(1.,.45+(end-t)*60)))
   faces=[(3*j+k,3*j+k+1,3*j+k+4,3*j+k+3) for j in range(len(tt)-1) for k in range(2)]
   ordered(tiles,pts,faces,'tile')
 # A continuous ceramic cap covers each hip, one actual mesh following the
 # common boundary (rather than relying on intersecting roof panels).
 def cap(path,r,m,z=.04,ends=False):
  pts=[]
  for i,p0 in enumerate(path):
   a=Vector(path[max(i-1,0)]);b=Vector(path[min(i+1,len(path)-1)])
   d=b-a; lateral=Vector((-d.y,d.x,0)).normalized()
   for j in range(7):
    v=math.pi*j/6
    p1=Vector(p0)+lateral*r*math.cos(v)
    pts.append((p1.x,p1.y,p1.z+z+r*math.sin(v)))
  f=[(7*i+j,7*i+j+1,7*i+j+8,7*i+j+7) for i in range(len(path)-1) for j in range(6)]
  ordered(tiles,pts,f,m)
  if ends:
   for k,j in [(0,0),(-1,7*(len(path)-1))]:
    arc=pts[j:j+7];normal=(Vector(arc[1])-Vector(arc[0])).cross(Vector(arc[2])-Vector(arc[0]))
    outward=Vector(path[k])-Vector(path[1 if k==0 else -2])
    tiles.add(arc,[tuple(range(7)) if normal.dot(outward)>0 else tuple(reversed(range(7)))],m)
 for e in (0,2):
  for u in (-1,1):
   cap([pp(e,u,i/RR) for i in range(RR+1)],.116,'ridge')
 # Continuous low weathering course plus subtle transverse rise at ends.
 def crown(x):
  return (x,0,height(1,0)+.04+.10*(abs(x)/(U*.70))**6)
 cap([crown(U*.70*(2*i/32-1)) for i in range(33)],.195,'ridge',ends=True)
 for i in range(1,math.ceil(L*.70/.37)):
  x=-U*.70+.37*i
  if x+.024<U*.70:cap([crown(x-.024),crown(x+.024)],.206,'ridge',.043)
 def X(q):return(cx+q[0]*ca-q[1]*sa,cy+q[0]*sa+q[1]*ca,Zb+q[2])
 for n,b in [('StonePlinth',stone),('Timber',frame),('Dancheong',paint),('HippedRoof',roof),('CeramicCourses',tiles)]:
  compact=n in ('HippedRoof','CeramicCourses')
  if not compact:b.v=[X(q) for q in b.v]
  ob=b.render('Wolji_'+p['key']+'_'+n,houses[p['key']])
  if compact:
   # Keeping positions local until rendering also stops 14-bit float GLB
   # packing from eating centimeter-sized detail at far world coordinates.
   ob.location=(cx/1000,cy/1000,Zb/1000)
   ob.rotation_euler.z=p['angle']
   ob['roof_revision']='four aligned fields; constant-pitch end courses stopped at hips'
  ob['osm_geometry']=p['osmId'];ob['exterior_scope']='Authored approximation, not a measured reconstruction'
for p in D['pavilions']:pavilion(p)

if '--pine-stock' in args:
    trees=coll('04 · 실제 잎 메시 소나무 · Blender 장면용')
    treepath=Path(args[args.index('--pine-stock')+1]);bpy.ops.import_scene.gltf(filepath=str(treepath.resolve()))
    imported=bpy.context.selected_objects[:];source=bpy.data.collections.new('Tevy Scots Pine / CC0 needles')
    source.use_fake_user=True;bpy.context.view_layer.update();bounds=[]
    for ob in imported:
        if ob.type!='MESH':continue
        clone=ob.copy();clone.parent=None;clone.matrix_world=ob.matrix_world.copy();source.objects.link(clone)
        bounds.extend(clone.matrix_world@v.co for v in clone.data.vertices)
    for ob in imported:bpy.data.objects.remove(ob,do_unlink=True)
    minz,maxz=min(v.z for v in bounds),max(v.z for v in bounds)
    source.instance_offset=((min(v.x for v in bounds)+max(v.x for v in bounds))/2,(min(v.y for v in bounds)+max(v.y for v in bounds))/2,minz)
    pool=[]
    site=Polygon(D['site']);pines=patch.intersection(site).difference(outer.buffer(3.3)).difference(paths.buffer(3.3))
    real=R.getstate()
    for i in range(700):
        x,y=R.uniform(1260,1544),R.uniform(184,446);point=Point(x,y)
        if not pines.covers(point) or any(math.dist((a,b),(x,y))<7 for a,b in pool):continue
        # Loose near-shore and back-garden planting study; individual tree coordinates are not surveyed.
        if shore.distance(point)>43 and R.random()<.73:continue
        if any(Polygon(p['footprint']).distance(point)<6 for p in D['pavilions']):continue
        pool.append((x,y))
        if len(pool)>=58:break
    for i,(x,y) in enumerate(pool):
        ob=bpy.data.objects.new(f'CC0 Needle Pine {i+1}',None);ob.instance_type='COLLECTION';ob.instance_collection=source;trees.objects.link(ob)
        ob.rotation_euler.z=R.random()*math.tau;ob.location=(x/1000,y/1000,(h(x,y)-.14)/1000)
        a=R.uniform(5.6,9.2)/(maxz-minz)/1000;ob.scale=(a,a,a)
    R.setstate(real)
    for m in bpy.data.materials:
        n=m.node_tree.nodes.get('Principled BSDF') if m.use_nodes else None
        if n and n.inputs['Alpha'].links:
            co=n.inputs['Alpha'].links[0].from_node
            if co.type=='MATH' and co.operation=='GREATER_THAN':co.inputs[1].default_value=.20
    bpy.ops.file.pack_all()

def extra(n,data):
 ob=bpy.data.objects.new(n,data);rig.objects.link(ob);return ob
world=bpy.data.worlds.new('Wolji diffuse sky');world.use_nodes=True;scene.world=world
world.node_tree.nodes.get('Background').inputs[0].default_value=(.38,.49,.58,1);world.node_tree.nodes.get('Background').inputs[1].default_value=.8
sun=extra('West daylight',bpy.data.lights.new('West daylight','SUN'));sun.data.energy=2.35;sun.data.angle=.10;sun.rotation_euler=(.60,-.43,-.29)
scene.render.engine='CYCLES';scene.cycles.samples=20;scene.cycles.use_denoising=False
scene.render.resolution_x=1280;scene.render.resolution_y=786;scene.render.image_settings.file_format='JPEG'
cams={}
for name,eye,target,lens in [
 ('across-pond',(1503.,293.,112.7),(1391.,306.,108.4),34),
 ('overview',(1518.,208.,158.),(1411.,311.,109.4),36),
]:
 cam=extra(name,bpy.data.cameras.new(name));cam.location=Vector(eye)*.001;cam.rotation_euler=(Vector(target)*.001-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.clip_start=.00008;cam.data.clip_end=10;cam.data.lens=lens;cams[name]=cam
scene.camera=cams['across-pond']
scene['site']='Gyeongju Donggung Palace & Wolji, present exterior interpretation'
scene['attribution']=D['odbl']
scene['limits']=D['limits']
bpy.ops.wm.save_as_mainfile(filepath=str((out/'donggung-wolji.blend').resolve()),compress=True)
bpy.ops.object.select_all(action='DESELECT')
for c in [groundC,roadsC,*houses.values()]:
 for ob in c.objects:ob.select_set(True)
bpy.ops.export_scene.gltf(filepath=str((out/'donggung-wolji-raw.glb').resolve()),export_format='GLB',use_selection=True,export_apply=True,export_extras=True)
if '--render' in args:
 for name,cam in cams.items():
  scene.camera=cam;scene.render.filepath=str((out/f'donggung-wolji-{name}.jpg').resolve());bpy.ops.render.render(write_still=True)
