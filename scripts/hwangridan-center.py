"""Photo-based public facade of Hwangridan-gil Living Culture Center."""
import argparse,gzip,json,math,random,sys
from pathlib import Path
import bpy
from mathutils import Matrix,Vector

p=argparse.ArgumentParser(description=__doc__)
p.add_argument('output',type=Path)
p.add_argument('--render',action='store_true')
a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
out=a.output.resolve()
out.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene
rng=random.Random(105826)
palette={
 'plaster':((.68,.667,.62),.82), 'eaves':((.73,.73,.68),.81),
 'fascia':((.43,.415,.39),.88), 'slat':((.19,.10,.054),.72),
 'charcoal':((.042,.049,.051),.87), 'charcoal-light':((.066,.068,.066),.86),
 'charcoal-dark':((.028,.033,.034),.89), 'mortar':((.13,.131,.123),.99),
 'tile':((.044,.047,.052),.78),'tile-end':((.084,.082,.079),.8),
 'aluminum':((.111,.127,.135),.39),'glass':((.078,.192,.237),.19),
 'glass-reflection':((.12,.276,.36),.25), 'balustrade':((.31,.558,.62),.20),
 'light-metal':((.71,.697,.645),.40), 'ramp':((.56,.478,.367),.95),
 'concrete':((.49,.473,.43),.95), 'asphalt':((.078,.083,.091),.95),
 'powder':((.81,.797,.72),.68),'letters':((.031,.033,.034),.58),
 'tactile':((.72,.511,.075),.78),'banner':((.72,.71,.68),.85),
 'banner-type':((.27,.52,.40),.82),'lamp':((.92,.79,.45),.34),
}
mats={}; buf={}
for k,(c,r) in palette.items():
 m=bpy.data.materials.new(k);m.use_nodes=True
 bs=m.node_tree.nodes['Principled BSDF']
 bs.inputs['Base Color'].default_value=(*c,1);bs.inputs['Roughness'].default_value=r
 m.diffuse_color=(*c,1)
 if k=='balustrade':
  bs.inputs['Alpha'].default_value=.27
  bs.inputs['IOR'].default_value=1.44
 if k.startswith('glass'):
  bs.inputs['Coat Weight'].default_value=.32
 mats[k]=m

def f(g,m,ps):
 vs,fs=buf.setdefault((g,m),([],[]));fs.append(tuple(range(len(vs),len(vs)+len(ps))));vs.extend(ps)
def b(g,m,x,y,z,w,d,h):
 ps=[(x+w*i/2,y+d*j/2,z+h*k/2) for i,j,k in
  ((-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1))]
 for ix in ((3,2,1,0),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)):
  f(g,m,[ps[i] for i in ix])
def pipe(g,m,a,b,r=.035,n=12):
 t=(Vector(b)-Vector(a)).normalized()
 u=t.cross(Vector((1,0,0)))
 if u.length<.01:u=t.cross(Vector((0,1,0)))
 u.normalize();v=t.cross(u)
 rings=[[Vector(q)+r*(u*math.cos(i*math.tau/n)+v*math.sin(i*math.tau/n)) for i in range(n)] for q in (a,b)]
 x,y=rings
 for i in range(n):
  j=(i+1)%n
  f(g,m,(x[i],x[j],y[j],y[i]))
 f(g,m,list(reversed(x)));f(g,m,y)
def panel(g,x,y,z,w,h,divs=2,entry=False):
 # Reflective lower glazing is not a fabricated visitor interior behind the facade.
 b(g,'aluminum',x,y,z,w+.105,.11,h+.11)
 b(g,'glass',x,y-.061,z,w-.052,.029,h-.047)
 b(g,'glass-reflection',x,y-.077,z+h*.194,w-.09,.009,h*.51)
 for j in range(divs+1):
  d=-w/2+j*w/divs
  b(g,'aluminum',x+d,y-.087,z,.06,.077,h+.08)
 for dz in (-h/2,h/2):
  b(g,'aluminum',x,y-.087,z+dz,w+.06,.077,.052)
 if entry:
  b(g,'aluminum',x,y-.092,z+h*.51,w,.086,.14)
  for dx in (-.12,.12):pipe(g,'light-metal',(x+dx,y-.15,z-.36),(x+dx,y-.15,z-.06),.018,9)
def col(g,x,y,z0,z1,r=.152):
 pipe(g,'plaster',(x,y,z0),(x,y,z1),r,20)
 pipe(g,'eaves',(x,y,z1-.11),(x,y,z1),r+.064,20)
 pipe(g,'fascia',(x,y,z0),(x,y,z0+.10),r+.042,20)
