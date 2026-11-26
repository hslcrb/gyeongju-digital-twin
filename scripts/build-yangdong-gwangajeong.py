"""Public exterior and open roof plan of Gwangajeong, with real DSM and approach."""
import bpy,gzip,json,math,os,sys,random,bisect
from pathlib import Path
from mathutils import Vector
if 'BLENDER_VENDOR' in os.environ:sys.path.insert(0,os.environ['BLENDER_VENDOR'])
from shapely.geometry import Polygon,LineString,Point,box
from shapely import constrained_delaunay_triangles
from shapely.ops import transform
args=sys.argv[sys.argv.index('--')+1:];f,region,out=map(Path,args[:3]);out.mkdir(exist_ok=True,parents=True)
D=json.loads(f.read_text());P=json.load(gzip.open(region,'rt'))['grid'];H=P['heights'];R=random.Random(1714)
bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene
def coll(name):
 c=bpy.data.collections.new(name);scene.collection.children.link(c);return c
ground=coll('01 · 공개 접근로와 실제 DSM')
yard=coll('02 · 낮은 석담 및 외부 마당')
exterior=coll('03 · 관가정 공개 외관')
roofC=coll('04 · 실제 마당 구멍이 있는 기와지붕')
context=coll('90 · 주변 산지 DSM · Blender 장면에서만')
rig=coll('91 · 검증 카메라와 조명')
pal={
 'grass':((.166,.238,.092),(.256,.310,.119)),
 'soil':((.389,.309,.221),(.455,.376,.287)),
 'foot':((.424,.373,.265),(.513,.456,.345)),
 'stone':((.277,.254,.213),(.471,.424,.339)),
 'darkstone':((.169,.152,.126),(.305,.278,.238)),
 'roof':((.061,.064,.061),(.120,.124,.118)),
 'ridged':((.102,.106,.102),(.191,.189,.175)),
 'plaster':((.571,.490,.360),(.687,.609,.457)),
 'wood':((.203,.125,.076),(.317,.213,.139)),
 'railing':((.181,.133,.089),(.282,.211,.141)),
 'woodDark':((.095,.060,.032),(.184,.109,.059)),
}
def mat(n,c,rough=.82):
 m=bpy.data.materials.new(n);m.use_nodes=True;m.diffuse_color=(*c,1)
 p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*c,1);p.inputs['Roughness'].default_value=rough
 v=m.node_tree.nodes.new('ShaderNodeVertexColor');v.layer_name='YangdongFinish';m.node_tree.links.new(v.outputs['Color'],p.inputs['Base Color'])
 return m
M=mat('Yangdong baked vertex coloration',(.3,.27,.21),.89)
class B:
 def __init__(self):self.v=[];self.f=[];self.c=[]
 def add(self,v,f,m,weight=None):
  k=len(self.v);self.v.extend(v);self.f.extend(tuple(k+i for i in q) for q in f)
  a,b=pal[m]
  for i,q in enumerate(v):
   t=R.uniform(.16,.83) if weight is None else max(0,min(1,weight(*q)))
   self.c.append(tuple(p+(q-p)*t for p,q in zip(a,b)))
 def make(self,name,col,convert=lambda p:p):
  if not self.f:return None
  mesh=bpy.data.meshes.new(name);mesh.from_pydata([tuple(n/1000 for n in convert(v)) for v in self.v],[],self.f);mesh.update()
  ob=bpy.data.objects.new(name,mesh);col.objects.link(ob);mesh.materials.append(M)
  a=mesh.color_attributes.new(name='YangdongFinish',type='FLOAT_COLOR',domain='POINT')
  a.data.foreach_set('color',[v for c in self.c for v in (*c,1.)]);return ob
def box3(b,x,y,z,w,d,h,color):
 if min(w,d,h)<=0:return
 v=[(x+i*w/2,y+j*d/2,z+k*h) for k in (0,1) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))]
 b.add(v,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],color)
