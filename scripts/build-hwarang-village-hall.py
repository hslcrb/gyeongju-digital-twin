"""The publicly shown Hwarang Village Exhibition Hall, its exterior apron and DEM."""
from pathlib import Path
import bpy,math,json,gzip,bisect,random,os,sys
from mathutils import Vector,Matrix
if 'BLENDER_VENDOR' in os.environ:sys.path.insert(0,os.environ['BLENDER_VENDOR'])
from shapely.geometry import Polygon,Point,LineString,box
from shapely.geometry.polygon import orient
from shapely import constrained_delaunay_triangles
from shapely.ops import unary_union
args=sys.argv[sys.argv.index('--')+1:]; layout,regional,out=map(Path,args[:3]);out.mkdir(exist_ok=True,parents=True)
D=json.loads(layout.read_text()); G=json.load(gzip.open(regional,'rt'))['grid']; H=G['heights']; rng=random.Random(27431)
bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene
def col(name):
 c=bpy.data.collections.new(name);scene.collection.children.link(c);return c
ground=col('01 · 실제 지형 · 지오레퍼런스')
entry=col('02 · 동쪽 공개 진입 광장')
hall=col('03 · 곡면 석벽과 성가퀴')
roof=col('04 · 옥상 석재 데크와 한옥 외관')
door=col('05 · 붉은 기둥과 공개 전면')
context=col('90 · 주변 실제 DSM · Blender 렌더 전용')
rig=col('91 · 검증 카메라·조명')
C={
'grass':((.109,.182,.071),(.272,.336,.159)), 'walk':((.373,.33,.264),(.568,.49,.378)),
'pave':((.468,.398,.300),(.628,.526,.392)), 'road':((.079,.083,.079),(.126,.127,.119)),
'kerb':((.33,.349,.323),(.49,.49,.423)), 'stone':((.418,.421,.395),(.595,.604,.563)),
'mortar':((.29,.30,.287),(.40,.409,.38)), 'top':((.42,.44,.426),(.57,.58,.56)),
'black':((.043,.045,.043),(.070,.074,.067)), 'bronze':((.161,.081,.036),(.315,.173,.083)),
'red':((.35,.071,.035),(.577,.140,.072)), 'green':((.075,.169,.097),(.151,.254,.144)),
'tile':((.07,.077,.072),(.131,.128,.118)), 'window':((.015,.029,.031),(.048,.067,.063)),
}
def mat(n,c,r,metal=0):
 m=bpy.data.materials.new(n);m.diffuse_color=(*c,1);m.use_nodes=True
 bs=m.node_tree.nodes.get('Principled BSDF')
 bs.inputs['Base Color'].default_value=(*c,1);bs.inputs['Roughness'].default_value=r;bs.inputs['Metallic'].default_value=metal
 node=m.node_tree.nodes.new('ShaderNodeVertexColor');node.layer_name='WallColor';m.node_tree.links.new(node.outputs['Color'],bs.inputs['Base Color'])
 return m
M={k:mat('Hwarang · '+k,v[1],.32 if k=='window' else .90,.27 if k=='window' else 0.) for k,v in C.items()}
class B:
 def __init__(self): self.v=[];self.f=[];self.colors=[];self.mat=[]
 def add(self,v,f,finish,pattern=None):
  i=len(self.v);self.v.extend(v);self.f.extend(tuple(i+j for j in q) for q in f);self.mat.extend([finish]*len(f))
  a,b=C[finish]
  shade=rng.uniform(.16,.88)
  for q in v:
   t=shade if pattern is None else max(0,min(1,pattern(*q)))
   self.colors.append(tuple(o+(p-o)*t for o,p in zip(a,b)))
 def draw(self,name,c,xf=lambda x:x):
  if not self.f:return None
  m=bpy.data.meshes.new(name);m.from_pydata([tuple(x/1000 for x in xf(v)) for v in self.v],[],self.f);m.update()
  ob=bpy.data.objects.new(name,m);c.objects.link(ob)
  i=list(dict.fromkeys(self.mat)); indices={v:n for n,v in enumerate(i)}
  for k in i:m.materials.append(M[k])
  for p,k in zip(m.polygons,self.mat):p.material_index=indices[k]
  a=m.color_attributes.new(name='WallColor',type='FLOAT_COLOR',domain='POINT')
  a.data.foreach_set('color',[t for v in self.colors for t in (*v,1.)])
  return ob