def bricks(g,x,y,w,z0,z1):
 b(g,'mortar',x,y,(z0+z1)/2,w,.27,z1-z0)
 rows=math.floor((z1-z0)/.106)
 for k in range(rows):
  starts=(k%2)*.155
  for j in range(-1, math.ceil(w/.312)):
   aa=max(-w/2,-w/2+j*.312+starts+.008)
   bb=min(w/2,-w/2+(j+1)*.312+starts-.008)
   if bb-aa>.045:
    b(g,rng.choice(('charcoal','charcoal','charcoal-light','charcoal-dark')),
      x+(aa+bb)/2,y-.144,z0+(k+.5)*.106,bb-aa,.041,.092)

base='01 Ground floor | recess, glazing, brick and columns'
b(base,'charcoal',0,1.42,2.26,21.10,18.02,3.30)
# Different setback on the right leaves the projecting entrance canopy legible.
bricks(base,4.87,-8.21,11.08,.88,3.72)
panel(base,-8.22,-8.49,2.17,3.42,2.56,3)
panel(base,-4.59,-8.49,2.17,3.49,2.56,3,True)
panel(base,-1.89,-8.49,2.17,1.68,2.56,1)
panel(base,3.14,-8.53,2.50,4.19,1.85,3)
bricks(base,8.10,-8.53,4.67,.92,3.61)
for x,y in ((-10.28,-8.69),(-6.25,-8.75),(-.86,-8.73),(1.28,-8.46),(5.81,-8.45),(10.27,-8.43)):
 col(base,x,y,.82,3.76,.174)
 for z,r in ((3.46,.09),(3.52,.106)):
  pipe(base,'letters',(x,y-.135,z),(x,y-.28,z-.04),r,8)
 pipe(base,'lamp',(x,y-.251,3.399),(x,y-.251,3.445),.055,8)

upper='02 Balcony | split line and laminated glass guards'
for x,y,w,d in ((-5.32,-9.48,10.76,2.38),(5.35,-8.79,10.62,1.78)):
 b(upper,'fascia',x,y,4.02,w,d,.55)
 b(upper,'eaves',x,y,3.77,w+.06,d+.06,.13)
 for i in range(int(w/.138)):
  b(upper,'slat',x-w/2+.07+i*.138,y,3.689,.070,d-.08,.031)
 fy=y-d/2
 for i in range(math.ceil(w/1.27)):
  n=math.ceil(w/1.27);px=x-w/2+(i+.5)*w/n
  b(upper,'balustrade',px,fy-.021,4.78,w/n-.047,.025,1.0)
  if i==0:pipe(upper,'aluminum',(x-w/2,fy,4.27),(x-w/2,fy,5.29),.025,7)
  pipe(upper,'aluminum',(px+w/(2*n),fy,4.27),(px+w/(2*n),fy,5.29),.025,7)
  for dz in (4.49,5.00):
   b(upper,'aluminum',px+w/(2*n)-.03,fy-.04,dz,.089,.045,.041)
 pipe(upper,'light-metal',(x-w/2,fy,5.285),(x+w/2,fy,5.285),.028,11)
 for i in range(int(w/.76)):
  px=x-w/2+.32+i*.76
  pipe(upper,'eaves',(px,fy+.262,4.25),(px,fy+.262,4.98),.058,9)
  pipe(upper,'eaves',(px,fy+.262,4.91),(px,fy+.262,5.00),.095,10)
# Perpendicular return at the setback; the frosted glass does not span empty air.
b(upper,'balustrade',.025,-10.08,4.78,.028,1.23,1.0)
pipe(upper,'light-metal',(.025,-10.65,5.285),(.025,-9.49,5.285),.027)
b(upper,'charcoal',0,1.36,5.77,21.12,18.12,2.72)
b(upper,'charcoal-dark',0,1.35,4.02,21.02,17.90,.57)
bricks(upper,0,-8.11,20.97,4.28,6.91)
for i,x in enumerate((-8.47,-4.90,-1.35,2.19,5.73,9.17)):
 panel(upper,x,-8.36,5.53,3.08 if i not in (0,5) else 2.82,1.92,3)
for x in (-10.20,-6.60,-2.92,.68,4.27,7.73,10.23):
 col(upper,x,-8.57,4.29,7.03,.138)
# Rear and sides are neutral closures, not invented windows.
b(upper,'eaves',0,9.85,6.99,21.16,.31,.32)

roof='03 Roof | tiled silhouette and exposed white rafters'
W=22.9;D=21.77;Y=.11;Z=7.19
def tilepoint(x,t):
 q=(abs(x)/(W/2))**7
 return (x,Y+D/2*t,Z+1.55*(1-abs(t))**1.62+q*(.30+.12*t*t))