def cyl(b,x,y,z,a,height,color,n=9):
 v=[(x+math.cos(i*math.tau/n)*a*(1.-.1*k),y+math.sin(i*math.tau/n)*a*(1.-.1*k),z+k*height) for k in (0,1) for i in range(n)]
 f=[tuple(range(n-1,-1,-1)),tuple(range(n,n*2))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
 b.add(v,f,color)
def terrain0(x,y):
 u=(x-P['x'])/P['step'];v=(y-P['y'])/P['step'];i,j=int(u),int(v);a,b=u-i,v-j
 p,q,r,s=H[j][i],H[j][i+1],H[j+1][i],H[j+1][i+1]
 return 2*(p+(q-p)*a+(s-q)*b if a>=b else p+(s-r)*a+(r-p)*b)
def hires(x,y):
 xs,ys=D['xSamples'],D['ySamples'];g=D['heights'];i=max(0,min(len(xs)-2,bisect.bisect_right(xs,x)-1));j=max(0,min(len(ys)-2,bisect.bisect_right(ys,y)-1))
 a=(x-xs[i])/(xs[i+1]-xs[i]);b=(y-ys[j])/(ys[j+1]-ys[j]);p,q,r,s=g[j][i],g[j][i+1],g[j+1][i],g[j+1][i+1]
 return 2*(p*(1-a)*(1-b)+q*a*(1-b)+r*(1-a)*b+s*a*b)
def smooth(x):
 a=max(0,min(1,x));return a*a*(3-2*a)
area=box(*D['rect']);house=Polygon(D['outer'],[D['courtyard']]);hole=Polygon(D['courtyard']); O=Polygon(D['outer'])
base=D['siteDatum']; a0,b0,a1,b1=D['rect']
# Photos show a level earthen terrace below the raised public front; grades are approximated.
tx,ty=D['outer'][0];ux,uy=D['outer'][1]
theta=math.atan2(uy-ty,ux-tx)
def TF(x,y):return (tx+x*math.cos(theta)-y*math.sin(theta),ty+x*math.sin(theta)+y*math.cos(theta))
terrace=Polygon([TF(x,y) for x,y in ((-3.9,-21.8),(16.9,-21.8),(19.54,-19.55),(19.54,-15.45),(-4.,-15.45))]).intersection(area)

def surface(x,y):
 edge=smooth(min(x-a0,a1-x,y-b0,b1-y)/12)
 near=1-smooth(O.distance(Point(x,y))/8)
 v=base-.34+(hires(x,y)-base+.34)*(1-near*.97)
 flat=1-smooth(terrace.distance(Point(x,y))/5.0)
 v=v*(1-flat)+(base-.61)*flat
 return terrain0(x,y)*(1-edge)+v*edge
def polys(g):
 if g.geom_type=='Polygon' and not g.is_empty:yield g
 elif hasattr(g,'geoms'):
  for a in g.geoms:yield from polys(a)
def triangles(g,step):
 a,b,c,d=g.bounds
 for y in range(math.floor(b),math.ceil(d),step):
  for x in range(math.floor(a),math.ceil(c),step):
   for t in polys(g.intersection(box(x,y,x+step,y+step))):
    for tr in constrained_delaunay_triangles(t).geoms:
     if tr.area<.00008:continue
     q=list(tr.exterior.coords)[:-1];yield q if tr.exterior.is_ccw else q[::-1]
def gmesh(name,geom,step,fn,finish,col,pattern=None):
 if geom.is_empty:return
 b=B()
 for q in triangles(geom,step): b.add([(x,y,fn(x,y)) for x,y in q],[(0,1,2)],finish,pattern)
 return b.make(name,col)
def grass(x,y,z):return .51+.24*math.sin(x*.091+y*.048)+.17*math.sin(x*.15-y*.241)
# Exact footprint courtyard remains physically open to sky. No private floorplan geometry.
def local_yard(poly):
 a,b=poly.bounds[:2];c,d=poly.bounds[2:];return box(a-2.7,b-4.0,c+3.1,d+2.6).intersection(area)
public=local_yard(O).union(terrace).difference(O).intersection(area)
visitor=LineString(D['approach']).buffer(.93,cap_style=2).intersection(area).difference(O)
earth=area.difference(public.union(visitor)).difference(house).difference(hole)
gmesh('Gwangajeong_DSM_PhysicalInset',earth,3,surface,'grass',ground,grass)
gmesh('Gwangajeong_PublicForecourt_Approx',public.difference(visitor),2,surface,'soil',yard,grass)
gmesh('Gwangajeong_Approach_OSM374018352',visitor,2,lambda x,y:surface(x,y)+.035,'foot',ground,grass)
gmesh('Gwangajeong_Courtyard_Empty',hole,1,lambda x,y:base-.27,'soil',yard,grass)
dictW={str(k):v for k,v in D['walls'].items()}
perimeter=B();cap=B()
for key,pts in dictW.items():
 for a,b in zip(pts,pts[1:]):
  d=math.dist(a,b);n=max(1,math.ceil(d/.76));dx,dy=b[0]-a[0],b[1]-a[1];nx,ny=-dy/d,dx/d
  for i in range(n):
   p=(a[0]+dx*(i+.025)/n,a[1]+dy*(i+.025)/n);q=(a[0]+dx*(i+.975)/n,a[1]+dy*(i+.975)/n)
   def seg(batch,zoff,height,half,finish):
    v=[(base0[0]+w*nx,base0[1]+w*ny,surface(*base0)+zoff+k*height) for k in (0,1) for base0,w in ((p,-half),(q,-half),(q,half),(p,half))]
    batch.add(v,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],finish)
   for j in range(3):seg(perimeter,.28*j,.274,.235+R.uniform(-.027,.027),'stone')
   seg(cap,.83,.15,.285,'roof')