def cube(b,x,y,z,w,d,h,finish,ang=0.):
 c,s=math.cos(ang),math.sin(ang)
 vert=[(x+i*c*w/2-j*s*d/2,y+i*s*w/2+j*c*d/2,z+k*h) for k in (0,1) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))]
 b.add(vert,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],finish)
def cylinder(b,x,y,z,r,h,finish,n=12):
 v=[(x+r*(1.-.04*k)*math.cos(i*math.tau/n),y+r*(1.-.04*k)*math.sin(i*math.tau/n),z+k*h) for k in (0,1) for i in range(n)]
 b.add(v,[tuple(range(n-1,-1,-1)),tuple(range(n,n*2))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],finish)
foot=orient(Polygon(D['rings']['outer']),sign=1.)
annex=Polygon(D['rings']['annex']).intersection(foot)
upper=Polygon(D['rings']['upperWing']).intersection(foot)
plaza=Polygon(D['rings']['arrival']).difference(foot.buffer(.08))
outer=box(*D['rect']);datum=D['plazaLevel']; a,b,c,d=D['rect']
terrace=foot.union(plaza)
route=unary_union([LineString(p).buffer(2.35,cap_style=2) for p in D['route']]).intersection(outer).difference(foot)
def dsm(x,y):
 u=(x-G['x'])/G['step'];v=(y-G['y'])/G['step'];i,j=int(u),int(v);a,b=u-i,v-j
 p,q,r,s=H[j][i],H[j][i+1],H[j+1][i],H[j+1][i+1]
 return 2*(p+(q-p)*a+(s-q)*b if a>=b else p+(s-r)*a+(r-p)*b)
def high(x,y):
 xs,ys=D['xs'],D['ys'];h=D['heights'];i=max(0,min(len(xs)-2,bisect.bisect_right(xs,x)-1));j=max(0,min(len(ys)-2,bisect.bisect_right(ys,y)-1))
 a=(x-xs[i])/(xs[i+1]-xs[i]);b=(y-ys[j])/(ys[j+1]-ys[j]);p,q,r,s=h[j][i],h[j][i+1],h[j+1][i],h[j+1][i+1]
 return 2*(p*(1-a)*(1-b)+q*a*(1-b)+r*(1-a)*b+s*a*b)
def ease(x):
 x=max(0.,min(x,1.));return x*x*(3-2*x)
def h(x,y):
 a,b,c,d=D['rect']
 edge=ease(min(x-a,c-x,y-b,d-y)/16)
 flat=1-ease(terrace.distance(Point(x,y))/13)
 v=high(x,y)*(1-flat)+datum*flat
 return dsm(x,y)*(1-edge)+v*edge
def vary(x,y,z):return .53+.26*math.sin(.078*x+.023*y)+.16*math.sin(.29*x-.22*y)
def polygons(v):
 if v.geom_type=='Polygon' and not v.is_empty:yield v
 elif hasattr(v,'geoms'):
  for g in v.geoms:yield from polygons(g)
def triangulate(geom,step):
 if geom.is_empty:return
 x0,y0,x1,y1=geom.bounds
 for j in range(math.floor(y0),math.ceil(y1),step):
  for i in range(math.floor(x0),math.ceil(x1),step):
   for p in polygons(geom.intersection(box(i,j,i+step,j+step))):
    for t in constrained_delaunay_triangles(p).geoms:
     if t.area<.00007:continue
     q=list(t.exterior.coords)[:-1];yield q if t.exterior.is_ccw else q[::-1]
def surf(name,shape,step,z,finish,c):
 batch=B()
 for t in triangulate(shape,step):batch.add([(x,y,z(x,y)) for x,y in t],[(0,1,2)],finish,vary)
 return batch.draw(name,c)
surf('Hwarang_DSM_PhysicalInset',outer.difference(plaza.union(route).union(foot)),4,h,'grass',ground)
surf('Hwarang_Mapped_VisitorApproach_971088526',route.difference(plaza),2,lambda x,y:h(x,y)+.065,'road',entry)
surf('Hwarang_Visible_EntryApron',plaza,2,lambda x,y:h(x,y)+.057,'pave',entry)
groundDeck=foot.difference(annex); Zfire=datum+10.25
cx,cy=D['point'];ex,ey=D['facadeCenter'];V=Vector((ex-cx,ey-cy)).normalized();W=Vector((-V.y,V.x))
facadeOrigin=Point(ex,ey);fa=math.atan2(W.y,W.x)
def face(u,v,z):return (ex+W.x*u+V.x*v,ey+W.y*u+V.y*v,datum+z)
# Smooth geological appearance is from dressed stone blocks, never an attached picture.
shell=B();blocks=B();over=B();notches=B()
ext=list(foot.exterior.coords)
def prism_between(dst,a,b,left,right,lo,hi,m):
 x,y=a;xx,yy=b;dx,dy=xx-x,yy-y;d=math.hypot(dx,dy)
 if d<1e-6:return
 n=(dy/d,-dx/d)
 v=[(p[0]+q*n[0],p[1]+q*n[1],z) for z in (lo,hi) for p,q in ((a,right),(b,right),(b,left),(a,left))]
 dst.add(v,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m)