xs=[-W/2+W*i/96 for i in range(97)]
ts=[i/7 for i in range(-7,8)]
for i,(x,q) in enumerate(zip(xs,xs[1:])):
 for u,v in zip(ts,ts[1:]):
  f(roof,'tile',[tilepoint(x,u),tilepoint(q,u),tilepoint(q,v),tilepoint(x,v)])
  p0,p1=tilepoint(x,u),tilepoint(x,v)
  pipe(roof,'tile',(*p0[:2],p0[2]+.038),(*p1[:2],p1[2]+.038),.068,6)
 for sign in (-1,1):
  xx,yy,zz=tilepoint(x,sign)
  pipe(roof,'tile-end',(xx,yy-.032,zz+.039),(xx,yy+.032,zz+.039),.075,9)
  if i%2==0:
   p0,p1=tilepoint(x,sign*.77),tilepoint(x,sign*.973)
   pipe(roof,'eaves',(*p0[:2],p0[2]-.16),(*p1[:2],p1[2]-.16),.083,10)
for t,m,r in ((0,'tile-end',.105),(-1,'eaves',.115),(1,'eaves',.115)):
 for x,q in zip(xs[::4],xs[4::4]):
  p0,p1=tilepoint(x,t),tilepoint(q,t)
  d=.03 if t==0 else -.17
  pipe(roof,m,(*p0[:2],p0[2]+d),(*p1[:2],p1[2]+d),r,10)
for x in (-W/2,W/2):
 for t0,t1 in zip(ts,ts[1:]):
  p0,p1=tilepoint(x,t0),tilepoint(x,t1)
  pipe(roof,'tile-end',p0,p1,.075,8)
  f(roof,'eaves',[(p0[0]*.94,p0[1],Z-.14),(p1[0]*.94,p1[1],Z-.14),(p1[0]*.94,p1[1],p1[2]-.07),(p0[0]*.94,p0[1],p0[2]-.07)])
for x,y in ((0,-10.17),(0,10.30)):
 b(roof,'eaves',x,y,7.02,22.28,.45,.25)

ground='04 Access | five steps, tactile strips and entry ramp'
b(ground,'asphalt',0,-3,-.14,36,34,.24)
b(ground,'concrete',0,-8.91,.38,21.45,3.69,.76)
for i in range(5):
 z=.145*(i+1)
 b(ground,'concrete',-5.12,-12.28+.39*i,z/2,8.94,.43,z)
 for j in range(17):
  b(ground,'fascia',-9.56+.52*j,-12.495+.39*i,z-.05,.018,.014,.090)
b(ground,'concrete',-5.12,-10.34,.385,8.94,.49,.77)
for y,xx,w in ((-12.42,-5.12,7.7),(-9.50,-4.57,3.1)):
 h=.005 if y<-12 else .773
 b(ground,'tactile',xx,y,h,w,.30,.018)
 for i in range(int(w/.11)):
  px=xx-w/2+.05+i*.11
  for j in (-.09,0,.09):
   pipe(ground,'tactile',(px,y+j,h+.004),(px,y+j,h+.019),.026,6)
ramp='05 Step-free approach | sloping concrete, parapets and tubular rails'
x0,x1=-.91,9.86
near,far=-12.89,-10.48
def ht(x):
 return .76-(x-x0)*.735/(x1-x0)
for j in range(32):
 u=x0+j*(x1-x0)/32;v=x0+(j+1)*(x1-x0)/32
 f(ramp,'concrete',[(u,near,ht(u)),(v,near,ht(v)),(v,far,ht(v)),(u,far,ht(u))])
for y in (near,far):
 # Target plane joins the deck; handrails follow the incline rather than stairs.
 for yy in (y,y-.165):
  f(ramp,'ramp',[(x0,yy,-.02),(x1,yy,-.02),(x1,yy,ht(x1)+.22),(x0,yy,ht(x0)+.22)])
 f(ramp,'ramp',[(x0,y-.165,ht(x0)+.22),(x1,y-.165,ht(x1)+.22),(x1,y,ht(x1)+.22),(x0,y,ht(x0)+.22)])
 for z in (.45,.98):
  pipe(ramp,'light-metal',(x0-.12,y-.072,ht(x0)+z),(x1+.12,y-.072,ht(x1)+z),.034,12)
 for j in range(10):
  x=x0+j*(x1-x0)/9
  pipe(ramp,'light-metal',(x,y-.072,ht(x)+.20),(x,y-.072,ht(x)+.98),.031,11)
b(ramp,'concrete',-.46,-10.37,.38,1.0,1.2,.76)
for y,z in ((-13.44,.006),(-14.08,-.004)):
 b(ground,'powder',0,y,z,33,.088,.016)