perimeter.make('Gwangajeong_Public_StoneBoundary',yard);cap.make('Gwangajeong_Public_WallCap',yard)
# A modest roofed threshold appears in published exterior photographs. Its spacing
# uses the mapped break between the two observed OSM stone-wall endpoints only.
gateA=dictW['789729295'][0];gateB=dictW['789729294'][-1]
gateX,gateY=((a+b)*.5 for a,b in zip(gateA,gateB))
gateAngle=math.atan2(gateB[1]-gateA[1],gateB[0]-gateA[0])
gca,gsa=math.cos(gateAngle),math.sin(gateAngle);gateW=math.dist(gateA,gateB)
gateH=surface(gateX,gateY)
def gateTransform(v):return (gateX+v[0]*gca-v[1]*gsa,gateY+v[0]*gsa+v[1]*gca,gateH+v[2])
g= B();gRoof=B()
for x in (-gateW*.41,gateW*.41):
 box3(g,x,0,0,.66,.62,.21,'stone');box3(g,x,0,.19,.216,.225,2.24,'woodDark')
box3(g,0,0,2.30,gateW*.97,.32,.19,'wood');box3(g,0,0,2.52,gateW*1.09,.38,.14,'woodDark')
for j in range(math.ceil(gateW/.20)+2):
 x=-gateW*.57+j*.188
 for sign in (-1,1):
  v=[(x+side*.094,sign*.88*t,2.59+.46*(1-t)**1.63+.07*(abs(x)/(gateW*.57))**4)
     for t in (0,1) for side in (-1,1)]
  gRoof.add(v,[(0,1,3,2) if sign>0 else (2,3,1,0)],'roof')
  box3(gRoof,x,0,3.084,.20,.23,.12,'ridged')
g.make('Gwangajeong_Public_OuterGateTimber',yard,gateTransform)
gRoof.make('Gwangajeong_Public_OuterGateRoof',yard,gateTransform)

# Align authored exterior trims with the official footprint orientation.
x0,y0=D['outer'][0];x1,y1=D['outer'][1];A=math.atan2(y1-y0,x1-x0);ca,sa=math.cos(A),math.sin(A)
def L(p):
 dx,dy=p[0]-x0,p[1]-y0
 return (dx*ca+dy*sa,-dx*sa+dy*ca)