def entrance(x,y):
 p=Vector((x-ex,y-ey));return abs(p.dot(W))<5.65 and p.dot(V)>-3.6
for a,b in zip(ext,ext[1:]):
 n=math.ceil(math.dist(a,b)/1.28);dx,dy=b[0]-a[0],b[1]-a[1]
 for i in range(n):
  p=(a[0]+dx*i/n,a[1]+dy*i/n);q=(a[0]+dx*(i+1)/n,a[1]+dy*(i+1)/n);mx,my=(p[0]+q[0])*.5,(p[1]+q[1])*.5
  gate=entrance(mx,my)
  prism_between(shell,p,q,-.29,.02,datum+(3.23 if gate else -.56),Zfire,'mortar')
  prism_between(over,p,q,-.28,.25,Zfire-.05,Zfire+.35,'kerb')
  if not (Point(mx,my).distance(Point(cx-15,cy+13))<14):
   aa=(p[0]+.22*(q[0]-p[0]),p[1]+.22*(q[1]-p[1]));bb=(q[0]-.22*(q[0]-p[0]),q[1]-.22*(q[1]-p[1]))
   prism_between(over,aa,bb,-.27,.19,Zfire+.33,Zfire+.93,'stone')
  if mx>cx and i%2==0 and not gate:
   aa=(p[0]+.19*(q[0]-p[0]),p[1]+.19*(q[1]-p[1]));bb=(q[0]-.19*(q[0]-p[0]),q[1]-.19*(q[1]-p[1]))
   prism_between(notches,aa,bb,-.03,.37,datum+6.13,datum+6.64,'black')
shoreline=LineString(ext);L=shoreline.length
for k in range(15):
 z=datum-.41+k*.71
 span=L/max(2,round(L/1.15));phase=span*.48 if k%2 else 0.
 for i in range(round(L/span)):
  s=span*i+phase
  if s+span*.96>L:continue
  p=shoreline.interpolate(s+.028).coords[0];q=shoreline.interpolate(s+span-.032).coords[0]
  m=shoreline.interpolate(s+span*.51)
  if entrance(m.x,m.y) and k<6:continue
  prism_between(blocks,p,q,.015,.092+rng.uniform(.01,.055),z,z+.657,'stone')
for name,b in [('StoneCurve_ExteriorShell',shell),('StoneCourse_DressedBlocks',blocks),('Parapet_Crenellations',over),('Facade_ShadowRecesses',notches)]:b.draw('Hwarang_'+name,hall)
surf('Hwarang_RoofDeck_OpenExterior',foot.buffer(-.20),3,lambda *_:Zfire,'top',roof)
surf('Hwarang_Annex_UpperTerrace',annex,3,lambda *_:Zfire+1.26,'walk',roof)
surf('Hwarang_UpperWing_Roof',upper,2,lambda *_:Zfire+3.25,'top',roof)
surf('Hwarang_RoofGarden_WalkTrace',Polygon(D['rings']['roofWalk']).intersection(foot),2,lambda *_:Zfire+.044,'walk',roof)
for index,key in enumerate(('roofGreenA','roofGreenB')):
 geom=Polygon(D['rings'][key]).intersection(foot)
 surf(f'Hwarang_RoofGarden_Planting_{index+1}',geom,2,lambda *_:Zfire+.17,'grass',roof) 
nw=B()
for shape,z in [(annex,1.25),(upper,3.25)]:
 for polys in polygons(orient(shape,sign=1.)):
  for a,b in zip(list(polys.exterior.coords),list(polys.exterior.coords)[1:]):
   prism_between(nw,a,b,-.06,.06,Zfire,Zfire+z,'stone')
nw.draw('Hwarang_RoofWing_ExteriorWalls',roof)