sign='06 Public signs | volume letters, no photo texture'
b(sign,'powder',-5.32,-10.685,4.075,9.15,.046,.495)
b(sign,'banner',-5.20,-10.710,4.81,3.45,.042,.73)
font=bpy.data.fonts.load('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc')
def label(name,s,x,y,z,size,mat,xstretch=1.0):
 d=bpy.data.curves.new(name,'FONT');d.font=font;d.body=s;d.align_x='CENTER';d.align_y='CENTER';d.size=size;d.extrude=.009
 o=bpy.data.objects.new(name,d);S.collection.objects.link(o)
 o.location=(x,y,z);o.scale.x=xstretch;o.rotation_euler=(math.pi/2,0,0);d.materials.append(mats[mat]);o.select_set(True);bpy.context.view_layer.objects.active=o
 bpy.ops.object.convert(target='MESH');o.select_set(False)
label('Main inscription','스마트 관광도시 경주',-5.34,-10.727,4.07,1.10,'letters',1.34)
# Plain typographic interpretation of the visible banner; illustrations are not copied.
label('Banner · not a reprographic copy','황리단길',-5.20,-10.744,4.81,1.0,'banner-type',1.30)
b(sign,'powder',-.96,-13.095,1.12,.94,.048,.25)
label('Entrance identification','생활문화센터',-.96,-13.128,1.12,.19,'letters')

collections={}
for (g,m),(v,fcs) in buf.items():
 if g not in collections:
  c=bpy.data.collections.new(g);S.collection.children.link(c);collections[g]=c
 me=bpy.data.meshes.new(g+' '+m);me.from_pydata(v,[],fcs);me.update()
 ob=bpy.data.objects.new(m,me);collections[g].objects.link(ob);me.materials.append(mats[m])
 ob.select_set(True);bpy.context.view_layer.objects.active=ob
 bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT')
 bpy.ops.mesh.remove_doubles(threshold=.00001);bpy.ops.mesh.normals_make_consistent(inside=False)
 bpy.ops.object.mode_set(mode='OBJECT');ob.select_set(False)

S.world=bpy.data.worlds.new('Blue-grey daylight')
S.world.use_nodes=True
bg=S.world.node_tree.nodes['Background']
bg.inputs['Color'].default_value=(.59,.71,.88,1);bg.inputs['Strength'].default_value=.61
bpy.ops.object.light_add(type='SUN',location=(-12,-28,34))
sun=bpy.context.object;sun.rotation_euler=(math.radians(27),math.radians(-24),math.radians(-26))
sun.data.energy=2.55;sun.data.angle=.16
bpy.ops.object.camera_add();cam=bpy.context.object;S.camera=cam
S.render.engine='CYCLES';S.cycles.samples=42;S.cycles.use_denoising=False
S.view_settings.view_transform='AgX'
S.render.resolution_x=1280;S.render.resolution_y=760
S.render.image_settings.file_format='JPEG';S.render.image_settings.quality=89
def view(at,look,lens):
 cam.location=at;cam.rotation_euler=(Vector(look)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=lens
view((13,-30,6.1),(-.35,-8.3,4.12),29)
S['place']='Hwangridan-gil Living Culture Center, Poseok-ro 1058-26'
S['evidence']='2026-09 municipal release photograph and VisitKorea entrance and oblique images; site dimensions are inferred.'
bpy.ops.wm.save_as_mainfile(filepath=str(out/'hwangridan-center.blend'),compress=True)
if a.render:
 S.render.filepath=str(out/'hwangridan-center-exterior.jpg');bpy.ops.render.render(write_still=True)
 view((10.1,-18.1,3.38),(-1.10,-10.51,1.98),28)
 S.render.filepath=str(out/'hwangridan-center-ramp.jpg');bpy.ops.render.render(write_still=True)
# OSM way 1481128675. Front direction inferred from road approach.
east,north=-48.0975,361.915
grid=json.load(gzip.open(Path(__file__).resolve().parent.parent/'data/gyeongju-scene.json.gz'))['grid']
cx=(east-grid['x'])/grid['step'];cy=(north-grid['y'])/grid['step'];i,j=int(cx),int(cy)
u,v=cx-i,cy-j;hs=grid['heights'];A,B,C,D=hs[j][i],hs[j][i+1],hs[j+1][i],hs[j+1][i+1]
h=(A+(B-A)*u+(D-B)*v if u>=v else A+(D-C)*u+(C-A)*v)
M=Matrix.Translation((east/1000,north/1000,h/500))@Matrix.Rotation(math.radians(-9.56),4,'Z')@Matrix.Scale(.001,4)
bpy.ops.object.select_all(action='DESELECT')
for o in S.objects:
 if o.type=='MESH':o.matrix_world=M@o.matrix_world;o.select_set(True)
bpy.ops.export_scene.gltf(filepath=str(out/'hwangridan-center-raw.glb'),export_format='GLB',use_selection=True)
print(json.dumps(dict(east=east,north=north,elevation=h,parts=len(buf)+3)))