def X(p):return (x0+p[0]*ca-p[1]*sa,y0+p[0]*sa+p[1]*ca,base+p[2])
def XL(x,y):return L((x,y))
localO=[L(p) for p in D['outer']];localHole=[L(p) for p in D['courtyard']]
local=Polygon(localO,[localHole]);lp=Polygon(localO);lin=LineString(localO);lh=LineString(localHole)
plinth=B();stone=B();wall=B();frame=B();veranda=B();upper=B();roof=B();tiles=B();ridge=B()
# Trap no hidden interior walls: model just the public-facing envelope and sky-open outline.
for q in triangles(local,1):plinth.add([(x,y,.04) for x,y in q],[(0,1,2)],'stone')
for a,b in zip(localO,localO[1:]):
 d=math.dist(a,b);dx,dy=(b[0]-a[0])/d,(b[1]-a[1])/d
 n=max(1,math.ceil(d/.73))
 for j in range(n):
  x,y=a[0]+dx*d*(j+.5)/n,a[1]+dy*d*(j+.5)/n; p1=x+dx*d*.47/n,y+dy*d*.47/n;p2=x-dx*d*.47/n,y-dy*d*.47/n
  verts=[(Q[0]+u*(-dy)*.28,Q[1]+u*dx*.28,-.39+z*.62) for z in (0,1) for Q,u in ((p2,-1),(p1,-1),(p1,1),(p2,1))]
  stone.add(verts,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],'stone')
 if abs(a[1]+15.9)<.06 and abs(b[1]+15.9)<.06:continue
 # Windowless/shallow graphic gables are not a reconstructed rear house or room plan.
 outset=.49; p=(a[0]-dy*outset,a[1]+dx*outset);q=(b[0]-dy*outset,b[1]+dx*outset)
 wall.add([(x,y,z) for z in (.12,2.14) for x,y in (p,q)],[(3,1,0,2)],'plaster')
 for x,y in (p,q):box3(frame,x,y,.13,.19,.19,2.18,'woodDark')
front=-15.35
# Raised public-visible west end and open side railing, observed in photographic views.
for x in [-3.54,-.79,2.04,4.68,7.13,9.66,12.02,14.37,16.82,19.0]:
 box3(stone,x,front,.05,.58,.54,.22,'darkstone')
 if x<=2.04:cyl(frame,x,front,.29,.151,2.31,'wood',11)
 else:box3(frame,x,front,.34,.21,.21,2.26,'wood')
 box3(upper,x,front,2.41,.51,.54,.19,'woodDark')
box3(upper,7.8,front,2.44,23.2,.39,.19,'woodDark')
box3(veranda,-.73,front+.64,.52,5.54,1.56,.16,'woodDark')
for i in range(31):box3(veranda,-3.40+.177*i,front+.63,.682,.168,1.51,.041,'wood')
for l in (-3.52,2.0):
 for j in range(7):box3(veranda,l,front+.1+j*.16,.72,.062,.07,.63,'railing')
 box3(veranda,l,front+.58,1.35,.10,1.15,.092,'railing')
for x in range(15):box3(veranda,-3.38+x*.365,front-.03,.72,.058,.067,.59,'railing')
box3(veranda,-.78,front-.02,1.31,5.60,.12,.08,'railing')
for x,d in ((3.26,2.28),(5.89,2.13),(11.0,2.2),(13.25,2.2),(15.63,2.12),(18.0,1.90)):
 box3(wall,x,front+.14,.36,d,.11,1.98,'plaster')
 box3(frame,x,front+.072,2.11,d,.093,.11,'woodDark')
 for a in (-1,1):box3(frame,x+a*d*.37,front+.053,.44,.062,.087,1.63,'wood')
# External threshold shown as closed wood leaves: no walkable private rooms.
for x in (8.03,8.90):
 box3(wall,x,front+.162,.32,.85,.12,2.06,'wood')
 for j in range(6):box3(frame,x-.35+j*.14,front+.086,.36,.024,.045,1.95,'woodDark')
for i in range(4):
 box3(stone,8.46,front-.18-i*.24,.05-i*.115,2.15,.30,.15,'stone')
# Native mesh roof preserves the courtyard void; eaves sweep up around mapped corners.
def roof_h(x,y):
 d=min(lin.distance(Point(x,y)),lh.distance(Point(x,y)))
 wing=2.7 if y<-10.4 else 2.43
 z=2.65+wing*(min(d/3.08,1)**1.54)
 # Slightly higher along the foreground end; not a restoration drawing.
 return z + .04*math.sin(x*.52-y*.25)
for t in triangles(local,1):
 roof.add([(x,y,roof_h(x,y)) for x,y in t],[(0,1,2)],'roof')
# Roof strip courses cover the tile field; clip every strip against both actual OSM rings.
for i in range(-17,79):
 x=i*.25
 line=LineString([(x,-16.1),(x,.17)]).intersection(local)
 for seg in (line.geoms if hasattr(line,'geoms') else [line]):
  if seg.geom_type!='LineString' or seg.length<.36:continue
  n=math.ceil(seg.length/.55)
  for j in range(n):
   a=seg.interpolate(j/n,normalized=True).coords[0];b=seg.interpolate((j+1)/n,normalized=True).coords[0]
   xx,yy=(a[0]+b[0])*.5,(a[1]+b[1])*.5
   slopeX=abs(roof_h(xx-.08,yy)-roof_h(xx+.08,yy))
   if slopeX>.25:continue
   v=[(v[0]+d,v[1],roof_h(v[0]+d,v[1])+h) for v in (a,b) for d,h in ((-.078,.022),(0,.067),(.078,.022))]
   tiles.add(v,[(0,1,4,3),(1,2,5,4)],'ridged')