# Splayed curved traditional entrance roof in front of a sealed, opaque-glass exterior.
timber=B();frame=B();glazing=B();ceramic=B();soff=B();tr=B()
for i in range(6):
 u=-7.1+2.84*i
 cylinder(timber,u,3.43,0.,.29,3.03,'red',16)
 cube(timber,u,3.43,0,.71,.66,.17,'stone')
 cube(timber,u,3.39,2.91,.94,.73,.18,'bronze')
cube(soff,0,2.46,3.115,15.76,2.21,.20,'bronze')
cube(soff,0,3.32,2.84,15.05,.31,.245,'bronze')
for k in range(51):cube(soff,-7.49+k*.30,3.55,3.12,.11,.54,.14,'bronze')
cube(soff,0,3.40,2.71,4.25,.22,.46,'black')
# Seal the photo-shown facade. This backing prevents accidental views through
# the shell but deliberately provides no room, door controls or interior.
cube(glazing,0,-1.02,.0,14.5,.29,3.30,'window')
for sign in (-1,1):
 cube(soff,sign*6.02,-.15,.0,1.1,1.75,3.15,'stone')
cube(frame,0,-.14,.018,11.30,.52,.171,'kerb')
for i in range(14):
 u=-5.19+i*.77;cube(glazing,u,-.37,.18,.717,.11,2.47,'window')
 cube(frame,u-.36,-.30,.14,.058,.17,2.61,'black')
cube(frame,0,-.30,.12,11.12,.14,.13,'black')
cube(frame,0,-.30,2.66,11.12,.14,.14,'black')
def porch(u,t):
 x=u; y=3.98-4.15*t+(abs(u)/7.72)**2*.24
 z=3.39+1.31*t**1.55+.285*(abs(u)/7.72)**6*(1-t)**2
 return (x,y,z)
for i in range(56):
 u=-7.72+i*.276;v=u+.276
 for j in range(10):
  a,b=j/10,(j+1)/10;q=[porch(u,a),porch(v,a),porch(v,b),porch(u,b)]
  ceramic.add(q,[(0,1,2,3)],'tile')
  r=[porch(u-.054,a),porch(u+.052,a),porch(u+.052,b),porch(u-.054,b)]
  ceramic.add([(x,y,z+.065) for x,y,z in r],[(0,1,2,3)],'black')
for name,Ba in [('Entry_Posts',timber),('Entry_Mullions',frame),('Entry_OpaqueGlazing',glazing),('Entry_CeramicCanopy',ceramic),('Entry_TimberAndRafters',soff)]:
 Ba.draw('Hwarang_'+name,door,lambda p:face(*p))
fontFile=Path('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc')
if fontFile.exists():
 glyph=bpy.data.curves.new('Hwarang public entrance lettering','FONT');glyph.body='화랑 전시관';glyph.font=bpy.data.fonts.load(str(fontFile))
 glyph.align_x='CENTER';glyph.align_y='CENTER';glyph.size=.00046
 ob=bpy.data.objects.new('Hwarang_Entry_PublicLettering',glyph);door.objects.link(ob)
 ob.location=Vector(face(0.,3.525,2.94))*.001
 ob.rotation_euler=Matrix(((W.x,0,V.x),(W.y,0,V.y),(0,1,0))).to_euler()
 m=bpy.data.materials.new('Hwarang Lettering Ivory');m.diffuse_color=(.76,.68,.50,1);glyph.materials.append(m)
 bpy.context.view_layer.objects.active=ob;ob.select_set(True);bpy.ops.object.convert(target='MESH');ob.select_set(False)