for coords in [
 [(-3.55,-13.12),(18.95,-13.12)],
 [(2.56,-10.5),(2.55,-2.70)],
 [(12.91,-10.5),(12.88,-2.65)],
 [(2.56,-2.70),(12.88,-2.65)],
]:
 l=LineString(coords);count=math.ceil(l.length/.32)
 for i in range(count+1):
  x,y=l.interpolate(i/count,normalized=True).coords[0]
  box3(ridge,x,y,roof_h(x,y)+.035,.34,.27,.14,'ridged')
for n,b in [('StonePlinth',plinth),('StoneFootings',stone),('ExteriorInfill',wall),('TimberPosts',frame),('PublicVerandaRailing',veranda),('EaveBeams',upper)]:
 o=b.make('Gwangajeong_'+n,exterior,X);o['scope']='Public exterior study only'
for n,b in [('Roof_OSM10961795',roof),('CeramicCourses',tiles),('RidgeTiles',ridge)]:b.make('Gwangajeong_'+n,roofC,X)
# Render-context surrounding green terrain only. No occupied houses or other reconstructed sites.
margin=box(3440,18450,3960,18880).difference(area);gmesh('Yangdong_Wider_DSM_Backdrop',margin,18,terrain0,'grass',context,grass)
def rigob(n,d):
 o=bpy.data.objects.new(n,d);rig.objects.link(o);return o
sun=rigob('Soft late morning',bpy.data.lights.new('Soft late morning','SUN'));sun.data.energy=2.7;sun.rotation_euler=(.48,-.60,-.50);sun.data.angle=.115
world=bpy.data.worlds.new('Yangdong clear sky');world.use_nodes=True;scene.world=world
world.node_tree.nodes.get('Background').inputs[0].default_value=(.38,.50,.59,1);world.node_tree.nodes.get('Background').inputs[1].default_value=.65
cams={}
for n,eye,aim,lens in [
 ('public-approach',(*TF(5.0,-25.1),base+2.0),(*TF(6.4,-15.4),base+1.5),20),
 ('veranda-detail',(*TF(-4.0,-21.7),base+1.42),(*TF(.8,-14.95),base+1.55),26),
 ('roof-context',(3736.,18582.,base+34.),(3702.,18611.,base+1.20),42),
]:
 cam=rigob(n,bpy.data.cameras.new(n));cam.location=Vector(eye)*.001;cam.rotation_euler=(Vector(aim)*.001-cam.location).to_track_quat('-Z','Y').to_euler()
 cam.data.clip_start=.00007;cam.data.clip_end=13;cam.data.lens=lens;cams[n]=cam
scene.camera=cams['public-approach'];scene.render.engine='CYCLES';scene.cycles.samples=20;scene.cycles.use_denoising=False
scene.render.resolution_x=1280;scene.render.resolution_y=780;scene.render.image_settings.file_format='JPEG'
scene['site']='Yangdong UNESCO village — Gwangajeong publicly visible exterior subset only'
scene['attribution']=D['attribution']
scene['limits']='No occupied homes, rooms, shrine or private areas reconstructed; no access assertion. OSM geometry and publicly documented appearance.'
bpy.ops.wm.save_as_mainfile(filepath=str((out/'yangdong-gwangajeong.blend').resolve()),compress=True)
bpy.ops.object.select_all(action='DESELECT')
for c in (ground,yard,exterior,roofC):
 for o in c.objects:o.select_set(True)
bpy.ops.export_scene.gltf(filepath=str((out/'yangdong-gwangajeong-raw.glb').resolve()),export_format='GLB',use_selection=True,export_apply=True,export_extras=True)
if '--render' in args:
 for n,c in cams.items():
  scene.camera=c;scene.render.filepath=str((out/f'yangdong-{n}.jpg').resolve());bpy.ops.render.render(write_still=True)