def pavilion(p,idx):
 x0,y0=p['pos'];w,d=p['width'],p['depth']; c,s=math.cos(p['rot']),math.sin(p['rot']);h0=Zfire+(.18 if idx==0 else .51)
 def xf(v):return(x0+v[0]*c-v[1]*s,y0+v[0]*s+v[1]*c,h0+v[2])
 structure=B();cov=B();features=B()
 cube(structure,0,0,0,w*.91,d*.89,.29,'stone')
 for x in (-w*.37,0,w*.37):
  for y in (-d*.35,d*.35):
   cylinder(structure,x,y,.31,.155,1.90,'red')
   cube(structure,x,y,2.00,.62,.57,.22,'green')
 for y in (-d*.34,d*.34):cube(structure,0,y,2.22,w*.84,.22,.20,'bronze')
 for x in (-w*.37,w*.37):cube(structure,x,0,2.22,.22,d*.86,.20,'bronze')
 for y in (-d*.35,d*.35):
  cube(structure,0,y,.48,w*.78,.10,.14,'bronze')
  for q in range(13):cube(structure,-w*.39+w*.065*q,y,.46,.047,.075,.44,'red')
 def skin(axis,u,t):
  if axis in (0,2):x=(2*u-1)*w*.5*(1-.42*t); y=(-1 if axis==0 else 1)*d*.5*(1-t)
  else:x=(-1 if axis==3 else 1)*w*.5*(1-.42*t);y=(2*u-1)*d*.5*(1-t)
  z=2.52+1.55*t**1.63+.36*abs(2*u-1)**6*(1-t)**3
  return (x,y,z)
 for axis in range(4):
  n=math.ceil((w if axis in (0,2) else d)/.27)
  for i in range(n):
   for j in range(10):
    u,v=i/n,(i+1)/n;t,k=j/10,(j+1)/10
    q=[skin(axis,u,t),skin(axis,v,t),skin(axis,v,k),skin(axis,u,k)]
    f=(0,1,2,3) if (Vector(q[1])-Vector(q[0])).cross(Vector(q[2])-Vector(q[0])).z>0 else (3,2,1,0)
    cov.add(q,[f],'tile')
    q=[skin(axis,u+.15/n,t),skin(axis,u+.36/n,t),skin(axis,u+.36/n,k),skin(axis,u+.15/n,k)]
    features.add([(x,y,z+.051) for x,y,z in q],[f],'black')
 for i in range(math.ceil(w*.58/.22)):cube(features,-w*.29+i*.22,0,4.03,.25,.28,.14,'tile')
 for n,b in [('Timber',structure),('HippedShell',cov),('CeramicCourses',features)]:b.draw(f'Hwarang_TerracePavilion_{idx+1}_{n}',roof,xf)
for i,p in enumerate(D['roofHanok']):pavilion(p,i)
# Streetscape validation contains only true terrain around the scoped asset.
surf('Hwarang_Regional_DSM_Context',box(-3350,2760,-2530,3500).difference(outer),18,dsm,'grass',context)
def rigobject(n,d):
 o=bpy.data.objects.new(n,d);rig.objects.link(o);return o
sun=rigobject('Warm side daylight',bpy.data.lights.new('Warm side daylight','SUN'));sun.data.energy=2.45;sun.data.angle=.12;sun.rotation_euler=(.53,-.54,-.40)
world=bpy.data.worlds.new('Gyeongju hill ambient');world.use_nodes=True;scene.world=world
world.node_tree.nodes.get('Background').inputs[0].default_value=(.46,.56,.65,1);world.node_tree.nodes.get('Background').inputs[1].default_value=.78
cams={}
for n,eye,target,lens in [
 ('entrance',(-2877.,3192.,datum+3.35),(-2912.,3193.,datum+5.2),24),
 ('context',(-2864.,3146.,datum+60.),(-2929.,3195.,datum+4.1),39),
 ('canopy',(-2887.,3187.,datum+2.68),(-2900.,3194.,datum+3.23),25),
]:
 c=rigobject(n,bpy.data.cameras.new(n));c.location=Vector(eye)*.001;c.rotation_euler=(Vector(target)*.001-c.location).to_track_quat('-Z','Y').to_euler()
 c.data.clip_start=.00008;c.data.clip_end=18;c.data.lens=lens;cams[n]=c
scene.camera=cams['entrance'];scene.render.engine='CYCLES';scene.cycles.samples=21;scene.cycles.use_denoising=False
scene.render.resolution_x=1280;scene.render.resolution_y=810;scene.render.image_settings.file_format='JPEG'
scene['evidence']='Gyeongju city public site map & exterior / KTO public exterior photography / Esri World Imagery roof trace / OSM / Copernicus DEM'
scene['scope']=D['limits']
bpy.ops.wm.save_as_mainfile(filepath=str((out/'hwarang-village-hall.blend').resolve()),compress=True)
bpy.ops.object.select_all(action='DESELECT')
for c in (ground,entry,hall,roof,door):
 for o in c.objects:o.select_set(True)
bpy.ops.export_scene.gltf(filepath=str((out/'hwarang-village-hall-raw.glb').resolve()),export_format='GLB',use_selection=True,export_apply=True,export_extras=True)
if '--render' in args:
 for n,c in cams.items():
  scene.camera=c;scene.render.filepath=str((out/f'hwarang-hall-{n}.jpg').resolve());bpy.ops.render.render(write_still=True)
